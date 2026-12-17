/* Trimoco quote + chat form handler (no backend needed).
   Sends to FormSubmit (free). The FIRST real submission triggers a one-time
   activation email to info@trimoco.com - click "Activate" in it once.
   If the send fails, the visitor's email app opens with the details filled in. */
(function () {
  var TO = "info@trimoco.com";
  // Submit-as-consent wording shown above the submit button. Stored with every lead email as the consent record. There is no checkbox.
  var CONTACT_DISCLOSURE = "By submitting, you agree Trimoco Construction may contact you about your project by phone, text and email, including with automated or AI-assisted calls. Consent is not a condition of purchase. Message and data rates may apply. Privacy Policy: https://www.trimoco.com/privacy/ Terms: https://www.trimoco.com/terms/";
  var ENDPOINT = "https://formsubmit.co/ajax/" + TO; // TODO(owner): swap for Web3Forms/Formspree key if preferred
  function mailto(a, source) {
    var body = "Name: " + (a.name || "") + "\nPhone: " + (a.phone || "") + "\n\n" + (a.message || "") + "\n\nContact consent: yes\n" + CONTACT_DISCLOSURE + "\n\n(" + source + ", " + location.href + ")";
    location.href = "mailto:" + TO + "?subject=" + encodeURIComponent("Quote request - trimoco.com") + "&body=" + encodeURIComponent(body);
  }
  window.trimocoSubmit = async function (answers, source) {
    var a = answers || {};
    try {
      var r = await fetch(ENDPOINT, {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify({
          _subject: "New " + source + " lead - trimoco.com",
          _template: "table",
          _captcha: "false",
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
        })
      });
      var d = await r.json().catch(function () { return {}; });
      if (r.ok && String(d.success) !== "false") {
        if (window.gtag) gtag("event", "generate_lead", { source: source });
        return true;
      }
    } catch (e) {}
    mailto(a, source);
    return false;
  };
})();
