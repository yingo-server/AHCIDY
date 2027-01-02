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

    add = json.loads((ROOT / "mods-add" / "mods-add.json").read_text(encoding="utf-8"))
    assert add["optional"] is True and add["loader"] == "neoforge" and add["minecraft"] == "1.21.1"
    for m in add["mods"]:
        for key in ("name", "slug", "version", "file", "role", "side", "license"):
            assert m.get(key), f"mods-add {m.get('slug')} 缺 {key}"
        assert (ROOT / "mods-add" / m["file"]).exists(), f"缺文件 mods-add/{m['file']}"

    packs = json.loads((ROOT / "mods-add" / "resources-add" / "resources-add.json").read_text(encoding="utf-8"))
    assert packs["optional"] is True and packs["type"] == "resourcepack"
    for p in packs["packs"]:
        for key in ("name", "slug", "version", "file", "role", "license"):
            assert p.get(key), f"resources-add {p.get('slug')} 缺 {key}"
        assert (ROOT / "mods-add" / "resources-add" / p["file"]).exists(), f"缺文件 {p['file']}"

    extras = json.loads((ROOT / "base-extras.json").read_text(encoding="utf-8"))
    assert len(extras["mods"]) >= 1
    for m in extras["mods"]:
        for key in ("name", "slug", "version", "side", "role"):
            assert m.get(key), f"base-extras {m} 缺 {key}"

    ext = json.loads((ROOT / "ext-mods.json").read_text(encoding="utf-8"))
    for m in ext["mods"]:
        for key in ("name", "slug", "version", "side", "role"):
            assert m.get(key), f"ext-mods {m} 缺 {key}"
        if m.get("localFile"):
            assert (ROOT / "mods-ext" / m["file"]).exists(), f"缺文件 mods-ext/{m['file']}"
    ultra = json.loads((ROOT / "ultra-mods.json").read_text(encoding="utf-8"))
    assert len(ultra["mods"]) == 10, len(ultra["mods"])
    for m in ultra["mods"]:
        for key in ("name", "slug", "version", "side", "role"):
            assert m.get(key), f"ultra-mods {m} 缺 {key}"

    for d in ("mods", "mods-add", "mods-add/resources-add"):
        assert (ROOT / d / "SHA256SUMS").exists(), f"缺 {d}/SHA256SUMS"

    ed = json.loads((ROOT / "editions.json").read_text(encoding="utf-8"))
    known = {m["modId"] for m in data["mods"]}
    for gname, g in ed["groups"].items():
        for mid in g["modIds"]:
            assert mid in known, f"editions.json 的 {gname} 引用了未知 modId: {mid}"
    for ename, cfg in ed["editions"].items():
        for gname in cfg["groups"]:
            assert gname in ed["groups"], f"{ename} 引用了未知分组 {gname}"
    assert set(ed["editions"]) == {"base", "default", "full", "ultra"}, list(ed["editions"])
    assert all(m["slug"] != "neococoa" for m in json.loads((ROOT / "mods-add" / "mods-add.json").read_text(encoding="utf-8"))["mods"])
    assert set(ed["variants"]) == {"any", "pc", "mobile"}, list(ed["variants"])
    by = {name: ed["editions"][name]["variants"] for name in ed["editions"]}
    assert by["base"] == ["any"], f"base 不应分平台: {by['base']}"
    assert by["default"] == ["pc", "mobile"] and by["full"] == ["pc", "mobile"], by
    assert by["ultra"] == ["pc"], f"ultra 仅 PC: {by['ultra']}"
    assert ed["editions"]["base"]["extMods"] is False, "base 不应含 ext 模组"
    assert ed["editions"]["default"]["extMods"] is True and ed["editions"]["default"]["modsAdd"] is False
    # 三档递进关系：base 无 qol/modsAdd；default 有 qol 无 modsAdd；full 全有
    assert "qol" not in ed["editions"]["base"]["groups"], "base 档不应包含 qol 组"
    assert ed["editions"]["base"]["modsAdd"] is False, "base 档不应包含 mods-add"
    assert "qol" in ed["editions"]["default"]["groups"], "default 档应包含 qol 组"
    assert ed["editions"]["default"]["modsAdd"] is False, "default 档不应包含 mods-add"
    assert ed["editions"]["full"]["modsAdd"] is True and ed["editions"]["full"]["resourcePacks"] == "all"
    assert ed["editions"]["base"]["resourcePacks"] == ["patrix-32x"], ed["editions"]["base"]["resourcePacks"]
    assert len(ed["editions"]["default"]["resourcePacks"]) == 4, ed["editions"]["default"]["resourcePacks"]
    assert (ROOT / "overrides" / "config" / "battlemusic-client.toml").exists()
    assert (ROOT / "overrides" / "resourcepacks" / "AHCIDY-BattleMusic.zip").exists()
    total = sum(len(v) for v in by.values()) * 2
    print(f"editions.json OK: {list(ed['editions'])}，平台变体 {by}，共 {total} 个包")

    assert (ROOT / "mods" / "NOTICE.md").exists(), "缺 mods/NOTICE.md"
    assert (ROOT / "mods" / "SHA256SUMS").exists(), "缺 mods/SHA256SUMS"
    print(f"mods.json OK: {len(ids)}；perf-mods.json OK: {len(slugs)}；"
          f"mods-add OK: {len(add['mods'])}；resources-add OK: {len(packs['packs'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
