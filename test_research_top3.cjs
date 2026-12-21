// Offline regression: explicit Top 3 must use source-backed local matches
// without retailer API calls, imaginary stock, or a model-number "3" trap.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");

const catalogue = JSON.parse(fs.readFileSync("public/data/mobile_research_catalogue.json", "utf8"));
const recent = JSON.parse(fs.readFileSync("public/data/india_recent_manufacturer_research.json", "utf8"));
const audited = JSON.parse(fs.readFileSync("public/data/india_18_budget_phone_research.json", "utf8"));
const allCards = audited.model_cards.concat(audited.current_review_cards).filter(c => c.research_budget_reference).concat(catalogue.model_cards, recent.model_cards);
const preview = JSON.parse(fs.readFileSync("data/mobile_research_preview.json", "utf8"));
assert.equal(catalogue.model_cards.length, 232);

const elements = new Map();
function element(id) {
  if (!elements.has(id)) {
    elements.set(id, {
      id, value: "", innerHTML: "", textContent: "", hidden: false,
      addEventListener() {}, scrollIntoView() {}, focus() {},
    });
  }
  return elements.get(id);
}
let shoppingCalls = 0;
const window = {
  location: {hash: "", search: ""},
  addEventListener() {},
  localStorage: {getItem() { return null; }, setItem() {}, removeItem() {}},
  CouponWorldShoppingRecommend() { shoppingCalls++; },
};
const document = {
  getElementById: element,
  querySelectorAll() { return []; },
  addEventListener() {},
};
function fetch(url) {
  if (url.includes("mobile_research_catalogue")) return Promise.resolve({ok: true, json: async () => catalogue});
  if (url.includes("mobile_research_preview")) return Promise.resolve({ok: true, json: async () => preview});
  if (url.includes("/coupons.json")) return Promise.resolve({ok: true, json: async () => []});
  if (url.includes("india_recent_manufacturer_research")) return Promise.resolve({ok: true, json: async () => recent});
  if (url.includes("india_sales_eight_research") || url.includes("india_recent_manufacturer_research")) {
    return Promise.resolve({ok: true, json: async () => null});
  }
  if (url.includes("india_18_budget_phone_research")) return Promise.resolve({ok: true, json: async () => audited});
  throw new Error("Unexpected data request: " + url);
}
// Freeze this fixture's date, not production freshness handling.
let testNow = Date.parse("2026-12-05T12:00:00Z");
class FixtureDate extends Date { static now() { return testNow; } }
const context = vm.createContext({window, document, fetch, console, URL, URLSearchParams, Map, Set, Date: FixtureDate});
const previewSource = fs.readFileSync("mobile-research-preview.js", "utf8");
const cardMarker = "  function renderInventoryCard(card, compact) {";
assert(previewSource.includes(cardMarker));
vm.runInContext(previewSource.replace(cardMarker, "  window.__renderInventoryCardForTest = renderInventoryCard;\n" + cardMarker), context);
const evidenceCard = {
  ...catalogue.model_cards[0],
  specifications: {}, frozen_variant_ids: [],
  missing_specifications: ["gpu", "ip_rating", "display_resolution"],
  audit_extra_specifications: {
    gpu: {label: "GPU", value: "Verified graphics", source_url: "https://example.test/chip"},
    ip_rating: {label: "IP rating", value: "Not disclosed", status: "not_disclosed", source_url: "https://example.test/ip"},
    display_resolution: {label: "Display resolution", value: "Untrusted source", source_url: "http://example.test/display"}
  }
};
const evidenceHTML = window.__renderInventoryCardForTest(evidenceCard, false);
assert(evidenceHTML.includes("Verified graphics"));
const pendingLine = evidenceHTML.match(/<strong>Verification pending:<\/strong> ([^<]*)/)[1];
assert(!pendingLine.includes("GPU"), "confirmed audited GPU is not pending");
assert(pendingLine.includes("IP rating"), "not-disclosed evidence must remain pending");
assert(pendingLine.includes("Display resolution"), "non-HTTPS evidence must remain pending");

const appSource = fs.readFileSync("app.js", "utf8");
const routeStart = appSource.indexOf("function isExplicitTopThreeQuery(");
const routeEnd = appSource.indexOf('heroSearchButton.addEventListener("click"', routeStart);
assert(routeStart >= 0 && routeEnd > routeStart, "Existing hero search route not found");
let routedSearch = null;
const routeContext = vm.createContext({
  window: {CouponWorldMobileResearch: {
    isResearchQuery() { return false; },
    submit(query) { routedSearch = query; },
  }},
  document: {getElementById() { return {scrollIntoView() {}}; }},
});
vm.runInContext(appSource.slice(routeStart, routeEnd), routeContext);
assert.equal(vm.runInContext('submitMobileResearchIfApplicable("top 3 phones under 25000")', routeContext), true);
assert.equal(routedSearch, "top 3 phones under 25000");
assert.equal(vm.runInContext('submitMobileResearchIfApplicable("iPhone 13")', routeContext), false,
  "A normal model number must not be mistaken for Top 3");

(async () => {
  await new Promise(resolve => setImmediate(resolve));
  const research = window.CouponWorldMobileResearch;
  assert(research, "Existing research engine did not initialize");
  const matches = research.submit("top 3 phones under 25000");
  const first = element("mobileResearchResults").innerHTML;
  assert.match(first, /Research-Verified (?:Top 3|picks)/, "Top 3 must render India-exact evidence lane");
  assert((first.match(/class="research-top3-result"/g) || []).length <= 3);
  assert((first.match(/class="research-top3-result"/g) || []).length > 0, "25k must retain a sourced maker-India variant");
  assert.match(first, /Current price and selected budget range unverified|Dated reference in selected band/);
  assert.match(first, /Go to Amazon product|Search Amazon/);
  assert.match(first, /Go to Flipkart product|Search Flipkart/);
  assert.match(first, /not measured camera, gaming or battery superiority/);
  assert.match(first, /tag=guru07cc-21/);
  assert.equal(shoppingCalls, 0, "Research Top 3 must not make an external shopping/paid API call");

  // Budget Top 3 must never admit unpriced models just to fill three slots.
  for (const budget of [10000, 15000, 20000, 25000, 30000]) {
    research.submit("top 3 phones under " + budget);
    const budgetHtml = element("mobileResearchResults").innerHTML;
    const budgetPicks = (budgetHtml.match(/class="research-top3-result"/g) || []).length;
    const picks = Array.from(budgetHtml.matchAll(/class="research-top3-result"[\s\S]*?data-mobile-model-card="([^"]+)"/g), m => m[1]);
    assert.equal(picks.length, budgetPicks, budget + " all chosen phones must be parseable");
    for (const key of picks) {
      const card = allCards.find(m => m.model_key === key);
      assert(card && card.india_identity_evidence.status === "INDIA_EXACT_VARIANT_DOCUMENTED",
        key + " cannot be recommended without official Indian market evidence");
      const ref = card.research_budget_reference;
      assert(ref && card.india_identity_evidence.verified_variants.some(v =>
        v.ram_gb === ref.ram_gb && v.storage_gb === ref.storage_gb),
        key + " manufacturer RAM/storage must match priced RAM/storage");
    }

    const datedQualified = (budgetHtml.match(/Dated reference in selected band; current price unverified/g) || []).length;
    assert.equal(budgetPicks, datedQualified, budget +
      " must not rank a phone without a dated reference in its budget band");
    assert.doesNotMatch(budgetHtml, /Current price and selected budget range unverified/,
      budget + " has an unpriced phone incorrectly inside ranked Top 3");
    assert.match(budgetHtml, /Price-unknown phones appear separately below/,
      "Price unknown research must stay in a separate lane");
  }
  // No filler slot: Redmi A5 still has exact official specs, but its
  // previously published BigBasket price is now link-only under store terms.
  const a5 = allCards.find(m => m.model_key === "redmi|a5");
  assert(a5 && a5.india_identity_evidence.status === "INDIA_EXACT_VARIANT_DOCUMENTED");
  assert.equal(a5.retailer_listing_reference.public_price, false);
  assert.equal(a5.research_budget_reference, undefined,
    "The BigBasket price must not leak into the ranking data or displayed price");
  for (const cap of [10000, 15000, 20000, 25000, 30000]) {
    research.submit("top 3 phones under " + cap);
    const markup = element("mobileResearchResults").innerHTML;
    const ranked = Array.from(markup.matchAll(/class="research-top3-result"[\s\S]*?data-mobile-model-card="([^"]+)"/g), m => m[1]);
    assert.equal(ranked.length, cap === 10000 ? 2 : 3,
      cap + " should show only policy-eligible dated variants");
    assert(!ranked.includes("redmi|a5"), "Link-only A5 must not fill a priced Top 3 slot");
  }
  research.submit("top 3 phones under 30000");
  assert.match(element("mobileResearchResults").innerHTML, /data-mobile-model-card="vivo\|t5x 5g"/,
    "Display deduplication must keep the verified India record over its weaker spelling alias");
  assert.match(element("mobileResearchResults").innerHTML, /data-research-compare-picks/);

  research.submit("top 3 phones under 10000");
  const lowerBudget = element("mobileResearchResults").innerHTML;
  assert.match(lowerBudget, /Research-Verified (?:Top 3|picks)/);
  assert((lowerBudget.match(/class="research-top3-result"/g) || []).length <= 3);
  assert.match(lowerBudget, /Additional relevant phones|Price-unknown phones appear separately below/);

    research.submit("top 3 phones under 15000");
  const midBudget = element("mobileResearchResults").innerHTML;
  assert.match(midBudget, /Research-Verified (?:Top 3|picks)/);
  assert((midBudget.match(/class="research-top3-result"/g) || []).length <= 3);
  const midRanked = Array.from(midBudget.matchAll(/class="research-top3-result"[\s\S]*?data-mobile-model-card="([^"]+)"/g), m => m[1]);
  assert(!midRanked.includes("oppo|a5x"),
    "Wrong A5x 4G/5G reference must never become a Top 3 research recommendation");

  for (const query of ["top three phones under 15000", "टॉप ३ मोबाइल १५००० के अंदर"]) {
    research.search(query);
    const translated = Array.from(element("mobileResearchResults").innerHTML.matchAll(/class="research-top3-result"[\s\S]*?data-mobile-model-card="([^"]+)"/g), m => m[1]);
    assert.deepEqual(translated, midRanked, query + " must reach the normal Top 3 sorter");
  }
  routeContext.window.CouponWorldMobileResearch.isResearchQuery = research.isResearchQuery;
  assert.equal(vm.runInContext('submitMobileResearchIfApplicable("Karbonn Rebel 4G")', routeContext), true);
  assert.equal(routedSearch, "Karbonn Rebel 4G");
  const five = [
    ["Infinix Smart 20 4G", "infinix|smart 20 4g", "infinix-smart-20-4g"],
    ["Lava Bold N2 5G", "lava|bold n2 5g", "lava-bold-n2-5g"],
    ["Lava Shark 2 5G", "lava|shark 2 5g", "lava-shark-2-5g"],
    ["Karbonn Rebel 4G", "karbonn|rebel", "karbonn-rebel-4g"],
    ["POCO C85 5G", "poco|c85 5g", "poco-c85-5g"],
  ];
  assert.equal(audited.current_review_cards.length, five.length);
  for (const [name, key, slug] of five) {
    const results = research.search(name);
    assert.equal(results.filter(i => i.card.model_key === key && i.card.current_budget_review).length, 1, name);
    assert.match(element("mobileResearchResults").innerHTML, new RegExp('href="/phones/under-15000/' + slug + '/"'));
    const ranked = research.search("top 3 " + name + " under 15000");
    const supplied = audited.current_review_cards.find(c => c.model_key === key);
    if (!supplied.research_budget_reference) {
      assert(!ranked.some(i => i.card.model_key === key), name + " should not rank without current review evidence");
      assert.equal((element("mobileResearchResults").innerHTML.match(/class="research-top3-result"/g) || []).length, 0, name);
    }
    assert(!ranked.some(i => i.card.model_key === "lava|bold n2"), name + " must not accidentally rank the 4G sibling");
  }
  const c85 = research.search("POCO C85 5G").find(i => i.card.model_key === "poco|c85 5g");
  assert.match(c85.card.specifications.chipset.value, /Dimensity 6300/);
  assert.doesNotMatch(c85.card.specifications.chipset.value, /G81/);
  assert.equal(research.search("Lava Bold N2 5G").filter(i => i.card.model_key === "lava|bold n2").length, 0);

  const eligibleAudited = audited.model_cards.filter(c => c.research_budget_reference);
  assert.equal(eligibleAudited.length, 4);
  assert(eligibleAudited.some(c => midRanked.includes(c.model_key)), "A reviewed audit model can earn an ordinary Top 3 slot");
  assert(eligibleAudited.every(c => !c.purchase_eligible && !c.current_stock_verified && !c.current_price_verified));
  const auditMatches = research.search("top 3 phones under 15000");
  for (const card of eligibleAudited) {
    assert(auditMatches.some(item => item.card.model_key === card.model_key),
      card.model_key + " must compete in the normal ranked query, not an isolated list");
  }
  let result = research.search("top 3 poco m7 pro 5g under 15000 6gb 128gb ois");
  assert(result.some(item => item.card.model_key === "poco|m7 pro"));
  const proHtml = element("mobileResearchResults").innerHTML;
  assert.match(proHtml, /class="research-top3-result"[\s\S]*?data-mobile-model-card="poco\|m7 pro"/);
  assert.match(proHtml, /Audited listing source/);
  assert.match(proHtml, /Current price and stock not verified/);
  assert.doesNotMatch(proHtml, /Current verified listing:/);
  result = research.search("top 3 poco m7 pro 5g under 15000 8gb 256gb ois");
  assert(!result.some(item => item.card.model_key === "poco|m7 pro"), "must not cross-match RAM/storage");
  result = research.search("top 3 poco m7 pro 5g under 14999 6gb 128gb");
  assert(!result.some(item => item.card.model_key === "poco|m7 pro"), "under excludes price equal to cap");
  for (const unavailable of ["poco x6 neo 5g", "infinix note 40x 5g", "samsung galaxy a16 5g"]) {
    result = research.search("top 3 " + unavailable + " under 15000");
    assert.equal((element("mobileResearchResults").innerHTML.match(/class="research-top3-result"/g) || []).length, 0,
      unavailable + " must not earn a dated-budget recommendation on unsupported proof");
  }
  try {
    testNow = Date.parse("2027-01-04T00:00:00Z");
    assert(!research.search("top 3 poco m7 pro 5g under 15000 6gb 128gb").some(item => item.card.model_key === "poco|m7 pro"),
      "expired audit reference must not pass a new query on an open tab");
  } finally { testNow = Date.parse("2026-12-05T12:00:00Z"); }

    research.submit("top three battery phones");
  const second = element("mobileResearchResults").innerHTML;
  assert.match(second, /Research-Verified Top 3|Research-Verified picks \([0-3]\/3 available\)/);
  assert.equal(shoppingCalls, 0);

  // Phone (3) is a real model name; the top-three instruction detector
  // must never reinterpret the isolated model number as a rank request.
  research.search("Nothing Phone (3)");
  const named = element("mobileResearchResults").innerHTML;
  assert.doesNotMatch(named, /Research-Verified Top 3/);

  assert(research.prefersBudgetAnswer("best camera phone under 20000"));
  assert(!research.prefersBudgetAnswer("iPhone 16 under 40000"));
  assert(!research.prefersBudgetAnswer("compare POCO M7 and Galaxy F06 under 15000"));
  const combined = research.budgetPicks("top 3 phones from 10000 to below 20000");
  assert(combined.length <= 3 && combined.length > 0);
  assert(combined.every(p=>10000<=p.price && p.price<20000 && p.ram && p.storage));
  assert(combined.every((p,index)=>p.rank===index+1 && p.order.total>=2));
  research.submit("top 3 phones from 10000 to below 20000");
  assert.match(element("mobileResearchResults").innerHTML, /How this order is decided/);
  assert.match(element("mobileResearchResults").innerHTML, /<strong>#1<\/strong>/);
  research.submit("phone under 20000");
  const normal = element("mobileResearchResults").innerHTML;
  assert.doesNotMatch(normal, /Research-Verified Top 3/);
  assert.match(normal, /not a verified Top-3 recommendation/);
  console.log("PASS: local Research-Verified Top 3, source gate, budget warning, retailer searches, no paid calls, model 3 identity, normal research unaffected");
})().catch(error => {console.error(error); process.exitCode = 1;});

// A tab left open overnight must not keep presenting an expired quote as recent.
{
  const now = Date.now();
  function tile(date) {
    const slots = {'[data-watch-amount]': {textContent: '₹12,499'}, '[data-watch-status]': {textContent: 'Retailer stock observed'}};
    return {getAttribute() {return date;}, querySelector(s) {return slots[s];}, classList: {add() {}}, slots};
  }
  const fresh = tile(new Date(now - 3600000).toISOString());
  const stale = tile(new Date(now - 37 * 3600000).toISOString());
  const future = tile(new Date(now + 60000).toISOString());
  vm.runInNewContext(fs.readFileSync('assets/cw-shopping-experience.js', 'utf8'), {
    document: {querySelectorAll() {return [fresh, stale, future];}, addEventListener() {}},
    window: {setInterval() {}}, Date, Number,
  });
  assert.equal(fresh.slots['[data-watch-amount]'].textContent, '₹12,499');
  assert.equal(stale.slots['[data-watch-amount]'].textContent, 'Check current price');
  assert.equal(future.slots['[data-watch-amount]'].textContent, 'Check current price');
}
