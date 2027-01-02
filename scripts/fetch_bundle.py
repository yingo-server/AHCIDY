#!/usr/bin/env python3
"""AHCIDY 在线版安装器：按 bundle.json 从 Modrinth 下载并校验所有文件。

用法：
    python3 fetch.py                 # 下载到当前目录（mods/、mods-add/、resourcepacks/）
    python3 fetch.py --dest DIR      # 下载到指定目录
    python3 fetch.py --list          # 只列出清单，不下载
    python3 fetch.py --no-verify     # 跳过哈希校验（不建议）

每个文件都会校验 sha512（清单里预置的是 Modrinth 官方接口给出的哈希）。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys
import time
import urllib.parse
import urllib.request

API = "https://api.modrinth.com/v2"
UA = "AHCIDY-Fetch/1.0 (https://github.com/yingo-server/AHCIDY)"
HERE = pathlib.Path(__file__).resolve().parent


def read_bytes(url: str, retries: int = 4, timeout: int = 300) -> bytes:
    last: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(3 + attempt * 3)
    raise SystemExit(f"下载失败 {url}: {last}")


def resolve_from_api(slug: str, version: str, loaders: list[str], game: str) -> dict | None:
    qs = ("?loaders=" + urllib.parse.quote(json.dumps(loaders))
          + "&game_versions=" + urllib.parse.quote(json.dumps([game])))
    try:
        data = json.loads(read_bytes(f"{API}/project/{slug}/version{qs}", timeout=60))
    except SystemExit:
        return None
    for v in data:
        if v["version_number"] == version:
            f = next((x for x in v["files"] if x.get("primary")), v["files"][0])
            return {
                "url": f["url"], "file": f["filename"], "size": f["size"],
                "sha1": f["hashes"].get("sha1"), "sha512": f["hashes"].get("sha512"),
            }
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dest", default=".")
    ap.add_argument("--bundle", default=str(HERE / "bundle.json"))
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--no-verify", action="store_true")
    args = ap.parse_args()

    bundle = json.loads(pathlib.Path(args.bundle).read_text(encoding="utf-8"))
    entries = bundle["entries"]
    remote = [e for e in entries if not e.get("bundled")]
    print(f"AHCIDY {bundle['version']} / {bundle['edition']}：需下载 {len(remote)} 个文件，"
          f"共 {sum(e['size'] for e in remote) / 1048576:.1f} MB")
    if args.list:
        for e in entries:
            print(f"  [{e['group']:<9}] {e['name']:<32} {e['version']:<30} {e['size'] / 1048576:6.1f} MB")
        return 0

    dest = pathlib.Path(args.dest)
    ok = skipped = failed = 0
    for e in entries:
        if e.get("bundled"):
            print(f"  * {e['dir']}/{e['file']}（随包附带，跳过）")
            skipped += 1
            continue
        target = dest / e["dir"] / e["file"]
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists() and target.stat().st_size == e["size"]:
            if args.no_verify or hashlib.sha512(target.read_bytes()).hexdigest() == e["sha512"]:
                print(f"  = {e['dir']}/{e['file']}（已存在且校验通过）")
                skipped += 1
                continue

        blob = None
        try:
            blob = read_bytes(e["url"])
        except SystemExit:
            blob = None
        if blob is not None and hashlib.sha512(blob).hexdigest() != e["sha512"]:
            blob = None
        if blob is None:  # 清单里的直链失效时回落到 API 解析
            loaders = ["neoforge"] if e["group"] != "resourcepacks" else ["minecraft"]
            info = resolve_from_api(e["slug"], e["version"], loaders, bundle["minecraft"])
            if info and info.get("sha512") == e["sha512"]:
                blob = read_bytes(info["url"])

        if blob is None:
            print(f"  ! {e['name']}: 下载失败或哈希不符")
            failed += 1
            continue
        if not args.no_verify and hashlib.sha512(blob).hexdigest() != e["sha512"]:
            print(f"  ! {e['name']}: 哈希不符，已丢弃")
            failed += 1
            continue
        target.write_bytes(blob)
        print(f"  + {e['dir']}/{e['file']}  {len(blob) / 1048576:.1f} MB")
        ok += 1

    print(f"\n完成：新下载 {ok}，已存在 {skipped}，失败 {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
