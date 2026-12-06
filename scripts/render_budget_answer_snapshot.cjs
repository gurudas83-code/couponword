// Use the deployed local search and evidence gates, not a second ranker.
"use strict";
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const root = process.argv[2], queries = JSON.parse(process.argv[3]);
const elements = new Map();
function element(id) {
  if (!elements.has(id)) elements.set(id, {
    hidden: false, value: "", innerHTML: "", textContent: "", dataset: {},
    addEventListener(){}, scrollIntoView(){}, focus(){}, querySelectorAll(){return [];},
  });
  return elements.get(id);
}
const window = {
  location:{hash:"",search:"",origin:"https://coupon-world.in"}, addEventListener(){},
  localStorage:{getItem(){return null;},setItem(){},removeItem(){}},
};
const document = {getElementById:element,querySelectorAll(){return [];},addEventListener(){}};
const supported = new Set(["mobile_research_catalogue.json", "india_sales_eight_research.json",
  "india_recent_manufacturer_research.json","india_18_budget_phone_research.json","mobile_research_preview.json","coupons.json"]);
function fetch(raw) {
  const url = new URL(raw, window.location.origin);
  const name = path.basename(url.pathname);
  if (url.origin !== window.location.origin || !supported.has(name)) throw Error("Unexpected snapshot request: " + raw);
  return Promise.resolve({ok:true,json:async()=>JSON.parse(fs.readFileSync(path.join(root,"data",name),"utf8"))});
}
(async()=>{
  const source = fs.readFileSync(path.join(root,"mobile-research-preview.js"),"utf8");
  vm.runInNewContext(source,{window,document,fetch,URL,URLSearchParams,console,Date,Map,Set});
  const engine = window.CouponWorldMobileResearch;
  await engine.ready;
  if (element("mobileResearchCatalogueCount").textContent === "Research catalogue unavailable") throw Error("Cannot load shortlist evidence");
  process.stdout.write(JSON.stringify(Object.fromEntries(queries.map(q=>[q,engine.budgetPicks(q)]))));
})().catch(e=>{ console.error(e); process.exitCode=1; });
