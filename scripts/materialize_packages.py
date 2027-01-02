#!/usr/bin/env python3
"""把 editions/<档位>[/<平台>]/index.json 物化成「每版一个文件夹」。

输出（--out，默认 packages/）：
    packages/<edition>[/<variant>]/mods/*.jar
    packages/<edition>[/<variant>]/resourcepacks/*.zip
    packages/<edition>[/<variant>]/overrides/...
    packages/<edition>[/<variant>]/index.json
重复的文件每个档位各放一份（用户要求的“哪怕重复”）。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import shutil
import sys
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
UA = "AHCIDY-Packages/1.0"
CACHE = pathlib.Path("/tmp/ahcidy-pkg-cache")


def fetch(url: str, dest: pathlib.Path, sha512: str, retries: int = 4) -> None:
    if dest.exists() and hashlib.sha512(dest.read_bytes()).hexdigest() == sha512:
        return
    CACHE.mkdir(parents=True, exist_ok=True)
    cached = CACHE / (sha512[:32] + "-" + dest.name)
    if cached.exists() and hashlib.sha512(cached.read_bytes()).hexdigest() == sha512:
        shutil.copy2(cached, dest)
        return
    last = None
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=300) as r:
                body = r.read()
            if hashlib.sha512(body).hexdigest() != sha512:
                raise ValueError("sha512 mismatch")
            cached.write_bytes(body)
            dest.write_bytes(body)
            return
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(3 + i * 3)
    raise SystemExit(f"下载失败 {url}: {last}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "packages"))
    args = ap.parse_args()
    out = pathlib.Path(args.out)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    index_files = sorted((ROOT / "editions").rglob("index.json"))
    if not index_files:
        raise SystemExit("没有 editions/**/index.json，先跑 scripts/write_edition_index.py")
    for idx_path in index_files:
        doc = json.loads(idx_path.read_text(encoding="utf-8"))
        rel = idx_path.parent.relative_to(ROOT / "editions")
        dest = out / rel
        (dest / "mods").mkdir(parents=True, exist_ok=True)
        (dest / "resourcepacks").mkdir(parents=True, exist_ok=True)
        for m in doc["mods"]:
            target = dest / "mods" / m["file"]
            if m.get("repoPath"):
                shutil.copy2(ROOT / m["repoPath"], target)
            else:
                fetch(m["url"], target, m["sha512"])
        for p in doc["resourcepacks"]:
            target = dest / "resourcepacks" / p["file"]
            if p.get("repoPath"):
                shutil.copy2(ROOT / p["repoPath"], target)
            else:
                fetch(p["url"], target, p["sha512"])
        ov = ROOT / "overrides"
        if ov.exists():
            shutil.copytree(ov, dest / "overrides", dirs_exist_ok=True)
        shutil.copy2(idx_path, dest / "index.json")
        print(f"{rel}: mods={len(doc['mods'])} packs={len(doc['resourcepacks'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
