#!/usr/bin/env python3
"""构建 AHCIDY 发行包（Modrinth 格式 .mrpack）。

组成由 editions.json 决定：
    base      = 玩法模组 + 性能优化（性能至上，无体验优化）
    optional  = base + 体验优化（JEI/Jade/MouseTweaks）+ mods-add + 材质包
每个版本 × {标准, 手机} × {在线获取, 离线包} = 8 个包：
    AHCIDY-<base|optional>[-mobile]-<online|offline>-<ver>.mrpack

手机变体剔除 desktop-only 模组（见 mods-add.json 的 desktopOnly 字段），
若存在 mobile-mods.json 则把里面的手机专用模组叠上去。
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
CACHE = pathlib.Path("/tmp/ahcidy-perf-cache")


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


def http_bytes(url: str, retries: int = 5) -> bytes:
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=300) as resp:
                return resp.read()
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(3 + attempt * 3)
    raise SystemExit(f"下载失败 {url}: {last}")


def slug_of(url: str) -> str:
    return url.rstrip("/").split("/")[-1]


def resolve(slug: str, version: str, kind: str) -> dict:
    """返回该 slug 在 1.21.1 对应加载器下、匹配 version 的文件元数据。"""
    loaders = ["minecraft"] if kind == "pack" else ["neoforge"]
    qs = ("?loaders=" + urllib.parse.quote(json.dumps(loaders))
          + "&game_versions=" + urllib.parse.quote(json.dumps(["1.21.1"])))
    versions = http_json(f"{API}/project/{slug}/version{qs}")
    picked = next((v for v in versions if v["version_number"] == version), None)
    if picked is None:
        picked = next((v for v in versions
                       if v["version_number"].startswith(version + "-")
                       or v["version_number"].startswith(version + "+")), None)
    if picked is None:
        versions.sort(key=lambda v: v["date_published"], reverse=True)
        picked = versions[0]
        print(f"! {slug}: 清单写 {version}，接口没匹配上，改用 {picked['version_number']}", file=sys.stderr)
    f = next((x for x in picked["files"] if x.get("primary")), picked["files"][0])
    return {"url": f["url"], "file": f["filename"], "size": f["size"],
            "sha1": f["hashes"]["sha1"], "sha512": f["hashes"]["sha512"],
            "version": picked["version_number"]}


def load_entries() -> dict[str, dict]:
    """把仓库里所有可分发文件整理成 {key: entry}。"""
    entries: dict[str, dict] = {}

    mods_json = json.loads((ROOT / "mods.json").read_text(encoding="utf-8"))["mods"]
    for m in mods_json:
        if m.get("modrinth"):
            info = resolve(slug_of(m["modrinth"]), m["version"], "mod")
            entries["mod:" + m["modId"]] = {
                "group": "mods", "dir": "mods", "name": m["name"], "slug": slug_of(m["modrinth"]),
                "version": info["version"], "file": info["file"], "repoPath": "mods/" + m["file"],
                "size": info["size"], "sha1": info["sha1"], "sha512": info["sha512"],
                "url": info["url"], "side": m.get("side", "both"),
                "desktopOnly": bool(m.get("desktopOnly")),
            }
        else:  # MezzConfig 在 Modrinth 上没有独立条目，随包附带
            local = ROOT / "mods" / m["file"]
            body = local.read_bytes()
            entries["mod:" + m["modId"]] = {
                "group": "mods", "dir": "mods", "name": m["name"], "slug": None,
                "version": m["version"], "file": m["file"], "repoPath": "mods/" + m["file"],
                "size": len(body), "sha1": hashlib.sha1(body).hexdigest(),
                "sha512": hashlib.sha512(body).hexdigest(), "url": None, "bundled": True,
                "side": m.get("side", "both"), "desktopOnly": bool(m.get("desktopOnly")),
            }

    for m in json.loads((ROOT / "perf-mods.json").read_text(encoding="utf-8"))["mods"]:
        info = resolve(m["slug"], m["version"], "mod")
        entries["perf:" + m["slug"]] = {
            "group": "perf", "dir": "mods", "name": m["name"], "slug": m["slug"],
            "version": info["version"], "file": info["file"], "repoPath": None,
            "size": info["size"], "sha1": info["sha1"], "sha512": info["sha512"],
            "url": info["url"], "side": m.get("side", "both"), "desktopOnly": False,
        }

    for m in json.loads((ROOT / "mods-add" / "mods-add.json").read_text(encoding="utf-8"))["mods"]:
        info = resolve(m["slug"], m["version"], "mod")
        entries["addon:" + m["slug"]] = {
            "group": "mods-add", "dir": "mods", "name": m["name"], "slug": m["slug"],
            "version": info["version"], "file": info["file"],
            "repoPath": "mods-add/" + m["file"],
            "size": info["size"], "sha1": info["sha1"], "sha512": info["sha512"],
            "url": info["url"], "side": m.get("side", "both"),
            "desktopOnly": bool(m.get("desktopOnly")),
        }

    for p in json.loads((ROOT / "mods-add" / "resources-add" / "resources-add.json").read_text(encoding="utf-8"))["packs"]:
        info = resolve(p["slug"], p["version"], "pack")
        entries["pack:" + p["slug"]] = {
            "group": "resourcepacks", "dir": "resourcepacks", "name": p["name"], "slug": p["slug"],
            "version": info["version"], "file": info["file"],
            "repoPath": "mods-add/resources-add/" + p["file"],
            "size": info["size"], "sha1": info["sha1"], "sha512": info["sha512"],
            "url": info["url"], "side": "client-only", "desktopOnly": False,
        }
    return entries


def local_bytes(e: dict) -> bytes:
    """离线包需要文件本体；perf 模组没有入库，按需下载并缓存。"""
    if e.get("repoPath"):
        return (ROOT / e["repoPath"]).read_bytes()
    CACHE.mkdir(parents=True, exist_ok=True)
    cached = CACHE / e["file"]
    if cached.exists() and hashlib.sha512(cached.read_bytes()).hexdigest() == e["sha512"]:
        return cached.read_bytes()
    body = http_bytes(e["url"])
    if hashlib.sha512(body).hexdigest() != e["sha512"]:
        raise SystemExit(f"下载内容哈希不符: {e['file']}")
    cached.write_bytes(body)
    return body


def env_of(side: str) -> dict:
    if side == "client-only":
        return {"client": "required", "server": "unsupported"}
    return {"client": "required", "server": "required"}


def readme_text(edition: str, variant: str, online: bool) -> str:
    ed = "可选版" if edition == "optional" else "基础版"
    var = "手机优化版" if variant == "mobile" else "标准版"
    kind = "在线获取" if online else "离线包"
    if online:
        how = ("这是 Modrinth 格式整合包（.mrpack）。在支持 .mrpack 的启动器里导入本文件即可，"
               "安装时启动器按 modrinth.index.json 里的地址与哈希从 Modrinth 下载校验；"
               "没有网络来源的文件（如 MezzConfig）已放在 overrides/ 里随包附带。")
    else:
        how = ("这是 Modrinth 格式整合包（.mrpack，离线包）。files 为空，全部 jar 与材质包都在 overrides/ 里，"
               "不联网也能装；手动安装就是把 overrides/mods/ 复制到 .minecraft/mods/。")
    extra = ""
    if edition == "base":
        extra += ("\n基础版 = 玩法模组（AE2、Mekanism、Tectonic、车万女仆、TaCZ、Sons of Sins 等 10 个）"
                  " + 性能优化（Sodium、Lithium、FerriteCore、ImmediatelyFast、Dynamic FPS 以及 28 个性能补全）"
                  "。没有 JEI / Jade / MouseTweaks 这类体验优化。\n")
    else:
        extra += ("\n可选版 = 基础版 + 体验优化（JEI、Jade、MouseTweaks、MezzConfig）+ 6 个可选模组与 4 个依赖库"
                  " + 6 个 32x 方向材质包 + 2 个红石材质包。\n")
    if variant == "mobile":
        extra += "\n手机优化版：剔除了 desktop-only 模组（NeoCocoa 输入法需要 X11/Cocoa 原生库，Android 上会崩）。\n"
    return (f"# AHCIDY {VERSION} — {ed}（{var}·{kind}）\n\n"
            f"Minecraft 1.21.1 / NeoForge {NEOFORGE} / Java 21\n\n{how}\n{extra}\n"
            "注意：lithostitched 内嵌 apollib 1.2.0，tectonic 内嵌 1.1.6，冲突时统一到 1.2.0。\n"
            "全部 jar 与材质包为第三方作品，著作权归各自作者，许可见 NOTICE。\n")


def build(outdir: pathlib.Path, edition: str, variant: str, online: bool, entries: list[dict]) -> pathlib.Path:
    tag = f"{edition}{'-mobile' if variant == 'mobile' else ''}-{'online' if online else 'offline'}-{VERSION}"
    path = outdir / f"AHCIDY-{tag}.mrpack"
    files = []
    if online:
        for e in entries:
            if e.get("bundled"):
                continue
            files.append({"path": f"{e['dir']}/{e['file']}",
                          "hashes": {"sha1": e["sha1"], "sha512": e["sha512"]},
                          "env": env_of(e["side"]), "downloads": [e["url"]], "fileSize": e["size"]})
    index = {
        "formatVersion": 1, "game": "minecraft", "versionId": VERSION,
        "name": f"AHCIDY {'可选版' if edition == 'optional' else '基础版'} {VERSION}"
                f"{'（手机）' if variant == 'mobile' else ''}",
        "files": files,
        "dependencies": {"minecraft": "1.21.1", "neoforge": NEOFORGE},
    }
    with zipfile.ZipFile(path, "w", allowZip64=True) as zf:
        zf.writestr("modrinth.index.json", json.dumps(index, ensure_ascii=False, indent=2) + "\n")
        zf.writestr("overrides/README.md", readme_text(edition, variant, online))
        zf.writestr("overrides/NOTICE.md", (ROOT / "mods" / "NOTICE.md").read_text(encoding="utf-8"))
        if edition == "optional":
            zf.writestr("overrides/mods-add-NOTICE.md", (ROOT / "mods-add" / "NOTICE.md").read_text(encoding="utf-8"))
        for e in entries:
            if online and not e.get("bundled"):
                continue
            body = local_bytes(e)
            comp = zipfile.ZIP_STORED if e["file"].lower().endswith((".jar", ".zip")) else zipfile.ZIP_DEFLATED
            zf.writestr(f"overrides/{e['dir']}/{e['file']}", body, compress_type=comp)
    return path


def main() -> int:
    global VERSION, NEOFORGE
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dist")
    ap.add_argument("--version", default=VERSION)
    ap.add_argument("--neoforge", default=NEOFORGE)
    ap.add_argument("--editions", default=str(ROOT / "editions.json"))
    args = ap.parse_args()
    VERSION, NEOFORGE = args.version, args.neoforge

    editions = json.loads(pathlib.Path(args.editions).read_text(encoding="utf-8"))
    mod_defs = {m["modId"]: m for m in json.loads((ROOT / "mods.json").read_text(encoding="utf-8"))["mods"]}
    entries = load_entries()

    mobile_extra_path = ROOT / editions["variants"]["mobile"].get("extraManifest", "mobile-mods.json")
    mobile_extra = []
    if mobile_extra_path.exists():
        for m in json.loads(mobile_extra_path.read_text(encoding="utf-8")).get("mods", []):
            info = resolve(m["slug"], m["version"], "mod")
            mobile_extra.append({
                "group": "mobile", "dir": "mods", "name": m["name"], "slug": m["slug"],
                "version": info["version"], "file": info["file"], "repoPath": None,
                "size": info["size"], "sha1": info["sha1"], "sha512": info["sha512"],
                "url": info["url"], "side": m.get("side", "both"), "desktopOnly": False,
            })

    outdir = pathlib.Path(args.out).resolve()
    outdir.mkdir(parents=True, exist_ok=True)

    built = []
    for edition, cfg in editions["editions"].items():
        keys = [f"mod:{mid}" for g in cfg["groups"] for mid in editions["groups"][g]["modIds"]]
        if cfg.get("perfMods"):
            keys += [k for k in entries if k.startswith("perf:")]
        if cfg.get("modsAdd"):
            keys += [k for k in entries if k.startswith("addon:")]
        if cfg.get("resourcePacks"):
            keys += [k for k in entries if k.startswith("pack:")]
        missing = [mid for mid in keys if mid.startswith("mod:") and mid not in entries]
        if missing:
            raise SystemExit(f"editions.json 引用了不存在的模组: {missing}")
        edition_entries, seen_names = [], set()
        for k in keys:                              # 同名文件只留一份（perf 与 mods-add 都带 cloth-config）
            e = entries[k]
            if e["file"] in seen_names:
                continue
            seen_names.add(e["file"])
            edition_entries.append(e)

        for variant, vcfg in editions["variants"].items():
            chosen = [e for e in edition_entries if not (vcfg["excludeDesktopOnly"] and e.get("desktopOnly"))]
            if variant == "mobile":
                chosen = chosen + mobile_extra
            for online in (True, False):
                p = build(outdir, edition, variant, online, chosen)
                sha = hashlib.sha256(p.read_bytes()).hexdigest()
                built.append((p.name, p.stat().st_size, sha, edition, variant, online, len(chosen)))
                print(f"  {p.name:<44} {p.stat().st_size / 1048576:7.1f} MB  entries={len(chosen)}")

    lines = [f"# AHCIDY {VERSION} 发行包", "",
             "| 文件 | 版本 | 变体 | 获取方式 | 模组/文件数 | 大小 | SHA-256 |",
             "|---|---|---|---|---|---|---|"]
    for name, size, sha, ed, var, online, n in built:
        lines.append(f"| `{name}` | {'可选版' if ed == 'optional' else '基础版'} | "
                     f"{'手机' if var == 'mobile' else '标准'} | {'在线' if online else '离线'} | {n} | "
                     f"{size / 1048576:.1f} MB | `{sha}` |")
    lines += ["",
              "## 组成", "",
              "- **基础版（base）**：性能至上。玩法模组（AE2、Applied Mekanistics、Mekanism、Mekanism Generators、GuideME、"
              "Tectonic、Lithostitched、车万女仆、TaCZ、Sons of Sins）+ 基础性能优化（Sodium、Lithium、FerriteCore、"
              "ImmediatelyFast、Dynamic FPS）+ `perf-mods.json` 里 28 个性能补全。**不含** JEI / Jade / MouseTweaks 等体验优化。",
              "- **可选版（optional）**：基础版 + 体验优化（JEI、Jade、MouseTweaks、MezzConfig）+ mods-add 的 6 个可选模组与 4 个依赖库 "
              "+ 6 个 32x 方向材质包 + 2 个红石材质包。",
              "- **标准版 / 手机优化版**：手机变体剔除 desktop-only 模组（NeoCocoa 需要 X11/Cocoa 原生库，Android 上会崩），"
              "其余相同；手机专用模组清单 `mobile-mods.json` 一旦有内容会自动叠加到手机版。",
              "- **在线获取 / 离线包**：在线版 `files` 写 Modrinth 直链 + sha1/sha512；离线版 `files` 为空，文件全在 `overrides/`。",
              "",
              "## 注意", "",
              "- `lithostitched` 内嵌 apollib 1.2.0，`tectonic` 内嵌 1.1.6，冲突时统一到 1.2.0。",
              "- 全部 jar 与材质包为第三方作品，著作权归各自作者，许可逐条见包内 NOTICE，作者要求即删。",
              "- 本仓库与 Mojang、Microsoft、NeoForge 无从属关系。"]
    (outdir / "release-notes.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (outdir / "SHA256SUMS.txt").write_text("".join(f"{sha}  {name}\n" for name, _, sha, *_ in built), encoding="utf-8")
    print(f"生成 {len(built)} 个包，见 {outdir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
