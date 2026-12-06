#!/usr/bin/env python3
"""Generate the DS 2027 project gallery as section files.

  python3 framework/gf2027/pages/gen_gallery.py   # writes pages/gallery/

Canvas page: Artboard-ukay (Project gallery). Copy and stats are the canvas copy; the 54 projects
(photo, category, title) come from the gallery spec (specs/pl-auto-project-gallery), which the
canvas draws as placeholders. Filter chips by category with counts, 18 cards shown first and
"Load More Projects" for the rest (forms/gallery.js). Each card links to the quote form, as drawn.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gen_services as gs  # noqa: E402
import gen_svcmat as sm  # noqa: E402

REPO, esc, text, rel = gs.REPO, gs.esc, gs.text, gs.rel
PAGE = 18


def projects():
    s = yaml.safe_load((REPO / "specs/pl-auto-project-gallery/spec.yaml").read_text())
    A = {k: rel(v["url"]) for k, v in s["assets"].items()}
    tok = next(x["tokens"] for x in s["sections"] if x["pattern"] == "gallery-grid-filter-lightbox")
    out, i = [], 1
    while f"image_{i}" in tok:
        out.append({"img": A[tok[f"image_{i}"]["asset"]], "cat": text(tok[f"heading_{2 * i + 2}"]), "title": text(tok[f"heading_{2 * i + 3}"])})
        i += 1
    return out


def gallery():
    t = sm.canvas("Artboard-ukay.dc.html")
    lede = text(re.search(r"</h1><p[^>]*>(.*?)</p>", t).group(1))
    stats = [(text(a), text(b)) for a, b in re.findall(r'font-size: 44px[^"]*">(.*?)</div><div[^>]*>(.*?)</div>', t)]
    end = sm.section_after(t, "See something close to your part?")
    end_p = text(re.search(r"</h2><p[^>]*>(.*?)</p>", end).group(1))
    P = projects()
    cats = sorted({p["cat"] for p in P})
    stats = [(str(len(P)) if b == "Projects" else a, b) for a, b in stats]
    chips = f'<button class="chip" type="button" aria-pressed="true" data-filter="all">All <span class="opacity-70">{len(P)}</span></button>' + "".join(
        f'<button class="chip" type="button" aria-pressed="false" data-filter="{esc(c)}">{esc(c)} <span class="opacity-70">{sum(p["cat"] == c for p in P)}</span></button>' for c in cats)
    cards = "".join(
        f'<a class="gf-card flex flex-col overflow-hidden text-fg-2" href="/project-quote/" data-team="{esc(p["cat"])}"{" hidden" if i >= PAGE else ""}>'
        f'<img class="aspect-[4/3] w-full object-cover" src="{esc(p["img"])}" alt="{esc(p["title"])}" loading="lazy">'
        f'<span class="flex flex-1 flex-col gap-2 px-6 pt-5 pb-6"><span class="text-[13px] font-medium text-cta">{esc(p["cat"])}</span>'
        f'<span class="text-[18px] font-bold leading-[1.35] text-fg-1">{esc(p["title"])}</span>'
        f'<span class="mt-auto pt-2 text-[15px] font-medium text-cta">Request a Quote for This Part →</span></span></a>' for i, p in enumerate(P))
    S = [("hero", "<!-- Project gallery (canvas Artboard-ukay); projects from specs/pl-auto-project-gallery. -->\n"
          + sm.hero([("Gallery", "")], ("Selected work", "from the microfabrication floor"), lede,
                    [("Upload CAD", "/project-quote/", "gf-btn--primary"), ("Request a Quote", "/project-quote/", "gf-btn--ghost-light")])),
         ("stats", sm.stats_band(stats, "The gallery at a glance")),
         ("gallery", f'''<!-- Filter + load more: forms/gallery.js. -->
<section class="bg-page">
  <div class="gf-wrap py-16 lg:py-24">
    <div class="gf-gallery flex flex-col gap-8" data-page="{PAGE}">
      <div class="flex flex-wrap gap-2" role="group" aria-label="Filter projects">{chips}</div>
      <div class="grid grid-cols-[repeat(auto-fill,minmax(min(300px,100%),1fr))] gap-6">{cards}</div>
      <div class="flex flex-col items-center gap-4"><span class="text-sm text-fg-3" data-gf-count aria-live="polite">Showing {min(PAGE, len(P))} of {len(P)} projects</span>
      <button class="gf-btn gf-btn--secondary" type="button" data-gf-more>Load More Projects</button></div>
    </div>
  </div>
</section>
<script data-gf-src="forms/gallery.js"></script>'''),
         ("newsletter", sm.newsletter()),
         ("cta", sm.cta("See something close to your part?", end_p, [("Upload CAD", "/project-quote/", "gf-btn--primary"), ("Request a Quote", "/project-quote/", "gf-btn--ghost-light")]))]
    return S


if __name__ == "__main__":
    sm.write("gallery", gallery())
