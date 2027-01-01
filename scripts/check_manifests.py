#!/usr/bin/env python3
"""清单结构检查：mods.json 与 perf-mods.json。"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main() -> int:
    data = json.loads((ROOT / "mods.json").read_text(encoding="utf-8"))
    assert data["minecraft"] == "1.21.1", data["minecraft"]
    assert data["loader"] == "neoforge", data["loader"]
    assert data["modCount"] == len(data["mods"]) == 19, data["modCount"]
    ids = [m["modId"] for m in data["mods"]]
    assert len(ids) == len(set(ids)), f"modId 重复: {ids}"
    for m in data["mods"]:
        for key in ("name", "modId", "version", "role", "license", "side"):
            assert m.get(key), f"{m.get('modId')} 缺 {key}"

    perf = json.loads((ROOT / "perf-mods.json").read_text(encoding="utf-8"))
    assert perf["minecraft"] == "1.21.1" and perf["loader"] == "neoforge"
    slugs = [m["slug"] for m in perf["mods"]]
    assert len(slugs) == len(set(slugs)), f"slug 重复: {slugs}"
    for m in perf["mods"]:
        for key in ("name", "slug", "version", "side", "role"):
            assert m.get(key), f"{m} 缺 {key}"
        assert m["side"] in ("both", "client-only", "auto"), m["side"]

    assert (ROOT / "mods" / "NOTICE.md").exists(), "缺 mods/NOTICE.md"
    assert (ROOT / "mods" / "SHA256SUMS").exists(), "缺 mods/SHA256SUMS"
    print(f"mods.json OK: {len(ids)}；perf-mods.json OK: {len(slugs)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
