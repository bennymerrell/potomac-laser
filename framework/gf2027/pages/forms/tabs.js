/* gf2027 tabs (material pages, e.g. "Plastics we machine"): chip buttons [role=tab] switch the
   matching [role=tabpanel]; arrow keys move between tabs. */
var s = document.currentScript, scope = s ? s.parentElement : document;
(scope.querySelectorAll(".gf-tabs:not([data-gf-wired])").length ? scope : document).querySelectorAll(".gf-tabs:not([data-gf-wired])").forEach(function (box) {
  box.dataset.gfWired = "1";
  var tabs = Array.prototype.slice.call(box.querySelectorAll('[role="tab"]'));
  function pick(tab) {
    tabs.forEach(function (t) {
      var on = t === tab, p = document.getElementById(t.getAttribute("aria-controls"));
      t.setAttribute("aria-selected", on ? "true" : "false");
      t.setAttribute("aria-pressed", on ? "true" : "false");
      t.tabIndex = on ? 0 : -1;
      if (p) { p.hidden = !on; }
    });
  }
  tabs.forEach(function (t, i) {
    t.addEventListener("click", function () { pick(t); });
    t.addEventListener("keydown", function (e) {
      var d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
      if (d) { var n = tabs[(i + d + tabs.length) % tabs.length]; pick(n); n.focus(); e.preventDefault(); }
    });
  });
  pick(tabs.find(function (t) { return t.getAttribute("aria-selected") === "true"; }) || tabs[0]);
});
