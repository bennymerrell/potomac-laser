#!/usr/bin/env python3
"""Assemble the DS 2027 pages (Design canvas -> Elementor) from their section files.

  python3 framework/gf2027/pages/build_pages.py        # writes pages/<page>/elementor.json

Each page directory holds numbered section files (01-hero.html, ...). Every section becomes one
full-width Elementor container holding one HTML widget, so sections stay reorderable in Elementor
while their insides are framework/Tailwind markup that WindPress compiles.

A section may end with <script data-gf-src="forms/x.js"></script>: it is replaced by
forms/_hubspot.js + forms/x.js, ASCII-escaped, base64-encoded and run as
new Function(atob('...'))() -- the pattern the live quote page uses, because WordPress mangles
`&&` and similar in widget scripts (memory: html-widget-script-mangling).
"""
from __future__ import annotations

import base64
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGES = {
    "home": {"title": "Home (DS 2027 draft)", "slug": "home-ds2027"},
    "contact": {"title": "Contact (DS 2027 draft)", "slug": "contact-ds2027"},
    "quote": {"title": "Request a Project Quote (DS 2027 draft)", "slug": "project-quote-ds2027"},
    "thanks": {"title": "Thank You", "slug": "thank-you"},
}
SCRIPT = re.compile(r'<script data-gf-src="(forms/[a-z-]+\.js)"></script>')


def ascii_js(src: str) -> str:
    """Escape non-ASCII so atob()'s Latin-1 output is the exact source."""
    return "".join(c if ord(c) < 128 else "\\u%04x" % ord(c) for c in src)


def bundle(rel: str) -> str:
    helper = (HERE / "forms/_hubspot.js").read_text()
    body = (HERE / rel).read_text()
    js = ascii_js("(function(){\n" + helper + "\n" + body + "\n})();")
    b64 = base64.b64encode(js.encode("ascii")).decode()
    return f"<script>/* gf2027 {rel}: framework/gf2027/pages/build_pages.py */new Function(atob('{b64}'))();</script>"


def page_data(name: str) -> list:
    out = []
    for i, f in enumerate(sorted((HERE / name).glob("[0-9][0-9]-*.html")), start=1):
        html = SCRIPT.sub(lambda m: bundle(m.group(1)), f.read_text())
        key = f"{name[:4]}{i:02d}"
        out.append({
            "id": f"g7{key}c", "elType": "container", "isInner": False,
            "settings": {"content_width": "full", "padding": {"unit": "px", "top": "0", "right": "0", "bottom": "0", "left": "0", "isLinked": True},
                         "flex_gap": {"unit": "px", "size": 0, "column": "0", "row": "0"}, "_title": f.stem},
            "elements": [{"id": f"g7{key}h", "elType": "widget", "widgetType": "html", "elements": [], "settings": {"html": html}}],
        })
    return out


def main() -> None:
    for name in PAGES:
        data = page_data(name)
        (HERE / name / "elementor.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
        print(f"{name}: {len(data)} sections")


if __name__ == "__main__":
    main()
