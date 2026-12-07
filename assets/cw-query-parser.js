/* Coupon World query modulation. Deterministic, local, and independent of paid AI APIs. */
(function (root) {
  "use strict";
  var wordNumbers = {
    "पांच":5,"पाँच":5,"दस":10,"पंद्रह":15,"पन्द्रह":15,"बीस":20,
    "पच्चीस":25,"तीस":30,"पैंतीस":35,"चालीस":40,"पचास":50,"साठ":60,
    "सत्तर":70,"अस्सी":80,"नब्बे":90,"सौ":100,
    "five":5,"ten":10,"fifteen":15,"twenty":20,"twenty five":25,
    "thirty":30,"forty":40,"fifty":50,
    // Latin-script Hindi/Hinglish number words, as people actually type them
    // ("bees hazaar", "pachees k"). Only multiples unlikely to collide with
    // English or model names; do NOT add "char"/"do"/"saath" (overlap other words).
    "panch":5,"das":10,"pandrah":15,"pandra":15,"bees":20,"pachees":25,
    "pacchis":25,"pachchis":25,"pacchees":25,"tees":30,"paintis":35,
    "chalis":40,"chaalis":40,"pachas":50,"pachaas":50,"pachhas":50,
    "sattar":70,"assi":80,"nabbe":90
  };
  var terms = [
    // Latin-script Hinglish and common spellings fold into the same English
    // token the matcher and answer pages use. Devanagari synonyms follow below.
    [/\b(?:photo|photography|photos|selfie|photu|photoo)\b/g,"camera"],
    [/\b(?:backup|back up)\b/g,"battery"],
    [/\b(?:pubg|bgmi|free ?fire|freefire|codm|call of duty|gameplay)\b/g,"gaming"],
    [/\b(?:fast charg(?:e|ing)|jaldi charge|turbo charg(?:e|ing)|quick charg(?:e|ing))\b/g,"fast charging"],
    [/\b(?:clean ui|clean android|stock android|near stock|bloatware free|no bloatware|saaf software)\b/g,"clean ui"],
    [/\b(?:padhai|college|student|study)\b/g,"student"],
    [/\b(?:office|work use)\b/g,"office"],
    [/\b(?:parents|mummy|papa|mom|dad|elderly|buzurg)\b/g,"parents"],
    [/\b(?:nahi chahiye|nahin chahiye|mat dena|ke alawa|chhodkar|bina)\b/g,"nahi chahiye"],
    [/\b(?:accha|acha|achha|badhiya|badiya|mast|sahi|jhakaas|jabardast|damdaar|damdar)\b/g,"good"],
    [/फोटो|फ़ोटो|सेल्फी|सेल्फ़ी/g,"camera"],
    [/बैकअप/g,"battery"],
    [/गेम्स|गेमप्ले/g,"gaming"],
    [/फास्ट चार्जिंग|फ़ास्ट चार्जिंग|जल्दी चार्ज|तेज़ चार्जिंग/g,"fast charging"],
    [/अमोलेड/g,"amoled"],
    [/साफ सॉफ्टवेयर|साफ़ सॉफ्टवेयर|क्लीन यूआई/g,"clean ui"],
    [/मोटोरोला|मोटो/g,"motorola"],[/पोको/g,"poco"],[/रियलमी|रीयलमी/g,"realme"],
    [/आईकू|आईक्यू/g,"iqoo"],[/नथिंग/g,"nothing"],[/शाओमी|शियोमी/g,"xiaomi"],
    [/पढ़ाई|पढाई|कॉलेज|छात्र|विद्यार्थी/g,"student"],
    [/ऑफिस|ऑफ़िस|दफ्तर/g,"office"],
    [/मम्मी|पापा|बुज़ुर्ग|बुजुर्ग/g,"parents"],
    [/अच्छा|बढ़िया|बढिया|जबरदस्त|शानदार|दमदार/g,"good"],
    [/कैमरा/g,"camera"],[/बैटरी/g,"battery"],[/गेमिंग|खेलने/g,"gaming"],
    [/डिस्प्ले|स्क्रीन/g,"display"],[/रैम/g,"ram"],[/स्टोरेज/g,"storage"],
    [/वनप्लस/g,"oneplus"],[/गैलेक्सी|गैलक्सी/g,"galaxy"],[/पिक्सल|पिक्सेल/g,"pixel"],[/नोट/g,"note"],[/प्रो/g,"pro"],
    [/मैक्स/g,"max"],[/प्लस/g,"plus"],[/अल्ट्रा/g,"ultra"],[/मिनी/g,"mini"],[/नॉर्ड|नोर्ड/g,"nord"],
    [/नार्ज़ो|नार्जो/g,"narzo"],[/रेनो/g,"reno"],[/लावा/g,"lava"],[/इनफिनिक्स|इन्फिनिक्स/g,"infinix"],
    [/टेक्नो/g,"tecno"],[/गूगल/g,"google"],[/एप्पल|ऐपल/g,"apple"],[/फाइव\s*जी|5\s*जी/g,"5g"],[/फोर\s*जी|4\s*जी/g,"4g"],
    // Spoken model letters before a number: "ए 56" -> "a56", "एम 35" -> "m35".
    [/(?:^|\s)(एक्स|वाई|जेड|एम|एफ|एस|सी|टी|ए|बी|जी|एन|आर|यू|वी|के|ओ|पी)\s*(?=\d)/g,function(m,l){
      var map={"ए":"a","बी":"b","सी":"c","एफ":"f","जी":"g","के":"k","एम":"m","एन":"n","ओ":"o","पी":"p","आर":"r","एस":"s","टी":"t","यू":"u","वी":"v","एक्स":"x","वाई":"y","जेड":"z"};
      return " "+map[l];}],
    [/सैमसंग/g,"samsung"],[/रेडमी/g,"redmi"],[/आईफोन/g,"iphone"],
    [/वनप्लस/g,"oneplus"],[/विवो/g,"vivo"],[/ओप्पो/g,"oppo"],
    [/मोबाइल|स्मार्टफोन|फ़ोन|फोन/g,"phone"],[/टीवी|टेलीविज़न|टेलीविजन/g,"tv"],
    [/ईयरबड्स|ईयरबड|इयरबड्स|इयरबड/g,"earbuds"],[/हेडफोन/g,"headphones"],
    [/चार्जर/g,"charger"],[/पावर बैंक|पावरबैंक/g,"power bank"],
    [/नहीं चाहिए/g,"nahi chahiye"],[/छोड़कर|छोड़कर/g,"chhodkar"],
    [/मुझे|बताओ|दिखाओ|चाहिए|कौन सा|कौनसे|के अंदर|के नीचे|से कम|वाला|वाले|में|का|की|के|और|ज़रा|जरा/g," "]
  ];
  var MODEL_WORD=/\b(?:samsung|galaxy|iphone|apple|pixel|google|oneplus|nord|redmi|xiaomi|poco|vivo|iqoo|oppo|reno|realme|narzo|motorola|moto|nothing|cmf|lava|infinix|tecno|itel|honor|hmd|nokia|karbonn)\b/;
  function isShortFollowUp(text) {
    var words=String(text||"").split(/\s+/).filter(Boolean);
    if (MODEL_WORD.test(text)) return false;
    return words.length<=5 || /^(?:aur|and|also|ab|phir|then)\b/.test(text);
  }
  function modulate(input, previous) {
    var raw=String(input == null ? "" : input).trim().slice(0,240);
    var memory=previous || {};
    var text=raw.toLowerCase().replace(/[०-९]/g,function(c){return String("०१२३४५६७८९".indexOf(c));})
      .replace(/,/g,"").replace(/हज़ार|हजार|हज़ार|hazaar|hazar|thousand/gi,"thousand")
      .replace(/लाख|lakh|lac/gi,"lakh");
    Object.keys(wordNumbers).sort(function(a,b){return b.length-a.length;}).forEach(function(word){
      var pattern=new RegExp("(^|\\s)"+word+"(?=\\s|$)","gi");
      text=text.replace(pattern,function(_,lead){return lead+wordNumbers[word];});
    });
    // Replace only number + explicit price magnitude, not TV sizes, RAM, or model names.
    text=text.replace(/(\d+(?:\.\d+)?)\s*(thousand|k)\b/g,function(_,n){return String(Number(n)*1000);})
      .replace(/(\d+(?:\.\d+)?)\s*lakh\b/g,function(_,n){return String(Number(n)*100000);});
    var explicitPhone=/\b(phone|mobile|smartphone|iphone|galaxy|pixel|redmi|oneplus|realme|poco|iqoo|vivo|oppo|motorola|moto|nothing|infinix|tecno|lava)\b|फ़ोन|फोन|मोबाइल|गैलेक्सी|आईफोन|रेडमी|वनप्लस|रियलमी|पोको|विवो|ओप्पो|सैमसंग/i.test(text);
    var explicitTv=/\b(tv|television|smart tv|mini led|oled tv|qled)\b|टीवी/i.test(text);
    var explicitAudio=/\b(earbuds?|earphones?|headphones?|tws|audio|buds)\b|ईयरबड/i.test(text);
    var explicitAccessory=/\b(charger|charging adapter|power bank|powerbank|accessor(?:y|ies))\b|चार्जर|पावरबैंक/i.test(text);
    var categories=[explicitPhone,explicitTv,explicitAudio,explicitAccessory].filter(Boolean).length;
    var category=categories>1?"all":explicitTv?"tvs":explicitAudio?"earbuds":explicitAccessory?"accessories":explicitPhone?"phones":(memory.category||"phones");
    terms.forEach(function(pair){text=text.replace(pair[0],pair[1]);});
    // Spoken/typed model codes: "a 56" -> "a56", "m 35" -> "m35" (not "ram 8 gb", "in 15").
    text=text.replace(/(^|\s)([a-z]{1,2})\s+(\d{1,3}[a-z]?)(?!\s*(?:gb|tb|mah|hz|k|inch|mp|w|thousand)\b)(?=\s|$)/g,function(m,lead,letters,num){
      return /^(?:in|at|of|to|me|se|ka|ki|ke|ko|rs|is|on|or|vs)$/.test(letters)?m:lead+letters+num;
    });
    text=text.replace(/[?।!,]+/g," ").replace(/\s+/g," ").trim();
    var budget=null;
    var priceText=text.match(/(?:₹|rs\.?|inr|rupees|under|below|within|upto|up to|budget|price|maximum|less than)\s*(\d{4,7})\b/i);
    if(priceText) budget=Number(priceText[1]);
    else if (/^\s*\d{4,7}\b/.test(text) && /(?:phone|tv|earbuds|charger|battery|camera)/i.test(text))
      budget=Number(text.match(/^\s*(\d{4,7})/)[1]);
    else {
      var money=text.match(/\b(\d{4,7})\s*(?:rupees|tak|andar|ke\s+andar)\b/i);
      if(money) budget=Number(money[1]);
    }
    // People often type the budget as a bare number after the phone ("accha
    // phone 20000", "20000 wala phone"). Accept a standalone 4-7 digit number
    // only when it isn't a spec figure (mAh, GB, Hz, inch, MP, Ng) and lands in
    // a realistic price range, so model codes and 6000mAh are never a budget.
    if(budget===null){
      var bare=text.match(/(?:^|\s)(\d{4,7})(?!\s*(?:mah|gb|mb|hz|inch|mp|g\b|k\b|px|w\b))(?=\s|$)/i);
      if(bare){var n=Number(bare[1]);if(n>=3000&&n<=200000)budget=n;}
    }
    if(budget!==null && (budget<1000 || budget>1000000)) budget=null;
    var clearBudget=/\b(?:no budget|remove budget|any budget|forget budget)\b|बजट हटाओ/i.test(raw);
    if (clearBudget) budget=null;
    // Carry the earlier budget only into a short follow-up ("aur camera?", "5g wala"),
    // never into a fresh question that names a phone model or a brand.
    else if (budget===null && category===memory.category && memory.budget!=null && isShortFollowUp(text)) budget=memory.budget;
    // Strip only price-amount expressions. Do not turn 55-inch, 8GB or
    // the number inside a model identifier into an assumed price.
    var base=text.replace(/(?:₹|rs\.?|inr|rupees|under|below|within|upto|up to|budget(?: of)?|price|maximum|less than)\s*\d{4,7}\b/gi," ")
      .replace(/\b\d{4,7}\s*(?:rupees|tak|andar|ke\s+andar)\b/gi," ")
      .replace(/(^|\s)\d{4,7}(?=\s|$)/g,function(match,prefix) {
        return budget!==null && Number(match.trim())===budget ? prefix : match;
      })
      .replace(/\b(?:please|tell|me|show|find|give|suggest|recommend|want|need|a|an|the|some|which|for|i|to|aur|batao|dikhao|chahiye|achha|accha|good|wala|wale|wali|hona|honi|hone|liye|mein|me|ka|ki|ke|ko|se|pe|par|tak|andar|bhai|yaar|plz|pls|kya|hai|chahiye)\b/gi," ")
      .replace(/\s+/g," ").trim();
    // A short follow-up can refine earlier intent without repeating the whole query.
    if(!explicitPhone && !explicitTv && !explicitAudio && !explicitAccessory &&
       memory.category===category && memory.baseQuery && /^(?:aur\s+)?(?:camera|battery|gaming|display|ram|storage|5g|ois)\b/i.test(base)) {
      base=(memory.baseQuery+" "+base).trim();
    }
    // Preserve explicit excluded brands; never weaken an identity or eligibility gate.
    var query=base;
    if(category==="phones") {
      if(!/\b(phone|mobile|smartphone|iphone|galaxy|pixel)\b/i.test(query)) query+=" phone";
      if(budget!==null) query+=" under "+budget;
    }
    query=query.replace(/\s+/g," ").trim().slice(0,240);
    return {raw:raw,category:category,budget:budget,baseQuery:base,query:query,
      isFollowUp:!!(memory.category && !categories),hasPriceConstraint:budget!==null};
  }
  root.CouponWorldQueryParser={modulate:modulate};
}(typeof window!=="undefined"?window:globalThis));
