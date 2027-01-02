#!/usr/bin/env python3
"""把 mods-add 里服务端可用的 jar 拷进目标目录（默认 server/mods）。

按 mods-add/mods-add.json 的 side 字段跳过 client-only 模组；
依赖库（both）会一起装上，缺前置的话服务端会在加载阶段报错。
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
    data = json.loads((ROOT / "mods-add" / "mods-add.json").read_text(encoding="utf-8"))
    copied, skipped = [], []
    for mod in data["mods"]:
        if mod.get("side") == "client-only":
            skipped.append(mod["slug"])
            continue
        shutil.copy2(ROOT / "mods-add" / mod["file"], dest / mod["file"])
        copied.append(mod["slug"])
    print("mods-add 服务端模组:", len(copied), sorted(copied))
    print("跳过(仅客户端):", sorted(skipped))
    return 0


if __name__ == "__main__":
    sys.exit(main())
