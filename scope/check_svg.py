"""Lint the profile SVGs so nothing unsafe or unreadable ships.

Fails (exit 1) if an SVG in assets/ (recursively):
  - is larger than 120 KB (scope strips: 40 KB),
  - contains script, foreignObject, on*= handlers, @import, or external url()/href,
  - lacks <title> and <desc>,
  - is not well-formed XML,
  - (scope strips only) has text smaller than 12 px in viewBox units.
Usage: python scope/check_svg.py   (from the repository root)
"""
import os
import re
import sys
import xml.dom.minidom

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")

BANNED = [
    (re.compile(r"<script", re.I), "script element"),
    (re.compile(r"foreignObject", re.I), "foreignObject"),
    (re.compile(r"\son[a-z]+\s*=", re.I), "event handler attribute"),
    (re.compile(r"@import", re.I), "@import"),
    (re.compile(r"url\(\s*['\"]?(?!#|data:)", re.I), "external url()"),
    (re.compile(r"(?:xlink:)?href\s*=\s*['\"](?!#|data:)", re.I), "external href"),
]
DECORATIVE = {"icons"}  # aria-hidden icons need no title/desc


def check(path):
    errs = []
    rel = os.path.relpath(path, ROOT)
    data = open(path, "rb").read()
    is_scope = os.path.basename(path).startswith("scope-")
    limit = 40_000 if is_scope else 120_000
    if len(data) > limit:
        errs.append(f"{rel}: {len(data)} bytes > {limit}")
    text = data.decode("utf-8")
    try:
        xml.dom.minidom.parseString(data)
    except Exception as e:  # noqa: BLE001 - report any parse failure
        errs.append(f"{rel}: not well-formed XML ({e})")
    for rx, what in BANNED:
        if rx.search(text):
            errs.append(f"{rel}: contains {what}")
    if os.path.basename(os.path.dirname(path)) not in DECORATIVE:
        if "<title" not in text or "<desc" not in text:
            errs.append(f"{rel}: missing <title> or <desc>")
    if is_scope:
        for size in re.findall(r'font-size="([\d.]+)"', text):
            if float(size) < 12:
                errs.append(f"{rel}: font-size {size} < 12")
    return errs


def main():
    errors, n = [], 0
    for dirpath, _, files in os.walk(ASSETS):
        for f in sorted(files):
            if f.endswith(".svg"):
                n += 1
                errors += check(os.path.join(dirpath, f))
    for e in errors:
        print("FAIL", e)
    print(f"checked {n} SVGs, {len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
