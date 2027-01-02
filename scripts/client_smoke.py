#!/usr/bin/env python3
"""真实客户端冒烟测试：真装 1.21.1 + NeoForge，真启动客户端到主菜单，出问题就截屏。

服务端测不出来的东西（NeoCocoa 那种加载期就炸的客户端 mod）在这里会现形。
依赖：minecraft-launcher-lib、Xvfb、mesa(llvmpipe)、ImageMagick。

用法：
    python3 scripts/client_smoke.py --mods-dir /tmp/stage/mods --shot client.png --log client.log
"""
from __future__ import annotations

import argparse
import os
import pathlib
import shutil
import signal
import subprocess
import sys
import time

import minecraft_launcher_lib as mll

MENU_MARKERS = (
    "Sound engine started",
    "OpenAL initialized",
    "Narrator library",
    "Created: ",
    "Setting user: ",
)
ERROR_MARKERS = (
    "Error loading mods",
    "ModLoadingException",
    "Failed to wait for future",
    "Game crashed",
    "A potential solution has been determined",
    "Missing or unsupported mandatory dependencies",
    "java.lang.UnsatisfiedLinkError",
    "FATAL",
)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mc-dir", default="/tmp/mcclient")
    ap.add_argument("--mods-dir", required=True)
    ap.add_argument("--neoforge", default="21.1.269")
    ap.add_argument("--shot", default="client-shot.png")
    ap.add_argument("--log", default="client.log")
    ap.add_argument("--timeout", type=int, default=420)
    ap.add_argument("--settle", type=int, default=12)
    args = ap.parse_args()

    mc = pathlib.Path(args.mc_dir).resolve()
    mc.mkdir(parents=True, exist_ok=True)

    print("== 安装 1.21.1 + NeoForge", args.neoforge, flush=True)
    loader = mll.mod_loader.get_mod_loader("neoforge")
    version_id = loader.install("1.21.1", str(mc), loader_version=args.neoforge)
    print("version id:", version_id, flush=True)

    mods_target = mc / "mods"
    if mods_target.exists():
        shutil.rmtree(mods_target)
    shutil.copytree(args.mods_dir, mods_target)
    jars = sorted(mods_target.glob("*.jar"))
    print(f"mods: {len(jars)} 个", flush=True)

    options = {
        "username": "SmokeTest",
        "uuid": "00000000000000000000000000000000",
        "token": "0",
        "gameDirectory": str(mc),
        "launcherName": "AHCIDY-CI",
        "launcherVersion": "1.0",
    }
    cmd = mll.command.get_minecraft_command(version_id, str(mc), options)

    env = os.environ.copy()
    env.update({
        "LIBGL_ALWAYS_SOFTWARE": "1",
        "GALLIUM_DRIVER": "llvmpipe",
        "MESA_GL_VERSION_OVERRIDE": "4.5",
        "MESA_GLSL_VERSION_OVERRIDE": "450",
        "ALSOFT_DRIVERS": "null",
    })

    display = ":99"
    xvfb = subprocess.Popen(["Xvfb", display, "-screen", "0", "1280x720x24", "-nolisten", "tcp"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    env["DISPLAY"] = display
    time.sleep(1.5)

    log_path = pathlib.Path(args.log)
    log_path.write_text("", encoding="utf-8")
    manifest_path = mc / "hooks.txt"

    print("== 启动客户端（Xvfb + llvmpipe）", flush=True)
    proc = subprocess.Popen(cmd, cwd=str(mc), env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, bufsize=1,
                            start_new_session=True)

    deadline = time.time() + args.timeout
    seen_menu = False
    hits_errors: list[str] = []
    recent: list[str] = []
    with log_path.open("a", encoding="utf-8") as fh:
        while time.time() < deadline:
            if proc.poll() is not None:
                break
            line = proc.stdout.readline() if proc.stdout else ""
            if not line:
                time.sleep(0.2)
                continue
            fh.write(line)
            fh.flush()
            recent.append(line.rstrip())
            if len(recent) > 400:
                recent.pop(0)
            if any(m in line for m in MENU_MARKERS):
                seen_menu = True
                print("  menu marker:", line.strip()[:120], flush=True)
                break
            if any(m in line for m in ERROR_MARKERS):
                hits_errors.append(line.strip()[:200])

    # 收起已读输出，等界面稳定后截屏
    time.sleep(args.settle)
    subprocess.run(["sh", "-c", f"import -display {display} -window root {args.shot} 2>/dev/null || true"],
                   env=env, check=False)
    shot_ok = pathlib.Path(args.shot).exists() and pathlib.Path(args.shot).stat().st_size > 8000

    # 把剩余输出也记下来（可能有后续异常）
    if proc.poll() is None:
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
            time.sleep(3)
            if proc.poll() is None:
                os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
        except Exception:  # noqa: BLE001
            pass
    try:
        rest = proc.stdout.read() if proc.stdout else ""
        if rest:
            with log_path.open("a", encoding="utf-8") as fh:
                fh.write(rest)
    except Exception:  # noqa: BLE001
        pass
    xvfb.terminate()

    log_text = log_path.read_text(encoding="utf-8", errors="replace")
    real_errors = [ln for ln in log_text.splitlines()
                   if any(m in ln for m in ("Error loading mods", "ModLoadingException",
                                            "Failed to wait for future", "Game crashed",
                                            "Missing or unsupported mandatory",
                                            "UnsatisfiedLinkError"))]
    crashed = "Game crashed" in log_text or "*** A fatal error" in log_text

    print("== 结果 ==")
    print("  到主菜单:", seen_menu)
    print("  截图:", shot_ok, args.shot)
    print("  崩溃:", crashed, "| 关键错误行:", len(real_errors))
    for ln in real_errors[:15]:
        print("   !", ln.strip()[:220])
    if not seen_menu:
        print("  日志尾部:")
        for ln in log_text.splitlines()[-25:]:
            print("   |", ln[:220])

    ok = seen_menu and not crashed and not real_errors
    print("CLIENT_SMOKE:", "OK" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
