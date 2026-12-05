#!/usr/bin/env python3
"""Build Gutenberg post_content for the blog post
"How laser micromachining speeds up prototype iteration".

Source: Design canvas https://claude.ai/artifact/T26Ha5qCSmU6Pita9UE194 (project/Main.dc.html,
version 1796110071-87c1). Copy is verbatim; the LOOK is the site's existing blog look:
the theme's Single template supplies the banner (Blog eyebrow, title, author | date, featured
image), so the body uses core blocks styled by the theme, plus the same patterns as recent posts
(12027: dot-separated keyword line, `geyser` columns/groups).

Image ids/urls are placeholders filled server-side after upload:
  __HERO_ID__ __HERO_URL__ __DIAG_ID__ __DIAG_URL__
"""
import json
import pathlib

HERE = pathlib.Path(__file__).parent

HERO_ALT = ("Laser micromachining workstation: a microscope objective focuses the beam onto a metal "
            "plate clamped on a precision stage, drilling rows of fine holes.")
DIAG_ALT = ("Flow diagram comparing one design revision. Photolithography or molding: edit CAD file, "
            "new mask, master or mold, make and inspect parts, test option A; the next revision repeats "
            "all four steps to test B. Laser micromachining: edit CAD file, no tooling step, make and "
            "inspect parts, test options A, B and C together; the next revision is three steps.")
CTA_URL = "https://www.potomac-laser.com/project-quote/#projectForm"  # user 2026-12-01: default-language page, not the canvas note's /en-uk/

GF = "https://www.goodfellow.com/usa"


def p(html, attrs=None):
    a = (" " + json.dumps(attrs)) if attrs else ""
    cls = ""
    if attrs and attrs.get("className"):
        cls = f' class="{attrs["className"]}"'
    return f"<!-- wp:paragraph{a} -->\n<p{cls}>{html}</p>\n<!-- /wp:paragraph -->"


def h(text, level):
    a = "" if level == 2 else " " + json.dumps({"level": level})
    return f'<!-- wp:heading{a} -->\n<h{level} class="wp-block-heading">{text}</h{level}>\n<!-- /wp:heading -->'


def img(id_tok, url_tok, alt, caption=None):
    cap = f'<figcaption class="wp-element-caption">{caption}</figcaption>' if caption else ""
    return (f'<!-- wp:image {{"id":{id_tok},"sizeSlug":"full","linkDestination":"none"}} -->\n'
            f'<figure class="wp-block-image size-full"><img src="{url_tok}" alt="{alt}" class="wp-image-{id_tok}"/>{cap}</figure>\n'
            f'<!-- /wp:image -->')


def card_column(label, title, text):
    # Padded geyser card; titles as bold paragraphs (the theme styles h4 as light uppercase).
    inner = "\n\n".join([
        '<!-- wp:paragraph {"style":{"typography":{"fontSize":"12px","letterSpacing":"0.12em"}}} -->\n'
        f'<p style="font-size:12px;letter-spacing:0.12em"><strong>{label.upper()}</strong></p>\n'
        '<!-- /wp:paragraph -->',
        '<!-- wp:paragraph {"style":{"typography":{"fontSize":"20px"}}} -->\n'
        f'<p style="font-size:20px"><strong>{title}</strong></p>\n'
        '<!-- /wp:paragraph -->',
        p(text),
    ])
    return ('<!-- wp:column {"backgroundColor":"geyser","style":{"spacing":{"padding":{"top":"24px","right":"24px","bottom":"24px","left":"24px"}}}} -->\n'
            '<div class="wp-block-column has-geyser-background-color has-background" '
            'style="padding-top:24px;padding-right:24px;padding-bottom:24px;padding-left:24px">' + inner + '</div>\n'
            '<!-- /wp:column -->')


blocks = [
    p("24 TO 48 H TURNAROUND&nbsp; ·&nbsp; NO MASKS OR MOLDS&nbsp; ·&nbsp; SEVERAL VARIANTS PER RUN"),
    # standfirst = post_excerpt and hero = featured image: the blog layout renders both above the body

    h("The cost of slow prototype iteration", 2),
    p("Most prototypes do not work perfectly the first time, whether they are molded, etched or laser "
      "micromachined. It might be a channel that's slightly too narrow, a hole that's a few microns left of "
      "where you need it to be, or a material that behaves differently than expected. This imperfect cycle "
      "is normal, and is why prototyping exists – what matters most is how quickly you can learn from "
      "each version and begin testing the next."),
    p("Prototype iteration speed often decides how fast a product reaches the market. This article looks at "
      "how laser micromachining cuts the wait between prototypes, and gets you to a working design in fewer "
      "rounds."),

    h("Why laser micromachining shortens the cycle", 2),
    p("Photolithography and molding are the usual alternatives for making micro-scale parts, and both rely "
      "on tooling, such as a mask, master or mold, to shape each part. Here's how a single design revision "
      "compares between those processes and laser micromachining."),
    img("__DIAG_ID__", "__DIAG_URL__", DIAG_ALT,
        "One design revision, not to scale. A, B and C are design options under test."),
    p("The difference is the tooling step. Laser micromachining doesn't need it, so an updated CAD file goes "
      "straight to the laser, and several options can be tested in one run."),

    h("1. There is no tooling to wait for", 3),
    p("In photolithography and molding, the geometry of a final piece is dictated by hardware: in masks, "
      "masters and molds. Each new iteration needs new hardware, which means redesigning and remaking or "
      "altering the tools. In laser micromachining, there is no such equivalent step."),
    p("A focused beam removes or modifies material to produce fine features and tight tolerances, with "
      "minimal mechanical stress or distortion. The beam follows a toolpath taken straight from your CAD "
      "file, and the laser source is matched to your material and features, from deep-UV excimer up through "
      "IR and CO2. Because nothing sits between the design and the part, there's no tooling step to repeat."),
    p("This removes one of the longest and most expensive steps from every iteration, and is why prototypes "
      "can turn around in as little as 24 to 48 hours."),

    h("2. You can test several variants at once", 3),
    p("Instead of building one version, testing it, and then building the next, you can machine several "
      "variants in the same run. A microfluidics team, for example, might order three channel widths on the "
      "same substrate and test them side by side. Testing variants in parallel can replace several "
      "sequential rounds with only one."),

    h("3. One process covers many features", 3),
    p("Cutting, drilling, ablating and surface patterning are all done by laser, so through-holes, blind "
      "features, outlines and fine patterns can be produced together. When a part needs more than laser "
      "work, CNC micromachining, micro 3D printing, hot embossing, and bonding and assembly are all in-house "
      "too, which cuts out handoffs between suppliers."),

    h("4. The prototype can be made in the production material", 3),
    p("Laser micromachining works across polymers, glass, ceramics, and metals, from "
      f'<a href="{GF}/material/alloys/stainless-steels">stainless steel</a>, '
      f'<a href="{GF}/material/metals/copper">copper</a> and '
      f'<a href="{GF}/material/alloys/nitinol-alloys">nitinol</a> to '
      f'<a href="{GF}/brands/kapton">Kapton</a>, '
      f'<a href="{GF}/material/polymers/peek-polyether-ether-ketone">PEEK</a>, '
      f'<a href="{GF}/material/polymers/pmma-polymethyl-methacrylate">PMMA</a> and '
      f'<a href="{GF}/borosilicate-glass-sheet-group">borosilicate glass</a>. '
      "You can supply your own material or choose from more than 170,000 products through Goodfellow. "
      "Because the prototype is made in the material you plan to use in production, any problems with the "
      "material show up in testing rather than after the design has been signed off."),

    h("When to use laser micromachining vs photolithography?", 2),
    p("With its rapid turnaround, laser micromachining is the better choice while a design is still changing: "
      "prototypes, small batches, and anything you expect to revise. At these quantities it is also usually "
      "the more cost-effective option, as you do not have to pay for a mask or mold that must be remade or "
      "edited with every design change. Photolithography and molding come into their own at high volumes, "
      "once the design is fixed and the cost of tooling is spread across thousands of parts."),
    '<!-- wp:columns -->\n<div class="wp-block-columns">'
    + card_column("Design still changing", "Laser micromachining",
                  "Suited to early and evolving designs, where each revision goes straight from CAD to part.")
    + "\n\n"
    + card_column("Design fixed", "Photolithography and molding",
                  "Suited to mature designs at scale, where one set of tooling serves a long production run.")
    + "</div>\n<!-- /wp:columns -->",

    h("Working with Goodfellow Microfabrication", 2),
    p("Goodfellow Microfabrication has provided laser micromachining for prototypes and production runs "
      "since 1982, across a wide range of materials. As part of the Goodfellow Group, we can also help "
      "source the material your prototype needs, so it can be made in the material you plan to use in "
      "production."),

    '<!-- wp:group {"backgroundColor":"geyser","layout":{"type":"constrained"}} -->\n'
    '<div class="wp-block-group has-geyser-background-color has-background">'
    + p("<strong>GET STARTED</strong>") + "\n\n"
    + h("Upload your drawing or CAD file", 3) + "\n\n"
    + p("Our engineers will review it for manufacturability and respond within 24 hours.") + "\n\n"
    + '<!-- wp:buttons -->\n<div class="wp-block-buttons">'
      '<!-- wp:button {"textColor":"white","style":{"elements":{"link":{"color":{"text":"var:preset|color|white"}}},"typography":{"textDecoration":"none"}}} -->\n'
      f'<div class="wp-block-button"><a class="wp-block-button__link has-white-color has-text-color has-link-color wp-element-button" href="{CTA_URL}" style="text-decoration:none">Upload your drawing</a></div>\n'
      '<!-- /wp:button --></div>\n<!-- /wp:buttons -->'
    + '</div>\n<!-- /wp:group -->',
]

content = "\n\n".join(blocks)
(HERE / "post_content.html").write_text(content)

meta = {
    "post_type": "blog",
    "post_title": "How Laser Micromachining Speeds Up Prototype Iteration",
    "post_name": "laser-micromachining-prototype-iteration",
    # The blog layout prints the excerpt under the title, like the canvas's standfirst.
    "post_excerpt": ("A lot of the time between prototype iterations is spent waiting, not making. "
                     "Here's where that time goes, and how laser micromachining can help you get it back."),
    "author_login": "elizabeth.chopak@goodfellow.com",
    "post_date": None,  # user 2026-12-01: publish date = the day it goes live (canvas said Nov 27)
    "blog_category": ["Articles"],
    "blog_tag_candidates": ["Laser Micromachining", "Prototyping", "Rapid Prototyping", "Microfabrication",
                            "Microfluidics", "Photolithography", "Prototype Iteration"],
    "aioseo_title": "How Laser Micromachining Speeds Up Prototype Iteration | Goodfellow Microfabrication",
    "aioseo_description": ("Laser micromachining needs no masks or molds, so prototype revisions turn around "
                           "in 24–48 hours and several design variants can be tested in one run."),
    "aioseo_keyphrase": "laser micromachining prototyping",
    "hero_alt": HERO_ALT,
    "diag_alt": DIAG_ALT,
}
(HERE / "post_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2))
print(len(content), "bytes of post_content")
