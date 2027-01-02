#!/usr/bin/env python3
"""打包 AHCIDY 发行版：基础 / 可选 × 在线获取 / 离线。

输出到 --out 目录（默认 dist/）：
    AHCIDY-base-online-<ver>.zip     仅清单 + 安装器（脚本自己去 Modrinth 拉）
    AHCIDY-base-offline-<ver>.zip    基础 19 个 jar 全带
    AHCIDY-optional-online-<ver>.zip 可选版清单 + 安装器
    AHCIDY-optional-offline-<ver>.zip  基础 + 可选模组 + 材质包全带
    以及 release-notes.md、SHA256SUMS.txt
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
import zipfile

API = "https://api.modrinth.com/v2"
UA = "AHCIDY-Release/1.0 (https://github.com/yingo-server/AHCIDY)"
ROOT = pathlib.Path(__file__).resolve().parent.parent
VERSION = "0.1.0"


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


def slug_of(modrinth_url: str) -> str:
    return modrinth_url.rstrip("/").split("/")[-1]


def resolve(slug: str, version: str, kind: str) -> dict:
    qs = ("?loaders=" + urllib.parse.quote(json.dumps(["neoforge" if kind != "pack" else "minecraft"]))
          + "&game_versions=" + urllib.parse.quote(json.dumps(["1.21.1"])))
    versions = http_json(f"{API}/project/{slug}/version{qs}")
    picked = next((v for v in versions if v["version_number"] == version), None)
    if picked is None:
        picked = next((v for v in versions if v["version_number"].startswith(version + "-")
                       or v["version_number"].startswith(version + "+")), None)
    if picked is None:
        versions.sort(key=lambda v: v["date_published"], reverse=True)
        picked = versions[0]
        print(f"! {slug}: 清单版本 {version} 未找到，改用 {picked['version_number']}", file=sys.stderr)
    f = next((x for x in picked["files"] if x.get("primary")), picked["files"][0])
    return {"url": f["url"], "file": f["filename"], "size": f["size"],
            "sha1": f["hashes"]["sha1"], "sha512": f["hashes"]["sha512"],
            "version": picked["version_number"]}


def build_entries(optional: bool) -> list[dict]:
    entries: list[dict] = []

    mods = json.loads((ROOT / "mods.json").read_text(encoding="utf-8"))["mods"]
    for m in mods:
        if not m.get("modrinth"):
            # Modrinth 上没有独立条目（如 MezzConfig），在线版直接随包带上
            local = ROOT / "mods" / m["file"]
            body = local.read_bytes()
            entries.append({"group": "mods", "dir": "mods", "name": m["name"], "slug": None,
                            "version": m["version"], "file": m["file"], "repoFile": m["file"], "size": len(body),
                            "sha1": hashlib.sha1(body).hexdigest(),
                            "sha512": hashlib.sha512(body).hexdigest(),
                            "url": None, "bundled": True, "side": m.get("side", "both")})
            continue
        info = resolve(slug_of(m["modrinth"]), m["version"], "mod")
        entries.append({"group": "mods", "dir": "mods", "name": m["name"], "slug": slug_of(m["modrinth"]),
                        "version": info["version"], "file": info["file"], "repoFile": m["file"], "size": info["size"],
                        "sha1": info["sha1"], "sha512": info["sha512"], "url": info["url"],
                        "side": m.get("side", "both")})

    if optional:
        adds = json.loads((ROOT / "mods-add" / "mods-add.json").read_text(encoding="utf-8"))["mods"]
        for m in adds:
            info = resolve(m["slug"], m["version"], "mod")
            entries.append({"group": "mods-add", "dir": "mods-add", "name": m["name"], "slug": m["slug"],
                            "version": info["version"], "file": info["file"], "size": info["size"],
                            "sha1": info["sha1"], "sha512": info["sha512"], "url": info["url"],
                            "side": m.get("side", "both")})

        packs = json.loads((ROOT / "mods-add" / "resources-add" / "resources-add.json").read_text(encoding="utf-8"))["packs"]
        for p in packs:
            info = resolve(p["slug"], p["version"], "pack")
            entries.append({"group": "resourcepacks", "dir": "mods-add/resources-add", "name": p["name"],
                            "slug": p["slug"], "version": info["version"], "file": info["file"],
                            "size": info["size"], "sha1": info["sha1"], "sha512": info["sha512"],
                            "url": info["url"], "side": "client-only"})
    return entries


BASE_NOTE = """# {title}

Minecraft 1.21.1 / NeoForge 21.1.x / Java 21 —— {edition}

## 怎么装

{steps}

## 目录说明

{dirstruct}

## 校验

{verify}

问题反馈：https://github.com/yingo-server/AHCIDY/issues
"""

STEPS_ONLINE = """1. 装 Java 21 与 NeoForge 1.21.1 客户端。
2. 在解压出来的目录里跑 `python3 fetch.py`（需要 Python 3.9+，联网）。脚本会按 bundle.json 从 Modrinth 官方接口下载{what}并逐个校验 sha512。
3. 把 `mods/` 里的 jar 复制到 `.minecraft/mods/`。
4. 启动，看到主菜单就说明依赖没问题。"""

STEPS_OFFLINE = """1. 装 Java 21 与 NeoForge 1.21.1 客户端。
2. 把 `mods/` 里的 19 个 jar 复制到 `.minecraft/mods/`。
3. 启动，看到主菜单就说明依赖没问题。"""

EXTRA_STEPS = """
5. 可选扩展：把 `mods-add/` 里的 6 个 jar 也放进 `.minecraft/mods/`；材质包（`mods-add/resources-add/*.zip`）放进 `.minecraft/resourcepacks/`，进游戏后在「选项 - 资源包」里启用。
6. 开多人服时，Double Doors 与 Connected Glass 需要服务端也放；其余 4 个是纯客户端。"""


def dirstruct(optional: bool, online: bool) -> str:
    lines = []
    if online:
        lines += ["- `fetch.py`       在线安装器，按清单下载并校验哈希",
                  "- `bundle.json`   文件清单（slug、版本、文件大小、sha1/sha512、直链）"]
    lines += ["- `mods/`          " + ("19 个基础模组 jar" if not online else "下载后的基础模组会落在这里")]
    if optional:
        lines += ["- `mods-add/`      " + ("6 个可选模组（NeoCocoa 输入法 / I18nUpdateMod 汉化 / JourneyMap 地图 / More Mouse Tweaks / Double Doors / Connected Glass）" if not online else "可选模组下载后会落在这里"),
                  "- `mods-add/resources-add/`  6 个 32x 方向材质包 + 2 个红石材质包" + ("" if not online else "（下载后落在这里）"),
                  "- `mods-add/NOTICE.md`  许可与归属，著作权归原作者"]
    lines += ["- `NOTICE.md`      各模组许可与归属，著作权归原作者",
              "- `安装说明.md`    本文件"]
    return "\n".join(lines)


def make_note(optional: bool, online: bool) -> str:
    edition = ("可选版" if optional else "基础版") + ("（在线获取）" if online else "（离线包）")
    steps = STEPS_ONLINE.format(what="模组" + ("与材质包" if optional else "")) if online else STEPS_OFFLINE
    if optional:
        steps += EXTRA_STEPS
    verify = ("- 在线版下载时已自动校验 sha512。\n- `SHA256SUMS.txt` 是清单与安装器的哈希。"
              if online else
              "- 离线版：`cd mods && sha256sum -c SHA256SUMS`（可选版另有 `cd mods-add` 与 `cd mods-add/resources-add`）。\n- `SHA256SUMS.txt` 是整包说明与清单的哈希。")
    return BASE_NOTE.format(title=f"AHCIDY {VERSION} — {edition}", edition=edition, steps=steps,
                            dirstruct=dirstruct(optional, online), verify=verify)


def add(zf: zipfile.ZipFile, src: pathlib.Path, arc: str) -> None:
    comp = zipfile.ZIP_STORED if src.suffix.lower() in (".jar", ".zip") else zipfile.ZIP_DEFLATED
    zf.write(src, arc, compress_type=comp)


def build(outdir: pathlib.Path, optional: bool, online: bool, entries: list[dict]) -> pathlib.Path:
    tag = ("optional" if optional else "base") + ("-online" if online else "-offline")
    root = f"AHCIDY-{tag}-{VERSION}"
    path = outdir / f"{root}.zip"
    with zipfile.ZipFile(path, "w", allowZip64=True) as zf:
        zf.writestr(f"{root}/安装说明.md", make_note(optional, online))
        zf.writestr(f"{root}/NOTICE.md", (ROOT / "mods" / "NOTICE.md").read_text(encoding="utf-8"))
        if optional:
            zf.writestr(f"{root}/mods-add/NOTICE.md", (ROOT / "mods-add" / "NOTICE.md").read_text(encoding="utf-8"))
            zf.writestr(f"{root}/mods-add/README.md", (ROOT / "mods-add" / "README.md").read_text(encoding="utf-8"))
            zf.writestr(f"{root}/mods-add/resources-add/README.md",
                        (ROOT / "mods-add/resources-add/README.md").read_text(encoding="utf-8"))
        zf.writestr(f"{root}/bundle.json", json.dumps({
            "name": "AHCIDY", "version": VERSION, "edition": tag, "minecraft": "1.21.1",
            "loader": "neoforge", "java": "21", "optional": optional, "online": online,
            "entries": entries,
        }, ensure_ascii=False, indent=2) + "\n")

        if online:
            zf.writestr(f"{root}/fetch.py", (ROOT / "scripts" / "fetch_bundle.py").read_bytes())
            for e in entries:                      # 没有网络来源的小文件直接随包附带
                if e.get("bundled"):
                    add(zf, ROOT / e["dir"] / (e.get("repoFile") or e["file"]), f"{root}/{e['dir']}/{e['file']}")
        else:
            for e in entries:
                src = ROOT / e["dir"] / (e.get("repoFile") or e["file"])
                if not src.exists():
                    raise SystemExit(f"缺本地文件: {src}")
                add(zf, src, f"{root}/{e['dir']}/{e['file']}")
            add(zf, ROOT / "mods" / "SHA256SUMS", f"{root}/mods/SHA256SUMS")
            if optional:
                add(zf, ROOT / "mods-add" / "SHA256SUMS", f"{root}/mods-add/SHA256SUMS")
                add(zf, ROOT / "mods-add" / "resources-add" / "SHA256SUMS",
                    f"{root}/mods-add/resources-add/SHA256SUMS")
        zf.writestr(f"{root}/SHA256SUMS.txt",
                    "".join(f"{e['sha512']}  {e['dir']}/{e['file']}\n" for e in entries))
    return path


def main() -> int:
    global VERSION
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dist")
    ap.add_argument("--version", default=VERSION)
    args = ap.parse_args()
    VERSION = args.version

    outdir = pathlib.Path(args.out).resolve()
    outdir.mkdir(parents=True, exist_ok=True)

    base_entries = build_entries(optional=False)
    opt_entries = build_entries(optional=True)
    print(f"base 条目 {len(base_entries)}，可选版条目 {len(opt_entries)}")

    built = []
    for optional, entries, label in ((False, base_entries, "基础版"), (True, opt_entries, "可选版")):
        for online in (True, False):
            p = build(outdir, optional, online, entries)
            sha = hashlib.sha256(p.read_bytes()).hexdigest()
            built.append((p.name, p.stat().st_size, sha, label + ("（在线获取）" if online else "（离线包）")))
            print(f"  {p.name:<34} {p.stat().st_size / 1048576:7.1f} MB  {label}{'（在线）' if online else '（离线）'}")

    lines = [f"# AHCIDY {VERSION} 发行包", "", "| 包 | 版本 | 大小 | SHA-256 |", "|---|---|---|---|"]
    for name, size, sha, label in built:
        lines.append(f"| `{name}` | {label} | {size / 1048576:.1f} MB | `{sha}` |")
    lines += ["",
              "## 四个包的区别", "",
              "- **基础版**：19 个模组，开箱即玩。",
              "- **可选版**：基础版 + 6 个可选模组（NeoCocoa 输入法 / I18nUpdateMod 自动汉化 / JourneyMap 旅行地图 / More Mouse Tweaks / Double Doors / Connected Glass）+ 6 个 32x 方向材质包 + 2 个红石材质包。",
              "- **在线获取版**：包里只有 `bundle.json` 与 `fetch.py`，`python3 fetch.py` 按清单从 Modrinth 官方接口下载并校验 sha512，体积小。",
              "- **离线包**：jar 与材质包全带，不联网也能装。", "",
              "## 安装", "",
              "1. 装 Java 21 + NeoForge 1.21.1（21.1.x）。",
              "2. 在线版解压后跑 `python3 fetch.py`；离线版直接取 `mods/`。",
              "3. 把 `mods/` 里的 jar 放进 `.minecraft/mods/`；可选版的 `mods-add/*.jar` 同理，材质包放 `.minecraft/resourcepacks/`。",
              "4. 启动，看到主菜单就说明依赖没问题。", "",
              "## 注意", "",
              "- `lithostitched` 内嵌 apollib 1.2.0，`tectonic` 内嵌 1.1.6，冲突时统一到 1.2.0。",
              "- 性能优化补全（28 条）不在发行包里，用仓库的 `scripts/fetch_perf_mods.py` 按 `perf-mods.json` 拉取并校验。",
              "- 全部 jar 与材质包为第三方作品，著作权归各自作者，许可逐条见各目录 `NOTICE.md`，作者要求即删；材质包里有些是 All Rights Reserved，非商业原样收录。",
              "- 本仓库与 Mojang、Microsoft、NeoForge 无从属关系。"]
    (outdir / "release-notes.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (outdir / "SHA256SUMS.txt").write_text("".join(f"{sha}  {name}\n" for name, _, sha, _ in built), encoding="utf-8")
    print("生成:", outdir / "release-notes.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
