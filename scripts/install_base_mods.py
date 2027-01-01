#!/usr/bin/env python3
"""把仓库 mods/ 里服务端可用的模组拷进目标目录（默认 server/mods）。

sodium / immediatelyfast / dynamic_fps / mousetweaks 是纯客户端，装在专用服务端
会在 prelaunch 阶段直接崩，按 mods.json 的 side 字段跳过。
"""
from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dest", default="mods")
    args = ap.parse_args()
    dest = pathlib.Path(args.dest)
    dest.mkdir(parents=True, exist_ok=True)

    data = json.loads((ROOT / "mods.json").read_text(encoding="utf-8"))
    copied, skipped = [], []
    for mod in data["mods"]:
        if mod.get("side") == "client-only":
            skipped.append(mod["modId"])
            continue
        shutil.copy2(ROOT / "mods" / mod["file"], dest / mod["file"])
        copied.append(mod["modId"])
    print("基础服务端模组:", len(copied), sorted(copied))
    print("跳过(仅客户端):", sorted(skipped))
    return 0


if __name__ == "__main__":
    sys.exit(main())
