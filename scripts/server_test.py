#!/usr/bin/env python3
"""起一台 NeoForge 服务端，做冒烟测试与基础性能采样。

流程：启动 -> 等 Done -> /tick query 取 MSPT -> 20 次状态查询测延迟
-> 离线登录探测 -> 静置 30 秒统计 "Can't keep up" -> /stop -> 输出 JSON。

用法：
    python3 scripts/server_test.py --server-dir server --report server-report.json
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import statistics
import subprocess
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import mc_probe  # noqa: E402


def read_log(path: pathlib.Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return ""


def wait_for(proc: subprocess.Popen, log: pathlib.Path, pattern: str, deadline_s: int) -> float:
    start = time.time()
    while time.time() - start < deadline_s:
        text = read_log(log)
        if re.search(pattern, text):
            return time.time() - start
        if proc.poll() is not None:
            raise SystemExit("服务端进程提前退出：\n" + "\n".join(text.splitlines()[-60:]))
        time.sleep(3)
    raise SystemExit("等待超时：%s\n%s" % (pattern, "\n".join(read_log(log).splitlines()[-60:])))


def send(proc: subprocess.Popen, command: str) -> None:
    assert proc.stdin is not None
    proc.stdin.write(command + "\n")
    proc.stdin.flush()


def sample_tick(proc: subprocess.Popen, log: pathlib.Path, rounds: int = 3) -> list[float]:
    values: list[float] = []
    for _ in range(rounds):
        before = read_log(log)
        send(proc, "tick query")
        time.sleep(3)
        after = read_log(log)
        chunk = after[len(before):]
        m = re.search(r"Average time per tick:\s*([\d.]+)\s*ms", chunk)
        if not m:
            m = re.search(r"Average tick time:\s*([\d.]+)\s*ms", chunk)
        if m:
            values.append(float(m.group(1)))
    return values


def ping_latency(host: str, port: int, rounds: int = 20) -> list[float]:
    samples: list[float] = []
    for _ in range(rounds):
        t0 = time.perf_counter()
        conn = mc_probe.Conn(host, port)
        try:
            mc_probe.server_state(conn, host, port)
        finally:
            conn.close()
        samples.append((time.perf_counter() - t0) * 1000)
    return samples


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--server-dir", default="server")
    ap.add_argument("--version-file", default="neoforge-version.txt")
    ap.add_argument("--report", default="server-report.json")
    ap.add_argument("--boot-timeout", type=int, default=1500)
    ap.add_argument("--idle", type=int, default=30)
    ap.add_argument("--load", type=int, default=300, help="负载阶段召唤的生物数量（0 关闭）")
    args = ap.parse_args()

    srv = pathlib.Path(args.server_dir).resolve()
    log = srv / "server.log"
    nfv = pathlib.Path(args.version_file).read_text().strip()
    args_file = srv / "libraries/net/neoforged/neoforge" / nfv / "unix_args.txt"

    cmd = ["java", "-Xms1536M", "-Xmx3G", f"@{args_file}", "nogui"]
    print("启动:", " ".join(cmd))
    with log.open("w", encoding="utf-8") as fh:
        proc = subprocess.Popen(cmd, cwd=srv, stdin=subprocess.PIPE, stdout=fh,
                                stderr=subprocess.STDOUT, text=True)
        try:
            waited = wait_for(proc, log, r"Done \([0-9.]+s\)! For help", args.boot_timeout)
            boot = re.search(r"Done \(([0-9.]+)s\)! For help", read_log(log))
            boot_s = float(boot.group(1)) if boot else waited
            print(f"启动完成，日志耗时 {boot_s}s（实际等待 {waited:.0f}s）")

            mcpt = sample_tick(proc, log)
            print("MSPT 采样:", mcpt or "无 /tick 输出")

            lat = ping_latency("127.0.0.1", 25565)
            print(f"状态查询延迟: 中位数 {statistics.median(lat):.1f} ms，最大 {max(lat):.1f} ms")

            login = mc_probe.try_login("127.0.0.1", 25565, "ahcidy_ci_probe")
            print("登录探测:", json.dumps(login, ensure_ascii=False))
            if not login.get("ok"):
                raise SystemExit("登录探测失败")

            before = read_log(log)
            time.sleep(args.idle)
            new = read_log(log)[len(before):]
            behind = len(re.findall(r"Can't keep up", new))

            load_mspt = []
            if args.load:
                for cmd in (
                    "forceload add -64 -64 64 64",
                    "gamerule doMobSpawning false",
                    "execute positioned 0 -59 0 run summon minecraft:cow ~ ~ ~",
                ):
                    send(proc, cmd)
                for _ in range(args.load):
                    send(proc, "execute positioned 0 -59 0 run summon minecraft:cow ~ ~ ~")
                time.sleep(15)
                load_mspt = sample_tick(proc, log, rounds=3)
                send(proc, "kill @e[type=minecraft:cow]")
                send(proc, "forceload remove all")
                time.sleep(5)
                print("负载 MSPT:", load_mspt or "无 /tick 输出")

            send(proc, "stop")
            try:
                proc.wait(timeout=120)
            except subprocess.TimeoutExpired:
                proc.kill()

            report = {
                "bootSeconds": round(boot_s, 2),
                "msptSamples": [round(v, 3) for v in mcpt],
                "msptMedian": round(statistics.median(mcpt), 3) if mcpt else None,
                "statusPingMsMedian": round(statistics.median(lat), 2),
                "statusPingMsMax": round(max(lat), 2),
                "statusPings": len(lat),
                "loginOk": True,
                "cantKeepUp": behind,
                "loadMods": args.load,
                "loadMsptSamples": [round(v, 3) for v in load_mspt],
                "loadMsptMedian": round(statistics.median(load_mspt), 3) if load_mspt else None,
                "mods": len(list((srv / "mods").glob("*.jar"))),
            }
            pathlib.Path(args.report).write_text(json.dumps(report, ensure_ascii=False, indent=2),
                                                 encoding="utf-8")
            print(json.dumps(report, ensure_ascii=False))
            return 0
        finally:
            if proc.poll() is None:
                proc.kill()


if __name__ == "__main__":
    sys.exit(main())
