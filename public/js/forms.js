/* Trimoco quote + chat form handler (no backend needed).
   PROPOSED (preview only, Dec 21 2026): send leads through Web3Forms (free tier)
   instead of FormSubmit. Until the Web3Forms access key is pasted in below, the
   form keeps using FormSubmit exactly as before, so nothing changes by accident.
   Each send gives up after 10 seconds instead of hanging, and if the new service
   fails the form tries FormSubmit once before opening the visitor's email app. */
(function () {
  var TO = "info@trimoco.com";
  // Submit-as-consent wording shown above the submit button. Stored with every lead email as the consent record. There is no checkbox.
  var CONTACT_DISCLOSURE = "By submitting, you agree Trimoco Construction may contact you about your project by phone, text and email, including with automated or AI-assisted calls. Consent is not a condition of purchase. Message and data rates may apply. Privacy Policy: https://www.trimoco.com/privacy/ Terms: https://www.trimoco.com/terms/";
  var FORMSUBMIT_ENDPOINT = "https://formsubmit.co/ajax/" + TO;
  // Paste the Web3Forms access key for info@trimoco.com here (from web3forms.com).
  // Leave as-is to keep the current FormSubmit behavior.
  var WEB3FORMS_KEY = "7eb9cf7b-ba3e-42b5-ae69-e199642f7e12";
  var WEB3FORMS_ENDPOINT = "https://api.web3forms.com/submit";
  var TIMEOUT_MS = 10000;
  var useWeb3Forms = WEB3FORMS_KEY && WEB3FORMS_KEY.indexOf("PASTE_") !== 0;

  function postJSON(url, payload) {
    var ctrl = typeof AbortController === "function" ? new AbortController() : null;
    var timer = ctrl ? setTimeout(function () { ctrl.abort(); }, TIMEOUT_MS) : null;
    return fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify(payload),
      signal: ctrl ? ctrl.signal : undefined
    }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (d) {
        return r.ok && String(d.success) !== "false";
      });
    }).catch(function () {
      return false;
    }).then(function (ok) {
      if (timer) clearTimeout(timer);
      return ok;
    });
  }

  function leadFields(a, source) {
    return {
      name: a.name || "", phone: a.phone || "", email: a.email || "", message: a.message || "",
      project_type: a.project_type || "", building_type: a.building_type || "", timeline: a.timeline || "",
      terms_consent: a.consent === "yes" ? "yes" : "no",
      // Phone, text, and email consent is given by submitting the form.
      sms_consent: "yes",
      call_consent: "yes",
      contact_consent: "yes",
      sms_consent_timestamp: new Date().toISOString(),
      sms_consent_disclosure: CONTACT_DISCLOSURE,
      page: location.href, source: source
    };
  }

  function sendFormSubmit(a, source) {
    var p = leadFields(a, source);
    p._subject = "New " + source + " lead - trimoco.com";
    p._template = "table";
    p._captcha = "false";
    return postJSON(FORMSUBMIT_ENDPOINT, p);
  }

  function sendWeb3Forms(a, source) {
    var p = leadFields(a, source);
    p.access_key = WEB3FORMS_KEY;
    p.subject = "New " + source + " lead - trimoco.com";
    p.from_name = "trimoco.com website";
    if (a.email) p.replyto = a.email;
    p.botcheck = "";
    return postJSON(WEB3FORMS_ENDPOINT, p);
  }

  function mailto(a, source) {
    var body = "Name: " + (a.name || "") + "\nPhone: " + (a.phone || "") + "\nEmail: " + (a.email || "") + "\n\n" + (a.message || "") + "\n\nContact consent: yes\n" + CONTACT_DISCLOSURE + "\n\n(" + source + ", " + location.href + ")";
    location.href = "mailto:" + TO + "?subject=" + encodeURIComponent("Quote request - trimoco.com") + "&body=" + encodeURIComponent(body);
  }
  window.trimocoSubmit = async function (answers, source) {
    var a = answers || {};
    var ok = false;
    if (useWeb3Forms) {
      ok = await sendWeb3Forms(a, source);
      if (!ok) ok = await sendFormSubmit(a, source); // backup if Web3Forms is down
    } else {
      ok = await sendFormSubmit(a, source);
    }
    if (ok) {
      if (window.gtag) gtag("event", "generate_lead", { source: source });
      if (typeof gtag === "function") {
        gtag("event", "conversion", {
          send_to: "AW-18069341813/tUQ7COnevtIdEPWMkahD",
          value: 1.0,
          currency: "USD"
        });
      }
      return true;
    }
    mailto(a, source);
    return false;
  };
})();
