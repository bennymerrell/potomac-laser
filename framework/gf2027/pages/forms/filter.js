/* gf2027 filter chips (Employment "Current openings"): .gf-filter > button.chip[data-filter] shows
   only the [data-team] rows that match; "all" shows every row. */
var s = document.currentScript, scope = s ? s.parentElement : document;
(scope.querySelectorAll(".gf-filter:not([data-gf-wired])").length ? scope : document).querySelectorAll(".gf-filter:not([data-gf-wired])").forEach(function (box) {
  box.dataset.gfWired = "1";
  var chips = box.querySelectorAll("button[data-filter]"), rows = box.querySelectorAll("[data-team]");
  chips.forEach(function (chip) {
    chip.addEventListener("click", function () {
      var f = chip.getAttribute("data-filter");
      chips.forEach(function (c) { c.setAttribute("aria-pressed", c === chip ? "true" : "false"); });
      rows.forEach(function (r) { r.hidden = !(f === "all" || r.getAttribute("data-team") === f); });
    });
  });
});
