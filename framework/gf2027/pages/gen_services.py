#!/usr/bin/env python3
"""Generate the DS 2027 service detail pages (canvas ServiceDetail.dc.html) as section files.

  python3 framework/gf2027/pages/gen_services.py      # writes pages/svc-<key>/NN-*.html

One renderer, two content sources:
  - Laser Micromachining: the canvas's own copy (the design is drawn for that page), read from
    the canvas export at $GF_CANVAS/ServiceDetail.dc.html (default: the scratch export path).
  - CNC, Micro-Hole Drilling, Rapid Prototyping, 3D Printing: each page's pipeline spec
    (specs/pl-auto-*/spec.yaml), the content currently live, mapped onto the same sections.
The canvas's testimonial placeholders ("[Testimonial from the live site]") are filled from the
specs on every page. Sections the canvas drops (group cards, the old quote form) are not built.
Run build_pages.py afterwards to assemble Elementor JSON.
"""
from __future__ import annotations

import html
import os
import re
from html.parser import HTMLParser
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CANVAS = Path(os.environ.get("GF_CANVAS", "/private/tmp/claude-501/s/530693659379/scratchpad/ds-canvas/project"))

SERVICES = {  # key -> spec dir, live path, H1 (plain, accent), breadcrumb label
    "laser": ("pl-auto-laser-micromachining", "/services/laser-micromachining/", ("Laser", "micromachining"), "Laser Micromachining"),
    "cnc": ("pl-auto-cnc-micromachining", "/services/cnc-micro-machining-services/", ("CNC", "micromachining"), "CNC Micromachining"),
    "mhd": ("pl-auto-micro-hole-drilling", "/services/micro-hole-drilling/", ("Laser", "micro-hole drilling"), "Laser Micro-Hole Drilling"),
    "rp": ("pl-auto-rapid-prototyping", "/services/rapid-prototyping-services/", ("Rapid", "prototyping"), "Rapid Prototyping"),
    "3dp": ("pl-auto-3d-printing", "/services/3d-printing-contract-services/", ("3D printing", "contract services"), "3D Printing Contract Services"),
}
TICK = '<svg class="mt-1 flex-none text-cta" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"></path></svg>'


# ---------------------------------------------------------------- text helpers
def text(fragment: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment or ""))).strip()


def inline(fragment: str) -> str:
    """Keep only <strong>/<em>/<a> from a spec HTML fragment; drop wrapping <p>."""
    s = re.sub(r"</?p[^>]*>", "", fragment or "").strip()
    s = re.sub(r"<(?!/?(strong|em|a)\b)[^>]+>", "", s)
    return s.replace("https://www.potomac-laser.com", "")


def rel(url: str) -> str:
    u = (url or "").replace("https://www.potomac-laser.com", "")
    return "/project-quote/" if u.startswith("#") else u


def esc(s: str) -> str:
    return html.escape(s, quote=True)


class Grab(HTMLParser):
    """Flatten an HTML fragment into (tag, classes, text) for each element with direct text."""

    def __init__(self):
        super().__init__()
        self.stack, self.out = [], []

    def handle_starttag(self, tag, attrs):
        self.stack.append((tag, dict(attrs).get("class", "")))

    def handle_endtag(self, tag):
        while self.stack:
            if self.stack.pop()[0] == tag:
                break

    def handle_data(self, data):
        d = re.sub(r"\s+", " ", data).strip()
        if d and self.stack:
            tag, cls = self.stack[-1]
            self.out.append((tag, cls, html.unescape(d)))


def grab(fragment: str):
    g = Grab()
    g.feed(re.sub(r"<style.*?</style>|<script.*?</script>|<svg.*?</svg>", "", fragment, flags=re.S))
    return g.out


# ---------------------------------------------------------------- content from specs
def spec_data(key: str) -> dict:
    spec_dir, path, h1, crumb = SERVICES[key]
    d = yaml.safe_load((REPO / "specs" / spec_dir / "spec.yaml").read_text())
    assets = d.get("assets", {})
    sec = {s["pattern"]: s.get("tokens", {}) for s in d["sections"]}
    asset_url = lambda ref: rel(assets[ref["asset"]]["url"]) if isinstance(ref, dict) else rel(ref)

    hero = sec["hero-dark-stats-5-art"]
    stats = [(text(hero[f"heading_{i}"]), text(hero[f"heading_{i + 1}"])) for i in (1, 3, 5, 7, 9)]
    why = sec["split-photo-bullets-inset"]
    cards_t = sec["service-cards-5-link"]
    cards = []
    for n in range(1, 6):
        url = rel(cards_t[f"url_{n}"])
        if url.rstrip("/") == path.rstrip("/"):
            continue  # the page's own service
        cards.append({"title": text(cards_t[f"heading_{2 * n - 1}"]), "body": text(cards_t[f"body_{n}"]), "url": url, "img": asset_url(cards_t[f"image_{n}"])})

    # Applications by sector: the old explorer embed, one block per "Selected route".
    appx = sec["app-explorer-tabs-html"]["embed_1"]
    sectors = []
    for block in re.split(r'class="[^"]*appx-route', appx)[1:]:
        items = grab('<div class="x' + block)
        h3 = next((t for tag, c, t in items if tag == "h3"), "")
        p = next((t for tag, c, t in items if tag == "p"), "")
        chips = [t for tag, c, t in items if "appx-chip" in c]
        sectors.append({"title": h3, "body": p, "materials": ", ".join(chips)})

    # Capabilities: key/value rows of the old dark spec embed.
    caps_items = grab(sec["spec-rows-dark-html"]["embed_1"])
    caps_title = next((t for tag, c, t in caps_items if tag == "h2"), "Capabilities")
    caps_sub = next((t for tag, c, t in caps_items if tag == "p"), "")
    # Each row: a key div (font-semibold text-white/80) then the value div, whose text may be
    # split by <strong>/<span>, so take the value element whole.
    caps_html = re.sub(r"<style.*?</style>|<script.*?</script>|<svg.*?</svg>", "", sec["spec-rows-dark-html"]["embed_1"], flags=re.S)
    rows = [(text(a), text(b)) for a, b in re.findall(
        r'<div class="[^"]*font-semibold[^"]*text-white/80[^"]*">(.*?)</div>\s*<div[^>]*>(.*?)</div>', caps_html, re.S)]
    rows = [(a, b) for a, b in rows if a and b]

    # Process selection: three cards (title + "best when you need" points).
    proc_items = grab(sec["process-selection-html"]["embed_1"])
    proc_title = next((t for tag, c, t in proc_items if tag == "h2"), "")
    proc_sub = next((t for tag, c, t in proc_items if tag == "p"), "")
    procs, cur = [], None
    for tag, c, t in proc_items:
        if tag == "h3":
            cur = {"title": t, "points": []}; procs.append(cur)
        elif tag == "li" and cur is not None:
            cur["points"].append(t)
    for i, pr in enumerate(procs):
        pts = pr["points"]
        pr["best"] = pts[0] if pts else ""
        pr["body"] = (", ".join(pts[1:]) + ".") if len(pts) > 1 else ""
        pr["primary"] = i == 0

    wf = sec["workflow-steps-5-icons"]
    steps = [(text(wf[f"heading_{3 * i - 1}"]), text(wf[f"body_{i}"])) for i in range(1, 6)]
    tm = sec["testimonial-cards-3"]
    quotes = [(text(tm[f"body_{i}"]), text(tm[f"heading_{3 * i - 1}"]), text(tm[f"heading_{3 * i}"])) for i in (1, 2, 3)]
    fq = sec["faq-sticky-toggle"]
    faqs = [(text(fq[f"faq_q_{i}"]), inline(fq[f"faq_a_{i}"])) for i in range(1, 20) if f"faq_q_{i}" in fq]

    return {
        "h1": h1, "crumb": crumb, "lede": text(hero["body_3"]), "stats": stats,
        "why_title": "Why Goodfellow Microfabrication", "why_body": text(why["body_8"]),
        "why_bullets": [inline(why[f"body_{i}"]) for i in range(1, 6)], "why_note": text(why["body_6"]),
        "why_img": asset_url(why["image_1"]),
        "cards": cards, "sectors": sectors,
        "sectors_sub": "Each sector has its own precision route and typical materials. Every project includes a DFM review, with no minimum order and 24 to 48 hour prototype turnaround.",
        "caps_title": caps_title[:1] + caps_title[1:].lower(), "caps_sub": caps_sub, "caps": rows,
        "proc_title": proc_title, "proc_sub": proc_sub, "procs": procs,
        "steps": steps, "quotes": quotes, "faqs": faqs,
    }


# ---------------------------------------------------------------- content from the canvas (laser)
def canvas_data(base: dict) -> dict:
    """The canvas's own copy for Laser Micromachining; anything it leaves as a placeholder
    (team photo, testimonials, card images) keeps the spec content from `base`."""
    t = re.sub(r"<svg.*?</svg>", "", (CANVAS / "ServiceDetail.dc.html").read_text(), flags=re.S)
    t = re.sub(r">\s+<", "><", t)  # the export breaks lines between tags
    d = dict(base)
    d["lede"] = text(re.search(r"<h1.*?</h1>\s*<p[^>]*>(.*?)</p>", t, re.S).group(1))
    band = t[t.find('aria-label="By the numbers"'):]
    vals = re.findall(r'font-size: 44px[^"]*">(.*?)</div><div[^>]*>(.*?)</div>', band[:3000])
    d["stats"] = [(text(a), text(b)) for a, b in vals]
    why = t[t.find("Why Goodfellow Microfabrication</h2>"):]
    d["why_body"] = text(re.search(r"</h2><p[^>]*>(.*?)</p>", why, re.S).group(1))
    d["why_bullets"] = [text(x) for x in re.findall(r"<li[^>]*>(.*?)</li>", why[:why.find("</ul>")], re.S)]
    d["why_note"] = text(re.search(r"</ul><p[^>]*>(.*?)</p>", why, re.S).group(1))
    explore = t[t.find("Explore our precision capabilities</h2>"):t.find("Applications by sector</h2>")]
    canvas_cards = re.findall(r"<h3[^>]*>(.*?)</h3><p[^>]*>(.*?)</p>", explore, re.S)
    for card, (h3, p) in zip(d["cards"], canvas_cards):
        card["title"], card["body"] = text(h3), text(p)
    sect = t[t.find("Applications by sector</h2>"):t.find("Laser micromachining capabilities</h2>")]
    d["sectors_sub"] = text(re.search(r"</h2>\s*<p[^>]*>(.*?)</p>", sect, re.S).group(1))
    d["sectors"] = [{"title": text(a), "body": text(b), "materials": text(c)} for a, b, c in
                    re.findall(r'<h3[^>]*>(.*?)</h3><p[^>]*>(.*?)</p><div[^>]*><span[^>]*>Typical materials</span><br><span[^>]*>(.*?)</span>', sect, re.S)]
    caps = t[t.find("Laser micromachining capabilities</h2>"):]
    d["caps_title"] = "Laser micromachining capabilities"
    d["caps_sub"] = text(re.search(r"</h2>\s*<p[^>]*>(.*?)</p>", caps, re.S).group(1))
    d["caps"] = [(text(a), text(b)) for a, b in re.findall(r"<dt[^>]*>(.*?)</dt><dd[^>]*>(.*?)</dd>", caps, re.S)]
    proc = t[t.find("Laser, micro-CNC or micro 3D printing?"):t.find("From CAD to finished part")]
    d["proc_title"] = "Laser, micro-CNC or micro 3D printing?"
    d["proc_sub"] = text(re.search(r"</h2>\s*<p[^>]*>(.*?)</p>", proc, re.S).group(1))
    d["procs"] = [{"title": text(a), "body": text(b), "best": text(c), "primary": i == 0} for i, (a, b, c) in
                  enumerate(re.findall(r"<h3[^>]*>(.*?)</h3><p[^>]*>(.*?)</p><div[^>]*>Best for <span[^>]*>(.*?)</span>", proc, re.S))]
    flow = t[t.find("From CAD to finished part"):t.find("What our customers say")]
    d["steps"] = [(text(a), text(b)) for a, b in re.findall(r"<h3[^>]*>(.*?)</h3><p[^>]*>(.*?)</p>", flow, re.S)]
    d["faqs"] = [(text(q), esc(text(a))) for q, a in re.findall(r'class="faq-q"[^>]*>(.*?)</button>.*?<div id="faq-a\d+"[^>]*>(.*?)</div>', t, re.S)]
    return d


# ---------------------------------------------------------------- renderer
def head(title: str, sub: str = "", action: str = "") -> str:
    p = f'<p class="gf-lede">{esc(sub)}</p>' if sub else ""
    return (f'<div class="mb-10 flex flex-wrap items-end justify-between gap-x-6 gap-y-4"><div class="flex max-w-[720px] flex-col gap-3">'
            f'<h2 class="gf-h2">{esc(title)}</h2>{p}</div>{action}</div>')


def render(key: str, d: dict) -> list[tuple[str, str]]:
    h1a, h1b = d["h1"]
    S = []
    S.append(("hero", f'''<!-- Service hero (canvas ServiceDetail). -->
<section class="gf-grid text-white">
  <div class="gf-wrap flex flex-col gap-5 pt-16 pb-[72px] lg:pt-20 lg:pb-[88px]">
    <nav class="flex flex-wrap items-center gap-2 text-sm text-white/72" aria-label="Breadcrumb"><a class="strip-link" href="/">Home</a><span aria-hidden="true">/</span><a class="strip-link" href="/services-applications/">Services</a><span aria-hidden="true">/</span><span class="text-white" aria-current="page">{esc(d["crumb"])}</span></nav>
    <h1 class="gf-h1 max-w-[20ch] text-white">{esc(h1a)} <span class="text-accent">{esc(h1b)}</span></h1>
    <p class="gf-hero-lede">{esc(d["lede"])}</p>
    <div class="flex flex-wrap gap-3 pt-2"><a class="gf-btn gf-btn--primary" href="/project-quote/">Upload Drawing / CAD</a><a class="gf-btn gf-btn--ghost-light" href="/project-quote/">Request a Quote</a></div>
  </div>
</section>'''))
    stats = "".join(f'<div class="border-l-2 border-accent pl-[18px]"><div class="text-[44px] font-bold leading-none tracking-[-0.02em]">{esc(a)}</div><div class="mt-2 text-sm text-white/78">{esc(b)}</div></div>' for a, b in d["stats"])
    S.append(("stats", f'''<!-- By the numbers. -->
<section class="bg-brand-tertiary text-white" aria-label="By the numbers">
  <div class="gf-wrap grid grid-cols-[repeat(auto-fit,minmax(180px,1fr))] gap-8 py-14">{stats}</div>
</section>'''))
    bullets = "".join(f'<li class="flex gap-3 text-base leading-[1.6] text-fg-1">{TICK}<span>{b}</span></li>' for b in d["why_bullets"])
    S.append(("why", f'''<!-- Why Goodfellow Microfabrication (team photo from the live page; the canvas leaves a placeholder). -->
<section class="bg-page">
  <div class="gf-wrap py-16 lg:py-24">
    <div class="flex flex-wrap items-center gap-x-20 gap-y-12">
      <div class="flex flex-[1_1_480px] flex-col gap-4">
        <h2 class="gf-h2">{esc(d["why_title"])}</h2>
        <p class="m-0 text-[17px] leading-[1.6]">{esc(d["why_body"])}</p>
        <ul class="m-0 flex list-none flex-col gap-3 p-0">{bullets}</ul>
        <p class="mt-2 mb-0 text-sm text-fg-3">{esc(d["why_note"])}</p>
      </div>
      <div class="min-w-0 flex-[1_1_480px]"><img class="h-[300px] w-full rounded-lg object-cover sm:h-[420px]" src="{esc(d["why_img"])}" alt="The Goodfellow Microfabrication team" loading="lazy"></div>
    </div>
  </div>
</section>'''))
    cards = "".join(f'<a class="gf-card flex flex-col overflow-hidden text-fg-2" href="{esc(c["url"])}"><img class="h-[180px] w-full object-cover" src="{esc(c["img"])}" alt="" loading="lazy"><div class="flex flex-1 flex-col gap-2.5 px-7 pt-6 pb-7"><h3 class="gf-h3">{esc(c["title"])}</h3><p class="m-0 text-[15px] leading-[1.6]">{esc(c["body"])}</p><span class="mt-auto pt-2 font-medium text-cta">Learn More →</span></div></a>' for c in d["cards"])
    S.append(("explore", f'''<!-- Explore our precision capabilities (the other services). -->
<section class="bg-subtle">
  <div class="gf-wrap py-16 lg:py-24">
    {head("Explore our precision capabilities", action='<a class="gf-btn gf-btn--tertiary" href="/services-applications/">Explore Applications →</a>')}
    <div class="grid grid-cols-[repeat(auto-fit,minmax(min(260px,100%),1fr))] gap-6">{cards}</div>
  </div>
</section>'''))
    sectors = "".join(f'<div class="gf-card flex flex-col gap-2.5 p-7"><h3 class="gf-h3">{esc(s["title"])}</h3><p class="m-0 text-[15px] leading-[1.6]">{esc(s["body"])}</p><div class="mt-auto border-t border-line-2 pt-3 text-sm"><span class="text-fg-3">Typical materials</span><br><span class="font-medium text-fg-1">{esc(s["materials"])}</span></div><a class="gf-btn gf-btn--tertiary self-start" href="/project-quote/">Upload CAD →</a></div>' for s in d["sectors"])
    S.append(("sectors", f'''<!-- Applications by sector. -->
<section class="bg-page" id="applications">
  <div class="gf-wrap py-16 lg:py-24">
    {head("Applications by sector", d["sectors_sub"])}
    <div class="grid grid-cols-[repeat(auto-fit,minmax(min(300px,100%),1fr))] gap-6">{sectors}</div>
  </div>
</section>'''))
    rows = "".join(f'<div class="grid grid-cols-1 gap-x-8 gap-y-2 border-b border-line-1 py-[18px] sm:grid-cols-[minmax(160px,240px)_minmax(0,1fr)]"><dt class="text-[15px] font-semibold text-fg-1">{esc(a)}</dt><dd class="m-0 text-base leading-[1.6]">{esc(b)}</dd></div>' for a, b in d["caps"])
    S.append(("capabilities", f'''<!-- Capabilities. -->
<section class="bg-subtle">
  <div class="gf-wrap py-16 lg:py-24">
    {head(d["caps_title"], d["caps_sub"])}
    <dl class="m-0 border-t border-line-1">{rows}</dl>
  </div>
</section>'''))
    procs = "".join(
        f'<div class="gf-card flex flex-col gap-2.5 p-7{" shadow-[inset_0_4px_0_var(--color-accent)]" if p["primary"] else ""}"><h3 class="gf-h3">{esc(p["title"])}</h3><p class="m-0 text-[15px] leading-[1.6]">{esc(p["body"])}</p><div class="mt-auto border-t border-line-2 pt-3 text-sm text-fg-3">Best for <span class="font-semibold text-fg-1">{esc(p["best"])}</span></div></div>'
        for p in d["procs"])
    S.append(("process", f'''<!-- Process selection. -->
<section class="bg-page">
  <div class="gf-wrap py-16 lg:py-24">
    {head(d["proc_title"], d["proc_sub"])}
    <div class="grid grid-cols-[repeat(auto-fit,minmax(min(300px,100%),1fr))] gap-6">{procs}</div>
  </div>
</section>'''))
    steps = "".join(f'<div class="flex flex-col gap-3"><span class="gf-step-num" aria-hidden="true">{i}</span><h3 class="m-0 text-[18px] font-bold leading-[1.3] text-fg-1">{esc(a)}</h3><p class="m-0 text-[15px] leading-[1.6]">{esc(b)}</p></div>' for i, (a, b) in enumerate(d["steps"], 1))
    S.append(("workflow", f'''<!-- From CAD to finished part. -->
<section class="bg-subtle">
  <div class="gf-wrap py-16 lg:py-24">
    {head("From CAD to finished part")}
    <div class="grid grid-cols-[repeat(auto-fit,minmax(min(200px,100%),1fr))] gap-8">{steps}</div>
  </div>
</section>'''))
    quotes = "".join(f'<div class="gf-card flex flex-col gap-2.5 p-7"><p class="m-0 text-[17px] leading-[1.6] text-fg-1">{esc(q)}</p><div class="mt-auto border-t border-line-2 pt-3"><div class="text-[15px] font-semibold text-fg-1">{esc(n)}</div><div class="text-sm text-fg-3">{esc(r)}</div></div></div>' for q, n, r in d["quotes"])
    S.append(("testimonials", f'''<!-- What our customers say (quotes from the live page; the canvas leaves placeholders). -->
<section class="bg-page">
  <div class="gf-wrap py-16 lg:py-24">
    {head("What our customers say")}
    <div class="grid grid-cols-[repeat(auto-fit,minmax(min(300px,100%),1fr))] gap-6">{quotes}</div>
  </div>
</section>'''))
    faqs = "".join(
        f'<div class="border-b border-line-1"><button class="faq-q" type="button" aria-expanded="{"true" if i == 0 else "false"}" aria-controls="faq-{key}-{i}">{esc(q)}<span class="gf-faq-icon" aria-hidden="true">+</span></button><div class="gf-faq-a pr-12 pb-6 text-base leading-[1.7] text-fg-2" id="faq-{key}-{i}"{"" if i == 0 else " hidden"}>{a}</div></div>'
        for i, (q, a) in enumerate(d["faqs"]))
    S.append(("faq", f'''<!-- Frequently asked questions (toggles: forms/faq.js). -->
<section class="bg-subtle">
  <div class="gf-wrap py-16 lg:py-24">
    {head("Frequently asked questions", action='<a class="gf-btn gf-btn--secondary" href="/contact/">Ask a Technical Question</a>')}
    <div class="gf-faq border-t border-line-1">{faqs}</div>
  </div>
</section>
<script data-gf-src="forms/faq.js"></script>'''))
    S.append(("newsletter", (HERE / "contact/05-newsletter.html").read_text().replace("Contact 5/6 · Newsletter (canvas copy).", "Newsletter (canvas copy).")))
    S.append(("cta", '''<!-- Talk to the team (canvas copy). -->
<section class="gf-grid text-white">
  <div class="gf-wrap flex flex-wrap items-center justify-between gap-6 py-16 lg:py-24">
    <div class="flex flex-[1_1_520px] flex-col gap-3"><h2 class="gf-h2 text-white">Talk to the team.</h2><p class="gf-lede max-w-[60ch] text-white/78">Share your drawings and feature requirements. Our engineers review every design and respond within 24 hours.</p></div>
    <div class="flex flex-wrap gap-3"><a class="gf-btn gf-btn--primary" href="/project-quote/">Send a Drawing</a><a class="gf-btn gf-btn--ghost-light" href="/contact/">Email Us</a></div>
  </div>
</section>'''))
    return S


def main() -> None:
    for key in SERVICES:
        d = spec_data(key)
        if key == "laser":
            d = canvas_data(d)
        out = HERE / f"svc-{key}"
        out.mkdir(exist_ok=True)
        for old in out.glob("[0-9][0-9]-*.html"):
            old.unlink()
        for i, (name, body) in enumerate(render(key, d), 1):
            (out / f"{i:02d}-{name}.html").write_text(body.rstrip() + "\n")
        print(f"svc-{key}: {len(d['stats'])} stats, {len(d['cards'])} cards, {len(d['sectors'])} sectors, {len(d['caps'])} capability rows, {len(d['procs'])} processes, {len(d['steps'])} steps, {len(d['quotes'])} quotes, {len(d['faqs'])} FAQs")


if __name__ == "__main__":
    main()
