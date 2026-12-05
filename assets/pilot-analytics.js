/* GA4 telemetry for selected entry points, without raw queries or retailer URLs. */
(function () {
  'use strict';
  var starter = document.currentScript;
  var id = starter && starter.getAttribute('data-cw-ga-id');
  if (!/^G-[A-Z0-9]{6,20}$/.test(id || '') ||
      window.location.origin !== 'https://coupon-world.in' ||
      navigator.globalPrivacyControl === true ||
      navigator.doNotTrack === '1' || window.doNotTrack === '1' ||
      window['ga-disable-' + id] === true || window.cwPilotAnalyticsStarted) return;
  window.cwPilotAnalyticsStarted = true;

  // Keep only the known campaign codes we supply. Ignore arbitrary URLs,
  // query text, hashes, identifiers, or TV calculator input values.
  var page = new URL(window.location.pathname, window.location.origin);
  var supplied = new URLSearchParams(window.location.search);
  var permitted = {
    utm_source: ['x', 'twitter', 'whatsapp', 'reddit', 'facebook'],
    utm_medium: ['organic_social', 'referral'],
    utm_campaign: ['price_gap_pilot', 'tv_calculator_pilot']
  };
  Object.keys(permitted).forEach(function (key) {
    var value = supplied.get(key);
    if (permitted[key].indexOf(value) >= 0) page.searchParams.set(key, value);
  });
  var referral = '';
  try {
    var incoming = new URL(document.referrer);
    if (incoming.protocol === 'https:' || incoming.protocol === 'http:') referral = incoming.origin;
  } catch (_) { /* Direct arrival. */ }

  window.dataLayer = window.dataLayer || [];
  window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
  // Preserve GA4's normal first page_view/session attribution, but supply a
  // sanitized page URL and origin-only referrer. No ad personalization.
  window.gtag('js', new Date());
  window.gtag('config', id, {
    page_location: page.href,
    page_referrer: referral,
    allow_google_signals: false,
    allow_ad_personalization_signals: false
  });
  var google = document.createElement('script');
  google.async = true;
  google.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(id);
  document.head.appendChild(google);

  // Load the same outbound event contract already used on the homepage.
  var events = document.createElement('script');
  events.src = '/assets/discovery-analytics.js?v=pilot-20261205';
  document.head.appendChild(events);
})();
