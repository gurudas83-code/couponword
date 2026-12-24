// Independent, local calculations. No persistence or network requests.
(() => {
  "use strict";
  const hi = document.documentElement.lang.startsWith("hi");
  const t = (en, hindi) => hi ? hindi : en;
  const cm = n => (Math.round(n * 100) / 100).toLocaleString("en-IN") + t(" cm", " सेमी");
  const money = new Intl.NumberFormat("en-IN", {style:"currency", currency:"INR", maximumFractionDigits:2, minimumFractionDigits:0});
  const rupees = value => money.format(value);
  const field = (form, name) => form.elements.namedItem(name);
  const value = (form, name) => field(form, name).valueAsNumber;
  const close = n => Math.round(n * 1000) / 1000;
  function configure(form) {
    if (form.dataset.room === "desk") {
      const height = field(form, "height");
      height.disabled = field(form, "kind").value === "desk";
      height.closest("label").hidden = height.disabled;
    }
    if (form.dataset.room === "lift") {
      const box = form.querySelector("[data-box]");
      box.hidden = field(form, "carton").value === "lg";
      box.querySelectorAll("input").forEach(input => { input.disabled = box.hidden; });
    }
  }
  function desk(form) {
    const open = field(form, "kind").value === "desk";
    const dimensions = open ? ["width", "depth"] : ["width", "depth", "height"];
    const result = [[42, 93.2, 71.8, 17, 57.7], [48, 107.1, 47, 23, 67.5]].map(([size, body, base, depth, height]) => {
      const minimum = open ? [base, depth] : [body + 20, depth, height + 10];
      const gaps = dimensions.map((key, i) => close(value(form, key) - minimum[i]));
      const misses = gaps.flatMap((gap, i) => gap < 0 ? [cm(-gap) + " short on " + dimensions[i]] : []);
      if (misses.length) return size + "″ · " + misses.join(", ") + ".";
      const caution = open && value(form,"width") < body ? " The body extends beyond the desk. Choose wider furniture." : "";
      return size + "″ · " + (open ? "Base" : "Cabinet allowance") + " fits on paper. " +
        cm(gaps[0]) + " spare width, " + cm(gaps[1]) + " spare depth." + caution;
    });
    return result.join("\n") + "\nCheck stability, rear space and cable bends with the installer.";
  }
  function lift(form) {
    const box = field(form, "carton").value === "lg" ? form.dataset.carton.split(",").map(Number)
      : ["length","high","thick"].map(k => value(form,k));
    const [long, high, thick] = box;
    const limits = [
      ["door", thick, t("opening width","दरवाज़े की चौड़ाई")],
      ["doorH", high, t("opening height","दरवाज़े की ऊँचाई")],
      ["cabin", thick, t("lift width","लिफ़्ट की चौड़ाई")],
      ["depth", long, t("lift depth","लिफ़्ट की गहराई")],
      ["ceiling", high, t("lift height","लिफ़्ट की ऊँचाई")]
    ];
    // Measure the total gap on each axis, not the clearance on each side.
    const gaps = limits.map(([key, size, label]) => ({label, gap:close(value(form,key) - size)}));
    const misses = gaps.filter(item => item.gap < 0);
    if (misses.length) {
      return t("Too small for straight entry. ", "सीधे ले जाने की जगह कम है। ") +
        misses.map(x => x.label + " · " + cm(-x.gap) + t(" short"," कम")).join(", ") +
        t(". Ask the crew to assess another route.", "। टीम से दूसरा रास्ता जँचवाएँ।");
    }
    const least = gaps.reduce((a,b) => a.gap <= b.gap ? a : b);
    return (least.gap < 10 ? t("Very little room to handle the box.", "डिब्बा सँभालने की जगह बहुत कम है।")
      : t("The straight measurements clear the carton.", "सीधे रास्ते के नाप डिब्बे से बड़े हैं।")) +
      "\n" + t("Smallest total gap","सबसे कम कुल खाली जगह") + " · " + least.label + " · " + cm(least.gap) +
      t(". Have the delivery crew confirm turns, load and handling space.", "। मोड़, भार और डिब्बा उठाने की जगह टीम से जँचवाएँ।");
  }
  function bill(form) {
    const tariff = value(form,"tariff");
    const quotes = ["A","B"].map(k => {
      const installed = value(form,k+"price") + value(form,k+"extra");
      const energy = value(form,k+"units") * tariff;
      return {installed, energy, total:Math.round((installed + 5 * energy) * 100)};
    });
    const gap = quotes[0].total - quotes[1].total;
    const verdict = gap ? "TV " + (gap < 0 ? "A" : "B") + " costs " + rupees(Math.abs(gap)/100) + " less over five years." : "Both totals are equal over five years.";
    return verdict + "\n" + quotes.map((q,i) => "TV " + "AB"[i] + " · Installed " + rupees(q.installed) +
      " + power " + rupees(q.energy) + "/year → " + rupees(q.total/100) + " over five years.").join("\n");
  }
  function checklist(form) {
    const controls = form.querySelectorAll("input[type=checkbox]");
    const done = [...controls].filter(x => x.checked).length;
    form.querySelector("progress").value = done;
    form.querySelector("output").textContent = done + " of " + controls.length + " checked";
  }
  const render = {desk, lift, bill};
  document.querySelectorAll(".tv-room form[data-room]").forEach(form => {
    const kind = form.dataset.room;
    if (kind === "demo") {
      form.addEventListener("change", () => checklist(form));
      form.addEventListener("reset", () => setTimeout(() => checklist(form), 0));
      checklist(form);
      return;
    }
    const out = form.querySelector("output");
    const update = () => {
      configure(form);
      const valid = [...form.querySelectorAll("input:enabled")].every(el => el.validity.valid);
      out.textContent = valid ? render[kind](form) : t("Complete the visible fields with valid numbers.", "सभी दिख रहे खानों में सही नाप भरें।");
    };
    configure(form);
    form.addEventListener("input", update);
    form.addEventListener("change", update);
    form.addEventListener("submit", event => { event.preventDefault(); update(); });
    form.querySelector('button[type="submit"]').disabled = false;
    if (kind === "desk" || [...form.querySelectorAll("input:enabled")].some(el => el.value)) update();
  });
})();
