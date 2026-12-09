const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const script = fs.readFileSync(path.join(__dirname, "mobile-research-preview.js"), "utf8");
const start = script.indexOf("  function specNumbers(");
const end = script.indexOf("  var SPEC_ICONS", start);
assert(start >= 0 && end > start, "production spec-sheet functions missing");
const covers = vm.runInNewContext(script.slice(start, end) + "\nspecCovered", {});

const source = "https://support.apple.com/en-in/121031";
const terse = {label:"Refresh rate", value:"120 Hz", source};
const complete = {label:"Display refresh rate detail", value:"ProMotion adaptive refresh rates up to 120 Hz", source};
for (const input of [[terse, complete], [complete, terse]]) {
 assert.deepEqual(input.filter(row => !covers(row, input)), [complete]);
}
const corroborating = {...complete, source:"https://example.org/test"};
assert.equal(covers(terse, [terse, corroborating]), false);
console.log("Connected Finder spec-sheet duplicate resolution preserves source and richer value.");

const iqoo = "https://www.iqoo.com/in/products/z11-Lite-44w";
const incoming = {label:"Wired charging", value:"Up to 44 W FlashCharge", source:iqoo};
const outgoing = {label:"Reverse charging", value:"Up to 6 W output (5 V / 1.2 A) on the India Z11 Lite 44W 5G.", source:iqoo};
for (const input of [[incoming, outgoing], [outgoing, incoming]]) {
 assert.deepEqual(input.filter(row => !covers(row, input)), input);
}
