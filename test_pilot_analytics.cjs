'use strict';
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {runInNewContext} = require('node:vm');
const bootstrap = readFileSync('assets/pilot-analytics.js', 'utf8');
const eventCode = readFileSync('assets/discovery-analytics.js', 'utf8');

function simulate(navigator, opts = {}) {
  const scripts = [], events = {};
  const origin = opts.origin || 'https://coupon-world.in';
  const pathname = opts.pathname || '/seo/india-30-phone-price-watch.html';
  const search = opts.search || '?utm_source=x&utm_medium=organic_social&utm_campaign=price_gap_pilot&memo=private_address';
  const window = {
    location:{origin,pathname,search,hash:opts.hash || '#private_fragment',href:origin+pathname+search+'#private_fragment'}, innerWidth:390,
    localStorage:{getItem(){return opts.choice ?? 'allow'},setItem(){}},
    sessionStorage:{getItem(){return null},setItem(){}}, addEventListener(){}
  };
  const document = {
    documentElement:{lang:'en'}, getElementById(){return null},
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
const tags = '?utm_source=whatsapp&utm_medium=share&utm_campaign=tv_calculator_pilot';
const incoming = {pathname:'/hi/tvs/tv-size-calculator/', search:tags+'&memo=private_distance'};
assert.equal(simulate({}, {...incoming,choice:'deny'}).scripts.length,0);
const attributed = simulate({}, incoming);
runInNewContext(eventCode,attributed.realm);
attributed.events['cw-guide-result']({detail:'tv_result'});
attributed.events['cw-guide-result']({detail:'private_distance'});
const log = attributed.window.dataLayer.map(x=>Array.from(x));
assert.equal(log[2][2].page_location,'https://coupon-world.in'+incoming.pathname+tags);
const guideEvents = log.filter(x=>x[1]==='cw_guide_result');
assert.equal(guideEvents.length,1);
assert.equal(guideEvents[0][2].discovery_source,'whatsapp');
assert.equal(guideEvents[0][2].page_path,incoming.pathname);
assert(!JSON.stringify(log).includes('private_distance'));
const s = simulate({}, {repeat:true});
assert.equal(s.scripts.length,2);
assert.equal(s.scripts[0].src,'https://www.googletagmanager.com/gtag/js?id=G-EXAMPLE123');
assert.match(s.scripts[1].src,/\/assets\/discovery-analytics\.js/);
const conf = Array.from(s.window.dataLayer[2]);
assert.equal(conf[0],'config');
assert.equal(conf[2].page_location,'https://coupon-world.in/seo/india-30-phone-price-watch.html?utm_source=x&utm_medium=organic_social&utm_campaign=price_gap_pilot');
assert.equal(conf[2].page_referrer,'https://x.com');
assert.equal(conf[2].allow_ad_personalization_signals,false);
assert.equal(conf[2].send_page_view,false);
assert.equal(s.window.dataLayer.filter(record=>record[0]==='event'&&record[1]==='page_view').length,1);
assert.equal(simulate({}, {choice:'deny'}).scripts.length,0);
assert.equal(simulate({}, {search:'?q=private'}).scripts.length,0);
assert.equal(simulate({}, {hash:'#mobileResearchSearch?q=private'}).scripts.length,0);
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
console.log('PASS opted-in GA4 page views and retailer click, without personal URLs or a purchase claim');
