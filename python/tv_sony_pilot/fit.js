for (const form of document.querySelectorAll('.cabinet')) {
  const labels = form.dataset.locale === 'hi' ? ['चौड़ाई','ऊँचाई','गहराई'] : ['Width','Height','Depth'];
  const dims = form.dataset.body.split(',').map(Number);
  const output = form.querySelector('output');
  const clear = () => { output.textContent = ''; };
  form.addEventListener('input', clear);
  form.addEventListener('reset', clear);
  form.addEventListener('submit', event => {
    event.preventDefault();
    const diff = dims.map((mm,i) => Math.round(form.elements['m'+i].valueAsNumber*100-mm*10)/100);
    const ok = diff.every(n => n > 0);
    const note = form.dataset.locale === 'hi'
      ? (ok ? 'सिर्फ़ TV के लिए बची जगह। स्टैंड, तार और हवा के लिए अलग जगह रखें।' : 'जगह कम या बराबर है।')
      : (ok ? 'Spare room for the body only. Allow extra for a stand, cables and air.' : 'Too small or no clearance.');
    output.dataset.status = ok ? 'yes' : 'no';
    output.textContent = note + ' ' + diff.map((n,i)=>labels[i]+' '+(n>0?'+':'')+n+' cm').join(' · ');
  });
}
