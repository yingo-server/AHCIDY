#!/usr/bin/env python3
"""生成 page 分支的 index.html：极简下载选择页。

用法：
    python3 scripts/build_page.py --assets assets.json --out public/index.html
assets.json: [{"name": "AHCIDY-full-pc-offline-0.1.0.mrpack", "size": 458300000}, ...]
（CI 里用 `gh release view v0.1.0 --json assets` 生成）
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
OWNER = "yingo-server"
REPO = "AHCIDY"
PROXIES = [
    ("直连", ""),
    ("线路 1", "https://p.jackyu.cn/"),
    ("线路 2", "https://jiashu.1win.eu.org/"),
]
TIERS = [
    ("base", "基础", "性能至上。玩法 10 + 车万女仆魔法书 + 战斗音乐 + 性能 33 + Patrix 32x。无体验优化。"),
    ("default", "标准", "基础 + JEI / Jade / MouseTweaks / 万用皮肤补丁 / 音乐播放器 + 3 个材质包。"),
    ("full", "完整", "标准 + 7 个可选模组与依赖库 + 其余 4 个材质包。"),
    ("ultra", "极限", "完整 + 音效与视觉 10 项（Sound Physics、MAtmos、Iris、Distant Horizons…）。仅 PC。"),
]

TEMPLATE = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AHCIDY · 下载</title>
<style>
  :root {
    --bg: #faf9f5; --fg: #1f1e1d; --muted: #73716c;
    --line: #e6e4dc; --card: #ffffff; --accent: #d97757; --accent-fg: #ffffff;
  }
  @media (prefers-color-scheme: dark) {
    :root { --bg: #1f1e1d; --fg: #f5f4ef; --muted: #a6a39b; --line: #35332f; --card: #262523; }
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; background: var(--bg); color: var(--fg);
    font: 15px/1.65 ui-sans-serif, -apple-system, "Segoe UI", "PingFang SC", "Noto Sans CJK SC", sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  main { max-width: 720px; margin: 0 auto; padding: 64px 24px 96px; }
  h1 { font: 400 34px/1.25 "Iowan Old Style", Georgia, "Songti SC", serif; letter-spacing: -0.01em; margin: 0 0 8px; }
  .sub { color: var(--muted); margin: 0 0 44px; }
  h2 { font-size: 13px; font-weight: 600; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); margin: 36px 0 12px; }
  .tiers { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }
  @media (max-width: 560px) { .tiers { grid-template-columns: 1fr; } }
  button { font: inherit; color: inherit; cursor: pointer; }
  .tier {
    text-align: left; background: var(--card); border: 1px solid var(--line);
    border-radius: 12px; padding: 14px 16px; transition: border-color .12s, box-shadow .12s;
  }
  .tier:hover { border-color: #cfccc2; }
  .tier[aria-pressed="true"] { border-color: var(--accent); box-shadow: 0 0 0 1px var(--accent); }
  .tier b { display: block; font-size: 16px; font-weight: 600; margin-bottom: 4px; }
  .tier span { color: var(--muted); font-size: 13px; }
  .row { display: flex; gap: 8px; flex-wrap: wrap; }
  .seg { background: var(--card); border: 1px solid var(--line); border-radius: 9px; padding: 7px 14px; font-size: 14px; }
  .seg[aria-pressed="true"] { border-color: var(--accent); color: var(--accent); }
  .seg[disabled] { opacity: .4; cursor: not-allowed; }
  .file { margin-top: 32px; background: var(--card); border: 1px solid var(--line); border-radius: 14px; padding: 20px 22px; }
  .file .name { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 13.5px; word-break: break-all; }
  .file .meta { color: var(--muted); font-size: 13px; margin: 6px 0 18px; }
  .links { display: grid; gap: 8px; }
  .dl {
    display: flex; justify-content: space-between; align-items: center; text-decoration: none;
    border: 1px solid var(--line); border-radius: 10px; padding: 11px 14px; color: var(--fg);
    transition: border-color .12s, background .12s;
  }
  .dl:hover { border-color: var(--accent); }
  .dl small { color: var(--muted); }
  .dl.primary { background: var(--accent); border-color: var(--accent); color: var(--accent-fg); }
  .dl.primary small { color: rgba(255,255,255,.8); }
  footer { margin-top: 48px; color: var(--muted); font-size: 13px; }
  a { color: inherit; }
  .hint { margin-top: 18px; color: var(--muted); font-size: 13px; }
  .list { margin-top: 28px; background: var(--card); border: 1px solid var(--line); border-radius: 14px; padding: 6px 22px 16px; }
  .list h3 { font-size: 12px; font-weight: 600; letter-spacing: .06em; color: var(--muted); margin: 16px 0 8px; }
  .list ul { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: 1fr 1fr; column-gap: 22px; }
  @media (max-width: 560px) { .list ul { grid-template-columns: 1fr; } }
  .list li { display: flex; justify-content: space-between; gap: 10px; padding: 3px 0; border-bottom: 1px solid var(--line); font-size: 13.5px; }
  .list li:last-child { border-bottom: 0; }
  .list li span { color: var(--muted); font-size: 12px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 46%; }
  .list .sum { color: var(--muted); font-size: 12.5px; }
  .diff { margin: 0 0 6px; }
  .diff .tag { display: inline-block; font-size: 11px; padding: 1px 6px; border: 1px solid var(--line); border-radius: 6px; color: var(--muted); margin-left: 6px; vertical-align: 1px; }
  .diff ul { grid-template-columns: 1fr 1fr; }
  .up { color: var(--accent); }
</style>
</head>
<body>
<main>
  <h1>AHCIDY</h1>
  <p class="sub">A Human Civilization in Its Declining Years · 阿西代计划<br>Minecraft 1.21.1 · NeoForge 21.1 · Java 21</p>

  <h2>档位</h2>
  <div class="tiers" id="tiers"></div>

  <h2>平台</h2>
  <div class="row" id="platforms"></div>

  <h2>获取方式</h2>
  <div class="row" id="modes"></div>

  <div class="file">
    <div class="name" id="fname"></div>
    <div class="meta" id="fmeta"></div>
    <div class="links" id="links"></div>
  </div>

  <p class="hint" id="hint"></p>

  <div class="list" id="modlist"></div>

  <footer>
    全部版本与校验和：<a href="https://github.com/@@OWNER@@/@@REPO@@/releases">releases</a> ·
    源码与文档：<a href="https://github.com/@@OWNER@@/@@REPO@@">@@OWNER@@/@@REPO@@</a>
  </footer>
</main>
<script>
const PROXIES = @@PROXIES@@;
const TIERS = @@TIERS@@;
const ASSETS = @@ASSETS@@;
const LISTS = @@LISTS@@;
const DIFFS = @@DIFFS@@;
const RELEASE = "@@RELEASE@@";
const REPO = "https://github.com/@@OWNER@@/@@REPO@@/releases/download/";

const state = { tier: "default", platform: "pc", mode: "offline" };

function assetsFor(tier, platform, mode) {
  const base = `AHCIDY-${tier}` + (platform === "any" ? "" : `-${platform}`) + `-${mode}-`;
  const hit = Object.keys(ASSETS).find(k => k.startsWith(base));
  return hit ? { name: hit, size: ASSETS[hit] } : null;
}
function fmt(bytes) {
  if (bytes >= 1048576) return (bytes / 1048576).toFixed(1) + " MB";
  if (bytes >= 1024) return (bytes / 1024).toFixed(0) + " KB";
  return bytes + " B";
}
const GROUP_NAMES = [["mods", "核心内容"], ["gameplay", "通用附加"], ["perf", "性能补全"], ["ext", "附加功能"], ["mods-add", "可选扩展"], ["ultra", "音效与视觉"]];
function esc(s) { return String(s).replace(/[&<>]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c])); }
const GROUP_LABEL = Object.fromEntries(GROUP_NAMES);
function renderLists() {
  const box = document.getElementById("modlist");
  const key = state.tier + "/" + state.platform;
  const L = LISTS[key] || LISTS[state.tier + "/any"] || LISTS[state.tier + "/pc"];
  if (!L) { box.innerHTML = ""; return; }
  const by = {};
  L.mods.forEach(([n, v, g]) => { (by[g] = by[g] || []).push([n, v]); });
  let html = "";
  const D = DIFFS[key] || DIFFS[state.tier + "/any"] || DIFFS[state.tier + "/pc"];
  if (D) {
    const head = D.first
      ? `<h3>比上一档新增：这是第一档（base），以下即该档全部内容</h3>`
      : `<h3>比上一档（${D.prev}）新增 <span class="up">${D.added.length} 个模组</span>` +
        (D.addedPacks.length ? ` + <span class="up">${D.addedPacks.length} 个资源包</span>` : "") + `</h3>`;
    html += `<div class="diff">` + head;
    if (!D.first && D.added.length) {
      html += `<ul>` + D.added.map(([n, v, g]) =>
        `<li>${esc(n)}<span>${esc(GROUP_LABEL[g] || g)} · ${esc(v)}</span></li>`).join("") + `</ul>`;
    }
    if (!D.first && D.addedPacks.length) {
      html += `<h3>新增资源包（${D.addedPacks.length}）</h3><ul>` + D.addedPacks.map(([n, v]) =>
        `<li>${esc(n)}<span>${esc(v)}</span></li>`).join("") + `</ul>`;
    }
    if (D.removed.length || D.removedPacks.length) {
      html += `<h3>比上一档少（平台限制剔除）</h3><ul>` +
        D.removed.map(([n, v]) => `<li>− ${esc(n)}<span>${esc(v)}</span></li>`).join("") +
        D.removedPacks.map(([n, v]) => `<li>− ${esc(n)}<span>${esc(v)}</span></li>`).join("") + `</ul>`;
    }
    html += `</div>`;
  }
  html += `<h3>此版本包含的模组 · 共 ${L.mods.length} 个</h3>`;
  GROUP_NAMES.forEach(([g, title]) => {
    if (!by[g]) return;
    html += `<h3>${title}（${by[g].length}）</h3><ul>` +
      by[g].map(([n, v]) => `<li>${esc(n)}<span>${esc(v)}</span></li>`).join("") + `</ul>`;
  });
  html += `<h3>资源包 · 共 ${L.packs.length} 个</h3><ul>` +
    L.packs.map(([n, v]) => `<li>${esc(n)}<span>${esc(v)}</span></li>`).join("") + `</ul>`;
  box.innerHTML = html;
}
function render() {
  const tiers = document.getElementById("tiers");
  tiers.innerHTML = "";
  TIERS.forEach(([id, name, desc]) => {
    const b = document.createElement("button");
    b.className = "tier"; b.setAttribute("aria-pressed", id === state.tier);
    b.innerHTML = `<b>${name} · ${id}</b><span>${desc}</span>`;
    b.onclick = () => { state.tier = id; if (id === "ultra") state.platform = "pc"; if (id === "base") state.platform = "any"; render(); };
    tiers.appendChild(b);
  });
  const platforms = document.getElementById("platforms");
  platforms.innerHTML = "";
  const opts = state.tier === "base" ? [["any", "不分平台"]] : state.tier === "ultra" ? [["pc", "PC"]] : [["pc", "PC"], ["mobile", "手机"]];
  opts.forEach(([id, name]) => {
    const b = document.createElement("button");
    b.className = "seg"; b.textContent = name; b.setAttribute("aria-pressed", id === state.platform);
    b.disabled = state.tier === "base" || state.tier === "ultra";
    b.onclick = () => { state.platform = id; render(); };
    platforms.appendChild(b);
  });
  const modes = document.getElementById("modes");
  modes.innerHTML = "";
  [["offline", "离线包（推荐）"], ["online", "在线获取"]].forEach(([id, name]) => {
    const b = document.createElement("button");
    b.className = "seg"; b.textContent = name; b.setAttribute("aria-pressed", id === state.mode);
    b.onclick = () => { state.mode = id; render(); };
    modes.appendChild(b);
  });
  const a = assetsFor(state.tier, state.platform, state.mode);
  const fname = document.getElementById("fname");
  const fmeta = document.getElementById("fmeta");
  const links = document.getElementById("links");
  const hint = document.getElementById("hint");
  links.innerHTML = "";
  if (!a) { fname.textContent = "—"; fmeta.textContent = "这个组合没有对应文件"; return; }
  fname.textContent = a.name;
  fmeta.textContent = fmt(a.size) + " · " + (state.tier === "base" ? "48.8" /*placeholder*/ : "");
  const raw = REPO + RELEASE + "/" + a.name;
  PROXIES.forEach(([label, prefix], i) => {
    const url = prefix ? prefix + raw : raw;
    const el = document.createElement("a");
    el.className = "dl" + (i === 0 ? " primary" : "");
    el.href = url;
    el.innerHTML = `<span>${label}</span><small>${prefix ? "经镜像加速" : "GitHub 官方"}</small>`;
    links.appendChild(el);
  });
  renderLists();
  hint.textContent = state.tier === "base"
    ? "base 不分平台，手机与 PC 同一份；含 Battle Music 与 Patrix 32x。"
    : state.tier === "ultra"
      ? "ultra 仅 PC；含音效与视觉 10 项，离线包约 600 MB+。"
      : state.platform === "mobile"
        ? "手机版剔除 Spark / Observable；Music HUD + Modern UI 保留（Modern UI 官方列表没有 Android，若渲染异常先删这两个）。"
        : "PC 标准版/完整版：Music HUD（可扫码登录网易云账号）+ Modern UI + 万用皮肤补丁已内置。";
}
render();
</script>
</body>
</html>
"""


def load_lists() -> dict:
    """读 editions/**/index.json，整理成 {edition/variant: {mods, packs}} 以及相对上一档的新增/减少。"""
    out = {}
    for idx in sorted((ROOT / "editions").rglob("index.json")):
        doc = json.loads(idx.read_text(encoding="utf-8"))
        key = doc["edition"] + "/" + doc.get("variant", "any")
        out[key] = {
            "edition": doc["edition"], "variant": doc.get("variant", "any"),
            "mods": [[m["name"], m.get("version", ""), m.get("group", "mods"), m.get("slug") or m["name"]]
                     for m in doc.get("mods", [])],
            "packs": [[p["name"], p.get("version", ""), "", p.get("slug") or p["name"]]
                      for p in doc.get("resourcepacks", [])],
        }
    order = ["base", "default", "full", "ultra"]
    diff = {}
    for key, cur in out.items():
        i = order.index(cur["edition"])
        if i == 0:
            diff[key] = {"first": True, "prev": None,
                         "added": cur["mods"], "removed": [], "addedPacks": cur["packs"], "removedPacks": []}
            continue
        prev_ed = order[i - 1]
        prev = out.get(f"{prev_ed}/{cur['variant']}") or out.get(f"{prev_ed}/any") or out.get(f"{prev_ed}/pc")
        cur_ids = {m[3] for m in cur["mods"]}
        prev_ids = {m[3] for m in prev["mods"]}
        cur_p = {p[3] for p in cur["packs"]}
        prev_p = {p[3] for p in prev["packs"]}
        diff[key] = {
            "first": False, "prev": prev_ed,
            "added": [m for m in cur["mods"] if m[3] not in prev_ids],
            "removed": [m for m in prev["mods"] if m[3] not in cur_ids],
            "addedPacks": [p for p in cur["packs"] if p[3] not in prev_p],
            "removedPacks": [p for p in prev["packs"] if p[3] not in cur_p],
        }
    return {"lists": out, "diff": diff}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--assets", required=True)
    ap.add_argument("--out", default="public/index.html")
    ap.add_argument("--release", default="v0.1.0")
    args = ap.parse_args()

    raw = json.loads(pathlib.Path(args.assets).read_text(encoding="utf-8"))
    arr = raw.get("assets", raw) if isinstance(raw, dict) else raw
    assets = {}
    for a in arr:
        name = a["name"]
        if re.match(r"^AHCIDY-.+-online-|^AHCIDY-.+-offline-", name) and name.endswith(".mrpack"):
            assets[name] = int(a.get("size", 0))

    lists = load_lists()
    html = (TEMPLATE
            .replace("@@PROXIES@@", json.dumps(PROXIES, ensure_ascii=False))
            .replace("@@TIERS@@", json.dumps(TIERS, ensure_ascii=False))
            .replace("@@ASSETS@@", json.dumps(assets, ensure_ascii=False, indent=1))
            .replace("@@LISTS@@", json.dumps(lists["lists"], ensure_ascii=False))
            .replace("@@DIFFS@@", json.dumps(lists["diff"], ensure_ascii=False))
            .replace("@@RELEASE@@", args.release)
            .replace("@@OWNER@@", OWNER).replace("@@REPO@@", REPO))
    # 清掉占位文案里不合适的片段
    html = html.replace('fmeta.textContent = fmt(a.size) + " · " + (state.tier === "base" ? "48.8" /*placeholder*/ : "");',
                        'fmeta.textContent = fmt(a.size);')

    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size} bytes, {len(assets)} assets)")
    return 0


if __name__ == "__main__":
    main()
