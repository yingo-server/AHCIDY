#!/usr/bin/env python3
"""按 editions.json 给每个「版本×平台」写一份 index.json 到 editions/ 下。

main 分支：只有清单（小文件）；jar 由 packages.yml 在 packages 分支里物化。
"""
from __future__ import annotations

import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_release as br  # noqa: E402

KEY_PREFIX_FLAGS = (("baseExtras", "extra:"), ("perfMods", "perf:"), ("extMods", "ext:"),
                    ("ultraMods", "ultra:"), ("modsAdd", "addon:"))


def chosen_entries(editions, entries, edition, variant):
    cfg = editions["editions"][edition]
    vcfg = editions["variants"][variant]
    keys = [f"mod:{mid}" for g in cfg["groups"] for mid in editions["groups"][g]["modIds"]]
    for flag, prefix in KEY_PREFIX_FLAGS:
        if cfg.get(flag):
            keys += [k for k in entries if k.startswith(prefix)]
    drop = set(vcfg.get("exclude", []))
    mods, packs, seen = [], [], set()
    for k in keys:
        e = entries[k]
        if e["file"] in seen:
            continue
        if vcfg.get("excludeDesktopOnly") and e.get("desktopOnly"):
            continue
        if e.get("slug") in drop:
            continue
        seen.add(e["file"])
        mods.append(e)

    rp = cfg.get("resourcePacks")
    if rp == "all":
        pack_keys = [k for k in entries if k.startswith("pack:")]
    elif isinstance(rp, list):
        pack_keys = ["pack:" + s for s in rp]
    else:
        pack_keys = []
    for k in pack_keys:
        packs.append(entries[k])
    return mods, packs


def slim(e: dict) -> dict:
    out = {k: e.get(k) for k in ("name", "file", "slug", "version", "side", "group", "url")}
    out["sha512"] = e.get("sha512")
    out["sizeMB"] = round(e.get("size", 0) / 1048576, 2)
    if e.get("repoPath"):
        out["repoPath"] = e["repoPath"]
    else:
        out["repoPath"] = None
    return out


def main() -> int:
    editions = json.loads((br.ROOT / "editions.json").read_text(encoding="utf-8"))
    entries = br.load_entries()
    out_root = br.ROOT / "editions"
    for edition, cfg in editions["editions"].items():
        for variant in cfg["variants"]:
            mods, packs = chosen_entries(editions, entries, edition, variant)
            base = out_root / edition if variant == "any" else out_root / edition / variant
            base.mkdir(parents=True, exist_ok=True)
            doc = {
                "edition": edition, "variant": variant, "minecraft": "1.21.1",
                "neoforge": br.NEOFORGE, "java": "21",
                "overrides": editions.get("overrides", []),
                "mods": [slim(e) for e in mods],
                "resourcepacks": [slim(e) for e in packs],
            }
            (base / "index.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print(f"{edition}/{variant}: {len(mods)} mods + {len(packs)} packs -> {base.relative_to(br.ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
