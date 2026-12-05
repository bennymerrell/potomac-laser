/* gf2027 contact form -> HubSpot "[Potomac] Contact Form" 54d0ec75 (feed #18 properties). */
var FORM = "54d0ec75-106d-43eb-a420-0ff22e448e6d", FORM_ID = "contact_form";
var f = gfFindForm(".gf-contact-form");
if (f) { if (f.dataset.gfWired) { f = null; } else { f.dataset.gfWired = "1"; } }
if (f) {
  var errBox = f.querySelector(".gf-form-error"), btn = f.querySelector('button[type="submit"]'), started = false;
  var v = function (n) { var e = f.elements[n]; return e ? (e.value || "").trim() : ""; };
  f.addEventListener("input", function () { if (!started) { started = true; gfTrack(FORM_ID, "lead_form_start"); } });
  f.addEventListener("submit", async function (ev) {
    ev.preventDefault(); gfHideError(errBox);
    var d = { email: v("email"), firstname: v("first"), lastname: v("last"), phone: v("phone"), company: v("company"), website: v("website"), potomac_message: v("message") };
    if (!d.firstname || !d.lastname || !d.email || !d.phone || !d.company || !d.potomac_message) {
      gfShowError(errBox, "Please fill in every field marked *."); gfTrack(FORM_ID, "lead_form_submit_error", { error: "validation" }); return;
    }
    if (!gfEmailOk(d.email)) { gfShowError(errBox, "That email address does not look right. Please check it."); gfTrack(FORM_ID, "lead_form_submit_error", { error: "email" }); return; }
    d.hs_lead_status = "NEW"; d.lifecyclestage = "lead";
    btn.disabled = true;
    try {
      var r = await gfSubmit(FORM, FORM_ID, d, true);
      if (r.ok) { var to = f.getAttribute("data-thanks"); if (to) { location.href = to; return; } f.reset(); }
      else { gfShowError(errBox, "We could not send that just now. Please try again, or email inq@goodfellow.com."); }
    } catch (e) { console.error(e); gfShowError(errBox, "We could not send that just now. Please check your connection, or email inq@goodfellow.com."); }
    btn.disabled = false;
  });
}
