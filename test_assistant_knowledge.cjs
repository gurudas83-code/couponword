"use strict";
/* The on-site assistant must recognise every published product and term, survive
   unclear speech, and never invent an answer. Usage: node test_assistant_knowledge.cjs public */
const fs = require("node:fs"), vm = require("node:vm"), path = require("node:path"), assert = require("node:assert/strict");
const root = process.argv[2] || "public";
const box = {console};
vm.runInNewContext(fs.readFileSync(path.join(__dirname, "assets/cw-knowledge-answer.js"), "utf8"), box);
const knowledge = JSON.parse(fs.readFileSync(path.join(root, "data/assistant_knowledge.json"), "utf8"));
const engine = box.CouponWorldKnowledge.build(knowledge);
const ask = (q, memory) => engine.answer(q, Object.assign({hindi: true}, memory));
const names = (a) => (a && a.products || []).map((p) => p.row.n).join(" | ");
const words = (a) => a ? a.paragraphs.join(" ") : "";

function share(label, rows, question, right, floor) {
  const bad = rows.filter((row) => !right(ask(question(row)), row));
  assert(1 - bad.length / rows.length >= floor, `${label}: ${bad.length}/${rows.length} missed, e.g. ${bad.slice(0, 5).map((b) => b.n || b).join(", ")}`);
}
const named = (a, row) => !!a && a.products.some((p) => p.row.u === row.u);
const stammer = (s) => s.split(" ").map((w) => /^[a-z]{4,}/i.test(w) ? `${w.slice(0, 2)} ${w.slice(0, 2)} ${w}` : w).join(" ");
const slur = (s) => s.toLowerCase().replace(/s(?!h)/g, "t").replace(/r/g, "l");
share("phone names", knowledge.phones, (p) => p.n + " ki battery", named, .97);
share("stammered phone names", knowledge.phones, (p) => stammer(p.n) + " ki battery", named, .97);
share("slurred phone names", knowledge.phones, (p) => slur(p.n) + " ki battery", named, .8);
share("TV names", knowledge.tvs, (p) => p.n + " tv", named, .95);
share("earbud names", knowledge.buds, (p) => p.n + " earbuds battery", named, .95);
share("glossary words", knowledge.terms.flatMap((t) => t.a.filter((a) => !/^ip\d/.test(a)).map((a) => ({n: a, t}))),
  (r) => r.n + " kya hota hai", (a, r) => words(a).includes(r.t.hi.slice(0, 40)), .97);
share("questions about the site", knowledge.site.flatMap((s) => s.a), (q) => q, (a) => a && a.kind === "site", .98);

// Real spoken questions, unclear ones included.
assert.match(names(ask("सै सै सैमसंग ए छप्पन की बैटरी कितनी है")), /Galaxy A56/);
assert.match(names(ask("तैमतंग गैलेक्ती ए छप्पन की बैटली")), /Galaxy A56/);
assert.match(names(ask("लेडमी नोट चौदह की बैतली")), /Redmi Note 14/);
assert.match(names(ask("वन प्लस तेरह और तेरह आर में कौन अच्छा है")), /OnePlus 13 \| OnePlus 13R/);
assert.match(names(ask("redmi not 14 camra")), /Redmi Note 14/);
assert.match(words(ask("एमोलेट क्या होता है")), /पिक्सल/);
assert.match(words(ask("एच डी एम आई टू पॉइंट वन क्या है")), /PS5/);
assert.match(words(ask("8 फुट दूर से कितने इंच का टीवी")), /55 इंच/);
assert.equal(ask("oled aur qled me kya farak hai").kind, "difference");
// A follow-up keeps the phone; a new name replaces it.
const first = ask("Galaxy A56 का कैमरा");
assert.match(names(ask("और इसकी बैटरी", {products: first.products})), /Galaxy A56/);
const both = ask("Galaxy A36 और A56 में क्या फर्क है");
assert.match(words(ask("और इनकी बैटरी", {products: both.products})), /A36[\s\S]*A56/);
// Answer in the language that was asked.
assert.equal(ask("what is OIS").hindi, false);
assert.equal(ask("OIS kya hota hai").hindi, true);

// Never invent: unknown models, unrecorded facts, off-topic and noise.
assert.equal(ask("iphone 29 ki battery").kind, "missing");
assert.match(words(ask("iphone 29 ki battery")), /दर्ज नहीं/);
["आज मौसम कैसा है", "who is the prime minister", "लाल बत्ती अ ब स"].forEach((q) => assert.equal(ask(q).kind, "unknown", q));
// Budget searches still go to the existing finder.
["पंद्रह हजार में कैमरा फोन", "20000 me gaming phone", "camera phone under 20000"].forEach((q) => assert.equal(ask(q), null, q));
// Words our own pages use are never "corrected" into something else.
["qe", "qh"].forEach((k) => knowledge.general[k].forEach((r) => assert.equal(engine.understand(r[0]).fixed.length, 0, r[0])));
// A fact printed anywhere on the list of all phones is known to the assistant.
const list = fs.readFileSync(path.join(root, "phones/all/index.html"), "utf8"), shown = {};
for (const m of list.matchAll(/<article class="repo-phone"([^>]*)>.*?<h3>(?:<a[^>]*>)?([^<]+)/gs)) shown[m[2].replace(/&amp;/g, "&")] = Object.fromEntries(["mah", "hz", "w"].map((key, i) => [key, (m[1].match(/data-f="([^"]*)"/) || ["", ""])[1].split("|")[i]]).filter((a) => /^\d+$/.test(a[1] || "")));
[["mah", "ki battery kitni hai", (v) => Number(v).toLocaleString("en-IN")], ["w", "ki charging kitne watt ki hai", (v) => v + " W"], ["hz", "ka refresh rate kitna hai", (v) => v + " Hz"]].forEach(([key, question, value]) =>
  share("known " + key, knowledge.phones.filter((p) => shown[p.n] && shown[p.n][key]), (p) => p.n + " " + question, (a, p) => named(a, p) && words(a).includes(value(shown[p.n][key])), .99));
// Budget with a measurable wish, cheapest, brand and launch questions are answered from records.
const cheap = ask("15000 ke andar sabse badi battery");
assert.equal(cheap.kind, "list"); assert.match(words(cheap), /15,000/); assert(cheap.cards.length > 2);
assert(ask("sabse sasta 5G phone").cards[0].price.includes("₹"));
assert.match(words(ask("samsung ke kitne phone hain")), /Samsung/);
assert.equal(ask("naya phone kaun sa aaya hai").kind, "news");
assert.equal(ask("iphone se accha phone kaun sa hai"), null);
assert.match(names(ask("iphone se ki battery")), /iPhone SE/);
assert.match(words(ask("Lava Bold N2 5G ka processor")), /T8200/);
assert.match(words(ask("Lava Bold N2 ki battery")), /5,000/);
// Speech gives several guesses: the one naming a real phone wins.
assert.equal(engine.pick(["सब संग ए छप्पन", "samsung a56"]), "samsung a56");
// Every link the assistant can give exists in this build.
const missing = new Set();
const visit = (u) => { const f = u.split("#")[0]; if (!fs.existsSync(path.join(root, f, f.endsWith("/") ? "index.html" : ""))) missing.add(u); };
["phones", "tvs", "buds", "terms"].forEach((g) => knowledge[g].forEach((r) => { visit(r.u); if (r.h) visit("/hi" + r.u); }));
knowledge.site.forEach((s) => visit(s.u));
["/hi/tvs/tv-size-calculator/", "/tvs/tv-size-calculator/", "/tvs/how-to-choose/", "/accessories/earbuds-20/", "/hi/tvs/", "/phones/all/", "/hi/guides/smartphone-buying-guide/", "/hi/guides/earbuds-buying-guide/"].forEach(visit);
// Match both language calculators, including the boundaries between panel sizes.
for (const prefix of ["", "/hi"]) {
  const html = fs.readFileSync(path.join(root, prefix, "tvs/tv-size-calculator/index.html"), "utf8");
  const sizes = JSON.parse(html.match(/const sizes = (\[[^\]]+\])/)[1]);
  const factor = Number(html.match(/const target = distanceIn \* ([.\d]+)/)[1]);
  assert.deepEqual(knowledge.tvSizing, {sizes, factor});
  for (let inches = 24; inches <= 480; inches++) {
    const ft = Math.floor(inches / 12), extra = inches % 12;
    const q = prefix ? ft + " फ़ुट " + (extra ? extra + " इंच " : "") + "पर कितने इंच का TV लें?" :
      "What size TV for " + ft + " ft " + extra + " in?";
    const size = sizes.filter(s => s <= inches * factor).pop() || sizes[0];
    const reply = ask(q);
    assert(words(reply).includes(size + (prefix ? " इंच" : "-inch")), q + " " + words(reply));
    assert.equal(reply.links[0].url, prefix + "/tvs/tv-size-calculator/");
  }
}
for (const q of ["६ फीट ६ इंच टीवी", "6.5 फीट टीवी", "6ft 6in TV", "6′6″ टीवी"]) {
  assert.match(words(ask(q)), /48 इंच/, q);
}
for (const q of ["6 feet 12 inches TV", "6.5 feet 3 inches TV", "40 ft 1 inch TV", "8 ft wall TV size", "8 se 10 feet TV", "8 to 10 feet TV"]) {
  assert.doesNotMatch(words(ask(q)), /\d+-inch TV|\d+ इंच से शुरुआत/, q);
}
assert.match(words(ask("6 फूट 6 इंच पर टीवी")), /48 इंच/);
assert.match(words(ask("What size TV for 2 metres?")), /48-inch/);
assert.match(words(ask("What size TV for 2.5m?")), /55-inch/);
assert.match(words(ask("BGMI aur college ke liye kaunsa phone le")), /FPS/);
assert.match(words(ask("8 feet 55 inch TV")), /55 इंच/);
assert.match(words(ask("75 इंच TV की लंबाई-चौड़ाई कितनी होती है?")), /166.*93/);
assert.match(words(ask("5000 mAh बैटरी कितने घंटे चलती है?")), /14 घंटे 48 मिनट.*19 घंटे 59 मिनट/);
assert.match(words(ask("BGMI और कॉलेज, दोनों के लिए कौन सा लें?")), /FPS/);
assert.match(words(ask("Are prices guaranteed?")), /dated/i);
assert.match(words(ask("How long does a 7000mAh battery last?")), /capacity/i);
assert.doesNotMatch(words(ask("6000 mAh कितने घंटे चलती है?")), /Galaxy A36/);
const affordable = ask("5G phones with 5000 mAh under 20000");
assert(affordable.cards.length > 0);
for (const card of affordable.cards) {
  const row = knowledge.phones.find(p => p.n === card.name);
  assert(row.budgetOk && !row.o && row.p[0] < 20000 && /^5G/i.test(row.s.net), card.name);
}
assert.match(words(ask("EP-T2510N में केबल मिलती है?")), /EP-T2510N.*नहीं.*EP-T2510X.*USB-C/);
assert.match(words(ask("Does the EP-T2510X come with a cable?")), /EP-T2510N without.*EP-T2510X with/);
// The assistant must return the exact published answer and source, including new FAQs.
for (const [q, a, url] of [...knowledge.general.qh, ...knowledge.general.qe]) {
  const reply = ask(q);
  assert.equal(words(reply), a, q);
  assert.equal(reply.links[0].url, url, q);
  visit(url);
}
for (const q of knowledge.clarify) assert.equal(ask(q).kind, "unknown", q);
// A pack is a different fact from the phone's maximum wired charging speed.
const packs = knowledge.phones.filter(x => x.pack);
assert(packs.length >= 100);
for (const prefix of ["", "/hi"]) {
  const guide = fs.readFileSync(path.join(root, prefix, "guides/charger-in-box/index.html"), "utf8");
  assert.equal(packs.length, (guide.match(/<span [^>]*data-box-state=/g) || []).length);
  for (const r of packs) {
    const {state, jump, watts, limit} = r.pack;
    const tag = guide.match(new RegExp('<span id="' + jump + '"[^>]+>'))[0];
    for (const [k,v] of Object.entries({state, watts, limit})) assert(tag.includes('data-box-' + k + '="' + v + '"'), r.n);
    const q = prefix ? r.n + " के डिब्बे में चार्जर मिलता है?" : "Does " + r.n + " come with a charger in the box?";
    const reply = ask(q);
    assert.equal(reply.links[0].url, prefix + "/guides/charger-in-box/#" + jump, q);
    assert.equal(reply.products[0].row.u, r.u);
    const mark = {yes: ["includes a charger", "चार्जर मिलता है"], no: ["excludes the charger", "चार्जर नहीं मिलता"], unlisted: ["does not confirm", "पुष्टि नहीं हुई"]};
    assert(words(reply).includes(mark[state][prefix ? 1 : 0]), q);
    if (watts) assert(words(reply).includes(watts + " W"), q);
    if (state === "yes" && !watts) assert(words(reply).includes(prefix ? "रेटिंग की पुष्टि नहीं हुई" : "wattage is unconfirmed"), q);
    if (limit) assert(words(reply).includes(limit + " W"), q);
    visit(reply.links[0].url);
    if (prefix) assert.equal(ask(r.n + " ke box me charger milta hai kya?").products[0].row.u, r.u);
  }
}
assert.match(words(ask("POCO M7 5G ke box me charger hai?")), /33 W.*18 W/);
assert.match(words(ask("Galaxy A56 के साथ चार्जर मिलता है?")), /चार्जर नहीं मिलता/);
assert.match(words(ask("क्या vivo T4x 5G के साथ चार्जर मिलता है?")), /चार्जर मिलता है/);
assert.equal(ask("Does iPhone 29 come with a charger in the box?").kind, "missing");
assert.equal(ask("Galaxy A56 charging speed").kind, "spec");
assert.deepEqual([...missing], []);
console.log("PASS assistant knowledge:", knowledge.phones.length, "phones,", knowledge.tvs.length, "TVs,", knowledge.buds.length, "earbuds,", knowledge.terms.length, "terms");
