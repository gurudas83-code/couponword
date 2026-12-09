# Hindi Budget Guide Template

Use this checklist for every Hindi phone-budget page so the same quality fixes are applied once and repeated consistently.

## New-page intake form

- **Slug:** phones-under-______.html
- **Budget:** ₹________ तक
- **Language:** Hindi + natural Hinglish
- **Year in title/H1:** 2026
- **Primary intent:** camera / battery / gaming / display / balanced / 5G
- **Target buyer groups:** student / daily use / camera / gaming / long-term / senior
- **Verified India variants:** model + RAM/storage + network
- **Price evidence date:** YYYY-MM-DD
- **Price wording:** dated snapshot; never call it a live price
- **Primary CTA label:** Flipkart पर कीमत देखें
- **FAQ visible on page:** yes / no
- **FAQ JSON-LD:** only when the same questions and answers are visible
- **Final checks:** build / tests / live HTTP 200 / rendered text

## Required page structure

1. One clear Hinglish title and H1, for example:  
   Best Phones Under ₹30,000 in India (2026): Camera, Battery, Gaming और 5G
2. A short answer-first introduction explaining who the page is for.
3. One comparison table with:
   - Phone
   - Key specs
   - Exact RAM/storage variant
   - Dated price snapshot
   - Best for
   - Main watch-out
4. Category verdicts based on evidence, not unsupported universal winners.
5. Visible buying checklist:
   - exact India model and variant
   - real camera samples / long-session gaming / comparable battery tests
   - software support and service
   - stock, seller, colour, warranty, delivery and final checkout price
6. Visible FAQ section in natural Hinglish.
7. FAQ JSON-LD only if it exactly matches the visible FAQ copy.

## Editorial rules

- Use simple Hinglish: keep technical terms such as Processor, Display, Battery, Camera, Gaming and 5G in English when that improves clarity.
- Keep every phone/model only once in the main comparison flow. Do not repeat the same models in a separate “शोध शुरू करने के लिए मॉडल” block.
- Keep one budget-lane widget/section; do not add duplicate research-model lists.
- Never expose developer notes, implementation status, database metadata, internal route names or cleanup instructions in the public page.
- A dated price is a research reference, not a live offer. Do not promise current price, stock or discount.
- Do not call a phone “#1” or “best overall” without comparable evidence. Prefer labels such as “Best AMOLED/value pick” or “Best for gaming evidence”.
- Do not infer better camera quality from megapixels alone.
- Clearly separate manufacturer specifications from independent testing.
- Keep the page useful even when evidence is pending: explain what the reader should verify.

## Technical SEO checklist

- Title and H1 match the budget and search intent.
- One canonical URL; no duplicate title/H1.
- Hindi page has readable Hinglish labels and clean internal links.
- Product/FAQ schema must not contain claims hidden from the visible page.
- FAQ answers in JSON-LD must match visible answers exactly.
- No stale “live price” language.
- Validate HTML, schema and links in the production build.
- Check the live URL after deployment, not only the source.

## Reusable QA sign-off

- [ ] Natural Hinglish, not robotic Hindi
- [ ] One clear H1 and strong title
- [ ] Key specs visible in comparison
- [ ] Exact India variant is clear
- [ ] Dated-price disclaimer is visible
- [ ] No duplicate model/research block
- [ ] No developer/database text leaks
- [ ] FAQ text and schema match
- [ ] Budget-lane section appears once
- [ ] Build/tests passed
- [ ] Live page returns HTTP 200 and shows the new copy

