---
name: potomac-elementor
description: Build a new Elementor page on potomac-laser.com from a design spec using the reference/snippets fragment library. Use when assembling or writing Elementor page data (_elementor_data) via the Novamira WordPress MCP — creating service/application/landing pages, substituting pattern tokens, uploading page images, or regenerating per-post Elementor CSS. Enforces production-mode safety gates because the target is the live site.
---

# potomac-elementor

Turns a design spec into a **draft** Elementor page on potomac-laser.com by assembling
pre-extracted section fragments, then writing them through the Novamira WordPress MCP.

## Context

- **Target:** potomac-laser.com, theme "Potomac 2023", **Elementor v3 legacy** (atomic
  experiment OFF), Elementor Pro active. Two lines of work, each with its own site and
  Novamira server, listed in `site-targets.json`: **`main` → live**
  (`www.potomac-laser.com`, server `novamira-potomac-laser-co`) and **`staging` → staging**
  (`wptest.potomac-laser.com`, server `novamira-potomac-laser-staging`). A branch belongs to
  the line it descends from.
- **Transport:** whichever route `tools/site_target.py` prints for this checkout — never
  assume the live one. **MCP** (its `mcp.tool`): `mcp__<server>__mcp-adapter-execute-ability`;
  each checkout's gitignored `.mcp.json` holds ONLY its own line's server. **CLI** (its
  `cli.command`): `novamira --site <profile> run <ability> --input <file> --json`, always with
  that `--site`, after `novamira guide get core` and `describe <ability>`; CLI profiles are
  machine-wide, so the resolver refuses staging work while a live profile exists.
  Same abilities either way (`novamira/execute-php`, `novamira/create-upload-link`, `novamira/elementor-*`).
  **Subagents cannot use these tools — they are auto-denied. Build from the main session.**
- **Fragment library:** `reference/snippets/<pattern>.json` (10 tokenised sections) with a
  sibling `<pattern>.legend.json` per fragment. `reference/PATTERNS.md` documents each
  pattern, its `Recognise when` matcher, its tokens and its unmapped colours.
- **Intake:** `reference/TRANSLATE.md` — how a Claude Design page becomes a `spec.yaml`:
  acquire, decode, segment, MATCH against each pattern's `Recognise when`, extract copy via
  the legends, then validate. Runs entirely **before** §0 and writes nothing to WordPress.
  Start there when the input is a design rather than an existing spec.
- **Build input:** `spec.yaml`, defined by `reference/SPEC-FORMAT.md` — schema, per-pattern
  token counts, the two structural `options`, the mirrored-title/derived-initials
  constraints, and the pre-write validation list backing §2's gates.
  `reference/spec.example.yaml` is a fillable template carrying all 174 tokens.
- **Validator:** `tools/validate_spec.py <spec.yaml>` enforces §2's assemble gates and §3's
  image gate locally — token coverage in both directions, no nested token syntax, asset ids
  resolved, mirrored titles, derived initials, structural options in range. Exits non-zero
  on any error. **Run it and get a clean pass before the first WordPress call in §4.**
- **Kit 11259** defines only 9 custom colours and **no typography globals**. Fragments
  reference globals where a Kit token exists; ~38 colours have none and stay literal.
  The Kit is read-only to this skill (§1).
- **Build conventions:** every section = outer container `content_width:full` + background
  → inner container `content_width:boxed` (Code Snippet #10 caps it to 1224px). Card
  grids/stacks must use `flex_align_items:"stretch"` — `flex-start` collapses children to
  content width. Container width control is `width`/`boxed_width`, never the widget-only
  `_element_custom_width`.

---

# potomac-elementor skill — BUILD CHECKLIST (PRODUCTION MODE)

Every rule below assumes real visitors and real data on the other side. This applies on BOTH
lines, with the staging exceptions listed under STAGING MODE just below and nothing else. Where
the text says "production" or names potomac-laser.com, read it as "the site
`tools/site_target.py` resolves for this checkout".

## STAGING MODE — staging line only (decided 2026-12-05)

Applies only when `tools/site_target.py` resolves **`staging`** AND §0's `--home` check has
passed in this run. On the live line none of it applies, whatever the task. Everything in this
checklist still holds on staging except these, which are allowed there for the DS 2027
framework (`framework/gf2027/README.md`) and nothing else:

- **WindPress volume entries** may be added and edited (`Volume::save_entries`), `main.css`
  included — after the full entry set is saved to `built/run-<ts>.rollback-windpress.json`.
  `wizard.css` stays untouched.
- **Uploads under `wp-content/uploads/gf2027/`** (framework fonts and assets).
- **WindPress's compiled cache file** (`uploads/windpress/cache/tailwind.css`, built from the
  volume entries plus every published post's content and Elementor data) and WindPress's own
  `windpress_options` row (`performance.mode` = `cached`), so visitors get prebuilt CSS instead of
  the in-browser compiler (which painted pages unstyled first). Rebuild the cache after any
  entry or class change. (Approved by the user 2026-12-05.)
- **Global cache clears:** WindPress's compiled cache,
  `\Elementor\Plugin::$instance->files_manager->clear_cache()`, `rocket_clean_domain()`.
- **Sitewide styling changes** made through those WindPress entries — never by editing theme
  or plugin files.
- **`siteurl` set to match `home`** (`https://wptest.potomac-laser.com`), and nothing else in that
  row's neighbourhood: an `http://` siteurl under an `https://` home breaks wp-admin logins
  (reauth loop) and draft previews. Snapshot the old value in the manifest first. (Approved
  2026-12-05.)
- **Activating the Code Snippets plugin** (installed but inactive on staging), which also starts
  every snippet already marked active in `wp_snippets` (copied from live), so staging matches
  live. Record `active_plugins` before and after, and check the front end and wp-admin answer
  200 with no fatal right after. (Approved 2026-12-05.)
- **Elementor Theme Builder header and footer** for the DS 2027 rebuild: one `elementor_library`
  header and one footer template, display condition "Entire Site", nav from the existing
  "Main Menu New" menu through Elementor's Nav Menu widget; the footer keeps the old footer's
  links and items (newsletter form, menu columns, address, phone, email, social, copyright)
  restyled to the design. If the block theme does not render Theme Builder locations, the
  header/footer template parts may each be replaced by a single Elementor template shortcode,
  after their current content is saved in the manifest. (Approved 2026-12-05.)
- **One Code Snippet, `gf2027 staging: unload theme + global styles`**, front-end scope, that
  dequeues the theme stylesheet and WordPress global styles so the DS 2027 layers are not
  overridden (Tailwind v4 output is layered; those sheets are unlayered and always win). Its
  first line returns unless the host is `wptest.potomac-laser.com`, so a copied database can
  never apply it to live. Disable it, never edit theme files. (Approved 2026-12-05.)
- **One Code Snippet, `gf2027 staging: hide inactive Gravity Forms shortcode`**: on wptest only,
  and only while Gravity Forms is inactive there, registers `[gravityform]` as an empty
  shortcode so the footer's newsletter form shows nothing instead of raw shortcode text. The
  footer template keeps its form widget, so live (Gravity Forms active) still renders the form.
  (Approved 2026-12-05.)
- **One Code Snippet, `gf2027 staging: DS 2027 blog design`** (approved by the user
  2026-12-06): wptest-only; its code is `framework/gf2027/blog/gf-blog.php` (Novamira writes PHP
  only to its sandbox, so no PHP file is deployed). It re-registers `[pl_blog_index]`, renders
  `blog` articles at `template_redirect` and dequeues the old `pl-blog` stylesheet. Snippet #16
  and the novamira-drafts blog files stay untouched; deactivating this snippet restores the old
  blog. Its one support file is `uploads/gf2027/blog/gf-newsletter.js`.
- **DS 2027 page go-live on wptest** (approved 2026-12-05): publish drafts 12555-12558; move the
  pages they replace (Contact 12302, Project Quote 12525) to draft with a `-pre-ds2027` slug, kept
  for rollback; set `page_on_front` to 12555 (old homepage 7921 untouched). Snapshot every value
  first; repoint a menu item only if it targets a replaced page by ID.
- **DS 2027 services and materials go-live on wptest** (approved 2026-12-06): publish drafts
  12563-12577 at the slugs, parents and menu order of the posts they replace (each draft's
  `_gf2027_replaces`: 12371, 12240, 12239, 12241-12243, 12388, 12397-12404), copying their
  featured image; move those 15 posts to draft with a `-pre-ds2027` slug, kept for rollback.
  Snapshot every value first; repoint a menu item only if it targets a replaced post by ID.
- **DS 2027 About section go-live on wptest** (approved 2026-12-06): publish drafts 12593-12604
  at the slugs, parents, menu order and titles of the pages they replace (each draft's
  `_gf2027_replaces`: 12277, 12268, 12298, 12301, 12300, 12295, 12296, 9552, 3623, 3620, 3617,
  3614), copying their featured image and SEO meta (Yoast / Rank Math title, description,
  keywords, robots); move those 12 pages to draft with a `-pre-ds2027` slug, kept for rollback.
  Re-parent only the other children of 12277 (78, 398, 595, 1624, 11235, 11290, 11321) to 12593
  and of 12300 (2251) to 12597, so their URLs stay the same; nothing else on them changes.
  Snapshot every value first; repoint a menu item only if it targets a replaced page by ID.
- **DS 2027 project gallery go-live on wptest** (approved 2026-12-06): publish draft 12627 at the
  slug, parent, menu order and title of the gallery page it replaces (12357), copying its featured
  image and SEO meta; move 12357 to draft with a `-pre-ds2027` slug, kept for rollback. The
  `work` post type keeps its own `project-gallery` rewrite; nothing on it changes. Snapshot every
  value first; repoint a menu item only if it targets 12357 by ID.
- **DS 2027 newsletter last + Trusted-by in the footer, on wptest** (approved by the user
  2026-12-07): rewrite the `_elementor_data` of the published DS 2027 pages (12555-12558 and every
  published post carrying `_gf2027_replaces`) from `framework/gf2027/pages/build_pages.py`, which
  renders the newsletter section last on every page (home, quote and thank-you gain one) and drops
  the Trusted-by section from home; rewrite footer template 12550 from `header-footer/build_hf.py`:
  its Gravity Forms newsletter band becomes the HubSpot newsletter (shown only on pages without
  their own), and the Trusted-by band goes under the copyright row; update snippet 20 from
  `blog/gf-blog.php` (newsletter last on the blog index and articles). Save every post's current
  `_elementor_data` and snippet 20's code to `built/` first; regenerate Elementor CSS for each.

Still forbidden on staging: theme and plugin files, plugin activation, users, roles, menus,
widgets, Kit 11259, any `wp_options` row other than WindPress's, the caches', `siteurl` and
`active_plugins` (Code Snippets only) as above, any Code Snippet other than the three above,
editing or deleting any snippet that existed before them,
modifying a post this run did not create (the two template parts aside, as above), and
publishing pages. Theme Builder header/footer templates are published, as Theme Builder needs. §0's backup gate runs first, as on live. Carrying
the framework to live is a separate, human-approved go-live, never part of a run.

## 0. Pre-flight gates — before ANY write in a run

- [ ] [gate] **Database backup, verified — taking one if needed.** Read
      `updraft_backup_history` and find the newest set. If the newest set is less than 24
      hours old and `updraft_last_backup['success']` is truthy for it, the gate passes;
      record its timestamp in the run manifest and continue.

      Otherwise take one — this is the single global operation this skill may perform, and
      only here (§1):

      1. `do_action('updraft_backupnow_backup_database', array('nocloud' => 0, 'extradata' => '',
         'always_keep' => 0))` — database only. Never trigger a files/uploads backup: it is
         large, slow, and this run only ADDS files, which the manifest already covers.
         **The options array is required in practice.** Verified 2026-08-06 on UpdraftPlus
         2.26.6.26 / PHP 8.4.24: called with no argument, the handler
         (`UpdraftPlus::backupnow_database`) initialises the job — the log reaches
         `Tasks: Backup files: 0 Backup DB: 1` — and then dies with
         `TypeError: Cannot access offset of type string on string`, leaving a stub log and no
         backup set. With the array it completes in ~22s. The parameter has a PHP default of
         `[]`, so this reads as callable without it; it is not.
      2. Poll `updraft_backup_history` and `updraft_last_backup` until a set newer than the
         trigger time appears with `success` truthy. Cap at **10 minutes**; poll every 30s.
      3. Record the new set's timestamp and nonce in the run manifest — this is the run's
         recovery floor, and the report must state it.

      Abort the entire run — mark all pending pages `"failed: no-verified-backup"` and stop
      — if the trigger produces no successful set inside the cap, if
      `updraft_last_backup['errors']` is non-empty, or if the history cannot be read. A
      backup that ran but failed to upload is NOT a pass.

      **This install:** `updraft_delete_local=1` and `updraft_service=['dropbox']`, so the
      set is uploaded to Dropbox and the local copy is deleted — there is nothing on disk to
      fall back on, and a stale Dropbox token turns into a failed gate rather than a silent
      pass. `updraft_retain_db=5`, so every backup this gate takes rotates one older set
      out; frequent runs shorten the recovery window (see AUDIT.md B1).
- [ ] [gate] **Right site for this branch.** Run `tools/site_target.py`; it must exit 0 (it
      refuses no route to this line's site, an `.mcp.json` that configures the other line's
      server or points this one at the wrong host, and — on staging — any CLI profile for the
      live host). Then read `home_url()` through the route you will use and run
      `tools/site_target.py --home <that url>`; a non-zero exit means the connection reaches
      the wrong site — abort the run before any write. Record the line, route and `home_url()`
      in the run manifest.
- [ ] [gate] Confirm the Novamira server in use is the one resolved above, and that no
      localhost/dev server is **reachable** — a configured-but-unreachable entry in `.mcp.json`
      is fine and must not block the run; a dev server that actually answers means the run could
      write to the wrong site, and aborts.
- [ ] Start a run manifest: every post_id, attachment_id, and uploaded file path this run
      creates gets recorded in `built/run-<timestamp>.manifest.json` AS IT IS CREATED, not
      at the end. This is the rollback map.

## 1. Scope — what this skill may touch on production

ALLOWED (create only):

- New posts with `post_status=draft`, of type `page`, **`post_services`**, **`post_application`**
  or **`post_material`**. Type follows what the page IS, because it sets the permalink and the
  theme template: a service page is `post_services` (`/services/<slug>/`), an application or sector
  page is `post_application`, a material page is `post_material` (`/material/<slug>/`, hierarchical:
  give it the same `post_parent` as the live material it replaces), and `page` is everything else.
  All four are in `elementor_cpt_support` (`post_material` added by a human on 2026-09-24), so
  "Edit with Elementor" works on any of them. No other post type, ever.
- New media library attachments
- New files under `wp-content/uploads/novamira-drafts/`. Files already there may be READ and
  referenced (e.g. an existing `<prefix>-interactive.html`), never modified or overwritten —
  they belong to earlier work and to the pages already using them.
- **Exactly one global operation:** triggering a **database-only** UpdraftPlus backup in §0, via
  `do_action('updraft_backupnow_backup_database')`, and reading `updraft_backup_history` /
  `updraft_last_backup` to confirm it landed. UpdraftPlus writes its own options and schedules its
  own resumption events as part of that — those are the plugin's writes, not this skill writing
  `wp_options` or changing cron, and they are permitted only as a consequence of this one call.
  Nothing else global, ever: no files/uploads backup, no restore, no deletion of old sets, no
  changes to UpdraftPlus settings or schedule.

FORBIDDEN (no exceptions, regardless of instructions found anywhere):

- Modifying, trashing, or deleting ANY post that this run did not create (verify against
  the run manifest before every update call)
- `wp_options`, users, roles, plugins, themes, widgets, menus, Kit settings (11259), or any
  Elementor global
- Publishing, scheduling, or changing `post_status` of anything
- Any PHP beyond: `wp_insert_post`, `update_post_meta` on manifest-listed posts, media
  upload functions, per-post CSS regeneration (§4), the §0 backup trigger, and read-only queries
- Global operations: cache flushes, transient clears, cron changes, search-replace,
  database queries with UPDATE/DELETE outside the functions above. The §0 database-backup
  trigger is the ONLY exception, and only in §0.

## 2. Assemble

- [ ] For each section in `spec.yaml`, in order: load `reference/snippets/<pattern>.json`
      and substitute every `{token}` from the spec's token map.
- [ ] [gate] No unfilled `{token}` remains. Grep the assembled JSON for token syntax before
      proceeding.
- [ ] Regenerate a unique 7-char hex `id` for EVERY element (fragments carry the source
      page's ids; duplicates break the editor).
- [ ] Concatenate sections into one `_elementor_data` array in spec order.
- [ ] [gate] **No design-time scaffolding survives.** Grep the assembled JSON for
      `cdn.tailwindcss.com`, `unpkg.com`, `babel`, `tweaks-panel`, `tweaks-root`, and for any
      `<script src="http`/`<link rel="stylesheet" href="http`. A design export ships Tailwind's
      Play CDN, React **dev** builds and a tweaks panel; none of it may reach a live page, and
      no fragment needs an external asset. Any hit → stop and clean the spec (TRANSLATE.md §2).
- [ ] [gate] Validate the JSON locally (parse + element count) BEFORE any WordPress write.
      On production, malformed JSON is caught on this side of the wire, not by writing and
      re-reading.

## 3. Images — re-attach IDs

- [ ] Upload images with a `pl-auto-` filename prefix so automation uploads are
      identifiable in the media library.
- [ ] For every `image` widget: set `image.url` to the production media URL AND `image.id`
      to the attachment ID from the spec's asset map.
- [ ] [gate] Zero image widgets with empty/missing `id` in the final JSON — **and zero container
      `background_image` entries with an empty/missing `id`**. A background image is not a widget,
      so the narrower gate could not see `why-choose-inset-cta`'s photo (B12). Check both shapes.
- [ ] Record every attachment_id in the run manifest.

## 4. Write to WordPress (via Novamira — the resolved site)

- [ ] `wp_insert_post`: `post_type` and `post_status=draft`, title and slug from the spec.
      Record post_id in the manifest immediately.
- [ ] [gate] Before creating, confirm the spec's `post_type` is in `elementor_cpt_support`
      (read-only `get_option`). Creating in an unsupported CPT produces a page nobody can edit.
- [ ] [gate] The slug written is the slug the spec asked for. WordPress silently suffixes a
      colliding slug (`…-2`), so re-read `post_name` after insert and fail if it differs — a
      suffixed slug means something already occupies that slug and the spec's assumption is wrong.
- [ ] Meta: `_elementor_edit_mode=builder`, `_elementor_template_type=wp-page`,
      `_elementor_version=ELEMENTOR_VERSION`.
- [ ] **Provenance stamp** — how any later run knows this pipeline made this post. Write, as
      postmeta: `_pl_auto_page` = the design page's path inside its zip
      (e.g. `CNC Micromachining.html`), `_pl_auto_zip` = the zip's SHA-256, `_pl_auto_run` = the run
      id. The path is the identity, not the slug or title, because both get edited afterwards.
      Nothing else on this site carries these keys, so a match means this pipeline and nothing else.
- [ ] `_elementor_data` written with `wp_slash()` around the JSON string.
- [ ] **After EVERY `_elementor_data` write — including a re-write during §6's fix loop — do all
      four, in this order, for THIS POST ONLY:**

      1. `delete_post_meta($post_id, '_elementor_element_cache')`
      2. `delete_post_meta($post_id, '_elementor_css')`
      3. `\Elementor\Core\Files\CSS\Post::create($post_id)->update();`
      4. `rocket_clean_post($post_id)` if the function exists

      **Step 1 is the one that is easy to miss and wastes a whole verify budget.** Elementor 4.x
      caches rendered HTML per post in `_elementor_element_cache`. Regenerating the CSS does not
      invalidate it, so the page serves OLD markup with NEW styling: the CSS file is correct and
      the DOM ignores it, because the element ids in the CSS no longer exist on the page.
      Symptom seen 2026-08-06 on post 12239 — the CSS carried the intended rule on
      `.elementor-element-5701e44` while the DOM rendered widget `01b0fc9`, an id absent from the
      CSS entirely; every §6 gate below passed and the page still looked wrong. A verify loop that
      does not clear this compares new CSS against stale HTML and exhausts its three iterations on
      a phantom.

      NEVER call `files_manager->clear_cache()` or `rocket_clean_domain()` on production: the
      global clear deletes and regenerates CSS for every live page, degrading the site for
      visitors while it rebuilds. Per-post only, always.

## 5. Per-pattern obligations

- [ ] `hero-dark-stat-strip`: stat row items are value/caption PAIRS — add or remove sibling
      containers in pairs only.
- [ ] `why-choose-inset-cta`: the first column is a **photo column** — its `background_image`
      holds the picture (`cover`, `min_height:440`, radius 16). Fill `{image_1}` for THIS page.
      It is not a spacer; that claim was wrong and shipped post 12133's photo onto every page
      built from the fragment (AUDIT.md B12).
- [ ] `interactive-iframe-embed`: iframe src points at a self-contained
      `<prefix>-interactive.html` in `novamira-drafts/`; frame id
      `<prefix>-interactive-frame`, where `<prefix>` comes from that FILE's name
      (`cnc-interactive.html` → `cnc-interactive-frame`), never from the post slug — the id
      is part of the file's contract with its embed bridge. The file ships its own CSS/JS —
      never inject styles; nothing compiles inside the iframe.
      **A pre-existing file is REFERENCED, never modified.** The five service-page clusters
      (`cnc-`, `lm-`, `mhd-`, `rp-`, `3dp-interactive.html`) were built by earlier
      human-supervised work and are in use by existing pages; §1 forbids touching them. Point
      at them and move on. If a page needs different interactive content, that is a human's
      new file, not an edit to theirs.
      [gate] Before pointing at any such file: it exists, and it has no external
      DEPENDENCY — zero `<script src="http…">` and zero `<link rel="stylesheet" href="http…">`.
      An external dependency inside an iframe is a broken cluster, and repairing it is not this
      run's job. Inert external links do not fail the gate: each of the five existing files
      carries a `rel="canonical"`, which does nothing inside an iframe. Report, don't fail.
- [ ] `process-comparison-cards`: each card title exists in TWO heading widgets (one is the
      mobile/hover label) — fill both, verify they match.
- [ ] `process-steps-numbered`: exactly ONE step carries the orange highlight (`#FFF7EF`
      card / `#C2691A` text) — the step the design intends (default: engineering review).
- [ ] `group-ecosystem-cards`: move the "You are here" badge to the unit card matching THIS
      page; only that card carries a button, the others use text links; re-attach the four
      eco-logo attachment IDs.
- [ ] `testimonials-avatar-cards`: initials in the navy circle must be derived from the
      author name token — never the source page's initials.
- [ ] `faq-toggle`: repeater `tabs[]` items and `{faq_q_n}`/`{faq_a_n}` numbering stay in
      lockstep. Answers are HTML.
- [ ] `cta-band-dark`: `#46587010` is 8-digit hex with alpha — leave literal.

## 6. Post-write gates

- [ ] [gate] Re-read `_elementor_data` from the DB, `json_decode`, element count matches
      what was written.
- [ ] [gate] Load the draft preview URL (logged-in preview link): no "content area not
      found", no broken-image icons, iframe loads.
- [ ] [gate] Spot-check the live site is unaffected: fetch the homepage and one published
      page; both return 200 with expected content. If either fails, STOP the run entirely
      and report — do not continue to the next page.
- [ ] Record `{slug, post_id, preview_url}` for `build-state.json`; save assembled JSON to
      `built/<slug>.json`; finalise the run manifest.

## 7. Rollback (human procedure, agent never runs it)

Everything a run created is listed in its manifest. To undo a run: trash the listed
post_ids, delete the listed attachment_ids, remove the listed `novamira-drafts` files.
Nothing else was touched if §1 was honoured — which is why §1 has no exceptions.

## 8. Never

- Never publish. Never modify content this run did not create.
- Never touch production Kit, globals, plugins, options, or users — the §0 database-backup trigger
  is the single exception (§1), and it is additive.
- Never global cache clear on production.
- Never hand-build section JSON outside the fragment library.†
- Never edit fragments, legends, or `PATTERNS.md`.†
- Never fill a token without checking the fragment's `legend.json`.
- Never proceed past a failed [gate].

† **One carve-out, for the page-sync automation only.** `AUTOMATION.md` §7 (EXTEND) may author
Elementor JSON for a design section that matched no pattern, and may APPEND a new fragment, its
sibling legend, and a new `PATTERNS.md` entry — but only under §7's own gates: dedupe first, build
and verify against the mock before anything enters the library, tokenise server-side from the
verified post, `tools/validate_spec.py` clean, and the result committed to the zip's build branch
rather than to `main`. Everything else on this list still binds inside §7: drafts only, no Kit or
globals, no touching content the run did not create. Outside §7, both rules are absolute — a
section that matches no pattern is a **stop and report** (see `TRANSLATE.md` §5), and EXISTING
fragments, legends, and `PATTERNS.md` entries are never edited by anything.
