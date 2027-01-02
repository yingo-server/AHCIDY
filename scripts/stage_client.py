#!/usr/bin/env python3
"""按 editions/<tier>[/<variant>]/index.json 把 mod 备到临时目录（客户端测试用，不下材质包）。"""
from __future__ import annotations
import argparse, hashlib, json, pathlib, shutil, time, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
UA = "AHCIDY-ClientTest/1.0"
CACHE = pathlib.Path("/tmp/ahcidy-stage-cache")


def fetch(url: str, dest: pathlib.Path, sha512: str, retries: int = 4) -> None:
    if dest.exists() and hashlib.sha512(dest.read_bytes()).hexdigest() == sha512:
        return
    CACHE.mkdir(parents=True, exist_ok=True)
    c = CACHE / (sha512[:32] + "-" + dest.name)
    if c.exists() and hashlib.sha512(c.read_bytes()).hexdigest() == sha512:
        shutil.copy2(c, dest); return
    last = None
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=300) as r:
                body = r.read()
            if hashlib.sha512(body).hexdigest() != sha512:
                raise ValueError("sha512 mismatch")
            c.write_bytes(body); dest.write_bytes(body); return
        except Exception as exc:  # noqa: BLE001
            last = exc; time.sleep(3 + i * 3)
    raise SystemExit(f"下载失败 {url}: {last}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--index", required=True)
    ap.add_argument("--dest", required=True)
    ap.add_argument("--packs", action="store_true")
    ap.add_argument("--exclude", default="", help="逗号分隔的 slug（测试时跳过，如 muonium）")
    args = ap.parse_args()
    doc = json.loads(pathlib.Path(args.index).read_text(encoding="utf-8"))
    out = pathlib.Path(args.dest)
    mods = out / "mods"
    if mods.exists(): shutil.rmtree(mods)
    mods.mkdir(parents=True)
    drop = {x.strip().lower() for x in args.exclude.split(",") if x.strip()}
    for m in doc["mods"]:
        if (m.get("slug") or "").lower() in drop or any(d in m["file"].lower() for d in drop):
            print("  - skip", m["file"])
            continue
        t = mods / m["file"]
        if m.get("repoPath"):
            shutil.copy2(ROOT / m["repoPath"], t)
        else:
            fetch(m["url"], t, m["sha512"])
    print(f"{args.index}: {len(doc['mods'])} mods -> {mods}")
    if args.packs:
        rp = out / "resourcepacks"; rp.mkdir(exist_ok=True)
        for p in doc["resourcepacks"]:
            t = rp / p["file"]
            if p.get("repoPath"): shutil.copy2(ROOT / p["repoPath"], t)
            else: fetch(p["url"], t, p["sha512"])
        print(f"packs: {len(doc['resourcepacks'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
