/* Jutte site statistics: Azure Application Insights, without cookies or browser storage.
   Counts page views and clicks on links and buttons. Never reads what visitors type into forms.
   Skips visitors whose browser sends Do Not Track or Global Privacy Control. */
(function () {
  "use strict";
  var CONNECTION = "InstrumentationKey=fba5a4fe-2274-467a-acb9-308f008e7260;IngestionEndpoint=https://eastus2-3.in.applicationinsights.azure.com/;LiveEndpoint=https://eastus2.livediagnostics.monitor.azure.com/;ApplicationId=a017a742-2def-4d80-8237-9e36e95358fc";
  var sdk = window.Microsoft && window.Microsoft.ApplicationInsights;
  if (!sdk || CONNECTION.indexOf("InstrumentationKey=") !== 0) return;
  if (navigator.doNotTrack === "1" || window.doNotTrack === "1" || navigator.globalPrivacyControl === true) return;

  var ai;
  try {
    ai = new sdk.ApplicationInsights({
      config: {
        connectionString: CONNECTION,
        disableCookiesUsage: true,
        isStorageUseDisabled: true,
        enableSessionStorageBuffer: false,
        disableAjaxTracking: true,
        disableFetchTracking: true,
        disableCorrelationHeaders: true,
        enableAutoRouteTracking: false,
        autoTrackPageVisitTime: false,
        enableUnhandledPromiseRejectionTracking: true,
        extensionConfig: { AppInsightsCfgSyncPlugin: { blkCdnCfg: true } }
      }
    });
    ai.loadAppInsights();
  } catch (e) {
    return;
  }

  var page = location.pathname.replace(/\/index\.html$/, "/").replace(/\.html$/, "") || "/";
  var params = new URLSearchParams(location.search);
  var campaign = (params.get("r") || "").slice(0, 40);
  var common = { page: page };
  if (campaign) common.campaign = campaign;

  // Page URL without its query string, so outreach parameters aren't stored with the visit.
  ai.trackPageView({ name: document.title, uri: location.origin + location.pathname, properties: common });

  function props(extra) {
    var p = {};
    var k;
    for (k in common) p[k] = common[k];
    for (k in extra) p[k] = extra[k];
    return p;
  }

  function destination(a) {
    var href = a.getAttribute("href") || "";
    if (!href) return "";
    if (/^mailto:/i.test(href)) return "email";
    if (/^tel:/i.test(href)) return "phone";
    try {
      var u = new URL(href, location.href);
      return u.origin === location.origin ? (u.pathname.replace(/\.html$/, "") || "/") + u.hash : u.hostname;
    } catch (e) {
      return "";
    }
  }

  document.addEventListener("click", function (e) {
    var t = e.target && e.target.closest ? e.target.closest("a, button") : null;
    if (!t) return;
    var label = (t.getAttribute("data-track") || t.getAttribute("aria-label") || t.textContent || "")
      .replace(/\s+/g, " ").trim().slice(0, 60);
    ai.trackEvent({ name: "Click" }, props({
      label: label,
      element: t.tagName.toLowerCase(),
      destination: t.tagName === "A" ? destination(t) : ""
    }));
  }, { capture: true, passive: true });

  // For site.js: named events with non-personal details only (for example the risk level of a check).
  window.jtTrack = function (name, details) {
    try { ai.trackEvent({ name: String(name).slice(0, 60) }, props(details || {})); } catch (e) { /* ignore */ }
  };
})();
