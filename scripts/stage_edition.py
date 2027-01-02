#!/usr/bin/env python3
"""按 editions.json 把某档某平台的模组备到目标目录（客户端冒烟测试用，不打包）。"""
from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_release as br  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--edition", required=True, choices=["base", "default", "full", "ultra"])
    ap.add_argument("--variant", default="pc", choices=["any", "pc", "mobile"])
    ap.add_argument("--dest", required=True)
    args = ap.parse_args()

    editions = json.loads((br.ROOT / "editions.json").read_text(encoding="utf-8"))
    entries = br.load_entries()
    cfg = editions["editions"][args.edition]
    vcfg = editions["variants"][args.variant]

    keys = [f"mod:{mid}" for g in cfg["groups"] for mid in editions["groups"][g]["modIds"]]
    flags = [("baseExtras", "extra:"), ("perfMods", "perf:"), ("extMods", "ext:"),
             ("ultraMods", "ultra:"), ("modsAdd", "addon:")]
    for flag, prefix in flags:
        if cfg.get(flag):
            keys += [k for k in entries if k.startswith(prefix)]

    drop = set(vcfg.get("exclude", []))
    chosen, seen = [], set()
    for k in keys:
        e = entries[k]
        if e["file"] in seen:
            continue
        if vcfg.get("excludeDesktopOnly") and e.get("desktopOnly"):
            continue
        if e.get("slug") in drop:
            continue
        seen.add(e["file"])
        chosen.append(e)

    dest = pathlib.Path(args.dest) / "mods"
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True, exist_ok=True)
    for e in chosen:
        tgt = dest / e["file"]
        if e.get("repoPath"):
            shutil.copy2(br.ROOT / e["repoPath"], tgt)
        else:
            tgt.write_bytes(br.local_bytes(e))
        print(f"  + {e['file']}  ({tgt.stat().st_size / 1048576:.1f} MB)")
    print(f"{args.edition}/{args.variant}: {len(chosen)} 个 mod 已备好 -> {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
