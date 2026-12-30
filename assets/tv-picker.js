"use strict";
const HI = document.documentElement.lang.startsWith("hi");
const L = HI ? {shown: (count, total) => `${total} में से ${count} TV दिख रहे हैं`, empty: "कोई TV नहीं मिला। फ़िल्टर हटाएँ या बदलें।", picked: " TV चुने", search: "Amazon पर खोजें", listing: "Amazon की लिस्टिंग", none: "दर्ज नहीं", model: "मॉडल", rows: {Resolution: "रेज़ोल्यूशन", HDMI: "HDMI", "With stand (W × H × D)": "स्टैंड सहित (चौ × ऊँ × ग)", Size: "साइज़", Panel: "पैनल", Refresh: "रिफ़्रेश रेट", "Gaming input": "गेमिंग इनपुट", HDR: "HDR", OS: "स्मार्ट OS", Sound: "आवाज़"}, storeRow: "दुकान"}
    : {shown: (count, total) => `${count} of ${total} TVs shown`, empty: "No TVs match. Change or clear the filters.", picked: " TVs picked", search: "Amazon search", listing: "Amazon listing", none: "Not documented", model: "Model", rows: {Resolution: "Resolution", HDMI: "HDMI", "With stand (W × H × D)": "With stand (W × H × D)", Size: "Size", Panel: "Panel", Refresh: "Refresh", "Gaming input": "Gaming input", HDR: "HDR", OS: "OS", Sound: "Sound"}, storeRow: "Store"};

// Hero video tabs: swap the clip and poster, then play.
const heroVideo = document.querySelector("#tv-guide-video");
for (const tab of document.querySelectorAll(".vtabs button")) {
    tab.addEventListener("click", () => {
        for (const other of document.querySelectorAll(".vtabs button")) other.setAttribute("aria-pressed", String(other === tab));
        heroVideo.poster = tab.dataset.poster;
        heroVideo.querySelector("source").src = tab.dataset.src;
        heroVideo.load();
        heroVideo.play().catch(() => {});
    });
}
const picker = document.querySelector("#tv-picker");
const cards = [...document.querySelectorAll("#grid .tv50-card")];
const groups = [...document.querySelectorAll(".tv-size-group")].map(el => ({
    el, cards: [...el.querySelectorAll(".tv50-card")], count: el.querySelector("[data-group-count]")
}));
const panelButtons = [...document.querySelectorAll("[data-tv-panel]")];
const filterStatus = document.querySelector("#tv-filter-status");
const clearBudget = document.querySelector("#tv-budget-clear");
const emptyBudget = HI ? "इस बजट में आपके फ़िल्टर से कोई दर्ज कीमत नहीं मिली। बाकी TV देखने के लिए सिर्फ बजट हटाएँ।"
    : "No recorded prices match this budget and your filters. Clear just the budget to see more TVs.";
const modelLabel = HI ? " मॉडल" : " models";
const keys = ["distance", "use", "hz", "size", "panel", "room", "budget"];
const normalize = text => text.toLowerCase().replace(/[^\p{L}\p{N}\p{M}]+/gu, "");
const searchKeys = cards.map(card => normalize(card.querySelector("h3").textContent + " " +
    (card.querySelector(".tv-model-code")?.textContent || "") + " " + (card.querySelector("h3 a")?.pathname || "")));
const compare = document.querySelector("#tv-compare");
const bar = document.querySelector("#compare-bar");

function applyFilters(readUrl = false) {
    const params = new URLSearchParams(location.search);
    if (readUrl) {
        for (const key of keys) picker.elements[key].value = params.get(key) || "";
    }
    const { distance, use, hz, size, model, panel, room, budget } = picker.elements;
    const words = model.value.trim().split(/\s+/).map(normalize).filter(Boolean);
    if (distance.value) size.value = "";
    const band = distance.selectedOptions[0];
    const filtering = words.length > 0 || keys.some(key => Boolean(picker.elements[key].value));
    let count = 0;
    for (const [index, card] of cards.entries()) {
        const inches = Number(card.dataset.size);
        const outsideBand = distance.value && (inches < Number(band.dataset.min) ||
            (band.dataset.max && inches > Number(band.dataset.max)));
        card.hidden = Boolean((distance.value ? outsideBand : size.value && card.dataset.size !== size.value) ||
            (use.value && !card.dataset.use.split(" ").includes(use.value)) ||
            (panel.value && card.dataset.panel !== panel.value) ||
            (room.value === "bright" && !card.dataset.use.split(" ").includes("bright")) ||
            (room.value === "dim" && card.dataset.panel !== "oled") ||
            (budget.value && (!card.dataset.datedPrice || Number(card.dataset.datedPrice) > Number(budget.value))) ||
            !words.every(word => searchKeys[index].includes(word)) ||
            (hz.value && (hz.value === "120" ? Number(card.dataset.hz) < 120 : card.dataset.hz !== hz.value)));
        if (!card.hidden) count++;
    }
    for (const group of groups) {
        const matches = group.cards.filter(card => !card.hidden).length;
        group.count.textContent = matches + modelLabel;
        group.el.hidden = !matches;
        group.el.open = filtering && matches > 0;
    }
    for (const button of panelButtons) button.setAttribute("aria-pressed", String(button.dataset.tvPanel === panel.value));
    filterStatus.hidden = !filtering;
    document.querySelector("#tv-count").textContent = count ? L.shown(count, cards.length) : budget.value ? emptyBudget : L.empty;
    clearBudget.hidden = Boolean(count || !budget.value);
    for (const field of [distance, use, hz, size, panel, room, budget]) {
        if (field.value) params.set(field.name, field.value);
        else params.delete(field.name);
    }
    if (!readUrl && location.protocol !== "file:") {
        const query = params.toString();
        history.replaceState(null, "", location.pathname + (query ? "?" + query : "") + location.hash);
    }
}

function updateCompare() {
    const inputs = cards.map(card => card.querySelector('input[type="checkbox"]'));
    const selected = inputs.flatMap((input, index) => {
        if (!input.checked) return [];
        const card = cards[index];
        // Facts printed on the card are read from it; the attribute holds only the rest.
        const specs = {Size: card.dataset.size + (HI ? " इंच" : " inch"), Panel: card.querySelector(".tv-thumb i")?.textContent || "",
            ...JSON.parse(card.dataset.compareRecord || '{"specs":{}}').specs};
        for (const item of card.querySelectorAll("dl div")) {
            const key = Object.keys(L.rows).find(name => L.rows[name] === item.querySelector("dt").textContent.trim());
            if (key && !specs[key]) specs[key] = item.querySelector("dd").textContent.trim();
        }
        return [{specs, name: card.querySelector("h3").textContent, amazon: card.querySelector(".buy a").href,
            datedPrice: card.querySelector(".tv-dated-price")?.textContent.trim()}];
    });
    for (const input of inputs) input.disabled = selected.length === 3 && !input.checked;
    bar.hidden = compare.hidden = selected.length < 2;
    bar.querySelector("span").textContent = selected.length + L.picked;
    const table = document.createElement("table");
    function addRow(label, values, header = false) {
        const row = table.insertRow();
        const heading = document.createElement("th");
        heading.scope = "row";
        heading.textContent = label;
        row.append(heading);
        for (const value of values) {
            const cell = document.createElement(header ? "th" : "td");
            if (header) cell.scope = "col";
            cell.append(value);
            row.append(cell);
        }
    }
    addRow(L.model, selected.map(item => item.name), true);
    for (const key of ["Size", "Panel", "Resolution", "Refresh", "Gaming input", "HDR", "OS", "Sound", "HDMI", "With stand (W × H × D)"]) {
        addRow(L.rows[key], selected.map(item => item.specs[key] || L.none));
    }
    if (selected.some(item => item.datedPrice)) {
        addRow(HI ? "तारीख वाली कीमत" : "Dated price (not live)",
            selected.map(item => item.datedPrice?.replace(/^[^:]+:\s*/, "") || L.none));
    }
    addRow(L.storeRow, selected.map(item => {
        const link = document.createElement("a");
        link.href = item.amazon;
        link.rel = "sponsored nofollow";
        link.textContent = new URL(item.amazon).pathname.replace(/\/$/, "") === "/s" ? L.search : L.listing;
        return link;
    }));
    compare.querySelector(".table-scroll").replaceChildren(table);
}

function jumpToSizes() {
    const heading = document.querySelector("#catalogue-heading");
    heading.focus({preventScroll: true});
    document.querySelector("#picker").scrollIntoView({block: "start"});
}

const filterDetails = document.querySelector("#tv-more-filters");
filterDetails.hidden = false;
const incomingFilters = new URLSearchParams(location.search);
if (incomingFilters.has("size") || incomingFilters.has("room") || incomingFilters.has("budget")) filterDetails.open = true;
document.querySelector("#tv-panel-actions").hidden = false;
picker.addEventListener("change", event => {
    if (event.target.name === "size" && event.target.value) picker.elements.distance.value = "";
    applyFilters();
});
picker.addEventListener("input", event => {
    if (event.target.name === "model") applyFilters();
});
picker.addEventListener("submit", event => { event.preventDefault(); applyFilters(); jumpToSizes(); });
for (const button of panelButtons) {
    button.addEventListener("click", () => {
        const next = picker.elements.panel.value === button.dataset.tvPanel ? "" : button.dataset.tvPanel;
        for (const key of [...keys, "model"]) picker.elements[key].value = "";
        picker.elements.panel.value = next;
        applyFilters();
        jumpToSizes();
    });
}
clearBudget.addEventListener("click", () => {
    picker.elements.budget.value = "";
    applyFilters();
    filterDetails.open = true;
    picker.elements.budget.focus({preventScroll: true});
});
picker.addEventListener("reset", () => setTimeout(() => { applyFilters(); jumpToSizes(); }, 0));
document.querySelector("#tv-compare-clear").addEventListener("click", () => {
    for (const card of cards) card.querySelector('input[type="checkbox"]').checked = false;
    const url = new URL(location.href);
    url.searchParams.delete("compare");
    if (location.protocol !== "file:") history.replaceState(null, "", url);
    updateCompare();
    jumpToSizes();
});
for (const card of cards) {
    const choice = card.querySelector(".compare-choice");
    choice.hidden = false;
    choice.addEventListener("change", updateCompare);
}
applyFilters(true);
const requestedModels = new Set((incomingFilters.get("compare") || "").split(",").slice(0, 3));
const requestedChoices = cards.filter(card => {
    const path = (card.querySelector("h3 a")?.pathname || "").replace(/\/$/, "");
    return path !== "" && requestedModels.has(path.slice(path.lastIndexOf("/") + 1));
});
if (requestedChoices.length >= 2) {
    for (const card of requestedChoices) card.querySelector('input[type="checkbox"]').checked = true;
    updateCompare();
    if (location.hash === "#tv-compare") compare.scrollIntoView({block: "start"});
}
