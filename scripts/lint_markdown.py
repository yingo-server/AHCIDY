#!/usr/bin/env python3
"""Markdown 排版检查：行尾空格、Tab、代码块配对、文件末尾换行、emoji。"""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u200D]")


def main() -> int:
    bad = []
    files = sorted(p for p in ROOT.rglob("*.md") if ".git" not in p.parts)
    for p in files:
        text = p.read_text(encoding="utf-8")
        rel = p.relative_to(ROOT)
        if text and not text.endswith("\n"):
            bad.append(f"{rel}: 缺文件末尾换行")
        if len(re.findall(r"^\s*(```|~~~)", text, flags=re.M)) % 2:
            bad.append(f"{rel}: 代码块未配对")
        if "\t" in text:
            bad.append(f"{rel}: 含 Tab 字符")
        for i, line in enumerate(text.splitlines(), 1):
            if line.rstrip() != line and line.strip():
                bad.append(f"{rel}:{i}: 行尾空格")
        if EMOJI.search(text):
            bad.append(f"{rel}: 含 emoji")
    if bad:
        print("\n".join(bad))
        return 1
    print(f"markdown lint OK ({len(files)} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
