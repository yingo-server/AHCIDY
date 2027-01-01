#!/usr/bin/env python3
"""AHCIDY docs verification.

Checks that the repository documentation is internally consistent:
  1. README.md exists, has exactly one H1, and starts with it.
  2. No duplicate headings (GitHub anchor collisions).
  3. Every in-page ToC anchor resolves to a real heading.
  4. Every relative Markdown link/image points at a file that exists.
  5. mods.json is valid JSON and matches the documented mod count.
  6. No obvious credential leakage anywhere in the tracked docs.

Exits non-zero on the first failing rule, printing a readable report.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
MODS_JSON = ROOT / "mods.json"
EXPECTED_MOD_COUNT = 19

errors: list[str] = []
notes: list[str] = []


def slug(text: str) -> str:
    """Approximate GitHub heading anchor generation."""
    text = text.strip().lower()
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"[^\w\s\u4e00-\u9fff-]", "", text)
    text = text.replace(" ", "-")
    text = re.sub(r"-{2,}", "-", text)
    return text.strip("-")


def strip_code_blocks(lines: list[str]) -> list[str]:
    out, inside = [], False
    for line in lines:
        if re.match(r"^\s*(```|~~~)", line):
            inside = not inside
            continue
        if not inside:
            out.append(line)
    return out


def check_readme() -> list[str]:
    if not README.exists():
        errors.append("README.md is missing")
        return []
    text = README.read_text(encoding="utf-8")
    lines = text.splitlines()
    notes.append(f"README.md: {len(lines)} lines, {len(text.encode())} bytes")

    in_fence = False
    h1, headings = [], []
    for i, line in enumerate(lines, 1):
        if re.match(r"^\s*(```|~~~)", line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line)
        if m:
            level, title = len(m.group(1)), m.group(2)
            headings.append((level, title, i))
            if level == 1:
                h1.append((title, i))

    first_line = next((i for i, l in enumerate(lines, 1) if l.strip()), 0)
    if len(h1) != 1:
        errors.append(f"README.md must have exactly one H1, found {len(h1)}")
    elif h1[0][1] != first_line:
        errors.append(f"README.md H1 should be the first non-empty line (found on line {h1[0][1]})")
    else:
        notes.append(f"H1: {h1[0][0]!r} (line {h1[0][1]})")

    seen: dict[str, int] = {}
    for level, title, line in headings:
        s = slug(title)
        if s in seen:
            errors.append(f"duplicate heading anchor #{s!r} at lines {seen[s]} and {line}")
        seen[s] = line
    notes.append(f"headings: {len(headings)} (unique anchors: {len(seen)})")

    in_fence = False
    for i, line in enumerate(lines, 1):
        if re.match(r"^\s*(```|~~~)", line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        for target in re.findall(r"\]\(([^)\s]+)\)", line):
            if target.startswith(("http://", "https://", "mailto:", "minis://")):
                continue
            if target.startswith("#"):
                anchor = target[1:].lower()
                if anchor not in seen:
                    errors.append(f"line {i}: broken anchor link {target!r}")
                continue
            path = target.split("#")[0].split("?")[0]
            if not path:
                continue
            if not (ROOT / path).exists():
                errors.append(f"line {i}: relative link points at missing file {path!r}")
        for src in re.findall(r'src="([^"]+)"', line):
            if src.startswith(("http://", "https://", "data:")):
                continue
            if not (ROOT / src).exists():
                errors.append(f"line {i}: image src points at missing file {src!r}")
    return lines


def check_mods() -> None:
    if not MODS_JSON.exists():
        errors.append("mods.json is missing")
        return
    try:
        data = json.loads(MODS_JSON.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"mods.json is not valid JSON: {exc}")
        return
    mods = data.get("mods", data if isinstance(data, list) else [])
    notes.append(f"mods.json: {len(mods)} entries (expected {EXPECTED_MOD_COUNT})")
    if len(mods) != EXPECTED_MOD_COUNT:
        errors.append(f"mods.json has {len(mods)} mods, expected {EXPECTED_MOD_COUNT}")

    missing_jars = [m.get("file") for m in mods if m.get("file") and not (ROOT / "mods" / m["file"]).exists()]
    present = sorted(p.name for p in (ROOT / "mods").glob("*.jar")) if (ROOT / "mods").is_dir() else []
    notes.append(f"mods/: {len(present)} jar files")
    if missing_jars:
        errors.append(f"mods/ is missing {len(missing_jars)} jar(s): {missing_jars[:3]}")
    extra = [n for n in present if n not in {m.get("file") for m in mods}]
    if extra:
        errors.append(f"mods/ contains jars not listed in mods.json: {extra[:3]}")

    readme = README.read_text(encoding="utf-8") if README.exists() else ""
    for mod in mods:
        for field in ("name", "modId", "version"):
            if not mod.get(field):
                errors.append(f"mods.json entry missing {field}: {mod!r}")
        mid = mod.get("modId", "")
        if mid and f"`{mid}`" not in readme and mid not in readme:
            notes.append(f"note: modId {mid!r} not mentioned in README.md")


def check_docs() -> None:
    md_files = sorted(p for p in ROOT.rglob("*.md") if ".git" not in p.parts)
    notes.append("markdown files: " + ", ".join(str(p.relative_to(ROOT)) for p in md_files))
    for path in md_files:
        text = path.read_text(encoding="utf-8")
        if re.search(r"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}", text):
            errors.append(f"possible GitHub token committed in {path.relative_to(ROOT)}")
        if "\t" in text:
            errors.append(f"tab character in {path.relative_to(ROOT)}")
        if not text.endswith("\n"):
            errors.append(f"{path.relative_to(ROOT)} does not end with a newline")
        fences = len(re.findall(r"^\s*(```|~~~)", text, flags=re.M))
        if fences % 2:
            errors.append(f"unbalanced code fences in {path.relative_to(ROOT)}")
        if re.search(r"[ \t]+$", text, flags=re.M):
            notes.append(f"note: trailing whitespace in {path.relative_to(ROOT)}")
        emoji = re.findall(
            "[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u200D]", text
        )
        if emoji:
            errors.append(
                f"emoji found in {path.relative_to(ROOT)}: {''.join(sorted(set(emoji)))}"
            )


def main() -> int:
    check_readme()
    check_mods()
    check_docs()

    print("== AHCIDY docs verification ==")
    for n in notes:
        print("  ·", n)
    if errors:
        print("\nFAILED:")
        for e in errors:
            print("  ✗", e)
        return 1
    print("\nAll checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
