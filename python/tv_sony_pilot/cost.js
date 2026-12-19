for (const form of document.querySelectorAll('.installed-cost')) {
  const hi = form.dataset.locale === 'hi';
  const out = form.querySelector('output');
  const names = ['Amazon', 'Flipkart'];
  const format = new Intl.NumberFormat('en-IN', {style:'currency',currency:'INR',minimumFractionDigits:0,maximumFractionDigits:2});
  const rupee = n => format.format(n/100);
  const read = name => {
    const field = form.elements.namedItem(name);
    return field.value !== '' && field.validity.valid ? Math.round(field.valueAsNumber * 100) : null;
  };
  const clear = () => { out.textContent = ''; };
  form.addEventListener('input', clear);
  form.addEventListener('reset', clear);
  window.addEventListener('pageshow', event => { if (event.persisted) form.reset(); });
  form.addEventListener('submit', event => {
    event.preventDefault();
    const a = read('a'), f = read('f'), ax = read('ax'), fx = read('fx');
    if (a === null || f === null) {
      out.textContent = hi ? 'पहले दोनों का चेकआउट दाम भरें।' : 'Enter both checkout totals first.';
      return;
    }
    const gap = Math.abs(a-f);
    const low = names[a < f ? 0 : 1], high = names[a < f ? 1 : 0];
    const threshold = gap
      ? (hi ? `अगर ${low} का अलग खर्च ${high} से ${rupee(gap)} ज़्यादा है तो कुल दाम बराबर होगा। उससे ज़्यादा हुआ तो ${high} सस्ता पड़ेगा।`
            : `If ${low}’s extras are ${rupee(gap)} higher than ${high}’s, totals tie. Above that, ${high} is cheaper.`)
      : (hi ? 'चेकआउट दाम बराबर हैं; जिसके अलग खर्च कम होंगे वही सस्ता पड़ेगा।'
            : 'The checkout totals tie; lower extras will decide.');
    if (ax === null || fx === null) {
      out.textContent = (hi ? 'अलग से लगने वाला खर्च पूरा नहीं है। अभी कोई दुकान सस्ती पक्की नहीं। ' : 'Separate charges are incomplete. No confirmed winner yet. ') + threshold;
      return;
    }
    const totalA = a+ax, totalF = f+fx, diff = totalA-totalF;
    const winner = names[diff < 0 ? 0 : 1];
    const result = diff === 0 ? (hi ? 'दोनों का कुल खर्च बराबर है।' : 'Installed totals tie.')
      : (hi ? `${winner} लगने के बाद ${rupee(Math.abs(diff))} सस्ता।` : `${winner} costs ${rupee(Math.abs(diff))} less installed.`);
    out.textContent = `Amazon ${rupee(totalA)} · Flipkart ${rupee(totalF)}. ` + result + ' ' + threshold;
  });
}
