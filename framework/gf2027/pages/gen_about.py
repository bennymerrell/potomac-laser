#!/usr/bin/env python3
"""Generate the DS 2027 About section as section files.

  python3 framework/gf2027/pages/gen_about.py   # writes pages/about/, pages/ab-*/, pages/cs-*/

Canvas pages: Artboard-3rp4 (About), AboutGroup, AboutEmployment, AboutQuality, AboutFAQs,
AboutCaseStudies, AboutCaseStudy, AboutNews. Copy is the canvas copy (itself an edit of the live
pages). Where the canvas draws a placeholder, the live content fills it: leadership photos, the
facility, benefits and certificate images and the group logos from the specs; the news list, the job
openings and four of the five case studies from the live site (_data/about.json, read 2026-12-06).
The canvas only draws "Prototyping at the speed of light" in full; the other case studies keep
their live text in the same layout (label column + prose), with "Conclusion" shown as "Outcome".
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gen_services as gs  # noqa: E402
import gen_svcmat as sm  # noqa: E402

REPO, esc, text, rel, head, TICK = gs.REPO, gs.esc, gs.text, gs.rel, gs.head, gs.TICK
canvas, section_after, newsletter, cta, stats_band = sm.canvas, sm.section_after, sm.newsletter, sm.cta, sm.stats_band
DATA = json.loads((HERE / "_data/about.json").read_text())

SUBNAV = [("about", "Overview", "/about/"), ("group", "About Our Group", "/about-our-group/"), ("employment", "Employment", "/about/employment/"),
          ("quality", "Quality Policy", "/about/quality-policy/"), ("news", "News", "/about/news/"), ("faqs", "FAQs", "/about/faqs/"),
          ("cases", "Case Studies", "/about/case-studies/")]
# Case studies in canvas order: key -> (page id, sector, live path)
CASES = {
    "wisp": (9552, "Collaboration", "/about/case-studies/wireless-sensor-project-wisp-at-potomac-photonics/"),
    "semi": (3623, "Semiconductor", "/about/case-studies/laser-micromachining-ramp-up-of-complex-semiconductor-part/"),
    "strain": (3620, "Aerospace", "/about/case-studies/strain-gauge-circuit-to-be-embedded-in-fiberglass/"),
    "proto": (3617, "Medical device", "/about/case-studies/prototyping-at-the-speed-of-light/"),
    "micro": (3614, "Electronics", "/about/case-studies/microhole-drilling-services/"),
}
CTA_TALK = ("Talk to the team.", "Send us a drawing or a short description of your project. Our engineers review every design and respond within one business day.",
            [("Send a Drawing", "/project-quote/", "gf-btn--primary"), ("Email Us", "/contact/", "gf-btn--ghost-light")])


def spec(name):
    s = yaml.safe_load((REPO / "specs" / f"pl-auto-{name}/spec.yaml").read_text())
    return {k: rel(v["url"]) for k, v in s.get("assets", {}).items()}, s


def h1_parts(t):
    m = re.search(r"<h1[^>]*>(.*?)<span[^>]*>(.*?)</span></h1>", t)
    return text(m.group(1)), text(m.group(2))


def lede_of(t):
    return text(re.search(r"</h1><p[^>]*>(.*?)</p>", t).group(1))


def hero(crumb, h1, lede, buttons=(), parent=("About", "/about/")):
    crumbs = ([parent] if parent else []) + [(crumb, "")]
    return sm.hero(crumbs, h1, lede, list(buttons)).replace('<div class="flex flex-wrap gap-3 pt-2"></div>', "")


def subnav(current):
    links = "".join(f'<a href="{u}"' + (' aria-current="page"' if k == current else "") + f">{esc(t)}</a>" for k, t, u in SUBNAV)
    return f'<nav class="border-b border-line-1 bg-page" aria-label="About"><div class="gf-wrap"><div class="ab-sub">{links}</div></div></nav>'


def ticks(items):
    return "".join(f'<li class="flex gap-3 text-base leading-[1.6] text-fg-1">{TICK}<span>{esc(i)}</span></li>' for i in items)


def card(title, body, extra=""):
    return f'<div class="gf-card flex flex-col gap-2.5 p-7"><h3 class="gf-h3">{esc(title)}</h3><p class="m-0 text-[15px] leading-[1.6]">{esc(body)}</p>{extra}</div>'


def ps(fragment):
    return [text(p) for p in re.findall(r"<p[^>]*>(.*?)</p>", fragment)]


def tail(sections, talk=CTA_TALK):
    return sections + [("newsletter", newsletter()), ("cta", cta(*talk))]


# ---------------------------------------------------------------- About (Artboard-3rp4)
def about():
    t = canvas("Artboard-3rp4.dc.html")
    A, _ = spec("about-potomac")
    story = section_after(t, "Our story")
    stats = [(text(a), text(b)) for a, b in re.findall(r'font-size: 44px[^"]*">(.*?)</div><div[^>]*>(.*?)</div>', t)]
    rap = section_after(t, "Rapid fabrication, from prototype to market")
    rap_p = ps(rap)[0]
    pillars = re.findall(r"<h3[^>]*>(.*?)</h3><p[^>]*>(.*?)</p>", rap)
    lead = section_after(t, "Leadership")
    people = re.findall(r"<h3[^>]*>(.*?)</h3><div[^>]*>(.*?)</div>(?:<p[^>]*>(.*?)</p>)?", lead)
    photos = [A["about_leader_simon"], A["about_leader_andrew"], A["about_leader_mike"], A["about_leader_saniya"]]
    nums = section_after(t, "By the numbers")
    num_cards = re.findall(r'<div class="gf-card"[^>]*><div[^>]*>(.*?)</div><div[^>]*>(.*?)</div><p[^>]*>(.*?)</p>', nums)

    S = [("hero", "<!-- About (canvas Artboard-3rp4). -->\n" + hero("About", h1_parts(t), lede_of(t),
                                                                     [("Our Services", "/services-applications/", "gf-btn--primary"), ("Project Gallery", "/project-gallery/", "gf-btn--ghost-light")], parent=None)),
         ("subnav", subnav("about"))]
    paras = "".join(f'<p class="m-0 text-[17px] leading-[1.6]">{esc(p)}</p>' for p in ps(story))
    S.append(("story", sm.split_section("bg-page", "Our story", paras, A["about_team_facility"]).replace('alt=""', 'alt="The Goodfellow Microfabrication team"')))
    S.append(("stats", stats_band(stats, "Goodfellow Microfabrication at a glance")))
    cards = "".join(card(text(h), text(p)) for h, p in pillars)
    S.append(("rapid", f'''<section class="bg-page">
  <div class="gf-wrap py-16 lg:py-24">
    {head("Rapid fabrication, from prototype to market", rap_p, '<div class="flex flex-wrap items-center gap-4"><a class="gf-btn gf-btn--secondary" href="/services-applications/">Our Services</a><a class="gf-btn gf-btn--tertiary" href="/project-gallery/">Project Gallery →</a></div>')}
    <div class="grid grid-cols-[repeat(auto-fit,minmax(min(300px,100%),1fr))] gap-6">{cards}</div>
    <a class="gf-btn gf-btn--tertiary mt-6" href="/about-our-group/">About Our Group →</a>
  </div>
</section>'''))
    pc = "".join(
        f'<div class="gf-card flex flex-col overflow-hidden"><img class="aspect-square w-full object-cover" src="{esc(photos[i])}" alt="{esc(text(n))}" loading="lazy">'
        f'<div class="flex flex-1 flex-col gap-1.5 px-6 pt-5 pb-6"><h3 class="gf-h3">{esc(text(n))}</h3><div class="text-sm font-medium text-cta">{esc(text(r))}</div>'
        + (f'<p class="m-0 mt-1.5 text-[15px] leading-[1.6]">{esc(text(b))}</p>' if b else "") + "</div></div>"
        for i, (n, r, b) in enumerate(people))
    S.append(("leadership", f'''<section class="bg-subtle">
  <div class="gf-wrap py-16 lg:py-24">
    {head("Leadership", ps(lead)[0])}
    <div class="grid grid-cols-[repeat(auto-fit,minmax(min(240px,100%),1fr))] gap-6">{pc}</div>
  </div>
</section>'''))
    nc = "".join(f'<div class="gf-card flex flex-col gap-2 p-7"><div class="text-sm font-medium text-fg-3">{esc(text(a))}</div><div class="text-[36px] font-bold leading-[1.1] tracking-[-0.02em] text-fg-1">{esc(text(b))}</div><p class="m-0 text-[15px] leading-[1.6]">{esc(text(c))}</p></div>' for a, b, c in num_cards)
    S.append(("numbers", f'''<section class="bg-page">
  <div class="gf-wrap py-16 lg:py-24">
    {head("By the numbers")}
    <div class="grid grid-cols-[repeat(auto-fit,minmax(min(300px,100%),1fr))] gap-6">{nc}</div>
  </div>
</section>'''))
    return tail(S)


# ---------------------------------------------------------------- About Our Group
def group():
    t = canvas("AboutGroup.dc.html")
    A, _ = spec("about-our-group")
    brands = [("am", "Goodfellow", A["group_logo_goodfellow"], "https://www.goodfellow.com/usa/"),
              ("mf", "Goodfellow Microfabrication", "/wp-content/uploads/gf2027/gfm-logo.png", "/"),  # the spec logo is the old Potomac mark
              ("stp", "Suisse Technology Partners", A["group_logo_stp"], "https://suisse-tp.ch/"),
              ("bas", "Bureau of Analysed Samples", A["group_logo_bas"], "https://www.basrid.co.uk/")]
    S = [("hero", "<!-- About Our Group (canvas AboutGroup). -->\n" + hero("About Our Group", h1_parts(t), lede_of(t),
                                                                          [(n, "#" + k, "gf-btn--ghost-light") for k, n, _, _ in brands])),
         ("subnav", subnav("group"))]
    for i, (k, name, logo, url) in enumerate(brands):
        sec = section_after(t, name)
        since = text(re.search(r"</h2><div[^>]*>(.*?)</div>", sec).group(1))
        body = ps(sec)[0]
        btn = text(re.search(r'class="gf-btn gf-btn--secondary"[^>]*>(.*?)</a>', sec).group(1))
        facts = [text(x) for x in re.findall(r"<li[^>]*>(.*?)</li>", sec)]
        here = '<span class="inline-flex w-fit items-center gap-2 rounded-pill bg-[#F0F4F8] px-3 py-1 text-[13px] font-semibold text-brand-tertiary"><span class="size-2 rounded-pill bg-accent" aria-hidden="true"></span>You are here</span>' if k == "mf" else ""
        ext = ' target="_blank" rel="noopener"' if url.startswith("http") else ""
        S.append((f"brand-{k}", f'''<section class="{"bg-page" if i % 2 == 0 else "bg-subtle"} scroll-mt-32" id="{k}">
  <div class="gf-wrap py-16 lg:py-24">
    <div class="flex flex-wrap items-start gap-x-16 gap-y-10">
      <div class="flex flex-[1_1_560px] flex-col gap-4">
        <img class="h-14 w-auto max-w-[260px] self-start object-contain" src="{esc(logo)}" alt="{esc(name)} logo" loading="lazy">
        {here}
        <h2 class="gf-h2">{esc(name)}</h2>
        <div class="text-[15px] font-medium text-fg-3">{esc(since)}</div>
        <p class="m-0 text-[17px] leading-[1.6]">{esc(body)}</p>
        <a class="gf-btn gf-btn--secondary self-start" href="{esc(url)}"{ext}>{esc(btn)}</a>
      </div>
      <div class="gf-card flex flex-[1_1_320px] flex-col gap-4 p-7"><div class="text-sm font-medium text-fg-3">Key facts</div><ul class="m-0 flex list-none flex-col gap-3 p-0">{ticks(facts)}</ul></div>
    </div>
  </div>
</section>'''))
    fin = section_after(t, "From material to finished micro-part")
    S.append(("material-to-part", f'''<section class="bg-page">
  <div class="gf-wrap py-16 lg:py-24">
    <div class="gf-card flex flex-wrap items-center justify-between gap-x-12 gap-y-6 p-7 shadow-[inset_0_4px_0_var(--color-accent)] sm:p-12">
      <div class="flex flex-[1_1_520px] flex-col gap-3"><h2 class="gf-h2">From material to finished micro-part</h2><p class="m-0 text-[17px] leading-[1.6]">{esc(ps(fin)[0])}</p></div>
      <div class="flex flex-wrap gap-3"><a class="gf-btn gf-btn--primary" href="/project-quote/">Request a Quote</a><a class="gf-btn gf-btn--secondary" href="/project-gallery/">View the Project Gallery</a></div>
    </div>
  </div>
</section>'''))
    return tail(S)


# ---------------------------------------------------------------- Employment
def employment():
    t = canvas("AboutEmployment.dc.html")
    A, _ = spec("employment")
    ben = section_after(t, "Benefits")
    S = [("hero", "<!-- Employment (canvas AboutEmployment); openings are the published job posts (read 2026-12-06). -->\n" + hero("Employment", h1_parts(t), lede_of(t),
                                                                                                                          [("View Openings", "#openings", "gf-btn--primary")])),
         ("subnav", subnav("employment"))]
    inner = f'<p class="m-0 text-[17px] leading-[1.6]">{esc(ps(ben)[0])}</p><ul class="m-0 flex list-none flex-col gap-3 p-0">{ticks(text(x) for x in re.findall(r"<li[^>]*>(.*?)</li>", ben))}</ul>'
    S.append(("benefits", sm.split_section("bg-page", "Benefits", inner, A["emp_benefits"]).replace('alt=""', 'alt="Inspection and quality control at our Baltimore facility"')))
    teams = []
    for j in DATA["jobs"]:
        if j["team"] not in teams:
            teams.append(j["team"])
    chips = '<button class="chip" type="button" aria-pressed="true" data-filter="all">All</button>' + "".join(f'<button class="chip" type="button" aria-pressed="false" data-filter="{esc(x)}">{esc(x)}</button>' for x in teams)
    rows = "".join(
        f'<a class="gf-card flex flex-wrap items-center justify-between gap-x-6 gap-y-2 px-7 py-6 text-fg-2" href="{esc(j["url"])}" data-team="{esc(j["team"])}">'
        f'<span class="flex flex-col gap-1.5"><span class="text-[19px] font-bold leading-[1.3] text-fg-1">{esc(j["title"])}</span>'
        f'<span class="flex flex-wrap gap-x-4 gap-y-1 text-sm text-fg-3"><span>{esc(j["team"])}</span><span>Baltimore, MD, USA</span><span>{esc(j["type"])}</span></span></span>'
        f'<span class="font-medium text-cta">View Details →</span></a>' for j in DATA["jobs"])
    S.append(("openings", f'''<section class="bg-subtle scroll-mt-32" id="openings">
  <div class="gf-wrap py-16 lg:py-24">
    {head("Current openings", "All roles are based at our Baltimore, MD facility.")}
    <div class="gf-filter flex flex-col gap-6"><div class="flex flex-wrap gap-2" role="group" aria-label="Filter by team">{chips}</div>
    <div class="flex flex-col gap-4">{rows}</div></div>
  </div>
</section>
<script data-gf-src="forms/filter.js"></script>'''))
    dsr = section_after(t, "Don't see the right role?")
    S.append(("no-role", f'''<section class="bg-page">
  <div class="gf-wrap py-16 lg:py-24">
    <div class="gf-card flex flex-wrap items-center justify-between gap-x-12 gap-y-6 p-7 shadow-[inset_0_4px_0_var(--color-accent)] sm:p-12">
      <div class="flex flex-[1_1_520px] flex-col gap-3"><h2 class="gf-h2">Don’t see the right role?</h2><p class="m-0 text-[17px] leading-[1.6]">{esc(ps(dsr)[0])}</p></div>
      <a class="gf-btn gf-btn--primary" href="/contact/">Contact Us</a>
    </div>
  </div>
</section>'''))
    return tail(S)


# ---------------------------------------------------------------- Quality Policy
def quality():
    t = canvas("AboutQuality.dc.html")
    A, _ = spec("quality-policy")
    goals = section_after(t, "To achieve these goals, we will")
    items = [text(x) for x in re.findall(r'<li[^>]*><span[^>]*>\d+</span><span[^>]*>(.*?)</span></li>', goals)]
    cert_p = text(re.search(r"ISO 13485:2016 certified</h3><p[^>]*>(.*?)</p>", goals).group(1))
    obj = section_after(t, "Our objectives")
    S = [("hero", "<!-- Quality Policy (canvas AboutQuality). -->\n" + hero("Quality Policy", h1_parts(t), lede_of(t))), ("subnav", subnav("quality"))]
    ol = "".join(f'<li class="flex gap-4"><span class="gf-step-num flex-none" aria-hidden="true">{i}</span><span class="pt-1.5 text-[17px] leading-[1.6] text-fg-1">{esc(x)}</span></li>' for i, x in enumerate(items, 1))
    S.append(("goals", f'''<section class="bg-page">
  <div class="gf-wrap py-16 lg:py-24">
    <div class="flex flex-wrap items-start gap-x-16 gap-y-10">
      <div class="flex flex-[1_1_560px] flex-col gap-6"><h2 class="gf-h2">To achieve these goals, we will</h2><ol class="m-0 flex list-none flex-col gap-5 p-0">{ol}</ol></div>
      <div class="gf-card flex flex-[1_1_320px] flex-col overflow-hidden"><img class="h-[260px] w-full bg-subtle object-contain p-4" src="{esc(A["qp_certificate"])}" alt="ISO 13485:2016 certificate" loading="lazy">
        <div class="flex flex-col gap-2.5 px-7 pt-6 pb-7"><h3 class="gf-h3">ISO 13485:2016 certified</h3><p class="m-0 text-[15px] leading-[1.6]">{esc(cert_p)}</p><a class="gf-btn gf-btn--tertiary self-start" href="{esc(A["qp_certificate"])}" target="_blank" rel="noopener">Download the Certificate →</a></div></div>
    </div>
  </div>
</section>'''))
    oc = "".join(card(text(h), text(p)) for h, p in re.findall(r"<h3[^>]*>(.*?)</h3><p[^>]*>(.*?)</p>", obj))
    S.append(("objectives", f'''<section class="bg-subtle">
  <div class="gf-wrap py-16 lg:py-24">
    {head("Our objectives")}
    <div class="grid grid-cols-[repeat(auto-fit,minmax(min(260px,100%),1fr))] gap-6">{oc}</div>
  </div>
</section>'''))
    return tail(S)


# ---------------------------------------------------------------- FAQs
def faqs():
    t = canvas("AboutFAQs.dc.html")
    body = t[t.find("Ordering</h2>") - 200:t.find("Still have a question?")]
    groups = []
    for m in re.finditer(r"<h2[^>]*>(.*?)</h2>(.*?)(?=<h2|$)", body):
        qa = re.findall(r'<button[^>]*class="faq-q"[^>]*>(.*?)</button><sc-if[^>]*><div[^>]*>(.*?)</div></sc-if>', m.group(2))
        groups.append((text(m.group(1)), [(text(q), text(a)) for q, a in qa]))
    S = [("hero", "<!-- FAQs (canvas AboutFAQs; toggles: forms/faq.js). -->\n" + hero("FAQs", h1_parts(t), lede_of(t))), ("subnav", subnav("faqs"))]
    blocks = []
    for gi, (g, qa) in enumerate(groups):
        items = "".join(
            f'<div class="border-b border-line-1"><button class="faq-q" type="button" aria-expanded="{"true" if gi == 0 and i == 0 else "false"}" aria-controls="faq-ab-{gi}-{i}">{esc(q)}<span class="gf-faq-icon" aria-hidden="true">+</span></button>'
            f'<div class="gf-faq-a pr-12 pb-6 text-base leading-[1.7] text-fg-2" id="faq-ab-{gi}-{i}"{"" if gi == 0 and i == 0 else " hidden"}>{esc(a)}</div></div>' for i, (q, a) in enumerate(qa))
        blocks.append(f'<h2 class="m-0 {"mt-12 " if gi else ""}mb-4 text-[26px] font-bold leading-[1.25] text-fg-1">{esc(g)}</h2><div class="gf-faq border-t border-line-1">{items}</div>')
    S.append(("faqs", f'''<section class="bg-page">
  <div class="gf-wrap py-16 lg:py-24">
    <div class="flex flex-wrap items-start gap-x-16 gap-y-10">
      <div class="min-w-0 flex-[1_1_640px]">{"".join(blocks)}</div>
      <aside class="gf-card flex flex-[1_1_280px] flex-col gap-3 p-7 lg:sticky lg:top-40"><h3 class="gf-h3">Still have a question?</h3><p class="m-0 text-[15px] leading-[1.6]">Our engineers review every enquiry and respond within one business day.</p><a class="gf-btn gf-btn--primary self-start" href="/contact/">Email Us</a></aside>
    </div>
  </div>
</section>
<script data-gf-src="forms/faq.js"></script>'''))
    return tail(S)


# ---------------------------------------------------------------- Case studies
def case_cards():
    t = canvas("AboutCaseStudies.dc.html")
    A, _ = spec("case-studies")
    cards = re.findall(r'<a class="gf-card"[^>]*>.*?<h3[^>]*>(.*?)</h3><p[^>]*>(.*?)</p>', t)
    out = {}
    for i, (k, (pid, sector, url)) in enumerate(CASES.items()):
        title = text(cards[i][0])
        if k == "wisp":  # the canvas card runs its "Collaboration" label into the title
            title = title.replace("Collaboration ", "", 1)
        out[k] = {"title": title, "body": text(cards[i][1]), "sector": sector, "url": url, "img": A[f"cs_img_{i + 1}"]}
    return t, out


def cs_card(c, body=True):
    b = f'<p class="m-0 text-[15px] leading-[1.6]">{esc(c["body"])}</p>' if body else ""
    return (f'<a class="gf-card flex flex-col overflow-hidden text-fg-2" href="{esc(c["url"])}"><img class="h-[200px] w-full object-cover" src="{esc(c["img"])}" alt="" loading="lazy">'
            f'<div class="flex flex-1 flex-col gap-2.5 px-7 pt-6 pb-7"><span class="text-[13px] font-medium text-cta">{esc(c["sector"])}</span><h3 class="gf-h3">{esc(c["title"])}</h3>{b}<span class="mt-auto pt-2 font-medium text-cta">Read the Case Study →</span></div></a>')


SIMILAR = ("Have a similar challenge?", "Send us your drawing or a short description of the problem. Our engineers review every design and respond within one business day.",
           [("Send a Drawing", "/project-quote/", "gf-btn--primary"), ("View the Project Gallery", "/project-gallery/", "gf-btn--ghost-light")])


def cases():
    t, C = case_cards()
    S = [("hero", "<!-- Case Studies (canvas AboutCaseStudies). -->\n" + hero("Case Studies", h1_parts(t), lede_of(t))), ("subnav", subnav("cases"))]
    S.append(("cases", f'''<section class="bg-page">
  <div class="gf-wrap py-16 lg:py-24"><div class="grid grid-cols-[repeat(auto-fit,minmax(min(340px,100%),1fr))] gap-6">{"".join(cs_card(c) for c in C.values())}</div></div>
</section>'''))
    return tail(S, SIMILAR)


def cs_sections(html_in: str):
    """Live case study body -> [(label, html)]: a paragraph opening with <strong>Label</strong> starts a row."""
    h = re.split(r'<img[^>]*Mask-group|<h6', html_in)[0]
    h = h.replace("&nbsp;", " ").replace("\xa0", " ")
    figs = [u for u in re.findall(r'<img[^>]*src="([^"]+)"', h) if not re.search(r"-\d+x\d+\.|\.svg", u)]
    rows, cur = [], None
    for p in re.findall(r"<p[^>]*>(.*?)</p>", h, re.S):
        p = p.strip()
        if not text(p):
            continue
        m = re.match(r"<strong>(.*?)</strong>\s*:?\s*(.*)", p, re.S)
        if m and len(text(m.group(1))) < 40:
            label = text(m.group(1)).rstrip(":").strip()
            label = {"Conclusion": "Outcome"}.get(label, label)
            cur = [label, []]
            rows.append(cur)
            rest = m.group(2).strip().lstrip(":").strip()
            if text(rest):
                cur[1].append(rest)
        else:
            if cur is None:
                cur = ["Overview", []]
                rows.append(cur)
            cur[1].append(p)
    return rows, figs


def case(key):
    t_idx, C = case_cards()
    c = C[key]
    pid = CASES[key][0]
    live = DATA["cs"][str(pid)]
    S = []
    if key == "proto":
        t = canvas("AboutCaseStudy.dc.html")
        h1 = h1_parts(t)
        lede = lede_of(t)
        stats = [(text(a), text(b)) for a, b in re.findall(r'font-size: 44px[^"]*">(.*?)</div><div[^>]*>(.*?)</div>', t)]
        rows = [(text(l), "".join(f"<p>{esc(text(p))}</p>" for p in re.findall(r"<p[^>]*>(.*?)</p>", b)))
                for l, b in re.findall(r"<h2[^>]*>(Challenge|Solution|Outcome)</h2><div[^>]*>(.*?)</div>", t)]
        figs = [live["thumb"]]
    else:
        title = c["title"]
        first, _, rest = title.partition(": ") if ": " in title else (" ".join(title.split()[:-2]), "", " ".join(title.split()[-2:]))
        h1 = (first + (":" if ": " in title else ""), rest)
        lede = f'{c["sector"]} · {c["body"]}'
        stats = []
        r, figs = cs_sections(live["content"])
        rows = [(l, "".join(f"<p>{x}</p>" for x in b)) for l, b in r if b]
        if not figs and live["thumb"]:
            figs = [live["thumb"]]
    S.append(("hero", f"<!-- Case study: {esc(c['title'])} (canvas AboutCaseStudy layout{'; canvas copy' if key == 'proto' else '; live text'}). -->\n"
              + hero(c["title"] if len(c["title"]) < 40 else c["title"][:38].rsplit(" ", 1)[0] + "…", h1, lede,
                     [("Send a Drawing", "/project-quote/", "gf-btn--primary"), ("All Case Studies", "/about/case-studies/", "gf-btn--ghost-light")], parent=("About", "/about/"))
              .replace('<a class="strip-link" href="/about/">About</a>', '<a class="strip-link" href="/about/">About</a><span aria-hidden="true">/</span><a class="strip-link" href="/about/case-studies/">Case Studies</a>', 1)))
    if stats:
        S.append(("stats", stats_band(stats, "The project in numbers")))
    row_html = []
    for i, (label, body) in enumerate(rows):
        row_html.append(f'<div class="grid grid-cols-1 gap-x-12 gap-y-3 border-b border-line-1 py-10 first:pt-0 sm:grid-cols-[minmax(160px,240px)_minmax(0,1fr)]"><h2 class="m-0 text-[24px] font-bold leading-[1.3] text-fg-1">{esc(label)}</h2><div class="gf-prose max-w-[760px]">{body}</div></div>')
        if i == 1 and figs:
            row_html.append(f'<figure class="my-10 mx-0"><img class="max-h-[520px] w-full rounded-lg bg-subtle object-contain" src="{esc(figs[0])}" alt="" loading="lazy"></figure>')
    extra = "".join(f'<figure class="my-10 mx-0"><img class="max-h-[520px] w-full rounded-lg bg-subtle object-contain" src="{esc(u)}" alt="" loading="lazy"></figure>' for u in figs[1:])
    if len(rows) < 2 and figs:
        extra = f'<figure class="my-10 mx-0"><img class="max-h-[520px] w-full rounded-lg bg-subtle object-contain" src="{esc(figs[0])}" alt="" loading="lazy"></figure>' + extra
    S.append(("story", f'''<section class="bg-page">
  <div class="gf-wrap py-16 lg:py-24">{"".join(row_html)}{extra}</div>
</section>'''))
    more = [C[k] for k in C if k != key][:3] if key != "proto" else [C["semi"], C["strain"], C["micro"]]
    S.append(("more", f'''<section class="bg-subtle">
  <div class="gf-wrap py-16 lg:py-24">
    {head("More case studies", action='<a class="gf-btn gf-btn--tertiary" href="/about/case-studies/">All Case Studies →</a>')}
    <div class="grid grid-cols-[repeat(auto-fit,minmax(min(300px,100%),1fr))] gap-6">{"".join(cs_card(m, body=False) for m in more)}</div>
  </div>
</section>'''))
    return tail(S, SIMILAR)


# ---------------------------------------------------------------- News index
def news():
    t = canvas("AboutNews.dc.html")
    canvas_rows = {text(h).lower(): text(p) for h, p in re.findall(r'<span[^>]*font-size: 19px[^"]*">(.*?)</span><span[^>]*font-size: 15px[^"]*">(.*?)</span>', t)}
    S = [("hero", "<!-- News (canvas AboutNews); the list is every published news post (read 2026-12-06), 12 shown first. -->\n" + hero("News", h1_parts(t), lede_of(t))),
         ("subnav", subnav("news"))]
    rows = []
    for i, n in enumerate(DATA["news"]):
        summary = canvas_rows.get(n["title"].lower(), n["excerpt"])
        rows.append(f'<a class="grid grid-cols-1 items-baseline gap-x-8 gap-y-2 border-b border-line-1 py-7 text-fg-2 hover:no-underline md:grid-cols-[minmax(160px,200px)_minmax(0,1fr)_auto]" href="{esc(n["link"])}"{" hidden data-gf-more" if i >= 12 else ""}>'
                    f'<span class="text-sm text-fg-3">{esc(n["date"])}</span><span class="flex flex-col gap-1.5"><span class="text-[19px] font-bold leading-[1.35] text-fg-1">{esc(n["title"])}</span>'
                    f'<span class="text-[15px] leading-[1.6]">{esc(summary)}</span></span><span class="whitespace-nowrap font-medium text-cta">Read the Story →</span></a>')
    S.append(("list", f'''<section class="bg-page">
  <div class="gf-wrap py-16 lg:py-24">
    <div class="gf-reveal"><div class="border-t border-line-1">{"".join(rows)}</div>
    <button class="gf-btn gf-btn--secondary mt-10" type="button" data-gf-reveal>Older News →</button></div>
  </div>
</section>
<script data-gf-src="forms/reveal.js"></script>'''))
    return tail(S)


def main():
    sm.write("about", about())
    sm.write("ab-group", group())
    sm.write("ab-employment", employment())
    sm.write("ab-quality", quality())
    sm.write("ab-faqs", faqs())
    sm.write("ab-cases", cases())
    sm.write("ab-news", news())
    for k in CASES:
        sm.write(f"cs-{k}", case(k))


if __name__ == "__main__":
    main()
