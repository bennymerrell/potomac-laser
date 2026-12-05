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
