// Homepage search helpers: spelling, ranges, product type and need lookups.
const assert = require("node:assert/strict");
require("./assets/cw-home-search.js");
const S = globalThis.CouponWorldHomeSearch;
const index = [
  {n: "Samsung Galaxy A56 5G", u: "/a", k: "phone"}, {n: "Samsung Galaxy S26 Ultra", u: "/b", k: "phone"},
  {n: "OnePlus 13", u: "/c", k: "phone"}, {n: "Samsung Galaxy Z Fold 8", u: "/d", k: "phone", t: "foldable folding"},
  {n: "Haier M70 55", u: "/e", k: "tv", t: "55 inch 55inch"}, {n: "Nothing Ear (a)", u: "/f", k: "earbuds", t: "noise cancelling anc"},
  {n: "Water- and dust-protected phones under ₹30,000", u: "/g", k: "guide"},
];
const vocab = S.vocabulary(index);
assert.equal(S.correct("samsun galxy a56", vocab), "samsung galaxy a56");
assert.equal(S.correct("onepluss", vocab), "oneplus");
for (const ok of ["samsung galaxy a56", "camera phone under 25000", "water proof", "phone under 20000"]) assert.equal(S.correct(ok, vocab), null, ok);
assert.equal(S.range("20000 to 25000"), "phone between 20000 and 25000");
assert.equal(S.range("20k-25k camera phone"), "camera phone between 20000 and 25000");
assert.equal(S.range("20-25k"), "phone between 20000 and 25000");
for (const no of ["8 to 12 gb ram", "iphone 17", "phone under 20000", "galaxy a56 vs a36"]) assert.equal(S.range(no), null, no);
assert.equal(S.category("55 inch tv"), "tv"); assert.equal(S.category('43" samsung'), "tv");
assert.equal(S.category("nothing earbuds"), "earbuds"); assert.equal(S.category("power bank"), "accessory");
assert.equal(S.category("6.7 inch phone"), "phone"); assert.equal(S.category("phone with charger"), "phone");
assert.equal(S.find(index, "s26 ultra", "phone")[0].u, "/b");
assert.equal(S.find(index, "foldable phone", "phone")[0].u, "/d");
assert.equal(S.find(index, "55 inch tv", "tv")[0].u, "/e");
assert.equal(S.find(index, "zzqq", "phone").length, 0);
assert.equal(S.guidesFor(index, "waterproof phone")[0].u, "/g");
console.log("home search: ok");
