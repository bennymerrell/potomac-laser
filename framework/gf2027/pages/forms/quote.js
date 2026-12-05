/* gf2027 guided project quote -> HubSpot "[Potomac] Start a Project" 9dba7d36 (feed #19).
   Step logic follows the canvas ProjectQuote script: step 1 details, step 2 description + service,
   step 3 optional file; send unlocks after step 2. The file is POSTed to the existing upload
   endpoint first (Code Snippet #12) and its URL sent as potomac_file_submission. Service has no
   HubSpot property, so it is folded into potomac_project_description (sending it would 400). */
var FORM = "9dba7d36-e36b-4a10-9411-9dc073dab7a0", FORM_ID = "project_quote_form";
var UPLOAD = "/wp-json/cnc-quote/v1/upload";
var f = gfFindForm(".gf-quote-form");
if (f) { if (f.dataset.gfWired) { f = null; } else { f.dataset.gfWired = "1"; } }
if (f) {
  var root = f.closest("section") || document, aside = root.querySelector('[aria-label="Your request"]');
  var steps = f.querySelectorAll(".gf-step"), btn = f.querySelector('button[type="submit"]'), hint = f.querySelector(".gf-send-hint");
  var errBox = f.querySelector(".gf-form-error"), emailBad = f.querySelector(".gf-email-bad");
  var chip = f.querySelector(".gf-file-chip"), chipName = f.querySelector(".gf-file-name"), fileErr = f.querySelector(".gf-file-error");
  var fileInput = f.elements.drawing, file = null, emailTouched = false, started = false;
  var v = function (n) { var e = f.elements[n]; return e ? (e.value || "").trim() : ""; };
  var setAll = function (sel, state) { root.querySelectorAll(sel).forEach(function (el) { el.setAttribute("data-state", state); }); };
  function render() {
    var d1 = !!(v("first") && v("last") && v("company")) && gfEmailOk(v("email"));
    var d2 = d1 && !!(v("description") && v("service"));
    var d3 = d2 && !!file;
    var st = [d1 ? "done" : "now", d2 ? "done" : (d1 ? "now" : "locked"), d3 ? "done" : (d2 ? "now" : "locked")];
    st.forEach(function (s, i) {
      var n = i + 1, next = s === "locked" ? ((i === 1 ? !d1 : (d1 ? !d2 : false)) ? "next" : "locked") : s;
      var label = s === "done" ? "Complete" : s === "now" ? "Now" : (next === "next" ? "Next" : "Locked");
      steps[i].setAttribute("data-state", s); steps[i].disabled = s === "locked";
      var lockedMsg = steps[i].querySelector(".gf-step-locked"); if (lockedMsg) { lockedMsg.classList.toggle("hidden", s !== "locked"); }
      setAll('[data-step-num="' + n + '"]', s);
      setAll('[data-step-pill="' + n + '"]', next);
      root.querySelectorAll('[data-step-label="' + n + '"]').forEach(function (el) { el.textContent = label; });
    });
    emailBad.classList.toggle("hidden", !(emailTouched && v("email").length > 3 && !gfEmailOk(v("email"))));
    btn.disabled = !d2;
    hint.textContent = d2 ? "No commitment. We respond within 24 hours." : (d1 ? "Describe your project to send your request." : "Complete your details to continue.");
    return d2;
  }
  f.addEventListener("input", function (e) {
    if (e.target.name === "email") { emailTouched = true; }
    if (!started) { started = true; gfTrack(FORM_ID, "lead_form_start"); }
    render();
  });
  f.addEventListener("change", render);
  fileInput.addEventListener("change", function () {
    var x = fileInput.files ? fileInput.files[0] : null; file = null;
    chip.classList.add("hidden"); chip.classList.remove("inline-flex"); fileErr.classList.add("hidden");
    if (x) {
      if (!/\.(step|stp|stl|iges|igs|pdf|dxf|dwg|zip)$/i.test(x.name)) { fileErr.textContent = "That file type is not supported. Use STEP, STL, IGES, PDF, DXF, DWG or ZIP."; fileErr.classList.remove("hidden"); fileInput.value = ""; }
      else if (x.size > 25 * 1024 * 1024) { fileErr.textContent = "That file is larger than 25 MB. Zip it or email it to us instead."; fileErr.classList.remove("hidden"); fileInput.value = ""; }
      else { file = x; chipName.textContent = x.name; chip.classList.remove("hidden"); chip.classList.add("inline-flex"); }
    }
    render();
  });
  f.addEventListener("submit", async function (ev) {
    ev.preventDefault(); gfHideError(errBox);
    if (!render()) { return; }
    btn.disabled = true; hint.textContent = file ? "Uploading your file…" : "Sending…";
    try {
      var fileUrl = "";
      if (file) {
        var fd = new FormData(); fd.append("file", file);
        var up = await fetch(UPLOAD, { method: "POST", body: fd });
        var uj = await up.json().catch(function () { return null; });
        if (!up.ok || !uj || !uj.url) { throw new Error("upload: " + (uj ? uj.error : up.status)); }
        fileUrl = uj.url;
      }
      var service = v("service");
      var r = await gfSubmit(FORM, FORM_ID, {
        email: v("email"), firstname: v("first"), lastname: v("last"), company: v("company"),
        potomac_project_name: "Project Quote: " + service,
        potomac_project_description: v("description") + "\n\nService: " + service,
        potomac_file_submission: fileUrl, hs_lead_status: "NEW", lifecyclestage: "lead"
      }, true);
      if (!r.ok) { throw new Error("hubspot " + r.status); }
      root.querySelector(".gf-sent-name").textContent = v("first");
      f.querySelector(".gf-quote-steps").classList.add("hidden");
      var sent = f.querySelector(".gf-quote-sent"); sent.classList.remove("hidden"); sent.classList.add("flex");
      if (aside) { aside.querySelector(".gf-quote-progress").classList.add("hidden"); var ss = aside.querySelector(".gf-quote-side-sent"); ss.classList.remove("hidden"); ss.classList.add("flex"); }
      try { sent.scrollIntoView({ behavior: "smooth", block: "center" }); } catch (e) {}
    } catch (e) {
      console.error(e);
      gfShowError(errBox, String(e.message).indexOf("upload") === 0 ? "We could not upload your file. Try again, or email it to inq@goodfellow.com." : "We could not send your request just now. Please try again, or email inq@goodfellow.com.");
      btn.disabled = false; render();
    }
  });
  f.querySelector(".gf-quote-reset").addEventListener("click", function () {
    f.reset(); file = null; emailTouched = false; chip.classList.add("hidden"); chip.classList.remove("inline-flex");
    f.querySelector(".gf-quote-steps").classList.remove("hidden");
    var sent = f.querySelector(".gf-quote-sent"); sent.classList.add("hidden"); sent.classList.remove("flex");
    if (aside) { aside.querySelector(".gf-quote-progress").classList.remove("hidden"); var ss = aside.querySelector(".gf-quote-side-sent"); ss.classList.add("hidden"); ss.classList.remove("flex"); }
    render();
  });
  render();
}
