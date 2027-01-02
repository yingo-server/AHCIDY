#!/usr/bin/env python3
"""真实客户端测试：启动到主菜单 → 直连服务器 → 打字发一条消息 → 截屏。

用法：
    python3 scripts/client_connect.py --mods-dir /tmp/stage/mods \
        --server vip.bj.frp.one:22717 --message "AHCIDY full-pc 42.3s"
输出 client-report.json（menuSeconds / connectSeconds / sent 等）。
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import signal
import shutil
import subprocess
import sys
import time
import queue
import threading

import minecraft_launcher_lib as mll

MENU_MARK = ("Sound engine started", "OpenAL initialized", "Created: ", "Narrator library")
JOIN_MARK = ("Connecting to ", "Connected to ", "joined the game")
BAD_MARK = ("Error loading mods", "ModLoadingException", "Failed to wait for future",
            "Game crashed", "Missing or unsupported mandatory", "UnsatisfiedLinkError",
            "FATAL")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mc-dir", default="/tmp/mcclient")
    ap.add_argument("--mods-dir", required=True)
    ap.add_argument("--neoforge", default="21.1.269")
    ap.add_argument("--server", default="vip.bj.frp.one:22717")
    ap.add_argument("--message", default="")
    ap.add_argument("--message-template", default="AHCIDY {edition} {menu}s")
    ap.add_argument("--edition", default="full-pc")
    ap.add_argument("--host", default=None)
    ap.add_argument("--port", default=None)
    ap.add_argument("--shot", default="client-shot.png")
    ap.add_argument("--log", default="client.log")
    ap.add_argument("--report", default="client-report.json")
    ap.add_argument("--boot-timeout", type=int, default=480)
    ap.add_argument("--join-wait", type=int, default=90)
    args = ap.parse_args()

    host, port = args.host, args.port
    if not host:
        host, _, port = args.server.partition(":")

    mc = pathlib.Path(args.mc_dir).resolve()
    mc.mkdir(parents=True, exist_ok=True)
    print("== 安装 1.21.1 + NeoForge", args.neoforge, flush=True)
    loader = mll.mod_loader.get_mod_loader("neoforge")
    version_id = loader.install("1.21.1", str(mc), loader_version=args.neoforge)
    print("version:", version_id, flush=True)

    mods = mc / "mods"
    if mods.exists():
        shutil.rmtree(mods)
    shutil.copytree(args.mods_dir, mods)
    print("mods:", len(list(mods.glob("*.jar"))), flush=True)

    options = {"username": "AHCIDYBot", "uuid": "00000000000000000000000000000000",
               "token": "0", "gameDirectory": str(mc),
               "launcherName": "AHCIDY-CI", "launcherVersion": "1.0"}
    cmd = mll.command.get_minecraft_command(version_id, str(mc), options)
    cmd += ["--quickPlayMultiplayer", f"{host}:{port}"]

    env = os.environ.copy()
    env.update({"LIBGL_ALWAYS_SOFTWARE": "1", "GALLIUM_DRIVER": "llvmpipe",
                "MESA_GL_VERSION_OVERRIDE": "4.5", "MESA_GLSL_VERSION_OVERRIDE": "450",
                "ALSOFT_DRIVERS": "null"})

    display = ":99"
    xvfb = subprocess.Popen(["Xvfb", display, "-screen", "0", "1280x720x24", "-nolisten", "tcp"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    env["DISPLAY"] = display
    time.sleep(1.5)

    log_path = pathlib.Path(args.log)
    log_path.write_text("", encoding="utf-8")
    t0 = time.time()
    proc = subprocess.Popen(cmd, cwd=str(mc), env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, bufsize=1,
                            start_new_session=True)
    t_menu = t_join = None
    errs: list[str] = []
    q: "queue.Queue[str]" = queue.Queue()

    def reader():
        assert proc.stdout is not None
        for line in proc.stdout:
            q.put(line)
        q.put("")

    threading.Thread(target=reader, daemon=True).start()

    deadline = time.time() + args.boot_timeout
    last_log = time.time()
    with log_path.open("a", encoding="utf-8") as fh:
        while time.time() < deadline:
            try:
                line = q.get(timeout=0.5)
            except queue.Empty:
                if proc.poll() is not None and q.empty():
                    break
                if time.time() - last_log > 60:          # 60 秒无输出就提示一下
                    print(f"  ... 已 {time.time() - t0:.0f}s 无新日志（进程仍活）", flush=True)
                    last_log = time.time()
                continue
            if line == "":
                break
            last_log = time.time()
            fh.write(line)
            fh.flush()
            if t_menu is None and any(m in line for m in MENU_MARK):
                t_menu = time.time() - t0
                print(f"  [menu] {t_menu:.1f}s  {line.strip()[:90]}", flush=True)
            if any(m in line for m in BAD_MARK):
                errs.append(line.strip()[:200])
            if t_menu and t_join is None and any(m in line for m in JOIN_MARK):
                t_join = time.time() - t0
                print(f"  [join] {t_join:.1f}s  {line.strip()[:90]}", flush=True)
                break
    if t_menu is None:
        print("  ! 超时/进程结束仍未到主菜单", flush=True)

    msg = args.message or args.message_template.replace("{edition}", args.edition).replace(
        "{menu}", f"{t_menu:.1f}" if t_menu else "?")
    print("== 等待进服", flush=True)
    time.sleep(args.join_wait if t_join else 5)

    def xdo(*a: str) -> subprocess.CompletedProcess:
        return subprocess.run(["xdotool", *a], env=env, capture_output=True, text=True)

    wids = xdo("search", "--onlyvisible", "--name", "Minecraft").stdout.split()
    wid = wids[0] if wids else None
    sent = False
    if wid:
        xdo("windowfocus", "--sync", wid)
        time.sleep(1.0)
        xdo("key", "--window", wid, "t")
        time.sleep(1.0)
        xdo("type", "--window", wid, "--delay", "60", msg)
        time.sleep(0.8)
        xdo("key", "--window", wid, "Return")
        sent = True
        print(f"  xdotool 发送: {msg!r} (window {wid})", flush=True)
    else:
        print("  ! 找不到 Minecraft 窗口，无法打字", flush=True)
    time.sleep(4)

    subprocess.run(["sh", "-c", f"import -display {display} -window root {args.shot} 2>/dev/null || true"],
                   env=env, check=False)

    if proc.poll() is None:
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
            time.sleep(3)
            if proc.poll() is None:
                os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
        except Exception:  # noqa: BLE001
            pass
    xvfb.terminate()

    text = log_path.read_text(encoding="utf-8", errors="replace")
    joined = bool(re.search(r"Connecting to |Connected to |joined the game", text))
    report = {
        "server": f"{host}:{port}", "message": msg,
        "menuSeconds": round(t_menu, 2) if t_menu else None,
        "connectSeconds": round(t_join, 2) if t_join else None,
        "joined": joined, "sent": sent, "errors": len(errs),
        "errorLines": errs[:8],
        "shot": pathlib.Path(args.shot).exists(),
    }
    pathlib.Path(args.report).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    good = bool(t_menu) and joined and sent and not errs
    print("CLIENT_CONNECT:", "OK" if good else "FAIL")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
