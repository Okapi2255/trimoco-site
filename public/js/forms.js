/* Trimoco quote + chat form handler (no backend needed).
   Sends to FormSubmit (free). The FIRST real submission triggers a one-time
   activation email to info@trimoco.com - click "Activate" in it once.
   If the send fails, the visitor's email app opens with the details filled in. */
(function () {
  var TO = "info@trimoco.com";
  // Exact opt-in wording shown next to the combined call/text consent checkbox; stored with every submission as the consent record.
  var SMS_DISCLOSURE = "Optional: Yes, Trimoco Construction can call or text me at the number above about my estimate. I understand calls may come from Trimoco's AI assistant or other automated technology, that this isn't a condition of any purchase, and that I can opt out anytime. Msg frequency varies; msg & data rates may apply. Reply HELP for help, STOP to opt out. See our Privacy Policy (https://www.trimoco.com/privacy/) and Terms (https://www.trimoco.com/terms/).";
  var ENDPOINT = "https://formsubmit.co/ajax/" + TO; // TODO(owner): swap for Web3Forms/Formspree key if preferred
  function mailto(a, source) {
    var body = "Name: " + (a.name || "") + "\nPhone: " + (a.phone || "") + "\n\n" + (a.message || "") + "\n\n(" + source + ", " + location.href + ")";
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
          sms_consent: a.sms_consent === "yes" ? "yes" : "no",
          call_consent: a.sms_consent === "yes" ? "yes" : "no",
          sms_consent_timestamp: new Date().toISOString(),
          sms_consent_disclosure: SMS_DISCLOSURE,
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
