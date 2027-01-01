#!/usr/bin/env python3
"""按 perf-mods.json 从 Modrinth 官方接口下载性能优化模组并校验哈希。

仓库不分发这些 jar，只放版本清单；下载与校验交给 CI（或本地手动跑）。
side=auto 的条目会读下载到的 jar 里 neoforge.mods.toml 的 side 声明自动判定。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re
import sys
import time
import urllib.parse
import urllib.request
import zipfile

API = "https://api.modrinth.com/v2"
UA = "AHCIDY-CI/1.0 (https://github.com/yingo-server/AHCIDY)"
ROOT = pathlib.Path(__file__).resolve().parent.parent


def http_json(url: str, retries: int = 4):
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(2 + attempt * 2)
    raise SystemExit(f"请求失败 {url}: {last}")


def download(url: str, dest: pathlib.Path, retries: int = 4) -> None:
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=180) as resp:
                dest.write_bytes(resp.read())
            return
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(3 + attempt * 3)
    raise SystemExit(f"下载失败 {url}: {last}")


def detect_side(jar: pathlib.Path) -> str:
    """读 jar 内 mods.toml：所有 side 声明都是 CLIENT 就判为 client-only。"""
    try:
        with zipfile.ZipFile(jar) as z:
            text = ""
            for name in ("META-INF/neoforge.mods.toml", "META-INF/mods.toml"):
                if name in z.namelist():
                    text = z.read(name).decode("utf-8", "replace")
                    break
        sides = {s.upper() for s in re.findall(r'side\s*=\s*"(\w+)"', text)}
        if sides == {"CLIENT"}:
            return "client-only"
        return "both"
    except Exception:  # noqa: BLE001
        return "unknown"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dest", default=str(ROOT / "mods"), help="下载目录")
    ap.add_argument("--server-only", action="store_true", help="跳过 client-only 模组")
    ap.add_argument("--report", default="", help="把结果写成 JSON")
    args = ap.parse_args()

    manifest = json.loads((ROOT / "perf-mods.json").read_text(encoding="utf-8"))
    dest = pathlib.Path(args.dest)
    dest.mkdir(parents=True, exist_ok=True)

    qs = "?loaders=" + urllib.parse.quote('["neoforge"]') + "&game_versions=" + urllib.parse.quote('["1.21.1"]')
    report, failed, skipped = [], [], []

    for entry in manifest["mods"]:
        versions = http_json(f"{API}/project/{entry['slug']}/version{qs}")
        picked = next((v for v in versions if v["version_number"] == entry["version"]), None)
        if picked is None:
            versions.sort(key=lambda v: v["date_published"], reverse=True)
            picked = versions[0] if versions else None
            if picked is None:
                failed.append(f"{entry['name']}: 无 1.21.1/neoforge 版本")
                continue
            print(f"! {entry['name']}: 清单写的是 {entry['version']}，接口上没有，改用 {picked['version_number']}")
        files = picked["files"]
        primary = next((f for f in files if f.get("primary")), files[0])
        target = dest / primary["filename"]

        side = entry.get("side", "both")
        if side == "auto" and args.server_only and target.exists():
            side = detect_side(target)

        if args.server_only and side == "client-only":
            skipped.append(entry["name"])
            report.append({"name": entry["name"], "slug": entry["slug"],
                           "version": picked["version_number"], "file": primary["filename"],
                           "side": "client-only", "skipped": True, "ok": True})
            print(f"  {entry['name']:<28} {picked['version_number']:<28} 跳过（仅客户端）")
            continue

        download(primary["url"], target)
        body = target.read_bytes()
        sha1 = hashlib.sha1(body).hexdigest()
        sha512 = hashlib.sha512(body).hexdigest()
        ok = sha1 == primary["hashes"].get("sha1", sha1) and sha512 == primary["hashes"].get("sha512", sha512)
        if side == "auto":
            side = detect_side(target)
            print(f"    ^ {entry['name']} 判定 side={side}")
        print(f"  {entry['name']:<28} {picked['version_number']:<28} {primary['filename']:<56} {side:<12} {'OK' if ok else 'HASH MISMATCH'}")
        report.append({
            "name": entry["name"], "slug": entry["slug"], "version": picked["version_number"],
            "file": primary["filename"], "sizeMB": round(primary["size"] / 1048576, 2),
            "side": side, "sha1": sha1, "sha512": sha512, "ok": ok, "skipped": False,
        })
        if not ok:
            failed.append(f"{entry['name']}: 哈希不匹配")

    kept = [r for r in report if not r["skipped"]]
    print(f"下载 {len(kept)} 个，跳过(client-only) {len(skipped)} 个 -> {skipped}")
    if args.report:
        pathlib.Path(args.report).write_text(json.dumps(
            {"downloaded": kept, "skipped_client_only": skipped, "failed": failed},
            ensure_ascii=False, indent=2), encoding="utf-8")
    if failed:
        print("失败:", failed)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
