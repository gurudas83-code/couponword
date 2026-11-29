"use strict";
const picker = document.querySelector("#tv-picker");
const cards = [...document.querySelectorAll(".tv50-card")];
const compare = document.querySelector("#tv-compare");
const bar = document.querySelector("#compare-bar");

function applyFilters(readUrl = false) {
    const params = new URLSearchParams(location.search);
    if (readUrl) {
        for (const key of ["size", "use", "hz"]) picker.elements[key].value = params.get(key) || "";
    }
    const { size, use, hz } = picker.elements;
    let count = 0;
    for (const card of cards) {
        card.hidden = Boolean((size.value && card.dataset.size !== size.value) ||
            (use.value && !card.dataset.use.split(" ").includes(use.value)) ||
            (hz.value && (hz.value === "120" ? Number(card.dataset.hz) < 120 : card.dataset.hz !== hz.value)));
        if (!card.hidden) count++;
    }
    document.querySelector("#tv-count").textContent = count + " TV models shown";
    for (const field of [size, use, hz]) {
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
    const selected = inputs.flatMap((input, index) => input.checked ? [JSON.parse(cards[index].dataset.compareRecord)] : []);
    for (const input of inputs) input.disabled = selected.length === 3 && !input.checked;
    bar.hidden = compare.hidden = selected.length < 2;
    bar.querySelector("span").textContent = selected.length + " selected";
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
    addRow("Model", selected.map(item => item.name), true);
    for (const key of ["Size", "Panel", "Refresh", "HDR", "OS", "Sound"]) {
        addRow(key, selected.map(item => item.specs[key] || "Not documented"));
    }
    addRow("Price", selected.map(item => {
        const link = document.createElement("a");
        link.href = item.amazon;
        link.rel = "sponsored nofollow";
        link.textContent = "Check Amazon";
        return link;
    }));
    compare.querySelector(".table-scroll").replaceChildren(table);
}

picker.hidden = false;
picker.addEventListener("change", () => applyFilters());
picker.addEventListener("reset", () => setTimeout(() => applyFilters(), 0));
for (const card of cards) {
    const choice = card.querySelector(".compare-choice");
    choice.hidden = false;
    choice.addEventListener("change", updateCompare);
}
applyFilters(true);
