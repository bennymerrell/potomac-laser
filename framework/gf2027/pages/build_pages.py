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

The newsletter section (`NN-newsletter.html`) always renders LAST, after the closing CTA, so it is
the block left showing under the header while the footer is revealed; pages without one get the
shared copy (contact/05-newsletter.html). Decided by the user 2026-12-07. Element ids come from
each file's number, so reordering does not rename them.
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
    # Services and materials (2026-12-06). `replaces` = the live post the draft is meant to swap with.
    "services": {"title": "Services & Applications", "slug": "services-applications-ds2027", "replaces": 12371},
    "svc-laser": {"title": "Laser Micromachining Services", "slug": "laser-micromachining-ds2027", "type": "post_services", "replaces": 12240},
    "svc-cnc": {"title": "CNC Micromachining Services", "slug": "cnc-micro-machining-services-ds2027", "type": "post_services", "replaces": 12239},
    "svc-mhd": {"title": "Laser Micro-Hole Drilling Services", "slug": "micro-hole-drilling-ds2027", "type": "post_services", "replaces": 12241},
    "svc-rp": {"title": "Rapid Prototyping Services", "slug": "rapid-prototyping-services-ds2027", "type": "post_services", "replaces": 12242},
    "svc-3dp": {"title": "3D Printing Contract Services", "slug": "3d-printing-contract-services-ds2027", "type": "post_services", "replaces": 12243},
    "materials": {"title": "Materials", "slug": "materials-ds2027", "replaces": 12388},
    "mat-metal": {"title": "Metal Parts", "slug": "metal-ds2027", "type": "post_material", "replaces": 12400},
    "mat-adhesives": {"title": "Pressure-Sensitive Adhesives", "slug": "pressure-sensitive-adhesives-ds2027", "type": "post_material", "replaces": 12397},
    "mat-glass": {"title": "Glass", "slug": "glass-ds2027", "type": "post_material", "replaces": 12398},
    "mat-kapton": {"title": "Kapton Polyimide", "slug": "kapton-polyimide-ds2027", "type": "post_material", "replaces": 12399},
    "mat-plastics": {"title": "Plastic Micromachining", "slug": "plastics-ds2027", "type": "post_material", "replaces": 12401},
    "mat-polymers": {"title": "Polymers", "slug": "polymers-ds2027", "type": "post_material", "replaces": 12402, "parent": 12401},
    "mat-stainless": {"title": "Stainless Steel", "slug": "stainless-steel-ds2027", "type": "post_material", "replaces": 12403, "parent": 12400},
    "mat-foils": {"title": "Thin Metal Foils", "slug": "thin-metal-foils-ds2027", "type": "post_material", "replaces": 12404},
    # About section (2026-12-06).
    "about": {"title": "About Goodfellow Microfabrication", "slug": "about-ds2027", "replaces": 12277},
    "ab-group": {"title": "About Our Group", "slug": "about-our-group-ds2027", "replaces": 12268},
    "ab-employment": {"title": "Employment", "slug": "employment-ds2027", "replaces": 12298, "parent": 12277},
    "ab-quality": {"title": "Quality Policy", "slug": "quality-policy-ds2027", "replaces": 12301, "parent": 12277},
    "ab-faqs": {"title": "FAQs", "slug": "faqs-ds2027", "replaces": 12300, "parent": 12277},
    "ab-cases": {"title": "Case Studies", "slug": "case-studies-ds2027", "replaces": 12295, "parent": 12277},
    "ab-news": {"title": "News", "slug": "news-ds2027", "replaces": 12296, "parent": 12277},
    "cs-wisp": {"title": "Wireless Sensor Project (WiSP) at Potomac Photonics", "slug": "wireless-sensor-project-wisp-ds2027", "replaces": 9552, "parent": 12295},
    "cs-semi": {"title": "Laser micromachining: ramp-up of complex semiconductor part", "slug": "laser-micromachining-ramp-up-ds2027", "replaces": 3623, "parent": 12295},
    "cs-strain": {"title": "Strain gauge circuit to be embedded in fiberglass", "slug": "strain-gauge-circuit-ds2027", "replaces": 3620, "parent": 12295},
    "cs-proto": {"title": "Prototyping At The Speed Of Light", "slug": "prototyping-at-the-speed-of-light-ds2027", "replaces": 3617, "parent": 12295},
    "cs-micro": {"title": "Microhole drilling Case Study", "slug": "microhole-drilling-services-ds2027", "replaces": 3614, "parent": 12295},
    # Project gallery (2026-12-06).
    "gallery": {"title": "Project Gallery", "slug": "project-gallery-ds2027", "replaces": 12357},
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


NEWSLETTER = HERE / "contact/05-newsletter.html"


def sections(name: str) -> list[tuple[int, str, str]]:
    """(number, title, html) per section, newsletter last; the shared one added if missing."""
    files = sorted((HERE / name).glob("[0-9][0-9]-*.html"))
    rest = [f for f in files if not f.stem.endswith("-newsletter")]
    news = [f for f in files if f.stem.endswith("-newsletter")]
    out = [(int(f.name[:2]), f.stem, f.read_text()) for f in rest + news]
    if not news:
        html = NEWSLETTER.read_text().replace("Contact 5/6 · Newsletter (canvas copy).", "Newsletter (canvas copy).")
        out.append((99, "99-newsletter", html))
    return out


def page_data(name: str) -> list:
    out = []
    for i, stem, src in sections(name):
        html = SCRIPT.sub(lambda m: bundle(m.group(1)), src)
        # The first four pages keep their original ids (already live); later ones need more than 4
        # characters to stay distinct (svc-laser vs svc-cnc).
        base = name[:4] if name in ("home", "contact", "quote", "thanks") else re.sub(r"[^a-z0-9]", "", name)[:6]
        key = f"{base}{i:02d}"
        out.append({
            "id": f"g7{key}c", "elType": "container", "isInner": False,
            "settings": {"content_width": "full", "padding": {"unit": "px", "top": "0", "right": "0", "bottom": "0", "left": "0", "isLinked": True},
                         "flex_gap": {"unit": "px", "size": 0, "column": "0", "row": "0"}, "_title": stem},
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
