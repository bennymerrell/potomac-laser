/* gf2027 gallery (canvas Artboard-ukay): chips [data-filter] narrow the cards [data-team] to one
   category; only the first data-page cards of the current filter show until "Load More Projects"
   adds another page. The count line says how many of how many are shown. */
var s = document.currentScript, scope = s ? s.parentElement : document;
(scope.querySelectorAll(".gf-gallery:not([data-gf-wired])").length ? scope : document).querySelectorAll(".gf-gallery:not([data-gf-wired])").forEach(function (box) {
  box.dataset.gfWired = "1";
  var size = parseInt(box.getAttribute("data-page"), 10) || 18, limit = size, filter = "all";
  var chips = box.querySelectorAll("button[data-filter]"), cards = Array.prototype.slice.call(box.querySelectorAll("[data-team]"));
  var more = box.querySelector("[data-gf-more]"), count = box.querySelector("[data-gf-count]");
  function render() {
    var match = cards.filter(function (c) { return filter === "all" || c.getAttribute("data-team") === filter; });
    cards.forEach(function (c) { c.hidden = true; });
    match.forEach(function (c, i) { c.hidden = i >= limit; });
    var shown = Math.min(limit, match.length);
    if (count) { count.textContent = "Showing " + shown + " of " + match.length + " project" + (match.length === 1 ? "" : "s"); }
    if (more) { more.hidden = shown >= match.length; }
  }
  chips.forEach(function (chip) {
    chip.addEventListener("click", function () {
      filter = chip.getAttribute("data-filter"); limit = size;
      chips.forEach(function (c) { c.setAttribute("aria-pressed", c === chip ? "true" : "false"); });
      render();
    });
  });
  if (more) { more.addEventListener("click", function () { limit += size; render(); }); }
  render();
});
