#!/usr/bin/env python3
"""把 Adoptium Temurin 的 Windows JRE 安装包（.msi）拉到仓库 jre/ 目录。

覆盖 Java 8 / 17 / 21 / 25 在 Windows 上 Adoptium 提供的全部架构：
    25: x64（Adoptium 目前只给 25 的 x64）
    21: x64, aarch64
    17: x64, x86
    8 : x64, x86
写 jre/SHA256SUMS 与 jre/README.md。
"""
from __future__ import annotations

import hashlib
import pathlib
import re
import sys
import time
import urllib.request

API = "https://api.adoptium.net/v3/installer/latest/{ver}/ga/windows/{arch}/jre/hotspot/normal/eclipse?project=jdk"
COMBOS = [(25, "x64"), (21, "x64"), (21, "aarch64"), (17, "x64"), (17, "x86"), (8, "x64"), (8, "x86")]
UA = "AHCIDY-JRE-Fetch/1.0"
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "jre"


def fetch(url: str, retries: int = 4) -> tuple[bytes, str]:
    last = None
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=600) as r:
                body = r.read()
                cd = r.headers.get("Content-Disposition", "")
                name = ""
                m = re.search(r'filename="?([^";]+)', cd)
                if m:
                    name = m.group(1)
                if not name:
                    m = re.search(r'filename=([^&]+)', r.geturl())
                    if m:
                        name = m.group(1)
                return body, name
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(4 + i * 4)
    raise SystemExit(f"下载失败 {url}: {last}")


def main() -> int:
    OUT.mkdir(exist_ok=True)
    rows = []
    for ver, arch in COMBOS:
        url = API.format(ver=ver, arch=arch)
        print(f"拉取 JRE {ver} / {arch} ...", flush=True)
        body, name = fetch(url)
        if not name:
            name = f"OpenJDK{ver}U-jre_{arch}_windows_hotspot.msi"
        if not name.lower().endswith(".msi"):
            name += ".msi"
        dest = OUT / name
        dest.write_bytes(body)
        sha = hashlib.sha256(body).hexdigest()
        rows.append({"version": ver, "arch": arch, "file": name, "size": len(body), "sha256": sha, "url": url})
        print(f"  -> {name}  {len(body) / 1048576:.1f} MB")

    # 清掉旧版本残留（同 arch 但文件名不同）
    keep = {r["file"] for r in rows}
    for f in OUT.glob("*.msi"):
        if f.name not in keep:
            f.unlink()

    (OUT / "SHA256SUMS").write_text("".join(f"{r['sha256']}  {r['file']}\n" for r in rows), encoding="utf-8")

    lines = [
        "# jre/ — Windows 用的 Java 运行时安装包（Adoptium Temurin JRE，.msi）",
        "",
        "由 `.github/workflows/jre.yml` 在 CI 里从 [Adoptium API](https://api.adoptium.net) 拉取，",
        "覆盖 Java 8 / 17 / 21 / 25 在 Windows 上 Adoptium 提供的架构（x64 / x86 / arm64；25 只有 x64）。",
        "Minecraft 1.21.1 需要 **Java 21**，所以一般装 `OpenJDK21U-jre_x64_windows_*.msi` 或 arm64 版。",
        "",
        "## 文件",
        "",
        "| 文件 | Java | 架构 | 大小 |",
        "|---|---|---|---|",
    ]
    for r in rows:
        lines.append(f"| `{r['file']}` | {r['version']} | {r['arch']} | {r['size'] / 1048576:.1f} MB |")
    lines += [
        "",
        "## 说明",
        "",
        "- 这是 **JRE**（运行时）不是 JDK，够跑游戏与启动器。",
        "- 双击 `.msi` 安装即可；安装后 `java -version` 确认。",
        "- 许可：Adoptium Temurin 以 GPL-2.0 with Classpath Exception + OpenJDK 汇编豁免发布，",
        "  详见 <https://adoptium.net/docs/faq/>；容器里的未修改二进制安装包仅作分发。",
        "- 校验：`sha256sum -c SHA256SUMS`（Windows: `certutil -hashfile <file> SHA256`）。",
        "",
        "## 更新",
        "",
        "Actions → `jre` → Run workflow（或每月 1 号自动跑一次），脚本会重新拉 latest，变了才提交喵。",
        "",
    ]
    (OUT / "README.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"完成：{len(rows)} 个 msi")
    return 0


if __name__ == "__main__":
    sys.exit(main())
