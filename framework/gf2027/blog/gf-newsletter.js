/* gf2027 blog newsletter: built from pages/forms/_hubspot.js + newsletter.js. Do not edit by hand. */
(function(){
/* gf2027 forms: shared HubSpot helper, prepended to each form script by build_pages.py.
   Mirrors the live Contact page script (reference/HUBSPOT-FORMS.md): UTM first/last persisted in
   localStorage and merged into fields, hubspotutk as hutk, dataLayer/gtag lead_form_* events
   (PII never sent: counts only), empty values dropped, objectTypeId 0-1. */
var GF_PORTAL = "143181153";
function gfUtm() {
  var o = {}, q = new URLSearchParams(location.search);
  ["utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "gclid"].forEach(function (k) {
    var v = q.get(k); if (v) { o[k] = v; }
  });
  try {
    if (Object.keys(o).length) {
      localStorage.setItem("pl_utm_last", JSON.stringify(o));
      if (!localStorage.getItem("pl_utm_first")) { localStorage.setItem("pl_utm_first", JSON.stringify(o)); }
    } else {
      o = JSON.parse(localStorage.getItem("pl_utm_last") || "null") || JSON.parse(localStorage.getItem("pl_utm_first") || "null") || {};
    }
  } catch (e) {}
  return o;
}
function gfHutk() { var m = document.cookie.match(/hubspotutk=([^;]+)/); return m ? m[1] : ""; }
function gfTrack(formId, ev, extra) {
  var p = { event: ev, form_id: formId, page_path: location.pathname }, u = gfUtm(), k;
  for (k in u) { p[k] = u[k]; }
  if (extra) { for (k in extra) { p[k] = extra[k]; } }
  try { (window.dataLayer = window.dataLayer || []).push(p); } catch (e) {}
  try { if (window.gtag) { window.gtag("event", ev, p); } } catch (e) {}
}
function gfEmailOk(v) { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v); }
/* Returns {ok, status, body}. `data` maps HubSpot property -> value. */
async function gfSubmit(formGuid, formId, data, withUtm) {
  var d = {}, k;
  for (k in data) { d[k] = data[k]; }
  if (withUtm) { var u = gfUtm(); for (k in u) { d[k] = u[k]; } }
  var fields = Object.keys(d).filter(function (k) { return d[k] != null; }).filter(function (k) { return String(d[k]) !== ""; })
    .map(function (k) { return { objectTypeId: "0-1", name: k, value: String(d[k]) }; });
  gfTrack(formId, "lead_form_submit", { fields_completed: fields.length });
  var r = await fetch("https://api.hsforms.com/submissions/v3/integration/submit/" + GF_PORTAL + "/" + formGuid, {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ fields: fields, context: { pageName: document.title, pageUri: location.href, hutk: gfHutk() || undefined } })
  });
  var body = await r.json().catch(function () { return null; });
  gfTrack(formId, r.ok ? "lead_form_submit_success" : "lead_form_submit_error", r.ok ? null : { error: "http_" + r.status });
  if (!r.ok) { console.error("HubSpot submit failed", r.status, body); }
  return { ok: r.ok, status: r.status, body: body };
}
function gfShowError(box, msg) { if (!box) { return; } box.textContent = msg; box.classList.remove("hidden"); }
function gfHideError(box) { if (box) { box.classList.add("hidden"); box.textContent = ""; } }
function gfFindForm(cls) {
  var s = document.currentScript, scope = s ? s.parentElement : null;
  var f = scope ? scope.querySelector(cls) : null;
  return f || document.querySelector(cls + ":not([data-gf-wired])");
}

/* gf2027 newsletter -> HubSpot "[Potomac] Subscribe - Newsletter" 986597b1: email only, lifecycle
   stage "subscriber" (as Gravity Forms feed #20 sent it). */
var FORM = "986597b1-ebce-4c39-98ac-ccfe1a21398d", FORM_ID = "newsletter_form";
var f = gfFindForm(".gf-newsletter-form");
if (f) { if (f.dataset.gfWired) { f = null; } else { f.dataset.gfWired = "1"; } }
if (f) {
  var errBox = f.querySelector(".gf-form-error"), done = f.querySelector(".gf-newsletter-done"), btn = f.querySelector('button[type="submit"]');
  f.addEventListener("submit", async function (ev) {
    ev.preventDefault(); gfHideError(errBox);
    var email = (f.elements.email.value || "").trim();
    if (!gfEmailOk(email)) { gfShowError(errBox, "Enter a valid email address."); return; }
    btn.disabled = true;
    try {
      var r = await gfSubmit(FORM, FORM_ID, { email: email, lifecyclestage: "subscriber" }, true);
      if (r.ok) { f.reset(); done.classList.remove("hidden"); }
      else { gfShowError(errBox, "We could not subscribe you just now. Please try again."); }
    } catch (e) { console.error(e); gfShowError(errBox, "We could not subscribe you just now. Please check your connection."); }
    btn.disabled = false;
  });
}

})();
