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

    # ext-mods.json：default 及以上统一叠的（MuoniumPlayer 本地文件 + CustomSkinLoader）
    for m in json.loads((ROOT / "ext-mods.json").read_text(encoding="utf-8"))["mods"]:
        if m.get("localFile"):
            local = ROOT / "mods-ext" / m["file"]
            body = local.read_bytes()
            entries["ext:" + m["slug"]] = {
                "group": "ext", "dir": "mods", "name": m["name"], "slug": m["slug"],
                "version": m["version"], "file": m["file"], "repoPath": "mods-ext/" + m["file"],
                "size": len(body), "sha1": hashlib.sha1(body).hexdigest(),
                "sha512": hashlib.sha512(body).hexdigest(), "url": None, "bundled": True,
                "side": m.get("side", "client-only"), "desktopOnly": bool(m.get("desktopOnly")),
            }
        else:
            info = resolve(m["slug"], m["version"], "mod")
            entries["ext:" + m["slug"]] = {
                "group": "ext", "dir": "mods", "name": m["name"], "slug": m["slug"],
                "version": info["version"], "file": info["file"], "repoPath": None,
                "size": info["size"], "sha1": info["sha1"], "sha512": info["sha512"],
                "url": info["url"], "side": m.get("side", "client-only"),
                "desktopOnly": bool(m.get("desktopOnly")),
            }

    # base-extras.json：全档位都带的附加玩法（车万女仆魔法书）
    for m in json.loads((ROOT / "base-extras.json").read_text(encoding="utf-8"))["mods"]:
        info = resolve(m["slug"], m["version"], "mod")
        entries["extra:" + m["slug"]] = {
            "group": "gameplay", "dir": "mods", "name": m["name"], "slug": m["slug"],
            "version": info["version"], "file": info["file"], "repoPath": None,
            "size": info["size"], "sha1": info["sha1"], "sha512": info["sha512"],
            "url": info["url"], "side": m.get("side", "both"), "desktopOnly": False,
        }

    # ultra-mods.json：ultra 档（仅 PC）的音效与视觉增强
    for m in json.loads((ROOT / "ultra-mods.json").read_text(encoding="utf-8"))["mods"]:
        info = resolve(m["slug"], m["version"], "mod")
        entries["ultra:" + m["slug"]] = {
            "group": "ultra", "dir": "mods", "name": m["name"], "slug": m["slug"],
            "version": info["version"], "file": info["file"], "repoPath": None,
            "size": info["size"], "sha1": info["sha1"], "sha512": info["sha512"],
            "url": info["url"], "side": m.get("side", "client-only"), "desktopOnly": False,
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


ED_NAMES = {"base": "基础版", "default": "标准版", "full": "完整版", "ultra": "极限版"}


def readme_text(edition: str, variant: str, online: bool) -> str:
    ed = ED_NAMES.get(edition, edition)
    var = {"mobile": "手机优化版", "pc": "PC", "any": "不限平台"}.get(variant, variant)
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
        extra += ("\n基础版 = 玩法模组 10 个（AE2、Applied Mekanistics、Mekanism、Mekanism Generators、GuideME、"
                  "Tectonic、Lithostitched、车万女仆、TaCZ、Sons of Sins）+ 基础性能 5 个（Sodium、Lithium、"
                  "FerriteCore、ImmediatelyFast、Dynamic FPS）+ 28 个性能补全。零体验优化。\n")
    elif edition == "default":
        extra += ("\n标准版 = 基础版 + 体验优化（JEI、Jade、MouseTweaks、MezzConfig）。\n")
    else:
        extra += ("\n完整版 = 标准版 + mods-add（NeoCocoa 以外的 5 个可选模组与 4 个依赖库，或 6 个视平台）"
                  " + 6 个 32x 方向材质包 + 2 个红石材质包。\n")
    if variant == "mobile":
        extra += ("\n手机优化版：剔除了 desktop-only 模组（NeoCocoa 需要 X11/Cocoa 原生库，Android 上会崩）"
                  "以及 Spark、Observable 两个桌面剖析工具。\n")
    return (f"# AHCIDY {VERSION} — {ed}（{var}·{kind}）\n\n"
            f"Minecraft 1.21.1 / NeoForge {NEOFORGE} / Java 21\n\n{how}\n{extra}\n"
            "注意：lithostitched 内嵌 apollib 1.2.0，tectonic 内嵌 1.1.6，冲突时统一到 1.2.0。\n"
            "全部 jar 与材质包为第三方作品，著作权归各自作者，许可见 NOTICE。\n")


def build(outdir: pathlib.Path, edition: str, variant: str, online: bool, entries: list[dict]) -> pathlib.Path:
    if variant == "any":
        tag = f"{edition}-{'online' if online else 'offline'}-{VERSION}"
    else:
        tag = f"{edition}-{variant}-{'online' if online else 'offline'}-{VERSION}"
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
        "name": f"AHCIDY {ED_NAMES.get(edition, edition)} {VERSION}"
                f"{'（手机）' if variant == 'mobile' else ('（PC）' if variant == 'pc' else '')}",
        "files": files,
        "dependencies": {"minecraft": "1.21.1", "neoforge": NEOFORGE},
    }
    with zipfile.ZipFile(path, "w", allowZip64=True) as zf:
        zf.writestr("modrinth.index.json", json.dumps(index, ensure_ascii=False, indent=2) + "\n")
        zf.writestr("overrides/README.md", readme_text(edition, variant, online))
        zf.writestr("overrides/NOTICE.md", (ROOT / "mods" / "NOTICE.md").read_text(encoding="utf-8"))
        if edition == "full":
            zf.writestr("overrides/mods-add-NOTICE.md", (ROOT / "mods-add" / "NOTICE.md").read_text(encoding="utf-8"))
        # 仓库自带的 overrides（battlemusic 配置 + 自定义音乐资源包）
        ov = ROOT / "overrides"
        if ov.exists():
            for f in sorted(ov.rglob("*")):
                if f.is_file():
                    comp = zipfile.ZIP_STORED if f.suffix.lower() in (".ogg", ".zip") else zipfile.ZIP_DEFLATED
                    zf.writestr("overrides/" + f.relative_to(ov).as_posix(), f.read_bytes(), compress_type=comp)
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

    mobile_extra_path = ROOT / (editions["variants"]["mobile"].get("extraManifest") or "mobile-mods.json")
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
        if cfg.get("baseExtras"):
            keys += [k for k in entries if k.startswith("extra:")]
        if cfg.get("perfMods"):
            keys += [k for k in entries if k.startswith("perf:")]
        if cfg.get("extMods"):
            keys += [k for k in entries if k.startswith("ext:")]
        if cfg.get("ultraMods"):
            keys += [k for k in entries if k.startswith("ultra:")]
        if cfg.get("modsAdd"):
            keys += [k for k in entries if k.startswith("addon:")]
        rp = cfg.get("resourcePacks")
        if rp == "all":
            keys += [k for k in entries if k.startswith("pack:")]
        elif isinstance(rp, list):
            keys += ["pack:" + slug for slug in rp]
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

        for variant in cfg.get("variants", list(editions["variants"])):
            vcfg = editions["variants"][variant]
            drop = set(vcfg.get("exclude", []))
            chosen = [e for e in edition_entries
                      if not (vcfg.get("excludeDesktopOnly") and e.get("desktopOnly"))
                      and e.get("slug") not in drop]
            if variant == "mobile":
                chosen = chosen + [e for e in mobile_extra if e["file"] not in {x["file"] for x in chosen}]
            for online in (True, False):
                p = build(outdir, edition, variant, online, chosen)
                sha = hashlib.sha256(p.read_bytes()).hexdigest()
                built.append((p.name, p.stat().st_size, sha, ED_NAMES.get(edition, edition),
                              {"mobile": "手机", "pc": "PC", "any": "不限"}[variant], online, len(chosen)))
                print(f"  {p.name:<44} {p.stat().st_size / 1048576:7.1f} MB  entries={len(chosen)}")

    lines = [f"# AHCIDY {VERSION} 发行包（3 档：base 不分平台，default/full 分 PC/手机；共 10 个）", "",
             "| 文件 | 档位 | 平台 | 获取 | 项数 | 大小 | SHA-256 |", "|---|---|---|---|---|---|---|"]
    for name, size, sha, ed, var, online, n in built:
        lines.append(f"| `{name}` | {ed} | {var} | {'在线' if online else '离线'} | {n} | "
                     f"{size / 1048576:.1f} MB | `{sha}` |")
    lines += ["",
              "## 三档组成", "",
              "- **base 基础版**：性能至上，零体验优化。玩法 10 个（AE2、Applied Mekanistics、Mekanism、Mekanism Generators、"
              "GuideME、Tectonic、Lithostitched、车万女仆、TaCZ、Sons of Sins）+ 基础性能 5 个（Sodium、Lithium、FerriteCore、"
              "ImmediatelyFast、Dynamic FPS）+ perf-mods.json 的 28 个性能补全 = 43 项。",
              "- **default 标准版**：base + 体验优化 4 个（JEI、MezzConfig、Jade、MouseTweaks）= 47 项。",
              "- **full 完整版**：default + mods-add 10 个（6 个可选模组 + 4 个依赖库）+ 6 个 32x 方向材质包 + 2 个红石材质包 = 64 项（手机版 63 项）。",
              "",
              "## 平台与获取方式", "",
              "- **pc**：电脑端（Windows / Linux / macOS）。",
              "- **mobile**：安卓手机（ZalithLauncher / Pojav 一类），自动剔除 desktop-only 模组（NeoCocoa 需要 X11/Cocoa 原生库）。",
              "- **platform**：base 档不分平台（文件名里没有 pc/mobile 段），default/full 才有 pc 与 mobile。",
              "- **mobile** 额外剔除 Spark、Observable（桌面剖析工具）；**base** 为玩法 + 全部性能优化，零体验优化。",
              "- **online**：mrpack 的 `files` 写 Modrinth 直链与 sha1/sha512，装的时候启动器自己去下。",
              "- **offline**：`files` 为空，所有 jar 与材质包在 `overrides/` 里，不联网也能装。",
              "",
              "## 配置要求", "",
              "见仓库 `docs/REQUIREMENTS.md`（PC 给 Intel/AMD CPU 与 NVIDIA/AMD 显卡，安卓给骁龙/天玑档位）。",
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
