"""Stage Boltt ACE's separate exact store and dated price presentation."""
import re
from python.phone_final_later import apply
from python.phone_final_g45 import section, grab, sourced, replace_once

EXACT = 'https://www.flipkart.com/boltt-ace-5g-midnight-black-128-gb/p/itmc7395bddbb3a4'
OEM = 'https://boltt.com/products/ace-5g'

def finish(markup):
    s=apply(markup,'boltt-ace-5g')
    old=section(s,'prices')
    table=grab(r'<table>.*?</table>',old)
    rows=re.findall(r'<tr><th scope="row">(.*?)</th><td><a href="([^"]+)">(₹[\d,]+) · (.*?)</a></td></tr>',table,re.S)
    if len(rows)!=3:
        raise ValueError('Boltt exact dated price records no longer match the checked form')
    stores=[]
    saved=[]
    for variant,url,amount,color in rows:
        stores.append(f'<tr><th scope="row">{variant} · {color}</th><td><a class="compare-button" href="{url}">Check this variant on Flipkart</a></td></tr>')
        saved.append(f'<li>{variant} · {color}: {amount} before fees.</li>')
    current='<table><caption>Match the India RAM, storage and colour</caption><thead><tr><th scope="col">Variant</th><th scope="col">Store listing</th></tr></thead><tbody>'+''.join(stores)+'</tbody></table>'
    past='<details class="boltt-history"><summary>Dated Flipkart store prices · <time datetime="2026-12-13">13 Dec 2026 IST</time></summary><ul>'+''.join(saved)+'</ul><p>Dated prices, not today’s checkout. A separate ₹129 Protect Promise fee was shown that day, which would bring the Sky Blue 6/128 GB record to ₹15,128 before delivery or discounts.</p></details>'
    new=replace_once(old,table,current)
    new=replace_once(new,grab(r'<details class="boltt-history">.*?</details>',new),past)
    new=replace_once(new,grab(r'<p>Flipkart displayed a separate .*?</p>',new),'<p>Check the seller, any fee and final total for your delivery PIN.</p>')
    new=new.replace('Dated Flipkart variant prices and retailer links','Exact Flipkart variants and store links')
    s=replace_once(s,old,new)

    old_comp=section(s,'buyer-comparison')
    new_comp='''<section class="review-box cw-final-section" id="buyer-comparison"><h2>Compare two alternatives</h2><ul>
<li><a href="/phones/under-15000/moto-g45-5g/">Moto G45 5G</a>: A smaller phone to compare if you want an easier one-handed grip and a wired headphone jack. <a href="https://en-in.support.motorola.com/app/answers/detail/a_id/187379">Motorola India specs</a> · <a href="/phones/under-15000/moto-g45-5g/#india-price-availability">Store links</a>.</li>
<li><a href="/phones/under-15000/iqoo-z10-lite-5g/">iQOO Z10 Lite 5G</a>: Consider it if you want a phone with a confirmed splash rating rather than relying on an unlisted rating. <a href="https://www.iqoo.com/in/products/param/z10-lite">iQOO India specs</a> · <a href="/phones/under-15000/iqoo-z10-lite-5g/#prices">Store links</a>.</li></ul><p><a href="#prices">Back to Boltt store links</a></p></section>'''
    s=replace_once(s,old_comp,new_comp)
    tray=grab(r'<details><summary>Can I use two SIMs and a microSD card together\?</summary>.*?</details>',s)
    warranty=grab(r'<details><summary>What does the India warranty cover\?</summary>.*?</details>',s)
    s=replace_once(s,tray,'')
    s=replace_once(s,warranty,'')
    tray=tray.replace('Confirm the tray on other packs.',f'Confirm the tray on other packs. {sourced("Exact Midnight Black 6/128 GB listing",EXACT)}.')
    faq=f'''<section class="review-box cw-final-section"><h2>In the box, updates and protection</h2>
<p>The checked Midnight Black 6 GB / 128 GB pack lists a charger, USB cable, case and SIM tool. Its charger’s wattage is not stated. {sourced("Exact India box listing",EXACT)}.</p>
<p>Boltt advertises three Android upgrades and four years of security updates. That is the maker’s stated policy, not a promise of four years from when you buy. {sourced("Boltt India",OEM)}.</p>
<div id="buyer-faq"><h3>Buyer FAQ</h3>{tray}{warranty}<details><summary>Do I need to buy a charger or case separately?</summary><p>The Midnight Black 6 GB / 128 GB box already lists both. Check the package list if you buy a different variant or seller bundle. {sourced("Exact Flipkart listing",EXACT)}.</p></details></div></section>'''
    s=replace_once(s,new_comp,new_comp+faq)
    tap='<style>#prices a.compare-button{display:inline-flex;align-items:center;min-height:44px;box-sizing:border-box}</style>'
    return replace_once(s,'</head>',tap+'</head>')
