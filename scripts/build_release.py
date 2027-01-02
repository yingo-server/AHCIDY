#!/usr/bin/env python3
"""打包 AHCIDY 发行版（启动器可识别的整合包格式）。

四个版本，每个都是一种启动器认识的格式：
    AHCIDY-base-online-<ver>.mrpack      Modrinth 格式，清单里写 Modrinth 直链，安装时下载
    AHCIDY-base-offline-<ver>.zip        CurseForge 格式（manifest.json + overrides），jar 全带
    AHCIDY-optional-online-<ver>.mrpack  同上，多 6 个可选模组 + 8 个材质包
    AHCIDY-optional-offline-<ver>.zip    CurseForge 格式，全带

说明文件：release-notes.md、SHA256SUMS.txt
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
NEOFORGE = "21.1.269"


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
            # Modrinth 上没有独立条目（MezzConfig），在线版直接随包带上
            local = ROOT / "mods" / m["file"]
            body = local.read_bytes()
            entries.append({"group": "mods", "dir": "mods", "name": m["name"], "slug": None,
                            "version": m["version"], "file": m["file"], "repoPath": "mods/" + m["file"],
                            "size": len(body), "sha1": hashlib.sha1(body).hexdigest(),
                            "sha512": hashlib.sha512(body).hexdigest(), "url": None,
                            "bundled": True, "side": m.get("side", "both")})
            continue
        info = resolve(slug_of(m["modrinth"]), m["version"], "mod")
        entries.append({"group": "mods", "dir": "mods", "name": m["name"], "slug": slug_of(m["modrinth"]),
                        "version": info["version"], "file": info["file"], "repoPath": "mods/" + m["file"],
                        "size": info["size"], "sha1": info["sha1"], "sha512": info["sha512"],
                        "url": info["url"], "side": m.get("side", "both")})

    if optional:
        adds = json.loads((ROOT / "mods-add" / "mods-add.json").read_text(encoding="utf-8"))["mods"]
        for m in adds:
            info = resolve(m["slug"], m["version"], "mod")
            entries.append({"group": "mods-add", "dir": "mods", "name": m["name"], "slug": m["slug"],
                            "version": info["version"], "file": info["file"],
                            "repoPath": "mods-add/" + info["file"],
                            "size": info["size"], "sha1": info["sha1"], "sha512": info["sha512"],
                            "url": info["url"], "side": m.get("side", "both")})

        packs = json.loads((ROOT / "mods-add" / "resources-add" / "resources-add.json").read_text(encoding="utf-8"))["packs"]
        for p in packs:
            info = resolve(p["slug"], p["version"], "pack")
            entries.append({"group": "resourcepacks", "dir": "resourcepacks", "name": p["name"],
                            "slug": p["slug"], "version": info["version"], "file": info["file"],
                            "repoPath": "mods-add/resources-add/" + info["file"],
                            "size": info["size"], "sha1": info["sha1"], "sha512": info["sha512"],
                            "url": info["url"], "side": "client-only"})
    return entries


def env_of(side: str) -> dict:
    if side == "client-only":
        return {"client": "required", "server": "unsupported"}
    return {"client": "required", "server": "required"}


def readme_text(optional: bool, online: bool) -> str:
    edition = ("可选版" if optional else "基础版") + ("（在线获取）" if online else "（离线包）")
    if online:
        how = ("这是 Modrinth 格式整合包（.mrpack）。\n"
               "在支持 .mrpack 的启动器里导入本文件即可，安装时启动器会按清单从 Modrinth 下载并校验哈希。\n"
               "MezzConfig 在 Modrinth 上没有独立条目，已经放在 overrides/mods/ 里随包附带。")
    else:
        how = ("这是 Modrinth 格式整合包（.mrpack，离线包）。\n"
               "在支持 .mrpack 的启动器里导入本文件即可：files 为空，全部 jar 与材质包都在 overrides/ 里，不联网也能装。\n"
               "手动安装也可以：把 overrides/mods/ 里的 jar 复制到 .minecraft/mods/。")
    extra = ""
    if optional:
        extra = ("\n可选版 = 基础版 + 6 个可选模组（NeoCocoa 输入法 / I18nUpdateMod 自动汉化 / JourneyMap 地图 / "
                 "More Mouse Tweaks / Double Doors / Connected Glass）+ 6 个 32x 方向材质包 + 2 个红石材质包。\n"
                 "材质包在 overrides/resourcepacks/ 里，进游戏后在「选项 - 资源包」启用。\n"
                 "开多人服时 Double Doors 与 Connected Glass 需要服务端也放；其余 4 个是纯客户端。\n")
    return (f"# AHCIDY {VERSION} — {edition}\n\n"
            f"Minecraft 1.21.1 / NeoForge {NEOFORGE} / Java 21\n\n"
            f"{how}\n{extra}\n"
            "注意：lithostitched 内嵌 apollib 1.2.0，tectonic 内嵌 1.1.6，冲突时统一到 1.2.0。\n"
            "性能优化补全（28 条）不在发行包里，用仓库的 scripts/fetch_perf_mods.py 按 perf-mods.json 拉取。\n"
            "全部 jar 与材质包为第三方作品，著作权归各自作者，许可见 NOTICE。\n")


def build_mrpack(outdir: pathlib.Path, optional: bool, online: bool, entries: list[dict]) -> pathlib.Path:
    root = f"AHCIDY-{'optional' if optional else 'base'}-{'online' if online else 'offline'}-{VERSION}"
    path = outdir / f"{root}.mrpack"
    index = {
        "formatVersion": 1, "game": "minecraft", "versionId": VERSION,
        "name": f"AHCIDY {'可选版' if optional else '基础版'} {VERSION}（{'在线获取' if online else '离线包'}）",
        "files": ([{"path": f"{e['dir']}/{e['file']}",
                    "hashes": {"sha1": e["sha1"], "sha512": e["sha512"]},
                    "env": env_of(e["side"]), "downloads": [e["url"]], "fileSize": e["size"]}
                   for e in entries if not e.get("bundled")] if online else []),
        "dependencies": {"minecraft": "1.21.1", "neoforge": NEOFORGE},
    }
    with zipfile.ZipFile(path, "w", allowZip64=True) as zf:
        zf.writestr("modrinth.index.json", json.dumps(index, ensure_ascii=False, indent=2) + "\n")
        zf.writestr("overrides/README.md", readme_text(optional, online=online))
        zf.writestr("overrides/NOTICE.md", (ROOT / "mods" / "NOTICE.md").read_text(encoding="utf-8"))
        if optional:
            zf.writestr("overrides/mods-add-NOTICE.md", (ROOT / "mods-add" / "NOTICE.md").read_text(encoding="utf-8"))
            zf.writestr("overrides/mods-add-README.md", (ROOT / "mods-add" / "README.md").read_text(encoding="utf-8"))
        for e in entries:
            # 在线版只带没有网络来源的文件；离线版全部带
            if online and not e.get("bundled"):
                continue
            src = ROOT / e["repoPath"]
            if not src.exists():
                raise SystemExit(f"缺本地文件: {src}")
            add(zf, src, f"overrides/{e['dir']}/{e['file']}")
    return path


def add(zf: zipfile.ZipFile, src: pathlib.Path, arc: str) -> None:
    comp = zipfile.ZIP_STORED if src.suffix.lower() in (".jar", ".zip") else zipfile.ZIP_DEFLATED
    zf.write(src, arc, compress_type=comp)


def main() -> int:
    global VERSION, NEOFORGE
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dist")
    ap.add_argument("--version", default=VERSION)
    ap.add_argument("--neoforge", default=NEOFORGE)
    args = ap.parse_args()
    VERSION = args.version
    NEOFORGE = args.neoforge

    outdir = pathlib.Path(args.out).resolve()
    outdir.mkdir(parents=True, exist_ok=True)

    base_entries = build_entries(optional=False)
    opt_entries = build_entries(optional=True)
    print(f"base 条目 {len(base_entries)}，可选版条目 {len(opt_entries)}")

    built = []
    for optional, entries, label in ((False, base_entries, "基础版"), (True, opt_entries, "可选版")):
        for online in (True, False):
            p = build_mrpack(outdir, optional, online, entries)
            sha = hashlib.sha256(p.read_bytes()).hexdigest()
            fmt = "Modrinth .mrpack"
            built.append((p.name, p.stat().st_size, sha, f"{label}{'（在线获取）' if online else '（离线包）'}", fmt))
            print(f"  {p.name:<36} {p.stat().st_size / 1048576:7.1f} MB  {label}{'（在线）' if online else '（离线）'}  {fmt}")

    lines = [f"# AHCIDY {VERSION} 发行包", "",
             "| 文件 | 版本 | 格式 | 大小 | SHA-256 |", "|---|---|---|---|---|"]
    for name, size, sha, label, fmt in built:
        lines.append(f"| `{name}` | {label} | {fmt} | {size / 1048576:.1f} MB | `{sha}` |")
    lines += ["",
              "## 四个版本", "",
              "- **基础版**：19 个模组，开箱即玩。",
              "- **可选版**：基础版 + 6 个可选模组（NeoCocoa 输入法 / I18nUpdateMod 自动汉化 / JourneyMap 旅行地图 / More Mouse Tweaks / Double Doors / Connected Glass）+ 6 个 32x 方向材质包 + 2 个红石材质包。",
              "- **在线获取版（.mrpack）**：Modrinth 格式。`modrinth.index.json` 里写下载地址与 sha1/sha512，安装时由启动器去 Modrinth 拉；体积只有几百 KB。MezzConfig 在 Modrinth 上没有独立条目，随包放在 overrides 里。",
              "- **离线包（.mrpack）**：同样是 Modrinth 格式，`files` 为空，全部 jar 与材质包塞在 `overrides/` 里，不联网也能装。",
              "",
              "四个包都是 Modrinth 格式（.mrpack）。另有 4 个手机优化版在准备中，会在这一版基础上加移动端专用模组。",
              "",
              "## 支持的启动器", "",
              "ZalithLauncher、PojavLauncher 系列、Modrinth App、Prism / MultiMC（mrpack 支持）、HMCL、PCL2 等都认这种格式。",
              "在启动器里点「导入整合包」选 .mrpack 即可；之前直接丢普通 zip 会提示「不支持的整合包」，因为那个 zip 里没有 modrinth.index.json。",
              "",
              "## 安装", "",
              "1. 装 Java 21（1.21.1 需要 Java 21）。",
              "2. 在启动器里选择「导入整合包」，选对应的 `.mrpack`。",
              "3. 让启动器装好 NeoForge 21.1.x，然后启动。",
              "4. 可选版的材质包在 `resourcepacks/`，进游戏后「选项 - 资源包」里启用。", "",
              "## 注意", "",
              "- `lithostitched` 内嵌 apollib 1.2.0，`tectonic` 内嵌 1.1.6，冲突时统一到 1.2.0。",
              "- 性能优化补全（28 条）不在发行包里，用仓库的 `scripts/fetch_perf_mods.py` 按 `perf-mods.json` 拉取并校验。",
              "- 全部 jar 与材质包为第三方作品，著作权归各自作者，许可逐条见包内 NOTICE，作者要求即删；材质包里有些是 All Rights Reserved，非商业原样收录。",
              "- 本仓库与 Mojang、Microsoft、NeoForge 无从属关系。"]
    (outdir / "release-notes.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (outdir / "SHA256SUMS.txt").write_text("".join(f"{sha}  {name}\n" for name, _, sha, _, _ in built), encoding="utf-8")
    print("生成:", outdir / "release-notes.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
