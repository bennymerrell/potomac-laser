#!/usr/bin/env python3
"""Assemble the DS 2027 header and footer as Elementor Theme Builder data.

  python3 framework/gf2027/header-footer/build_hf.py   # writes header.json and footer.json here

Static markup lives in the sibling .html files (reviewable, classes from the Design canvas and
the framework). Dynamic parts are real Elementor widgets: the header nav is a Nav Menu widget
bound to "Main Menu New". Styling that
Elementor itself emits for its widgets (unlayered CSS) is set through widget settings, because a
layered framework rule could not override it.

Footer (decided by the user 2026-12-07): [gff-news] the HubSpot newsletter, the same block every
DS 2027 page ends with, shown only on pages that have none of their own (vendor.css hides it
otherwise; it replaced the Gravity Form 5 band); [gff-body] the part revealed behind the page:
main footer, then the Trusted-by band as the last thing on the page.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "pages"))
from build_pages import NEWSLETTER, SCRIPT, bundle  # noqa: E402
NAVY, INK, SUBTLE, LINE1, LINE2, DARK, SOFT, ACCENT = (
    "#1D4159", "#0F1620", "#F6F8FB", "#DCE1EA", "#ECEFF4", "#0B1A2C", "#F0F4F8", "#F5821F")


def px(size, unit="px"):
    return {"unit": unit, "size": size, "sizes": []}


def box(top, right, bottom, left, unit="px"):
    return {"unit": unit, "top": str(top), "right": str(right), "bottom": str(bottom), "left": str(left), "isLinked": False}


def html(eid, name):
    return {"id": eid, "elType": "widget", "widgetType": "html", "elements": [],
            "settings": {"html": (HERE / name).read_text()}}


def container(eid, elements, **settings):
    base = {"content_width": "full", "padding": box(0, 0, 0, 0), "flex_gap": {"unit": "px", "size": 0, "column": "0", "row": "0"}}
    base.update(settings)
    return {"id": eid, "elType": "container", "isInner": False, "settings": base, "elements": elements}


def header() -> list:
    nav = {"id": "gfhnav1", "elType": "widget", "widgetType": "nav-menu", "elements": [], "settings": {
        "menu": "main-menu-new", "layout": "horizontal", "align_items": "left",
        "pointer": "underline", "animation_line": "fade",
        "submenu_icon": {"value": "fas fa-chevron-down", "library": "fa-solid"},
        "menu_typography_typography": "custom", "menu_typography_font_family": "Poppins",
        "menu_typography_font_size": px(14), "menu_typography_font_weight": "600",
        "color_menu_item": INK, "color_menu_item_hover": NAVY, "color_menu_item_active": NAVY,
        "pointer_color_menu_item_hover": NAVY, "pointer_color_menu_item_active": NAVY,
        "pointer_width": px(2), "padding_horizontal_menu_item": px(14), "padding_vertical_menu_item": px(12),
        "menu_space_between": px(4),
        "dropdown_typography_typography": "custom", "dropdown_typography_font_family": "Poppins",
        "dropdown_typography_font_size": px(14), "dropdown_typography_font_weight": "500",
        "color_dropdown_item": INK, "background_color_dropdown_item": "#FFFFFF",
        "color_dropdown_item_hover": NAVY, "background_color_dropdown_item_hover": SUBTLE,
        "color_dropdown_item_active": NAVY, "background_color_dropdown_item_active": SOFT,
        "dropdown_border_border": "solid", "dropdown_border_width": box(1, 1, 1, 1), "dropdown_border_color": LINE1,
        "dropdown_border_radius": box(8, 8, 8, 8),
        "dropdown_box_shadow_box_shadow_type": "yes",
        "dropdown_box_shadow_box_shadow": {"horizontal": 0, "vertical": 12, "blur": 32, "spread": 0, "color": "rgba(11,26,44,0.14)"},
        "padding_horizontal_dropdown_item": px(14), "padding_vertical_dropdown_item": px(10),
        "dropdown": "tablet", "toggle": "burger", "toggle_color": INK, "toggle_size": px(24),
        "_flex_size": "grow", "_css_classes": "gfh-navmenu"}}
    navright = {"id": "gfhnavr", "elType": "widget", "widgetType": "html", "elements": [], "settings": {"html": (
        '<div class="gfh"><div class="gfh-navright"><a href="/contact/"><svg width="14" height="14" viewBox="0 0 24 24" '
        'fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M20 10c0 4.99-5.54 10.19-7.4 11.79a1 1 0 0 1-1.2 0C9.54 20.19 4 14.99 4 10a8 8 0 0 1 16 0"></path>'
        '<circle cx="12" cy="10" r="3"></circle></svg> Baltimore, MD, USA</a></div></div>')}}
    # Boxed width excludes the 32px side padding (Elementor pads outside the inner box), so the
    # nav lines up with .gfh-wrap's content edge: 1440 - 2 * 32 = 1376.
    navrow = container("gfhrow2", [nav, navright],
                       content_width="boxed", boxed_width=px(1376), flex_direction="row", flex_align_items="center",
                       flex_justify_content="space-between", min_height=px(48), padding=box(0, 32, 0, 32),
                       flex_gap={"unit": "px", "size": 4, "column": "4", "row": "4"})
    shell = container("gfhshell", [html("gfhtop1", "header-top.html"), navrow],
                      flex_direction="column", css_classes="gfh",
                      background_background="classic", background_color="#FFFFFF",
                      border_border="solid", border_width=box(0, 0, 1, 0), border_color=LINE1)
    return [shell]


def footer() -> list:
    news_html = SCRIPT.sub(lambda m: bundle(m.group(1)), NEWSLETTER.read_text().replace(
        "Contact 5/6 · Newsletter (canvas copy).", "Footer newsletter, shown only where the page has none (canvas copy)."))
    news = container("gffnews", [{"id": "gffnewh", "elType": "widget", "widgetType": "html", "elements": [],
                                  "settings": {"html": news_html}}], css_classes="gff-news")
    main = container("gffmain", [html("gffmanh", "footer-main.html")],
                     background_background="classic", background_color=DARK,
                     border_border="solid", border_width=box(3, 0, 0, 0), border_color=ACCENT)
    trust = container("gfftrst", [html("gfftrsh", "footer-trusted.html")])
    main["isInner"] = trust["isInner"] = True
    body = container("gffbody", [main, trust], flex_direction="column", css_classes="gff-body")
    return [news, body]


def main() -> None:
    for name, data in (("header", header()), ("footer", footer())):
        out = HERE / f"{name}.json"
        out.write_text(json.dumps(data, indent=1) + "\n")
        print(f"wrote {out.relative_to(HERE.parent.parent.parent)}")


if __name__ == "__main__":
    main()
