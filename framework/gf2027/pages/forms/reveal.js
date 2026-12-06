/* gf2027 reveal (News "Older News"): .gf-reveal button[data-gf-reveal] shows the [data-gf-more]
   rows, then removes itself. */
var s = document.currentScript, scope = s ? s.parentElement : document;
(scope.querySelectorAll(".gf-reveal:not([data-gf-wired])").length ? scope : document).querySelectorAll(".gf-reveal:not([data-gf-wired])").forEach(function (box) {
  box.dataset.gfWired = "1";
  var btn = box.querySelector("button[data-gf-reveal]"), more = box.querySelectorAll("[data-gf-more]");
  if (!btn) { return; }
  if (!more.length) { btn.remove(); return; }
  btn.addEventListener("click", function () {
    more.forEach(function (r) { r.hidden = false; });
    if (more[0].focus) { more[0].focus(); }
    btn.remove();
  });
});
