# Goodfellow DS 2027 framework (Tailwind v4 via WindPress)

The base styling layer that replaces the site's current front-end styling. It is built
from **Goodfellow Design System 2027** and the **Goodfellow Microfabrication website**
Design canvas, and compiled on the site by WindPress (Tailwind v4, CSS-first).

| File | What it is | Edited by |
| --- | --- | --- |
| `source/tokens.json` | The design system's token file, copied verbatim (DS v1.8) | Re-copy from the DS on a DS update |
| `source/canvas-shared.css` | The style rules shared by the canvas artboards, as exported | Re-extract on a canvas update |
| `theme.css` | `@theme`: DS colours, fonts, type styles, radii, shadows → Tailwind utilities | **Generated**: `tools/build_framework.py` |
| `base.css` | Self-hosted Poppins, element defaults, prose links, focus ring | Hand |
| `components.css` | The canvas's shared layer (`gf-btn`, `gf-card`, `gf-grid`, `gfh-*` header, `ab-sub`, `faq-q`, `chip`, `foot-link`) on DS tokens | Hand |
| `vendor.css` | Plugin overrides (Weglot language switcher; Elementor containers for the footer reveal). **Unlayered on purpose**: plugin CSS is unlayered and beats any layer. Imported last in `main.css` | Hand |
| `header-footer/` | Theme Builder header/footer sources: markup, `build_hf.py`, generated Elementor JSON. Footer = `.gff-news` (newsletter, only where a page has none) + `.gff-body` (main footer, then Trusted by); the reveal and newsletter rules are in `vendor.css` | Hand + generated |
| `pages/` | Home, Contact, Project Quote, Thank You sections + form scripts; `build_pages.py` assembles Elementor JSON (newsletter section always last; added where a page has none) | Hand + generated |
| `pages/gen_services.py`, `pages/gen_svcmat.py` | Generate the services index, 5 service pages, materials hub and 8 material pages (`pages/services/`, `svc-*/`, `materials/`, `mat-*/`) from the Design canvas plus `specs/pl-auto-*/spec.yaml`; run them, then `build_pages.py` | Generated |
| `pages/gen_gallery.py`, `pages/forms/gallery.js` | Generate the project gallery (`pages/gallery/`) from the Design canvas and the gallery spec; category filter + Load More | Generated / Hand |
| `pages/gen_about.py`, `pages/_data/about.json` | Generate the About section (`pages/about/`, `ab-*/`, `cs-*/`) from the Design canvas; the JSON is the live news list, job openings and case study text read 2026-12-06 | Generated |
| `pages/forms/faq.js`, `pages/forms/tabs.js`, `pages/forms/filter.js`, `pages/forms/reveal.js` | FAQ (one answer open at a time), material tabs (click + arrow keys), job filter chips, Older News reveal | Hand |
| `blog/` | `gf-blog.php` (the code of Code Snippet 20: blog index + article template) and `gf-newsletter.js` (built from `pages/forms/`) | Hand + generated |
| `build_cache.py` | Compiles WindPress's cached front-end CSS (see below) | Hand |
| `fonts/` | Poppins 300/400/500/700 woff2 from the DS | DS |
| `probe.html` | One-widget test page exercising every layer | Hand |

## Utility names

Tailwind's default palette, radii and shadows are reset: only DS values exist.

- **Colour:** semantic first: `text-fg-1`…`fg-4`, `bg-page`, `bg-subtle`, `bg-sunken`,
  `bg-brand`, `bg-brand-soft`, `bg-dark`, `bg-cta` / `hover:bg-cta-hover`, `text-on-brand`,
  `border-line-1`, `border-line-2`, `border-line-strong`, `text-link`, `bg-accent`. Raw
  ramps keep DS names: `ink-0`…`ink-1000`, `brand-*`, `gf-navy-*`, `logo-*`, status
  colours. Retired aliases (teal, sky, `gf-blue*`, `gf-red*`) exist only as variables.
- **Type:** `text-display-1`, `text-display-2`, `text-h1`…`text-h4`, `text-body-lg`,
  `text-body`, `text-body-sm`, `text-stat-num`, `text-stat-label`, `text-caption`; each
  sets size, line height, tracking and weight. `font-sans`, `font-display`, `font-mono`.
- **Spacing:** Tailwind's own 4px unit equals the DS ramp (`sp-6` = 24px = `p-6`).
- **Radius:** `rounded-sm` 4px, `rounded-md` 8px, `rounded-lg` 16px, `rounded-pill`.
- **Shadow:** `shadow-1` resting, `shadow-2` hover, `shadow-3` modal, `shadow-focus`.
- **Width:** `max-w-narrow` 880px, `max-w-content` 1200px, `max-w-wide` 1440px; `.gf-wrap`
  is the canvas container (1440px, 32px gutters, 24px on phones).
- DS variable names (`--fg-1`, `--cta`, `--sp-4`, `--r-md`) are also defined, so markup
  copied from the design system resolves.

## Applying it to staging (runbook)

Staging line only, under SKILL.md **STAGING MODE**, from a session in the staging
worktree (the only checkout whose `.mcp.json` reaches wptest). Record everything in
`built/run-<timestamp>.manifest.json` as it happens.

1. **Right site.** `tools/site_target.py` → `staging`; read `home_url()` through the
   staging server; `tools/site_target.py --home <url>` exits 0.
2. **Backup.** SKILL.md §0 database backup, verified.
3. **Snapshot WindPress.** Confirm WindPress is active and record its version. Read every
   volume entry (`\WindPress\WindPress\Core\Volume::get_entries()`) and save the full set
   to `built/run-<ts>.rollback-windpress.json` BEFORE any write. This is the rollback.
4. **Fonts.** Upload `fonts/*.woff2` to `wp-content/uploads/gf2027/fonts/` (create-upload-link)
   and confirm each URL returns 200 with a font content type.
5. **Entries.** Add `gf2027/theme.css`, `gf2027/base.css` and `gf2027/components.css` with
   these files' exact contents. Rewrite `main.css` to import Tailwind in full (preflight
   ON) followed by the three entries, and drop the `brand.css` import. Leave `brand.css`
   and `wizard.css` themselves untouched. Show the old and new `main.css` in the manifest.
6. **Caches.** Clear WindPress's compiled cache, `\Elementor\Plugin::$instance->files_manager->clear_cache()`,
   `rocket_clean_domain()`.
7. **Probe page.** Create one DRAFT page, `pl-auto-framework-probe`, holding `probe.html`
   in a single HTML widget (SKILL.md §4 invalidation after the write).
8. **Verify in the user's Chrome** (wptest, logged in): the probe page's four blocks
   render; `getComputedStyle(document.body).fontFamily` starts with Poppins and the font
   files load; `.gf-btn--primary` is `rgb(23, 96, 172)`. Then screenshot the homepage
   and one service page: the old styling is expected to break (preflight on, old tokens
   gone); list what broke for the rebuild.

### Follow-up run (approved 2026-12-05)

9. **siteurl.** Record the current `siteurl`, set it to `home` (`https://wptest.potomac-laser.com`),
   read it back. Fixes the wp-admin reauth loop and draft previews.
10. **Unload the old styling.** Find the theme stylesheet's handle on a front-end page, then add
    ONE active Code Snippet, `gf2027 staging: unload theme + global styles` (front-end scope,
    host-guarded to wptest), dequeuing that handle and `global-styles`. Clear WP Rocket and
    Elementor caches; re-run the probe checks: buttons, h1, links and the FAQ toggle must now
    resolve to DS values.

Volume entries live flat in the WindPress root (`gf2027-theme.css` etc.): wptest runs on a
Windows host, where subfolder entries come back as `gf2027\x.css` and `./gf2027/x.css`
imports fail, breaking the whole compile.

**Rollback:** disable the snippet and restore the old `siteurl` from the manifest; restore the entries from `rollback-windpress.json` with `Volume::save_entries`,
clear the same caches, trash the probe page. The fonts can stay.

## Rebuilding the WindPress cache

WindPress runs in **`cached` mode** on staging (`windpress_options` → `performance.mode`):
visitors get one prebuilt `uploads/windpress/cache/tailwind.css` in `<head>`, no in-browser
compiler. (In the default hybrid mode, with no cache file, every visitor's browser compiled the
CSS after first paint, so pages showed unstyled for a moment.) The Elementor editor still uses
the live compiler. **Rebuild after any volume-entry change or any new Tailwind class in content:**

1. Entries: `novamira --site <profile> --json run windpress/get-volume-entries > entries.json`.
2. Content: with `novamira/execute-php`, write every published post's `post_content`, the
   `_elementor_data` of published posts and the `_menu_item_classes` to a temporary file under
   `uploads/gf2027/`, download it, then **delete it** (it is publicly readable while it exists).
3. `python3 framework/gf2027/build_cache.py entries.json content.txt <out>`; deterministic, and
   check that every class in `pages/` and `header-footer/` is present.
4. Upload `<out>/tailwind.css` to `wp-content/uploads/windpress/cache/tailwind.css`
   (create-upload-link, `overwrite: true`), compare bytes, then clear WP Rocket **including its
   minified assets** (`rocket_clean_minify('css')` then `rocket_clean_domain()`): pages link a
   minified copy under `wp-content/cache/min/`, and "clear website cache" alone keeps serving the
   old copy; if `wp-content/cache/min/1/wp-content/uploads/windpress/` survives that, delete it
   (novamira/delete-file): Rocket rebuilds it from the current file.

Rollback: delete the file and the `windpress_options` row (hybrid mode, in-browser compiler).

## Design vs design system

`tokens.json` is the source of truth; where the canvas and the DS disagree the canvas
wins on look (it is the approved design), and the gap goes back to the DS owner rather
than being fixed here.

- **Accent orange.** Every artboard's `accent` defaults to `#F5821F` (footer rule, 404
  digits, About sub-nav underline). The DS has no such colour (nearest `logo-orange`
  `#F08423`, chips and data only). Kept as `accent` in `build_framework.py` `CANVAS_EXTRAS`.
- **Prose links.** The canvas colours links CTA blue `#1760AC` (hover `#155E92`); the DS
  `fg-link` is navy `#1D4159`. Base layer follows the canvas, on classless anchors only
  (the canvas's blanket `a{}` rule would recolour buttons, which the DS warns against).
- **Dark hero.** The canvas `gf-grid` is a flat `#0B1A2C`; the DS's dark-surface law calls
  for the 80px keyline grid on heroes.
- **DS README vs tokens.json:** default radius 6px vs 8px; image radius 10px vs 16px; CTA
  `#1A71AB` (changelog 1.1) vs `#1760AC`; `bg-brand-soft` `#F2F8FC` vs `#F0F4F8`; README still
  asks for a red utility strip (the canvas uses navy) and loads Lucide from `unpkg@latest`.
- **JetBrains Mono** is named by the DS but not shipped; mono falls back to the system stack.
- **Form state colours.** The quote/contact artboards use four colours with no DS token (completed-step border `#9FD8B6`, success pill `#E7F5EC` / `#1F7A45`, field error `#B42318`); kept as `CANVAS_EXTRAS` in `build_framework.py`.
