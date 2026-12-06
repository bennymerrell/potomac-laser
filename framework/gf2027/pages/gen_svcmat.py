#!/usr/bin/env python3
"""Generate the DS 2027 services index, materials hub and material detail pages as section files.

  python3 framework/gf2027/pages/gen_svcmat.py   # writes pages/services/, pages/materials/, pages/mat-<key>/

Canvas pages: Artboard-2sz7 (services index), Artboard-dpk4 (materials hub), MaterialMetal (material
detail). The two index pages and Metal Parts use the canvas copy; the other seven materials use
their pipeline specs (specs/pl-auto-*/spec.yaml) mapped onto the material layout by section type:
split sections -> text + photo split, rich sections -> chips / cards / tick lists / prose by
content, galleries -> example parts, then Other materials, newsletter and CTA for every page.
Images: spec assets; the hub's material cards use each material's spec photo or WordPress featured
image (read 2026-12-06). Old pipeline preview links are mapped to the live URLs.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gen_services as gs  # noqa: E402  (shared helpers + CANVAS path)

REPO, CANVAS, esc, text, rel = gs.REPO, gs.CANVAS, gs.esc, gs.text, gs.rel

# Materials in the canvas sub-nav and hub (order as drawn), with live URLs and card images.
MATERIALS = [
    ("metal", "Metal Parts", "/material/metal/", "/wp-content/uploads/2026/09/pl-auto-mat-metalparts-1.webp"),
    ("plastics", "Plastic Micromachining", "/material/plastics/", "/wp-content/uploads/2011/11/MicroFluidics_HiREZ-2-768x569.webp"),
    ("adhesives", "Pressure-Sensitive Adhesives", "/material/pressure-sensitive-adhesives/", "/wp-content/uploads/2024/11/AdhesiveLayer_TSorterberg_030124-768x507.png.webp"),
    ("foils", "Thin Metal Foils", "/material/thin-metal-foils/", "/wp-content/uploads/2024/11/Metal-foil-768x484.webp"),
    ("kapton", "Kapton® Polyimide", "/material/kapton-polyimide/", "/wp-content/uploads/2019/11/kapton-1.webp"),
    ("ceramics", "Ceramics and PZT", "/material/ceramics/", "/wp-content/uploads/2018/07/laser-cutting-ceramic-768x508.webp"),
    ("microfluidics", "Microfluidics: Polymers vs. Glass", "/material/microfluidics-polymers-vs-glass/", "/wp-content/uploads/2016/04/MFluidicsJeri-768x375.webp"),
    ("silicon", "Silicon Wafers", "/material/silicon-2/", "/wp-content/uploads/2018/01/PP_SIL_WAFER_2-768x561.webp"),
    ("glass", "Glass", "/material/glass/", "/wp-content/uploads/2010/12/2d-barcode-at-20x-on-glass2-e1403210566985.webp"),
]
# Built material pages: key -> (spec, live path, breadcrumb, sub-nav key)
MAT_PAGES = {
    "metal": ("pl-auto-metal-parts", "/material/metal/", "Metal Parts", "metal"),
    "adhesives": ("pl-auto-adhesives", "/material/pressure-sensitive-adhesives/", "Pressure-Sensitive Adhesives", "adhesives"),
    "glass": ("pl-auto-glass", "/material/glass/", "Glass", "glass"),
    "kapton": ("pl-auto-kapton-polyimide", "/material/kapton-polyimide/", "Kapton® Polyimide", "kapton"),
    "plastics": ("pl-auto-plastic-micromachining", "/material/plastics/", "Plastic Micromachining", "plastics"),
    "polymers": ("pl-auto-polymers", "/material/plastics/polymers/", "Polymers", "plastics"),
    "stainless": ("pl-auto-stainless-steel", "/material/metal/stainless-steel/", "Stainless Steel", "metal"),
    "foils": ("pl-auto-thin-metal-foils", "/material/thin-metal-foils/", "Thin Metal Foils", "foils"),
}
# Pipeline preview ids (the trashed 2026-09 page drafts and others) -> live URLs.
PREVIEW = {"12392": "/material/metal/", "12393": "/material/plastics/", "12389": "/material/pressure-sensitive-adhesives/",
           "12396": "/material/thin-metal-foils/", "12391": "/material/kapton-polyimide/", "12394": "/material/plastics/polymers/",
           "12395": "/material/metal/stainless-steel/", "12390": "/material/glass/", "12357": "/project-gallery/",
           "12302": "/contact/", "12268": "/about-our-group/", "12240": "/services/laser-micromachining/",
           "12239": "/services/cnc-micro-machining-services/"}


def live(url: str) -> str:
    m = re.search(r"[?&](?:page_id|p)=(\d+)", url or "")
    if m and m.group(1) in PREVIEW:
        return PREVIEW[m.group(1)]
    return rel(url)


def fix_links(fragment: str) -> str:
    fragment = re.sub(r'href="([^"]+)"', lambda m: f'href="{esc(live(m.group(1)))}"', fragment)
    return re.sub(r'\s*style="[^"]*"', "", fragment)


TICK = gs.TICK
CHIP = '<div class="flex min-h-16 items-center gap-3 rounded-md border border-line-1 bg-page px-5 text-[17px] font-semibold text-fg-1"><span class="size-2.5 flex-none rounded-pill bg-brand-tertiary shadow-[0_0_0_3px_rgba(29,65,89,.12)]" aria-hidden="true"></span>{}</div>'


def head(title, sub="", action=""):
    return gs.head(title, sub, action)


def rich(fragment: str) -> str:
    """Spec rich HTML -> framework markup: pills -> chip grid, ul.cards -> card grid, ul.check ->
    tick list, p.note / p.related / p.aside -> small note, anything else -> prose."""
    out = []
    f = fix_links(fragment or "")
    f = re.sub(r"<p>\s*(<p[^>]*>.*?</p>)\s*</p>", r"\1", f, flags=re.S)
    # Old-design eyebrow labels (<p class="eb">) are banned by the DS: a small subheading instead.
    f = re.sub(r'<p class="eb">(.*?)</p>', r'<h3 class="m-0 text-[18px] font-bold leading-[1.3] text-fg-1">\1</h3>', f, flags=re.S)
    pos = 0
    pattern = re.compile(r'<p class="pills">(.*?)</p>|<ul class="cards[^"]*">(.*?)</ul>|<ul class="check[^"]*">(.*?)</ul>|<p class="(?:note|related|aside)">(.*?)</p>', re.S)
    for m in pattern.finditer(f):
        before = f[pos:m.start()].strip()
        if before:
            out.append(f'<div class="gf-prose max-w-[760px]">{before}</div>')
        if m.group(1) is not None:
            chips = "".join(CHIP.format(esc(text(c))) for c in re.findall(r'<span class="pill">(.*?)</span>', m.group(1), re.S))
            out.append(f'<div class="grid grid-cols-[repeat(auto-fill,minmax(min(240px,100%),1fr))] gap-3">{chips}</div>')
        elif m.group(2) is not None:
            cards = []
            for li in re.findall(r"<li>(.*?)</li>", m.group(2), re.S):
                meta = re.search(r'<span class="meta">(.*?)</span>', li, re.S)
                h3 = re.search(r"<h3>(.*?)</h3>", li, re.S)
                p = re.search(r"<p>(.*?)</p>", li, re.S)
                cards.append(f'<div class="gf-card flex flex-col gap-2.5 p-7">{f"<span class=&quot;text-sm font-medium text-cta&quot;>{esc(text(meta.group(1)))}</span>".replace("&quot;", chr(34)) if meta else ""}<h3 class="gf-h3">{esc(text(h3.group(1)) if h3 else "")}</h3><p class="m-0 text-[15px] leading-[1.6]">{esc(text(p.group(1)) if p else "")}</p></div>')
            out.append(f'<div class="grid grid-cols-[repeat(auto-fit,minmax(min(280px,100%),1fr))] gap-6">{"".join(cards)}</div>')
        elif m.group(3) is not None:
            items = "".join(f'<li class="flex gap-3 text-base leading-[1.6] text-fg-1">{TICK}<span>{esc(text(li))}</span></li>' for li in re.findall(r"<li>(.*?)</li>", m.group(3), re.S))
            out.append(f'<ul class="m-0 flex list-none flex-col gap-3 p-0">{items}</ul>')
        else:
            out.append(f'<p class="gf-note m-0 max-w-[760px] text-[15px] leading-[1.6] text-fg-3">{m.group(4).strip()}</p>')
        pos = m.end()
    tail = f[pos:].strip()
    if tail:
        out.append(f'<div class="gf-prose max-w-[760px]">{tail}</div>')
    return "\n".join(out)


def hero(crumbs: list[tuple[str, str]], h1: tuple[str, str], lede: str, buttons: list[tuple[str, str, str]]) -> str:
    trail = '<a class="strip-link" href="/">Home</a>' + "".join(
        f'<span aria-hidden="true">/</span>' + (f'<a class="strip-link" href="{esc(u)}">{esc(t)}</a>' if u else f'<span class="text-white" aria-current="page">{esc(t)}</span>') for t, u in crumbs)
    acc = f' <span class="text-accent">{esc(h1[1])}</span>' if h1[1] else ""
    btns = "".join(f'<a class="gf-btn {cls}" href="{esc(u)}">{esc(t)}</a>' for t, u, cls in buttons)
    return f'''<section class="gf-grid text-white">
  <div class="gf-wrap flex flex-col gap-5 pt-16 pb-[72px] lg:pt-20 lg:pb-[88px]">
    <nav class="flex flex-wrap items-center gap-2 text-sm text-white/72" aria-label="Breadcrumb">{trail}</nav>
    <h1 class="gf-h1 max-w-[20ch] text-white">{esc(h1[0])}{acc}</h1>
    <p class="gf-hero-lede">{esc(lede)}</p>
    <div class="flex flex-wrap gap-3 pt-2">{btns}</div>
  </div>
</section>'''


def subnav(current: str) -> str:
    links = '<a href="/materials/"' + (' aria-current="page"' if current == "all" else "") + ">All Materials</a>" + "".join(
        f'<a href="{esc(u)}"' + (' aria-current="page"' if k == current else "") + f">{esc(t)}</a>" for k, t, u, _ in MATERIALS)
    return f'''<nav class="border-b border-line-1 bg-page" aria-label="Materials"><div class="gf-wrap"><div class="ab-sub">{links}</div></div></nav>'''


def stats_band(pairs, label):
    items = "".join(f'<div class="border-l-2 border-accent pl-[18px]"><div class="text-[44px] font-bold leading-none tracking-[-0.02em]">{esc(a)}</div><div class="mt-2 text-sm text-white/78">{esc(b)}</div></div>' for a, b in pairs)
    return f'<section class="bg-brand-tertiary text-white" aria-label="{esc(label)}"><div class="gf-wrap grid grid-cols-[repeat(auto-fit,minmax(200px,1fr))] gap-8 py-14">{items}</div></section>'


def img_card(title, body, url, img, more):
    return (f'<a class="gf-card flex flex-col overflow-hidden text-fg-2" href="{esc(url)}"><img class="h-[180px] w-full object-cover" src="{esc(img)}" alt="" loading="lazy">'
            f'<div class="flex flex-1 flex-col gap-2.5 px-7 pt-6 pb-7"><h3 class="gf-h3">{esc(title)}</h3><p class="m-0 text-[15px] leading-[1.6]">{esc(body)}</p><span class="mt-auto pt-2 font-medium text-cta">{esc(more)}</span></div></a>')


def link_tile(title, url):
    return (f'<a class="flex min-h-14 items-center justify-between gap-3 rounded-md border border-line-1 bg-page px-5 text-base font-medium text-fg-1 hover:border-brand-tertiary" href="{esc(url)}">'
            f'{esc(title)}<span class="text-cta" aria-hidden="true">→</span></a>')


def newsletter():
    return (HERE / "contact/05-newsletter.html").read_text().replace("Contact 5/6 · Newsletter (canvas copy).", "Newsletter (canvas copy).")


def cta(title, body, buttons):
    btns = "".join(f'<a class="gf-btn {cls}" href="{esc(u)}">{esc(t)}</a>' for t, u, cls in buttons)
    return f'''<section class="gf-grid text-white">
  <div class="gf-wrap flex flex-wrap items-center justify-between gap-6 py-16 lg:py-24">
    <div class="flex flex-[1_1_520px] flex-col gap-3"><h2 class="gf-h2 text-white">{esc(title)}</h2><p class="gf-lede max-w-[60ch] text-white/78">{esc(body)}</p></div>
    <div class="flex flex-wrap gap-3">{btns}</div>
  </div>
</section>'''


def canvas(name: str) -> str:
    t = re.sub(r"<svg.*?</svg>", "", (CANVAS / name).read_text(), flags=re.S)
    return re.sub(r">\s+<", "><", t)


def section_after(t: str, h2: str) -> str:
    i = t.find(h2 + "</h2>")
    return t[i:t.find("</section>", i)]


# ---------------------------------------------------------------- services index (Artboard-2sz7)
def services_index():
    t = canvas("Artboard-2sz7.dc.html")
    spec = yaml.safe_load((REPO / "specs/pl-auto-services-and-applications/spec.yaml").read_text())
    A = {k: rel(v["url"]) for k, v in spec["assets"].items()}
    sec = {s["pattern"]: s["tokens"] for s in spec["sections"]}
    svc_imgs = {text(sec["service-cards-5-caps"][f"heading_{2 * i + 1}"]).lower().replace("cnc micro machining", "cnc micromachining"): A[sec["service-cards-5-caps"][f"image_{i}"]["asset"]] for i in range(1, 6)}
    app_tok = sec["service-cards-6-button"]
    apps_live = [(text(app_tok[f"heading_{2 * i + 1}"]), rel(app_tok[f"url_{i}"]), A[app_tok[f"image_{i}"]["asset"]]) for i in range(1, 7)]
    svc_urls = {"rapid prototyping": "/services/rapid-prototyping-services/", "cnc micromachining": "/services/cnc-micro-machining-services/",
                "laser micro-hole drilling": "/services/micro-hole-drilling/", "laser micromachining": "/services/laser-micromachining/",
                "3d printing contract services": "/services/3d-printing-contract-services/"}
    more_urls = {"Laser Cutting": "/services/laser-cutting/", "Laser Micro Welding": "/services/laser-micromachining-welding/", "Laser Marking": "/services/laser-marking-applications/",
                 "Laser Patterning": "/services/laser-patterning/", "Micro 3D Printing": "/services/3d-printing/", "Hot Embossing": "/services/hot-embossing/", "Bonding & Assembly": "/services/bonding-assembly/"}
    lede = text(re.search(r"</h1><p[^>]*>(.*?)</p>", t).group(1))
    stats = [(text(a), text(b)) for a, b in re.findall(r'font-size: 44px[^"]*">(.*?)</div><div[^>]*>(.*?)</div>', t)]
    svc = section_after(t, "Our services")
    svc_sub = text(re.search(r"</h2><p[^>]*>(.*?)</p>", svc).group(1))
    cards = re.findall(r'<a class="gf-card"[^>]*>.*?<h3[^>]*>(.*?)</h3><p[^>]*>(.*?)</p>', svc)
    more = [text(x).replace(" →", "") for x in re.findall(r'justify-content: space-between[^>]*>(.*?)</a>', svc)]
    app = section_after(t, "Our applications")
    app_sub = text(re.search(r"</h2><p[^>]*>(.*?)</p>", app).group(1))
    app_cards = re.findall(r'<a class="gf-card"[^>]*>.*?<h3[^>]*>(.*?)</h3><p[^>]*>(.*?)</p>', app)
    est = section_after(t, "Submit your drawing, get a quick estimate")
    est_p = text(re.search(r"</h2><p[^>]*>(.*?)</p>", est).group(1))
    feat = t[t.find("Everything you need for your business") - 600:]
    feats = re.findall(r'color: #1760AC">([^<]+)</div><h3[^>]*>(.*?)</h3><p[^>]*>(.*?)</p><a class="gf-btn gf-btn--tertiary" href="[^"]*"[^>]*>(.*?)</a>', feat)
    part = section_after(t, "Have a part in mind?")
    part_p = text(re.search(r"</h2><p[^>]*>(.*?)</p>", part).group(1))

    S = [("hero", "<!-- Services index (canvas Artboard-2sz7). -->\n" + hero([("Services", "")], ("Precision micromanufacturing", "for demanding applications"), lede,
                                                                             [("Request a Quote", "/project-quote/", "gf-btn--primary"), ("Upload CAD", "/project-quote/", "gf-btn--ghost-light")])),
         ("stats", stats_band(stats, "Goodfellow Microfabrication at a glance"))]
    svc_cards = "".join(img_card(text(h), text(p), svc_urls.get(text(h).lower(), "/services-applications/"), svc_imgs.get(text(h).lower(), "/wp-content/uploads/gf2027/hero-laser-cutting.jpg"), "Learn More →") for h, p in cards)
    tiles = "".join(link_tile(m, more_urls.get(m.replace("&amp;", "&"), "/services-applications/")) for m in more)
    S.append(("services", f'''<section class="bg-page" id="services">
  <div class="gf-wrap py-16 lg:py-24">
    {head("Our services", svc_sub)}
    <div class="grid grid-cols-[repeat(auto-fit,minmax(min(340px,100%),1fr))] gap-6">{svc_cards}</div>
    <h3 class="mt-14 mb-4 text-[20px] font-bold text-fg-1">More capabilities</h3>
    <div class="grid grid-cols-[repeat(auto-fill,minmax(min(260px,100%),1fr))] gap-3">{tiles}</div>
  </div>
</section>'''))
    app_map = {a[0].lower(): a for a in apps_live}
    app_html = "".join(img_card(text(h), text(p), app_map.get(text(h).lower(), (None, "/applications/", ""))[1], app_map.get(text(h).lower(), (None, None, "/wp-content/uploads/gf2027/hero-laser-cutting.jpg"))[2], "View Details →") for h, p in app_cards)
    S.append(("applications", f'''<section class="bg-subtle" id="applications">
  <div class="gf-wrap py-16 lg:py-24">
    {head("Our applications", app_sub, '<a class="gf-btn gf-btn--secondary" href="/applications/">View All Applications</a>')}
    <div class="grid grid-cols-[repeat(auto-fit,minmax(min(340px,100%),1fr))] gap-6">{app_html}</div>
  </div>
</section>'''))
    S.append(("estimate", f'''<section class="bg-page">
  <div class="gf-wrap py-16 lg:py-24">
    <div class="gf-card flex flex-wrap items-center justify-between gap-x-12 gap-y-6 p-7 shadow-[inset_0_4px_0_var(--color-accent)] sm:p-12">
      <div class="flex flex-[1_1_520px] flex-col gap-3"><h2 class="gf-h2">Submit your drawing, get a quick estimate</h2><p class="m-0 text-[17px] leading-[1.6]">{esc(est_p)}</p></div>
      <div class="flex flex-wrap gap-3"><a class="gf-btn gf-btn--primary" href="/project-quote/">Request a Quote</a><a class="gf-btn gf-btn--secondary" href="/contact/">Contact Us</a></div>
    </div>
  </div>
</section>'''))
    feat_urls = ["/materials/", "/about-our-group/"]
    feat_html = "".join(f'<div class="gf-card flex flex-col gap-2.5 p-7"><div class="text-sm font-medium text-cta">{esc(text(k))}</div><h3 class="m-0 text-[22px] font-bold leading-[1.3] text-fg-1">{esc(text(h))}</h3><p class="m-0 text-[15px] leading-[1.6]">{esc(text(p))}</p><a class="gf-btn gf-btn--tertiary mt-auto self-start" href="{feat_urls[i] if i < 2 else "/"}">{esc(text(b))}</a></div>' for i, (k, h, p, b) in enumerate(feats))
    S.append(("features", f'''<section class="bg-subtle">
  <div class="gf-wrap py-16 lg:py-24"><div class="grid grid-cols-[repeat(auto-fit,minmax(min(400px,100%),1fr))] gap-6">{feat_html}</div></div>
</section>'''))
    S.append(("newsletter", newsletter()))
    S.append(("cta", cta("Have a part in mind?", part_p, [("Request a Quote", "/project-quote/", "gf-btn--primary"), ("Contact Us", "/contact/", "gf-btn--ghost-light")])))
    return S


# ---------------------------------------------------------------- materials hub (Artboard-dpk4)
def materials_hub():
    t = canvas("Artboard-dpk4.dc.html")
    spec = yaml.safe_load((REPO / "specs/pl-auto-materials/spec.yaml").read_text())
    A = {k: rel(v["url"]) for k, v in spec["assets"].items()}
    lede = text(re.search(r"</h1><p[^>]*>(.*?)</p>", t).group(1))
    intro = section_after(t, "Materials and micromanufacturing from one group")
    intro_ps = [text(p) for p in re.findall(r"<p[^>]*>(.*?)</p>", intro)]
    intro_links = re.findall(r'<a[^>]*href="(https?://[^"]+)"[^>]*>(.*?)</a>', intro)
    stats = [(text(a), text(b)) for a, b in re.findall(r'font-size: 44px[^"]*">(.*?)</div><div[^>]*>(.*?)</div>', t)]
    mw = section_after(t, "Materials we machine")
    mw_sub = text(re.search(r"</h2><p[^>]*>(.*?)</p>", mw).group(1))
    cards = re.findall(r'<a class="gf-card"[^>]*>.*?<h3[^>]*>(.*?)</h3><p[^>]*>(.*?)</p>', mw)
    gf = section_after(t, "Materials from Goodfellow")
    gf_sub = text(re.search(r"</h2><p[^>]*>(.*?)</p>", gf).group(1))
    gf_links = re.findall(r'<a href="(https://www\.goodfellow\.com/[^"]+)"[^>]*>(.*?)</a>', gf)
    talk = section_after(t, "Talk to the team.")
    talk_p = text(re.search(r"</h2><p[^>]*>(.*?)</p>", talk).group(1))

    by_title = {m[1].replace("®", "").lower(): m for m in MATERIALS}
    S = [("hero", "<!-- Materials hub (canvas Artboard-dpk4). -->\n" + hero([("Materials", "")], ("Materials for", "micromanufacturing"), lede,
                                                                          [("Send a Drawing", "/project-quote/", "gf-btn--primary"), ("Browse Goodfellow Materials", "#materials-from-goodfellow", "gf-btn--ghost-light")])),
         ("subnav", subnav("all"))]
    links = "".join(f'<a class="gf-btn gf-btn--tertiary" href="{esc(u)}">{esc(text(l))}</a>' for u, l in intro_links)
    paras = "".join(f'<p class="m-0 text-[17px] leading-[1.6]">{esc(p)}</p>' for p in intro_ps)
    S.append(("intro", f'''<section class="bg-page">
  <div class="gf-wrap py-16 lg:py-24">
    <div class="flex flex-wrap items-center gap-x-20 gap-y-12">
      <div class="flex flex-[1_1_480px] flex-col gap-4"><h2 class="gf-h2">Materials and micromanufacturing from one group</h2>{paras}<div class="flex flex-wrap gap-x-6 gap-y-2 pt-1">{links}</div></div>
      <div class="min-w-0 flex-[1_1_480px]"><img class="h-[300px] w-full rounded-lg object-cover sm:h-[400px]" src="{esc(A["mat_materials_1"])}" alt="" loading="lazy"></div>
    </div>
  </div>
</section>'''))
    S.append(("stats", stats_band(stats, "Goodfellow materials at a glance")))
    mcards = "".join(img_card(text(h), text(p), by_title.get(text(h).replace("®", "").lower(), (0, 0, "/materials/", ""))[2], by_title.get(text(h).replace("®", "").lower(), (0, 0, 0, "/wp-content/uploads/gf2027/hero-laser-cutting.jpg"))[3], "View Material →") for h, p in cards)
    S.append(("materials", f'''<section class="bg-page">
  <div class="gf-wrap pb-16 lg:pb-24 pt-16 lg:pt-24">
    {head("Materials we machine", mw_sub)}
    <div class="grid grid-cols-[repeat(auto-fit,minmax(min(340px,100%),1fr))] gap-6">{mcards}</div>
  </div>
</section>'''))
    tiles = "".join(link_tile(text(l), u) for u, l in gf_links)
    S.append(("goodfellow", f'''<section class="bg-subtle" id="materials-from-goodfellow">
  <div class="gf-wrap py-16 lg:py-24">
    {head("Materials from Goodfellow", gf_sub, '<a class="gf-btn gf-btn--secondary" href="https://www.goodfellow.com/usa/">Visit Goodfellow Advanced Materials →</a>')}
    <div class="grid grid-cols-[repeat(auto-fill,minmax(min(260px,100%),1fr))] gap-3">{tiles}</div>
  </div>
</section>'''))
    S.append(("newsletter", newsletter()))
    S.append(("cta", cta("Talk to the team.", talk_p, [("Send a Drawing", "/project-quote/", "gf-btn--primary"), ("Email Us", "/contact/", "gf-btn--ghost-light")])))
    return S


# ---------------------------------------------------------------- material detail (MaterialMetal)
def material(key: str):
    spec_dir, path, crumb, nav_key = MAT_PAGES[key]
    spec = yaml.safe_load((REPO / "specs" / spec_dir / "spec.yaml").read_text())
    A = {k: rel(v["url"]) for k, v in spec.get("assets", {}).items()}
    img = lambda ref: A[ref["asset"]] if isinstance(ref, dict) else rel(ref)
    secs = spec["sections"]
    h = secs[0]["tokens"]
    title = text(h["heading_2"])
    lede = text(h["body_1"])
    body_secs = [s for s in secs[1:] if not s["pattern"].startswith("cta-band")]
    first, _, rest = title.partition(" ")  # canvas: "Precision <accent>metal parts</accent>"
    S = [("hero", f"<!-- Material: {crumb} (canvas MaterialMetal layout). -->\n" + hero([("Materials", "/materials/"), (crumb, "")], (first, rest), lede,
                                                                                    [("Send a Drawing", "/project-quote/", "gf-btn--primary"), ("Email Us", "/contact/", "gf-btn--ghost-light")])),
         ("subnav", subnav(nav_key))]
    metal = None
    if key == "metal":
        t = canvas("MaterialMetal.dc.html")
        intro = section_after(t, "Precise features in almost any metal")
        pm = section_after(t, "Popular metals we machine")
        metal = {"lede": text(re.search(r"</h1><p[^>]*>(.*?)</p>", t).group(1)),
                 "intro_p": text(re.search(r"</h2><p[^>]*>(.*?)</p>", intro).group(1)),
                 "bullets": [text(x) for x in re.findall(r"<li[^>]*>(.*?)</li>", intro)],
                 "metals_sub": text(re.search(r"</h2><p[^>]*>(.*?)</p>", pm).group(1)),
                 "metals": [text(x) for x in re.findall(r"</span>([^<]+)</div>", pm)],
                 "captions": [text(x) for x in re.findall(r"<figcaption[^>]*>(.*?)</figcaption>", section_after(t, "Example parts"))]}
        S[0] = ("hero", S[0][1].replace(esc(lede), esc(metal["lede"])))

    bg = ["bg-page", "bg-subtle"]
    n = 0
    for s in body_secs:
        tok = s.get("tokens") or {}
        pat = s["pattern"]
        h2 = text(tok.get("heading_2") or tok.get("heading_1") or "")
        cls = bg[n % 2]; n += 1
        images = [img(tok[k]) for k in sorted((k for k in tok if k.startswith("image")), key=lambda k: int(k.split("_")[1]))]
        bodies = [tok[k] for k in sorted((k for k in tok if k.startswith("body")), key=lambda k: int(k.split("_")[1]))]
        if metal and pat.startswith("split") and images:
            ticks = "".join(f'<li class="flex gap-3 text-base leading-[1.6] text-fg-1">{TICK}<span>{esc(b)}</span></li>' for b in metal["bullets"])
            inner = f'<p class="m-0 text-[17px] leading-[1.6]">{esc(metal["intro_p"])}</p><ul class="m-0 flex list-none flex-col gap-3 p-0">{ticks}</ul>'
            S.append(("intro", split_section(cls, h2, inner, images[0])))
        elif metal and pat.startswith("head-rich"):
            chips = "".join(CHIP.format(esc(m)) for m in metal["metals"])
            S.append(("metals", f'''<section class="{cls}">
  <div class="gf-wrap py-16 lg:py-24">
    {head(h2, metal["metals_sub"])}
    <div class="grid grid-cols-[repeat(auto-fill,minmax(min(240px,100%),1fr))] gap-3">{chips}</div>
    <div class="mt-8 flex flex-wrap gap-x-6 gap-y-2"><a class="gf-btn gf-btn--tertiary" href="/material/metal/stainless-steel/">Stainless Steel →</a><a class="gf-btn gf-btn--tertiary" href="/material/thin-metal-foils/">Thin Metal Foils →</a></div>
  </div>
</section>'''))
        elif pat.startswith("split") and images:
            S.append((f"split{n}", split_section(cls, h2, "\n".join(rich(b) for b in bodies), images[0])))
        elif pat.startswith(("media-grid", "figure-cards")):
            caps = metal["captions"] if metal else [text(b) for b in bodies if "ab-card__text" in b]
            note = next((b for b in bodies if 'class="related"' in b), "")
            figs = "".join(f'<figure class="m-0 flex flex-col gap-3"><img class="h-[240px] w-full rounded-lg object-cover" src="{esc(u)}" alt="{esc(caps[i]) if i < len(caps) else ""}" loading="lazy">' + (f'<figcaption class="text-[15px] font-medium text-fg-1">{esc(caps[i])}</figcaption>' if i < len(caps) else "") + "</figure>" for i, u in enumerate(images))
            S.append((f"gallery{n}", f'''<section class="{cls}">
  <div class="gf-wrap py-16 lg:py-24">
    {head(h2 or "Example parts", "A selection of parts we have micromachined." if not metal else "A selection of metal parts we have micromachined.", '<a class="gf-btn gf-btn--secondary" href="/project-gallery/">View the Project Gallery →</a>')}
    <div class="grid grid-cols-[repeat(auto-fit,minmax(min(340px,100%),1fr))] gap-6">{figs}</div>
  </div>
</section>'''))
        elif pat.startswith("tabs-panels"):
            names = re.findall(r'role="tab"[^>]*>([^<]+)</button>', tok.get("embed_1", ""))
            panels = [(text(tok.get(f"heading_{i + 3}", "")), tok.get(f"body_{i + 1}", "")) for i in range(len(names))]
            note = tok.get(f"body_{len(names) + 1}", "")
            tabs = "".join(f'<button class="chip" type="button" role="tab" id="gf-tab-{key}-{i}" aria-controls="gf-panel-{key}-{i}" aria-selected="{"true" if i == 0 else "false"}" aria-pressed="{"true" if i == 0 else "false"}">{esc(nm)}</button>' for i, nm in enumerate(names))
            pnl = "".join(f'<div class="gf-card max-w-[860px] p-7" role="tabpanel" id="gf-panel-{key}-{i}" aria-labelledby="gf-tab-{key}-{i}"{"" if i == 0 else " hidden"}><h3 class="gf-h3 mb-3">{esc(t)}</h3><div class="gf-prose">{fix_links(b)}</div></div>' for i, (t, b) in enumerate(panels))
            S.append((f"tabs{n}", f'''<section class="{cls}">
  <div class="gf-wrap py-16 lg:py-24">
    {head(h2)}
    <div class="gf-tabs flex flex-col gap-6"><div class="flex flex-wrap gap-2" role="tablist" aria-label="{esc(h2)}">{tabs}</div>{pnl}</div>
    {rich(note)}
  </div>
</section>
<script data-gf-src="forms/tabs.js"></script>'''))
        else:
            inner = "\n".join(rich(b) for b in bodies)
            top = head(h2).replace("mb-10 ", "") if h2 else ""
            pad = "py-16 lg:py-24" if h2 else "py-10"  # a heading-less "Related" band stays compact
            S.append((f"rich{n}", f'''<section class="{cls}">
  <div class="gf-wrap flex flex-col gap-6 {pad}">
    {top}
    {inner}
  </div>
</section>'''))
    others = [m for m in MATERIALS if m[2] != path][:3]
    canvas_others = {"metal": ["plastics", "foils", "kapton"]}
    if key in canvas_others:
        others = [m for k in canvas_others[key] for m in MATERIALS if m[0] == k]
    blurbs = {"metal": "Precise features in almost any metal, as small as 1 micron.", "plastics": "Almost any polymer, from a single prototype to production runs.",
              "adhesives": "Precision cutting and patterning of adhesive layers.", "foils": "Laser machining of thin metal foils.",
              "kapton": "Kapton® HN and VN held in stock, ready to machine.", "ceramics": "Laser cutting of ceramics and PZT.",
              "microfluidics": "How to choose the right substrate for your microfluidic device.", "silicon": "Laser micromachining of silicon wafers.", "glass": "Micromachining of glass substrates."}
    oc = "".join(img_card(t, blurbs[k], u, im, "View Material →") for k, t, u, im in others)
    S.append(("other", f'''<section class="bg-subtle">
  <div class="gf-wrap py-16 lg:py-24">
    {head("Other materials we machine", action='<a class="gf-btn gf-btn--tertiary" href="/materials/">All Materials →</a>')}
    <div class="grid grid-cols-[repeat(auto-fit,minmax(min(300px,100%),1fr))] gap-6">{oc}</div>
  </div>
</section>'''))
    S.append(("newsletter", newsletter()))
    S.append(("cta", cta("Talk to the team.", "Send us a drawing or a short description of your project, and our engineers will recommend a material and process.",
                         [("Send a Drawing", "/project-quote/", "gf-btn--primary"), ("Email Us", "/contact/", "gf-btn--ghost-light")])))
    return S


def split_section(cls, h2, inner, image):
    return f'''<section class="{cls}">
  <div class="gf-wrap py-16 lg:py-24">
    <div class="flex flex-wrap items-center gap-x-20 gap-y-12">
      <div class="flex flex-[1_1_480px] flex-col gap-4"><h2 class="gf-h2">{esc(h2)}</h2>{inner}</div>
      <div class="min-w-0 flex-[1_1_480px]"><img class="h-[300px] w-full rounded-lg object-cover sm:h-[420px]" src="{esc(image)}" alt="" loading="lazy"></div>
    </div>
  </div>
</section>'''


def write(dirname, sections):
    out = HERE / dirname
    out.mkdir(exist_ok=True)
    for old in out.glob("[0-9][0-9]-*.html"):
        old.unlink()
    for i, (name, body) in enumerate(sections, 1):
        (out / f"{i:02d}-{name}.html").write_text(body.rstrip() + "\n")
    print(f"{dirname}: {len(sections)} sections ({', '.join(n for n, _ in sections)})")


def main():
    write("services", services_index())
    write("materials", materials_hub())
    for key in MAT_PAGES:
        write(f"mat-{key}", material(key))


if __name__ == "__main__":
    main()
