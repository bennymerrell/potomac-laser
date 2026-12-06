/* gf2027 FAQ toggles (canvas ServiceDetail: one answer open at a time, the first open on load).
   Markup: .gf-faq > div > button.faq-q[aria-controls] + .gf-faq-a[id]. */
var s = document.currentScript, scope = s ? s.parentElement : document;
(scope.querySelectorAll(".gf-faq:not([data-gf-wired])").length ? scope : document).querySelectorAll(".gf-faq:not([data-gf-wired])").forEach(function (faq) {
  faq.dataset.gfWired = "1";
  var buttons = faq.querySelectorAll("button.faq-q");
  function set(btn, open) {
    var a = document.getElementById(btn.getAttribute("aria-controls"));
    btn.setAttribute("aria-expanded", open ? "true" : "false");
    if (a) { a.hidden = !open; }
    var icon = btn.querySelector(".gf-faq-icon");
    if (icon) { icon.textContent = open ? "−" : "+"; }
  }
  buttons.forEach(function (btn) {
    set(btn, btn.getAttribute("aria-expanded") === "true");
    btn.addEventListener("click", function () {
      var open = btn.getAttribute("aria-expanded") !== "true";
      buttons.forEach(function (b) { set(b, false); });
      set(btn, open);
    });
  });
});
