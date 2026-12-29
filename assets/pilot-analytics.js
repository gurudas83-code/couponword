/* One opt-in GA4 tag for public Coupon World pages. */
(function () {
  'use strict';
  var starter = document.currentScript;
  var id = starter && starter.getAttribute('data-cw-ga-id');
  if (!/^G-[A-Z0-9]{6,20}$/.test(id || '') ||
      window.location.origin !== 'https://coupon-world.in' ||
      window.cwAnalyticsInitialized) return;
  window.cwAnalyticsInitialized = true;

  var key = 'cw_analytics_choice_v1';
  var disable = 'ga-disable-' + id;
  var browserBlocks = navigator.globalPrivacyControl === true ||
    ['1', 'yes'].includes(navigator.doNotTrack) ||
    ['1', 'yes'].includes(window.doNotTrack) || window[disable] === true;
  var choice = '';
  try { choice = window.localStorage.getItem(key) || ''; } catch (_) {}
  var started = false;
  var privacyPath = '/guides/about-coupon-world/';
  var hi = (document.documentElement.lang || '').toLowerCase().indexOf('hi') === 0;
  var copy = hi ? {
    title: 'वैकल्पिक Analytics', line: 'साइट सुधारने के लिए विज़िट और स्टोर क्लिक गिनें?',
    allow: 'हाँ, अनुमति दें', deny: 'नहीं', link: 'गोपनीयता', on: 'Analytics चालू है।',
    off: 'Analytics बंद है।', blocked: 'ब्राउज़र की गोपनीयता सेटिंग के कारण Analytics बंद है।'
  } : {
    title: 'Optional analytics', line: 'Help us improve by counting visits and store clicks.',
    allow: 'Allow analytics', deny: 'No thanks', link: 'Privacy', on: 'Analytics is on.',
    off: 'Analytics is off.', blocked: 'Your browser privacy setting keeps analytics off.'
  };

  function start() {
    if (started || browserBlocks || choice !== 'allow') return;
    var searchKeys = Array.from(new URLSearchParams(window.location.search).keys());
    if (searchKeys.some(function (name) { return /^(q|s|search|query|keyword|search_term)$/i.test(name); }) ||
        (window.location.hash || '').indexOf('#mobileResearchSearch?') === 0) return;
    started = true;
    // Keep only campaign labels we publish. Never pass arbitrary parameters,
    // searches, hash fragments, full referrer paths or retailer URLs from here.
    var page = new URL(window.location.pathname, window.location.origin);
    var supplied = new URLSearchParams(window.location.search);
    var permitted = {
      utm_source: ['x', 'twitter', 'whatsapp', 'reddit', 'facebook', 'youtube', 'instagram'],
      utm_medium: ['organic_social', 'referral', 'share'],
      utm_campaign: ['price_gap_pilot', 'tv_calculator_pilot', 'six_guides', 'box_check', 'budget_total']
    };
    Object.keys(permitted).forEach(function (name) {
      var value = supplied.get(name);
      if (permitted[name].indexOf(value) >= 0) page.searchParams.set(name, value);
    });
    var referral = '';
    try {
      var incoming = new URL(document.referrer);
      if (incoming.protocol === 'https:' || incoming.protocol === 'http:') referral = incoming.origin;
    } catch (_) { /* Direct arrival. */ }

    window.dataLayer = window.dataLayer || [];
    window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
    window.gtag('consent', 'default', {
      analytics_storage: 'granted', ad_storage: 'denied',
      ad_user_data: 'denied', ad_personalization: 'denied'
    });
    window.gtag('js', new Date());
    window.gtag('config', id, {
      page_location: page.href, page_referrer: referral, send_page_view: false,
      allow_google_signals: false, allow_ad_personalization_signals: false
    });
    window.gtag('event', 'page_view', {
      send_to: id, page_location: page.href, page_referrer: referral
    });
    var google = document.createElement('script');
    google.async = true;
    google.referrerPolicy = 'strict-origin';
    google.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(id);
    document.head.appendChild(google);
    var events = document.createElement('script');
    events.src = '/assets/discovery-analytics.js?v=site-20261228';
    document.head.appendChild(events);
  }

  var panel = null;
  var preferences = document.getElementById('cw-analytics-preferences');
  function refresh() {
    if (preferences) {
      preferences.querySelector('[role="status"]').textContent = browserBlocks ? copy.blocked :
        (choice === 'allow' ? copy.on : copy.off);
      preferences.querySelectorAll('button').forEach(function (button) {
        button.disabled = browserBlocks || choice === button.getAttribute('data-cw-analytics-choice');
      });
    }
    if (panel) panel.hidden = !!choice || browserBlocks;
  }
  function select(value) {
    if (browserBlocks) return;
    choice = value;
    try { window.localStorage.setItem(key, choice); } catch (_) {}
    window[disable] = choice !== 'allow';
    if (started) window.gtag('consent', 'update', {analytics_storage: choice === 'allow' ? 'granted' : 'denied'});
    start();
    refresh();
  }
  function bind(root) {
    root.querySelectorAll('[data-cw-analytics-choice]').forEach(function (button) {
      button.addEventListener('click', function () { select(button.getAttribute('data-cw-analytics-choice')); });
    });
  }

  if (preferences) bind(preferences);
  if (!choice && !browserBlocks && !preferences) {
    panel = document.createElement('aside');
    panel.className = 'cw-analytics-choice';
    panel.setAttribute('aria-label', copy.title);
    // Static translations, never user or URL content. Nothing overlays the page.
    panel.innerHTML = '<strong>' + copy.title + '</strong><span>' + copy.line +
      ' <a href="' + privacyPath + '#privacy">' + copy.link + '</a></span><div>' +
      '<button type="button" data-cw-analytics-choice="allow">' + copy.allow + '</button>' +
      '<button type="button" data-cw-analytics-choice="deny">' + copy.deny + '</button></div>';
    var style = document.createElement('style');
    style.textContent = '.cw-analytics-choice{box-sizing:border-box;display:flex;align-items:center;flex-wrap:wrap;gap:.5rem 1rem;padding:.65rem 1rem;background:#12273e;color:#fff;font:14px/1.45 system-ui}.cw-analytics-choice[hidden]{display:none}.cw-analytics-choice a{color:#8cf1cd;text-decoration:underline}.cw-analytics-choice div{display:flex;gap:.5rem;flex-wrap:wrap}.cw-analytics-choice button{font:inherit;min-height:36px;padding:.25rem .7rem;border:1px solid #b4c4d3;border-radius:.45rem;background:#fff;color:#12273e;cursor:pointer}.cw-analytics-choice :focus-visible{outline:2px solid #8cf1cd;outline-offset:2px}';
    document.head.appendChild(style);
    document.body.appendChild(panel);
    bind(panel);
  }
  refresh();
  start();
  // Respect updated choices in another tab without sending duplicate page views.
  window.addEventListener('storage', function (event) {
    if (event.key !== key || browserBlocks) return;
    var previous = choice;
    choice = event.newValue || '';
    window[disable] = choice !== 'allow';
    if (started && previous !== choice) window.gtag('consent', 'update',
      {analytics_storage: choice === 'allow' ? 'granted' : 'denied'});
    start();
    refresh();
  });
})();
