'use strict';
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {runInNewContext} = require('node:vm');
const bootstrap = readFileSync('assets/pilot-analytics.js', 'utf8');
const eventCode = readFileSync('assets/discovery-analytics.js', 'utf8');

function simulate(navigator, opts = {}) {
  const scripts = [], events = {};
  const origin = opts.origin || 'https://coupon-world.in';
  const pathname = '/seo/india-30-phone-price-watch.html';
  const search = '?utm_source=x&utm_medium=organic_social&utm_campaign=price_gap_pilot&q=private_address';
  const window = {
    location:{origin,pathname,search,href:origin+pathname+search+'#private_fragment'}, innerWidth:390,
    sessionStorage:{getItem(){return null},setItem(){}}, addEventListener(){}
  };
  const document = {
    referrer:'https://x.com/another-user/status/123?secret=token',
    currentScript:{getAttribute(){return 'G-EXAMPLE123'}},
    createElement(){return {}},head:{appendChild(el){scripts.push(el)}},
    addEventListener(type,handler){events[type]=handler}
  };
  const realm={window,document,navigator,URL,URLSearchParams,Date,Number,Math,JSON,encodeURIComponent};
  runInNewContext(bootstrap,realm);
  if (opts.repeat) runInNewContext(bootstrap,realm);
  return {window, scripts, events, realm};
}
assert.equal(simulate({doNotTrack:'1'}).scripts.length,0);
assert.equal(simulate({globalPrivacyControl:true}).scripts.length,0);
assert.equal(simulate({}, {origin:'http://localhost:8000'}).scripts.length,0);
const s = simulate({}, {repeat:true});
assert.equal(s.scripts.length,2);
assert.equal(s.scripts[0].src,'https://www.googletagmanager.com/gtag/js?id=G-EXAMPLE123');
assert.match(s.scripts[1].src,/\/assets\/discovery-analytics\.js/);
const conf = Array.from(s.window.dataLayer[1]);
assert.equal(conf[0],'config');
assert.equal(conf[2].page_location,'https://coupon-world.in/seo/india-30-phone-price-watch.html?utm_source=x&utm_medium=organic_social&utm_campaign=price_gap_pilot');
assert.equal(conf[2].page_referrer,'https://x.com');
assert.equal(conf[2].allow_ad_personalization_signals,false);
runInNewContext(eventCode,s.realm);
s.events.click({target:{closest(q){
  return q === 'a[href]' ? {href:'https://www.amazon.in/dp/B0PHONE?tag=private_tag'} : null;
}}});
const records = s.window.dataLayer.map(record=>Array.from(record));
const outbound = records.find(r=>r[1]==='cw_retailer_outbound');
assert(outbound);
assert.equal(outbound[2].discovery_source,'x');
assert.equal(outbound[2].retailer,'amazon.in');
assert.equal(outbound[2].listing_type,'retailer_page');
assert(!JSON.stringify(records).match(/private_|B0PHONE|another-user|secret/));
assert(!records.some(r=>r[1]==='purchase'));
console.log('PASS targeted GA4 entry pages and retailer click, without personal URLs or a purchase claim');
