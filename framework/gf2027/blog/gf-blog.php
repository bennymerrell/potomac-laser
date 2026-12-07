<?php
/**
 * Goodfellow DS 2027 blog design (Design canvas: Artboard-k14m blog index, BlogArticle article).
 * Runs as the body of the Code Snippet "gf2027 staging: DS 2027 blog design" (Novamira only
 * writes PHP files to its sandbox, so the code lives in the snippet, not in uploads/). Source of
 * truth: framework/gf2027/blog/gf-blog.php in the repo; the snippet is this file minus `<?php`.
 *
 * Same data and URLs as the earlier design (Snippet #16, novamira-drafts/pl-blog-design.php, left
 * untouched): CPT `blog`, taxonomies `blog_category` / `blog_tag`, `?blog_cat=` and `?bpage=` on
 * /blog/, featured post from the ACF field `blog_featured` on page 13 (else the newest post).
 * Markup uses framework classes; WindPress serves them from its cached CSS, so rebuild the cache
 * (framework/gf2027/build_cache.py, with this file included in the scan) after changing classes.
 */
if (!defined('ABSPATH')) { exit; }
if (wp_parse_url(home_url(), PHP_URL_HOST) !== 'wptest.potomac-laser.com') { return; } // staging only

const GF_BLOG_PER_PAGE = 9;

/* ---------- Wiring: override the earlier design without editing it ---------- */
add_action('init', function () {
    remove_shortcode('pl_blog_index');
    add_shortcode('pl_blog_index', 'gf_blog_index');
}, 20);

/* Single `blog` article: the earlier design swaps template_include to a novamira-drafts file;
   this renders the same shell with gf_blog_article() as the body, before that swap runs. Header
   and footer go through the core template-part block, not block_header_area(): the parts hold the
   Elementor Theme Builder shortcodes, which only the block's renderer expands (and it adds the
   <header class="wp-block-template-part"> wrapper the sticky header rule targets). */
add_action('template_redirect', function () {
    if (!is_singular('blog')) { return; }
    if (have_posts()) { the_post(); }
    $gf_id = get_the_ID();
    ?><!doctype html>
<html <?php language_attributes(); ?>>
<head>
<meta charset="<?php bloginfo('charset'); ?>">
<meta name="viewport" content="width=device-width, initial-scale=1">
<?php wp_head(); ?>
</head>
<body <?php body_class('gf-blog-single'); ?>>
<?php if (function_exists('wp_body_open')) { wp_body_open(); } ?>
<div class="wp-site-blocks">
<?php echo do_blocks('<!-- wp:template-part {"slug":"header","tagName":"header"} /-->'); ?>
<main><?php echo gf_blog_article($gf_id); ?></main>
<?php echo do_blocks('<!-- wp:template-part {"slug":"footer","tagName":"footer"} /-->'); ?>
</div>
<?php wp_footer(); ?>
</body>
</html>
<?php
    exit;
}, 99);

add_action('wp_enqueue_scripts', function () {
    wp_dequeue_style('pl-blog'); // the earlier design's blog.css
    if (is_page('blog') || is_singular('blog')) {
        $f = WP_CONTENT_DIR . '/uploads/gf2027/blog/gf-newsletter.js';
        wp_enqueue_script('gf-blog-newsletter', content_url('uploads/gf2027/blog/gf-newsletter.js'), array(), file_exists($f) ? filemtime($f) : '1', true);
    }
}, 30);

/* ---------- Helpers ---------- */
function gf_blog_cat($id) {
    $t = get_the_terms($id, 'blog_category');
    return ($t && !is_wp_error($t)) ? $t[0] : null;
}
function gf_blog_img($id, $size = 'large') {
    $u = get_the_post_thumbnail_url($id, $size);
    return $u ? $u : content_url('uploads/gf2027/hero-laser-cutting.jpg');
}
function gf_blog_read_time($id) {
    $wc = str_word_count(wp_strip_all_tags(get_post_field('post_content', $id)));
    return max(1, (int) ceil($wc / 200));
}
function gf_blog_initials($name) {
    $i = '';
    foreach (preg_split('/\s+/', trim((string) $name)) as $w) {
        if ($w !== '') { $i .= strtoupper(substr($w, 0, 1)); }
        if (strlen($i) >= 2) { break; }
    }
    return $i ? $i : 'G';
}
function gf_blog_excerpt($id, $words) {
    return wp_trim_words(get_the_excerpt($id), $words);
}
function gf_blog_cat_url($slug) {
    return add_query_arg('blog_cat', $slug, home_url('/blog/'));
}

/* Article card (index grid). */
function gf_blog_card($id) {
    $cat = gf_blog_cat($id);
    $author = get_the_author_meta('display_name', get_post_field('post_author', $id));
    ob_start(); ?>
<a class="gf-card flex flex-col overflow-hidden text-fg-2" href="<?php echo esc_url(get_permalink($id)); ?>">
  <img class="h-[180px] w-full object-cover" src="<?php echo esc_url(gf_blog_img($id, 'medium_large')); ?>" alt="" loading="lazy" decoding="async">
  <div class="flex flex-1 flex-col gap-2.5 px-6 pt-5 pb-6">
    <div class="flex flex-wrap items-center gap-x-3 gap-y-1.5 text-[13px] text-fg-3"><?php if ($cat) : ?><span class="font-medium text-brand-tertiary"><?php echo esc_html(html_entity_decode($cat->name)); ?></span><span aria-hidden="true">·</span><?php endif; ?><span><?php echo esc_html(get_the_date('F j, Y', $id)); ?></span></div>
    <h3 class="m-0 text-[19px] font-bold leading-[1.35] text-fg-1"><?php echo esc_html(get_the_title($id)); ?></h3>
    <p class="m-0 text-[15px] leading-[1.6]"><?php echo esc_html(gf_blog_excerpt($id, 22)); ?></p>
    <div class="mt-auto flex items-center justify-between gap-3 pt-3 text-sm"><span class="text-fg-3"><?php echo esc_html($author); ?></span><span class="font-medium text-cta">Read Article →</span></div>
  </div>
</a>
<?php return ob_get_clean();
}

/* Smaller card (article page: More from the blog). */
function gf_blog_card_small($id) {
    $cat = gf_blog_cat($id);
    ob_start(); ?>
<a class="gf-card flex flex-col overflow-hidden text-fg-2" href="<?php echo esc_url(get_permalink($id)); ?>">
  <img class="h-[180px] w-full object-cover" src="<?php echo esc_url(gf_blog_img($id, 'medium_large')); ?>" alt="" loading="lazy" decoding="async">
  <div class="flex flex-col gap-2 px-6 pt-5 pb-6">
    <span class="text-[13px] text-fg-3"><?php if ($cat) : ?><span class="font-medium text-brand-tertiary"><?php echo esc_html(html_entity_decode($cat->name)); ?></span> · <?php endif; ?><?php echo esc_html(get_the_date('F j, Y', $id)); ?></span>
    <span class="text-[18px] font-bold leading-[1.35] text-fg-1"><?php echo esc_html(get_the_title($id)); ?></span>
  </div>
</a>
<?php return ob_get_clean();
}

/* Closing CTA band (index). */
function gf_blog_cta() {
    ob_start(); ?>
<section class="gf-grid text-white">
  <div class="gf-wrap flex flex-wrap items-center justify-between gap-6 py-16 lg:py-24">
    <div class="flex flex-[1_1_520px] flex-col gap-3"><h2 class="gf-h2 text-white">Ready to discuss your next micromachining project?</h2><p class="gf-lede text-white/78">Our engineers respond within 24 hours.</p></div>
    <div class="flex flex-wrap gap-3"><a class="gf-btn gf-btn--primary" href="/project-quote/">Request a Quote</a><a class="gf-btn gf-btn--ghost-light" href="/contact/">Contact Us</a></div>
  </div>
</section>
<?php return ob_get_clean();
}

/* Newsletter (index and articles, always the last block). Email only to HubSpot "[Potomac] Subscribe - Newsletter" 986597b1: the
   canvas also shows "Company (optional)" and a [CAPTCHA] placeholder; that form has no company
   property (sending one rejects the submission), so both are left out (decided 2026-12-06). */
function gf_blog_newsletter() {
    ob_start(); ?>
<section class="bg-subtle">
  <div class="gf-wrap flex flex-wrap items-center gap-x-20 gap-y-12 py-16 lg:py-[88px]">
    <div class="flex flex-[1_1_480px] flex-col gap-3"><h2 class="gf-h2">Get the latest from us</h2><p class="gf-lede">New articles, material spotlights and company news, sent to your inbox.</p></div>
    <form class="gf-newsletter-form flex flex-[1_1_440px] flex-col gap-3" novalidate>
      <div class="flex flex-wrap items-end gap-4"><label class="gf-label flex-[1_1_260px]">Email<input class="gf-input" type="email" name="email" required autocomplete="email"></label><button class="gf-btn gf-btn--primary" type="submit">Subscribe</button></div>
      <div class="gf-form-error hidden" role="alert"></div>
      <p class="gf-newsletter-done m-0 hidden text-[15px] font-medium text-success-ink" role="status">Thanks, you are subscribed.</p>
    </form>
  </div>
</section>
<?php return ob_get_clean();
}

/* ---------- Blog index: [pl_blog_index] on page 13 ---------- */
function gf_blog_index($atts = array()) {
    $base = get_permalink();
    $active = isset($_GET['blog_cat']) ? sanitize_title(wp_unslash($_GET['blog_cat'])) : '';
    $paged = isset($_GET['bpage']) ? max(1, (int) $_GET['bpage']) : 1;
    $cats = get_terms(array('taxonomy' => 'blog_category', 'hide_empty' => true, 'orderby' => 'count', 'order' => 'DESC'));
    if (is_wp_error($cats)) { $cats = array(); }

    $featured = 0;
    if ($paged === 1 && $active === '') {
        if (function_exists('get_field')) {
            $ff = get_field('blog_featured', 13);
            if (is_array($ff)) { $ff = reset($ff); }
            if ($ff) { $fid = is_object($ff) ? $ff->ID : (int) $ff; if (get_post_status($fid) === 'publish') { $featured = $fid; } }
        }
        if (!$featured) {
            $l = get_posts(array('post_type' => 'blog', 'numberposts' => 1, 'fields' => 'ids', 'post_status' => 'publish'));
            if ($l) { $featured = (int) $l[0]; }
        }
    }
    $args = array('post_type' => 'blog', 'post_status' => 'publish', 'posts_per_page' => GF_BLOG_PER_PAGE, 'paged' => $paged, 'ignore_sticky_posts' => true);
    if ($active) { $args['tax_query'] = array(array('taxonomy' => 'blog_category', 'field' => 'slug', 'terms' => $active)); }
    if ($featured) { $args['post__not_in'] = array($featured); }
    $q = new WP_Query($args);
    $pag_base = $active ? add_query_arg('blog_cat', $active, $base) : $base;

    ob_start(); ?>
<div class="gf-blog font-sans text-fg-2">
<section class="gf-grid text-white">
  <div class="gf-wrap flex flex-col gap-5 pt-16 pb-[72px] lg:pt-20 lg:pb-[88px]">
    <nav class="flex flex-wrap items-center gap-2 text-sm text-white/72" aria-label="Breadcrumb"><a class="strip-link" href="/">Home</a><span aria-hidden="true">/</span><span class="text-white" aria-current="page">Blog</span></nav>
    <h1 class="gf-h1 max-w-[18ch] text-white">Notes from the <span class="text-accent">micron scale</span></h1>
    <p class="gf-hero-lede">Company news, material deep-dives and case studies from the Goodfellow Microfabrication team in Baltimore.</p>
  </div>
</section>
<?php if ($featured) : $fc = gf_blog_cat($featured); ?>
<section class="bg-page">
  <div class="gf-wrap pt-14 lg:pt-[72px]">
    <a class="gf-card flex flex-wrap overflow-hidden text-fg-2" href="<?php echo esc_url(get_permalink($featured)); ?>">
      <img class="block h-[260px] min-w-0 flex-[1_1_520px] object-cover object-[50%_55%] sm:h-[400px]" src="<?php echo esc_url(gf_blog_img($featured, 'large')); ?>" alt="" decoding="async">
      <div class="box-border flex flex-[1_1_420px] flex-col justify-center gap-4 p-7 sm:p-12">
        <div class="flex flex-wrap items-center gap-x-4 gap-y-2 text-sm text-fg-3"><span class="inline-flex items-center gap-2 rounded-pill bg-gf-navy-50 px-3 py-1 font-medium text-brand-tertiary"><span class="size-2 rounded-pill bg-accent" aria-hidden="true"></span>Featured</span><?php if ($fc) : ?><span class="font-medium text-brand-tertiary"><?php echo esc_html(html_entity_decode($fc->name)); ?></span><?php endif; ?><span><?php echo esc_html(get_the_date('F j, Y', $featured)); ?></span></div>
        <h2 class="gf-h2 text-[32px]"><?php echo esc_html(get_the_title($featured)); ?></h2>
        <p class="m-0 text-[17px] leading-[1.6]"><?php echo esc_html(gf_blog_excerpt($featured, 34)); ?></p>
        <span class="font-medium text-cta">Read the Story →</span>
      </div>
    </a>
  </div>
</section>
<?php endif; ?>
<section class="bg-page" id="articles">
  <div class="gf-wrap pt-14 pb-16 lg:pt-[72px] lg:pb-24">
    <div class="mb-8 flex flex-wrap items-end justify-between gap-x-6 gap-y-4">
      <h2 class="gf-h2">All articles</h2>
      <div class="flex flex-wrap gap-2" role="group" aria-label="Filter by category">
        <a class="chip inline-flex items-center" href="<?php echo esc_url(remove_query_arg(array('blog_cat', 'bpage'), $base) . '#articles'); ?>" aria-pressed="<?php echo $active === '' ? 'true' : 'false'; ?>">All</a>
        <?php foreach ($cats as $c) : ?><a class="chip inline-flex items-center" href="<?php echo esc_url(add_query_arg('blog_cat', $c->slug, remove_query_arg('bpage', $base)) . '#articles'); ?>" aria-pressed="<?php echo $active === $c->slug ? 'true' : 'false'; ?>"><?php echo esc_html(html_entity_decode($c->name)); ?></a><?php endforeach; ?>
      </div>
    </div>
    <?php if ($q->have_posts()) : ?>
    <div class="grid grid-cols-[repeat(auto-fill,minmax(min(320px,100%),1fr))] gap-6">
      <?php while ($q->have_posts()) { $q->the_post(); echo gf_blog_card(get_the_ID()); } wp_reset_postdata(); ?>
    </div>
    <?php else : ?>
    <p class="m-0 text-[17px] text-fg-3">No articles in this category on this page yet.</p>
    <?php endif; ?>
    <?php
    $links = paginate_links(array('base' => add_query_arg('bpage', '%#%', $pag_base), 'format' => '', 'current' => $paged, 'total' => $q->max_num_pages, 'type' => 'array', 'prev_text' => '← Previous', 'next_text' => 'Next →', 'end_size' => 1, 'mid_size' => 1));
    if ($links) : ?>
    <nav class="gf-pagination mt-12 flex flex-wrap items-center justify-center gap-2 text-[15px]" aria-label="Pagination"><?php foreach ($links as $lk) { echo $lk; } ?></nav>
    <?php endif; ?>
  </div>
</section>
<?php echo gf_blog_cta(); echo gf_blog_newsletter(); /* newsletter last on every page (user, 2026-12-07) */ ?>
</div>
<?php return ob_get_clean();
}

/* ---------- Article (single `blog` post) ---------- */
function gf_blog_article($id) {
    $cat = gf_blog_cat($id);
    $author = get_the_author_meta('display_name', get_post_field('post_author', $id));
    $tags = get_the_terms($id, 'blog_tag');
    $excerpt = get_the_excerpt($id);
    $img = get_the_post_thumbnail_url($id, 'full');
    $rel_args = array('post_type' => 'blog', 'post_status' => 'publish', 'posts_per_page' => 3, 'post__not_in' => array($id), 'ignore_sticky_posts' => true);
    if ($cat) { $rel_args['tax_query'] = array(array('taxonomy' => 'blog_category', 'field' => 'term_id', 'terms' => $cat->term_id)); }
    $rel = get_posts($rel_args);
    if (count($rel) < 3) { unset($rel_args['tax_query']); $rel = get_posts($rel_args); }
    ob_start(); ?>
<div class="gf-blog font-sans text-fg-2">
<section class="gf-grid text-white">
  <div class="gf-wrap flex flex-col gap-6 pt-16 pb-[72px] lg:pt-20 lg:pb-[88px]">
    <nav class="flex flex-wrap items-center gap-2 text-sm text-white/72" aria-label="Breadcrumb"><a class="strip-link" href="/">Home</a><span aria-hidden="true">/</span><a class="strip-link" href="/blog/">Blog</a><?php if ($cat) : ?><span aria-hidden="true">/</span><a class="strip-link" href="<?php echo esc_url(gf_blog_cat_url($cat->slug)); ?>"><?php echo esc_html(html_entity_decode($cat->name)); ?></a><?php endif; ?></nav>
    <h1 class="gf-h1 max-w-[22ch] text-white lg:text-[52px] lg:leading-[1.08]"><?php echo esc_html(get_the_title($id)); ?></h1>
    <?php if ($excerpt) : ?><p class="gf-hero-lede"><?php echo esc_html(wp_trim_words($excerpt, 40)); ?></p><?php endif; ?>
    <div class="flex items-center gap-3 pt-1">
      <span class="flex size-11 flex-none items-center justify-center rounded-pill bg-accent text-[15px] font-bold text-fg-1" aria-hidden="true"><?php echo esc_html(gf_blog_initials($author)); ?></span>
      <div class="flex flex-col gap-0.5"><span class="text-[15px] font-medium text-white"><?php echo esc_html($author); ?></span><span class="text-sm text-white/72"><?php echo esc_html(get_the_date('F j, Y', $id) . ' · ' . gf_blog_read_time($id) . ' min read'); ?></span></div>
    </div>
  </div>
</section>
<?php if ($img) : ?>
<div class="gf-wrap pt-14"><img class="block h-[300px] w-full rounded-lg object-cover object-[50%_55%] sm:h-[560px]" src="<?php echo esc_url($img); ?>" alt="" decoding="async"></div>
<?php endif; ?>
<article class="gf-prose mx-auto box-border max-w-[1232px] px-6 pt-14 lg:px-[88px]">
  <?php echo apply_filters('the_content', get_post_field('post_content', $id)); ?>
  <div class="gf-prose-meta mt-6 flex flex-wrap items-center justify-between gap-3 border-y border-line-1 py-5 text-sm">
    <span>Filed under <?php
      $filed = array();
      if ($cat) { $filed[] = '<a href="' . esc_url(gf_blog_cat_url($cat->slug)) . '">' . esc_html(html_entity_decode($cat->name)) . '</a>'; }
      if ($tags && !is_wp_error($tags)) { foreach ($tags as $tg) { $filed[] = '<span>' . esc_html(html_entity_decode($tg->name)) . '</span>'; } }
      echo $filed ? implode(' · ', $filed) : 'Articles';
    ?></span>
    <a class="font-medium" href="/blog/">← Back to Blog</a>
  </div>
</article>
<section class="px-4 pt-[72px] sm:px-8">
  <div class="gf-grid mx-auto box-border flex max-w-[1376px] flex-wrap items-center justify-between gap-8 rounded-lg px-7 py-12 text-white sm:px-12 sm:py-14">
    <div class="flex flex-[1_1_440px] flex-col gap-3"><h2 class="gf-h2 text-[32px] text-white">Upload your drawing or CAD file</h2><p class="m-0 text-[17px] leading-[1.6] font-light text-white/78">Our engineers will review it for manufacturability and respond within 24 hours.</p></div>
    <div class="flex flex-wrap gap-3"><a class="gf-btn gf-btn--primary" href="/project-quote/">Upload Your Drawing →</a><a class="gf-btn gf-btn--ghost-light" href="/contact/">Talk to an Engineer</a></div>
  </div>
</section>
<?php if ($rel) : ?>
<section class="bg-page">
  <div class="gf-wrap py-16 lg:py-24">
    <div class="mb-8 flex flex-wrap items-end justify-between gap-4"><h2 class="gf-h2">More from the blog</h2><a class="gf-btn gf-btn--tertiary" href="/blog/">All Articles →</a></div>
    <div class="grid grid-cols-[repeat(auto-fit,minmax(min(300px,100%),1fr))] gap-6"><?php foreach ($rel as $r) { echo gf_blog_card_small($r->ID); } ?></div>
  </div>
</section>
<?php endif; ?>
<?php echo gf_blog_newsletter(); /* newsletter last on every page (user, 2026-12-07) */ ?>
</div>
<?php return ob_get_clean();
}
