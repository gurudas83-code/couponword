/* Coupon World on-site research assistant: uses existing evidence, no remote LLM, no invented prices. */
(function (root) {
  "use strict";
  var parser=root.CouponWorldQueryParser;
  function fold(value) {
    return String(value == null ? "" : value).toLocaleLowerCase("en-IN")
      .replace(/[^a-z0-9\u0900-\u097f]+/g," ").replace(/\s+/g," ").trim();
  }
  function sourceUrl(value) {
    try {
      var url=new URL(String(value||""));
      return url.protocol==="https:" && url.hostname && !url.username && !url.password ? url.href : "";
    } catch (_) {return "";}
  }
  function retailerOption(item) {
    // Host-and-scope validated; user still checks SKU, price and stock.
    if(!item || typeof item!=="object")return null;
    var retailer=String(item.retailer||"").toLowerCase();
    var hosts={amazon:["amazon.in","www.amazon.in"],
      flipkart:["flipkart.com","www.flipkart.com"],croma:["croma.com","www.croma.com"]};
    if(!hosts[retailer])return null;
    try {
      var parsed=new URL(String(item.url||""));
      if(parsed.protocol!=="https:"||parsed.username||parsed.password||
         !hosts[retailer].includes(parsed.hostname.toLowerCase()))return null;
      if(retailer==="amazon")parsed.searchParams.set("tag","guru07cc-21");
      var name={amazon:"Amazon",flipkart:"Flipkart",croma:"Croma"}[retailer];
      return {retailer:name,url:parsed.href,exact_model_link:item.exact_model_link===true,
        affiliate:retailer==="amazon"};
    } catch(_){return null;}
  }
  function retailerLinksFor(record) {
    return (Array.isArray(record&&record.retailer_links)?record.retailer_links:[])
      .map(retailerOption).filter(Boolean);
  }
  function retailLinksForAnswer(record,model) {
    return retailerLinksFor(record).map(function(item) {
      return {label:item.exact_model_link?
        item.retailer+" · matched model listing (check price and stock)":
        "Search "+item.retailer+" for "+model+" (not an exact listing)",
        url:item.url,affiliate:item.affiliate};
    });
  }
  function topic(query) {
    var s=fold(query);
    if (/camera|कैमरा|photo/.test(s)) return /camera|कैमरा|photo/;
    if (/battery|बैटरी|backup|charging/.test(s)) return /battery|playback|charging|mah|power|बैटरी/;
    if (/gaming|game|गेमिंग|refresh|120hz/.test(s)) return /gpu|chipset|refresh|hz|gaming|hdmi/;
    if (/anc|noise|sound|audio|bass|कैंसिल/.test(s)) return /noise|anc|sound|audio|driver|codec/;
    if (/size|inch|इंच/.test(s)) return /size|inch|panel/;
    if (/software|os|update/.test(s)) return /software|os|update|android/;
    return null;
  }
  function resultFields(record, query, max) {
    var specs=record&&record.specifications||[];
    var entries=Array.isArray(specs) ? specs :
      Object.keys(specs).map(function(key){var item=specs[key];return {label:key.replace(/_/g," "),value:item&&item.value,source_url:item&&item.source_url};});
    var relevant=topic(query);
    return entries.filter(function(item) {
      return item && item.value!=null && String(item.value).trim() && sourceUrl(item.source_url);
    }).sort(function(a,b){
      return Number(Boolean(relevant&&relevant.test(String(b.label))))-Number(Boolean(relevant&&relevant.test(String(a.label))));
    }).slice(0,max||3).map(function(item) {
      return {label:String(item.label||"Specification"),value:String(item.value),url:sourceUrl(item.source_url)};
    });
  }
  function eligibleRecord(record, category) {
    if (!record || !record.model || !record.brand) return false;
    if(category==="tvs")return record.category==="tvs";
    if(category==="earbuds")return record.category==="earbuds"||
      (record.category==="accessories"&&/earbud|earphone|tws/i.test(record.product_type||record.model));
    if(category==="accessories")return record.category==="accessories";
    return record.category==="tvs"||record.category==="earbuds"||record.category==="accessories";
  }
  function selectResearch(records, request, category) {
    var query=fold(request.baseQuery||request.query||"");
    var generic=/^(?:tv|television|smart tv|earbuds?|earphones?|headphones?|tws|accessories|accessory|charger|power bank|phone|mobile|audio|buds|बड्स|टीवी)?$/;
    var ignored=/^(?:best|top|good|great|suggest|compare|recommend|recommendation|for|under|below|with|and|the|a|an|one|in|on|show|give|me|please|want|need|phone|mobile|tv|television|smart|earbuds?|earphones?|headphones?|tws|accessories|accessory|audio|charger|power|bank|buds|budget|cheap|low|price|buy|camera|battery|gaming|sound|anc|bluetooth|noise|cancel|cancelling|cancellation|display|led|oled|screen|inch|inches|quality|size|battery|life|speaker|speakers|wireless|charging|5g|4k)$/;
    var terms=query.split(" ").filter(function(t) {return t.length>1 && !ignored.test(t) && !/^\d{4,7}$/.test(t);});
    var bare=generic.test(query)||terms.length===0;
    var wantsAnc=/(?:noise\s+cancel|\banc\b|active\s+noise)/i.test(query);
    var exactNumbers=terms.filter(function(t){return /^\d{2,3}$/.test(t);});
    // Size and product-code matches must be real: never reinterpret 55-inch as a budget.
    var choices=(records||[]).filter(function(x){return eligibleRecord(x,category);}).map(function(record){
      var name=fold(record.brand+" "+record.model+" "+(record.model_code||"")+" "+(record.manufacturer_model_code||""));
      var specText=fold((record.specifications||[]).map(function(s){return s.label+" "+s.value;}).join(" "));
      var hits=terms.filter(function(t){return name.split(" ").includes(t)||name.includes(t)||(/^\d{2,3}$/.test(t)&&specText.includes(t+" "));});
      var score=hits.length*10+(name.includes(query)&&query.length>2?25:0)+
        (terms.some(function(t){return fold(record.brand).includes(t);})?2:0);
      return {record:record,score:score,hits:hits.length};
    }).filter(function(x){
      // A named model / brand request must not be silently replaced with unrelated products.
      if(wantsAnc&&!/anc|noise cancel|adaptive noise/.test(fold((x.record.specifications||[]).filter(function(field){return sourceUrl(field.source_url);}).map(function(field){return field.label+" "+field.value;}).join(" "))))return false;
      if(bare)return true;
      if(!x.score)return false;
      if(terms.length>=2 && x.hits<terms.length)return false;
      if(exactNumbers.length && !x.hits)return false;
      return true;
    });
    choices.sort(function(a,b){return b.score-a.score||String(a.record.model).localeCompare(String(b.record.model));});
    return choices.slice(0,3).map(function(x){return x.record;});
  }
  // Exact model intent is separate from finding related research records. A request
  // for "iPhone 17" must never silently be answered as "iPhone 17 Pro".
  function requestedPhoneIdentity(request) {
    var phrase=fold(request && (request.baseQuery || request.raw) || "");
    if (/\b(?:compare|versus|vs)\b/.test(phrase)) return "";
    // "Apple mobile 17", "Apple 17" and "iPhone17" all refer to the
    // standard iPhone 17 unless the user explicitly says Pro, Max, etc.
    var apple=phrase.match(/\b(?:iphone\s*|apple\s+(?:(?:iphone|mobile|phone|smartphone)\s*)?)(\d{1,2}[a-z]?)(?:\s+(pro\s+max|pro|plus|max|mini|air))?(?=\s|$)/);
    if (apple) return "apple iphone "+apple[1]+(apple[2]?" "+apple[2]:"");
    var cleaned=phrase.replace(/\b(?:please|show|give|find|tell|me|i|want|need|a|the|best|top|good|suggest|recommend|for|with|camera|battery|gaming|display|storage|ram|price|model|models|buy|chahiye|batao|dikhao|hai|phone|mobile|smartphone)\b/g," ").replace(/\s+/g," ").trim();
    if (/^nothing phone\b/.test(phrase)) cleaned=cleaned.replace(/^nothing\s+/,"nothing phone ");
    // Spec words are not model names: "samsung 5g", "realme 8/128", "vivo 8gb 128gb".
    // The model test runs without them; a real model keeps its full name ("galaxy a56 5g").
    var withoutSpecs=cleaned.replace(/\b[45]g\b/g," ").replace(/\b\d+\s*(?:gb|tb)\b/g," ")
      .replace(/\b\d{1,2}\s+\d{2,4}\b/g," ").replace(/\b(?:under|below|ke|andar|tak|mein)\b/g," ").replace(/\s+/g," ").trim();
    // Only infer a named model when brand AND a model identifier are explicit.
    // Broader brand/category searches keep the current evidence ordering.
    if (/^(?:samsung|google|oneplus|xiaomi|redmi|vivo|oppo|realme|motorola|poco|nothing|iqoo|lava|honor|hmd|nokia|infinix|tecno)\s/.test(withoutSpecs) &&
        /\b(?:[a-z]{1,4}\d{1,4}[a-z]?|\d{1,3}[a-z]?)\b/.test(withoutSpecs)) return cleaned;
    return "";
  }
  function classifyPhoneMatches(request,matches) {
    var identity=requestedPhoneIdentity(request);
    var entries=Array.isArray(matches)?matches:[];
    if (!identity) return {identity:"",exact:entries,related:[]};
    var exact=[],related=[];
    entries.forEach(function(item) {
      var card=item&&item.card||{};
      var brand=fold(card.brand),model=fold(card.model);
      var full=model.indexOf(brand+" ")===0?model:(brand+" "+model).trim();
      (full===identity?exact:related).push(item);
    });
    return {identity:identity,exact:exact,related:related};
  }
  // --- Curated-answer routing -------------------------------------------
  // When a question already has a source-checked answer page on the site, send
  // the visitor straight to it. The matcher reads the GENERATED coverage file
  // (/data/mobile_query_answer_coverage.json), so every new answer page added
  // to the build becomes routable automatically — nothing here to retrain.
  var ANSWER_TOPICS=[
    ["camera",/camera|ois|photo|photograph/],
    ["gaming",/gaming|game|bgmi|pubg|fps/],
    ["battery",/battery|backup|mah|runtime/],
    ["charging",/fast charging|charging|charge|watt/],
    ["display",/amoled|120hz|120 hz|display|refresh/],
    ["5g",/\b5g\b/],
    ["software",/clean ui|stock android|software|update/],
    ["memory",/\bram\b|storage|\d+gb/],
    ["student",/student|college|study/],
    ["office",/office|work use/],
    ["parents",/parents|mummy|papa|elderly|buzurg/]
  ];
  function answerTopic(text){
    var s=fold(text);
    for(var i=0;i<ANSWER_TOPICS.length;i++){if(ANSWER_TOPICS[i][1].test(s))return ANSWER_TOPICS[i][0];}
    return "";
  }
  function answerBrand(text){
    var m=fold(text).match(/\b(samsung|redmi|xiaomi|oneplus|vivo|oppo|realme|poco|iqoo|motorola|nothing|iphone|apple)\b/);
    return m?m[1]:"";
  }
  // Returns the best curated answer page for a parsed request, or null. Kept
  // conservative on purpose: a budget that clearly conflicts disqualifies, and
  // a hit needs either an exact question match or a topic + compatible budget.
  function matchAnswer(coverage, request, raw){
    if(!Array.isArray(coverage)||!request)return null;
    var isHindi=/[ऀ-ॿ]/.test(String(raw||""));
    var reqTopic=answerTopic((request.baseQuery||"")+" "+(request.query||""));
    var reqBrand=answerBrand((request.baseQuery||"")+" "+String(raw||""));
    var reqBudget=request.budget;
    var reqExclude=/\bnahi chahiye\b/.test(fold(request.query||request.raw||""));
    var best=null;
    coverage.forEach(function(entry){
      if(!entry||!entry.indexable)return;
      var route=isHindi?(entry.hindi_route||entry.route):entry.route;
      if(!route)return;
      var text=fold([entry.question].concat(entry.aliases||[]).join(" "));
      var facets=fold((entry.mandatory||[]).concat(entry.preferred||[]).join(" ")+" "+text);
      var cap=typeof entry.cap==="number"?entry.cap:null;
      var score=0;
      // Exact or near-exact wording is the strongest signal.
      if(text===fold(request.raw||"")||text===fold(request.baseQuery||""))score+=20;
      // Budget: exact cap is a strong match; same bracket is mild; a clear
      // conflict rules the entry out so we never send a 20k query to a 50k page.
      if(reqBudget!=null&&cap!=null){
        if(reqBudget===cap)score+=4;
        else if(Math.abs(reqBudget-cap)<=5000)score+=1;
        else return;
      } else if(reqBudget!=null&&cap==null){score-=1;}
      // Topic match is the main disambiguator between same-budget pages.
      var entryTopic=answerTopic(facets);
      if(reqTopic&&entryTopic&&reqTopic===entryTopic)score+=4;
      else if(reqTopic&&entryTopic&&reqTopic!==entryTopic)score-=2;
      // Brand preference / exclusion alignment.
      if(reqBrand&&text.indexOf(reqBrand)>=0)score+=2;
      if(reqExclude&&/exclud|nahi|chhodkar|without|except/.test(text))score+=2;
      // Shared meaningful tokens (ignore generic filler).
      var reqTokens=fold(request.baseQuery||"").split(/\s+/).filter(function(t){
        return t.length>2&&!/^(?:phone|under|the|and|for|with|good|best|chahiye)$/.test(t);
      });
      var shared=reqTokens.filter(function(t){return text.indexOf(t)>=0;}).length;
      score+=shared;
      if(!best||score>best.score)best={entry:entry,route:route,score:score,isHindi:isHindi};
    });
    // Require real evidence of a match: exact wording, or topic + compatible
    // budget. Below that we stay with the normal research view.
    if(best&&best.score>=6)return best;
    return null;
  }
  // --- Named-phone matching ---------------------------------------------
  // "galaxy a56", "Samsung A 56", "सैमसंग गैलेक्सी ए 56" -> the phone's own entry.
  var GENERIC=/\b(?:5g|4g|lte|\d+\s?gb|\d+\s?tb|ram|storage|smartphone|phone|mobile|india|edition)\b/g;
  var VARIANT=/^(?:pro|max|plus|ultra|lite|neo|fe|prime|power|turbo|mini|air|edge|fold|flip|r|s|t|x)$/;
  function joinCodes(text){return String(text||"").replace(/\b([a-z]{1,3})\s+(\d{1,3}[a-z]?)\b/g,"$1$2");}
  function phoneCores(entry){
    var name=fold(entry.name), brand=fold(entry.brand);
    var model=name.indexOf(brand+" ")===0?name.slice(brand.length+1):name;
    var core=joinCodes(model.replace(GENERIC," ").replace(/\s+/g," ").trim());
    var cores=[core,brand+" "+core];
    // "galaxy a56" is also said as "samsung a56".
    if(/^galaxy\s/.test(core))cores.push(brand+" "+core.replace(/^galaxy\s+/,""));
    // "Reno14" is said as "reno 14"; "Nord CE4" as "nord ce 4".
    cores.slice().forEach(function(x){var spaced=x.replace(/([a-z])(\d)/g,"$1 $2");if(spaced!==x)cores.push(spaced);});
    var code=core.match(/(?:^|\s)([a-z]{1,3}\d{2,4}[a-z]{0,2})$/);
    return {core:core,cores:cores,brand:brand,code:code?code[1]:""};
  }
  function findNamedPhones(text,directory){
    var phones=directory&&directory.phones||{};
    var q=" "+joinCodes(fold(text).replace(GENERIC," ").replace(/\s+/g," "))+" ";
    var BRANDS=/\b(samsung|apple|iphone|google|pixel|oneplus|redmi|xiaomi|poco|vivo|iqoo|oppo|realme|motorola|moto|nothing|cmf|lava|infinix|tecno|karbonn|honor|hmd|nokia)\b/g;
    var askedBrands=(q.match(BRANDS)||[]);
    var hits={};
    Object.keys(phones).forEach(function(key){
      var entry=phones[key];
      var c=phoneCores(entry);
      if(!/\d/.test(c.core))return;
      var entryWords=" "+fold(entry.name)+" "+c.brand+" ";
      // A brand the user said must be this phone's brand ("oppo reno 14" is never "Xiaomi 14").
      if(askedBrands.length&&!askedBrands.some(function(b){return entryWords.indexOf(" "+b+" ")>=0||(b==="moto"&&c.brand==="motorola")||(b==="iphone"&&c.brand==="apple")||(b==="pixel"&&c.brand==="google")||(b==="xiaomi"&&c.brand==="redmi");}))return;
      // A bare number ("14") needs the brand; a model code ("t4x", "c61") may stand alone
      // only when it points to a single brand (checked below).
      var codeOnly=!askedBrands.length&&!/[a-z]{3,}/.test(c.core);
      if(codeOnly&&!/^[a-z]{1,3}\d{1,4}[a-z]{0,2}$/.test(c.core))return;
      var best=0,variant="";
      c.cores.forEach(function(core){
        var at=core?q.indexOf(" "+core+" "):-1;
        if(at<0)return;
        var score=core.length+(core.indexOf(c.brand)===0?0:1);
        if(score>best){
          best=score;
          // "redmi note 14 pro" must not be answered as plain "Redmi Note 14".
          var next=q.slice(at+core.length+2).split(" ")[0];
          variant=VARIANT.test(next)&&(" "+fold(entry.name)+" ").indexOf(" "+next+" ")<0?next:"";
        }
      });
      // "a56" said alone: the model code by itself, allowed only if one brand has it.
      if(!best&&!askedBrands.length&&c.code&&q.indexOf(" "+c.code+" ")>=0){
        best=c.code.length;codeOnly=true;
        var after=q.slice(q.indexOf(" "+c.code+" ")+c.code.length+2).split(" ")[0];
        variant=VARIANT.test(after)&&(" "+fold(entry.name)+" ").indexOf(" "+after+" ")<0?after:"";
      }
      if(best&&(!hits[entry.url]||hits[entry.url].score<best))hits[entry.url]={entry:entry,key:key,score:best-(variant?3:0),exact:!variant,asked:variant,codeOnly:codeOnly};
    });
    var codeBrands={};
    Object.keys(hits).forEach(function(k){if(hits[k].codeOnly)codeBrands[fold(hits[k].entry.brand)]=1;});
    if(Object.keys(codeBrands).length>1)Object.keys(hits).forEach(function(k){if(hits[k].codeOnly)delete hits[k];});
    var list=Object.keys(hits).map(function(k){return hits[k];}).sort(function(a,b){return b.score-a.score;});
    // "iphone 17 pro" also contains "iphone 17": keep only the most specific names.
    return list.filter(function(h){return h.score>=list[0].score-1;}).slice(0,3);
  }
  var core={fold:fold,findNamedPhones:findNamedPhones,joinCodes:joinCodes,sourceUrl:sourceUrl,resultFields:resultFields,selectResearch:selectResearch,retailerOption:retailerOption,retailerLinksFor:retailerLinksFor,
    requestedPhoneIdentity:requestedPhoneIdentity,classifyPhoneMatches:classifyPhoneMatches,
    answerTopic:answerTopic,matchAnswer:matchAnswer};
  root.CouponWorldAssistantCore=core;
  if(typeof document==="undefined")return;
  var host=document.getElementById("cwAssistant");
  var chat=document.getElementById("cwAssistantMessages");
  var form=document.getElementById("cwAssistantForm");
  var input=document.getElementById("cwAssistantInput");
  var microphone=document.getElementById("cwAssistantMic");
  var voiceToggle=document.getElementById("cwAssistantSpeak");
  var voiceLanguage=document.getElementById("cwAssistantLanguage");
  var notice=document.getElementById("cwAssistantNotice");
  if(!host||!chat||!form||!input||!parser)return;
  var session=null,lastProducts=[],turn=0,pending=false,recognizer=null;
  var categoryPromise=null;
  var answerCoveragePromise=null;
  var directoryPromise=null;
  function phoneDirectory(){
    if(directoryPromise)return directoryPromise;
    directoryPromise=fetch("/data/phone_directory.json",{credentials:"same-origin"})
      .then(function(response){if(!response.ok)throw Error("Phone directory unavailable");return response.json();})
      .catch(function(e){directoryPromise=null;throw e;});
    return directoryPromise;
  }
  var GUIDE_BUDGETS=[[10000,"/seo/phones-under-10000.html"],[15000,"/seo/phones-under-15000.html"],[20000,"/seo/phones-under-20000.html"],
    [25000,"/phones/under-25000/"],[30000,"/seo/phones-under-30000.html"],[50000,"/seo/phones-under-50000.html"]];
  function budgetGuide(budget){
    if(budget==null)return null;
    for(var i=0;i<GUIDE_BUDGETS.length;i++){if(budget<=GUIDE_BUDGETS[i][0])return GUIDE_BUDGETS[i];}
    return GUIDE_BUDGETS[GUIDE_BUDGETS.length-1];
  }
  // A named phone gets its own answer first, whatever the budget said.
  function namedPhoneReply(request,named,research){
    var paragraphs=[],links=[];
    named.forEach(function(hit,index){
      var found=research.search(hit.entry.name+" phone").find(function(item){
        return item&&item.card&&(item.card.model_key===hit.key||fold(displayName(item.card))===fold(hit.entry.name));
      });
      var card=found&&found.card;
      var fields=card?resultFields(card,request.query,4):[];
      if(!index&&!hit.exact)paragraphs.push("आपने जिस '"+hit.asked+"' मॉडल के बारे में पूछा, वह हमारी रिसर्च में अभी नहीं है। सबसे पास का मॉडल नीचे है; इसे वही फोन न मानें।");
      paragraphs.push((index||!hit.exact?"मिलता-जुलता मॉडल — ":"आपका पूछा फोन — ")+hit.entry.name+
        (fields.length?": "+fields.map(function(f){return niceLabel(f.label)+" "+f.value;}).join("; "):"। इसकी पूरी जानकारी नीचे पेज पर है।"));
      var ref=card&&card.research_budget_reference;
      if(ref&&ref.reference_price_inr){
        var day=String(ref.checked_at||"").match(/\d{4}-\d{2}-\d{2}/);
        var price="₹"+Number(ref.reference_price_inr).toLocaleString("en-IN");
        paragraphs.push(price+" "+(ref.retailer||"स्टोर")+" पर "+(day?day[0]:"")+" को दिखा था (आज का दाम नहीं)।"+
          (request.budget!=null?(ref.reference_price_inr<=request.budget?" यह आपके ₹"+request.budget.toLocaleString("en-IN")+" बजट के अंदर था।":" यह आपके ₹"+request.budget.toLocaleString("en-IN")+" बजट से ज़्यादा था।"):""));
      } else if(request.budget!=null){
        paragraphs.push("इस फोन का तारीख़ वाला दाम हमारे पास नहीं है, इसलिए ₹"+request.budget.toLocaleString("en-IN")+" बजट में होना पक्का नहीं कह सकते। स्टोर पर दाम देखें।");
      }
      links.push({label:hit.entry.name+" — पूरी जानकारी",url:hit.entry.url});
    });
    return {paragraphs:paragraphs,links:links};
  }
  var NICE={"chipset":"प्रोसेसर","display type":"डिस्प्ले","display inches":"स्क्रीन","display refresh max hz":"रिफ्रेश रेट",
    "battery mah typical":"बैटरी","rear main mp":"मुख्य कैमरा","front mp":"फ्रंट कैमरा","wired charging max w":"चार्जिंग",
    "network support":"नेटवर्क","ois":"OIS","ip rating":"IP रेटिंग","gpu":"GPU","security support years":"सिक्योरिटी अपडेट (साल)",
    "os upgrade generations":"Android अपडेट","operating system":"सॉफ़्टवेयर","rear camera system":"रियर कैमरा","front camera system":"फ्रंट कैमरा",
    "battery capacity description":"बैटरी","charging description":"चार्जिंग","display type description":"डिस्प्ले"};
  function niceLabel(label){var k=fold(String(label||"").replace(/_/g," "));return NICE[k]||label;}
  function displayName(card){
    var brand=String(card.brand||""),model=String(card.model||"");
    if(card.canonical_name)return String(card.canonical_name);
    if(card.audit_display_name)return String(card.audit_display_name);
    return fold(model).indexOf(fold(brand)+" ")===0?model:(brand+" "+model).trim();
  }
  function answerCoverage(){
    if(answerCoveragePromise)return answerCoveragePromise;
    answerCoveragePromise=fetch("/data/mobile_query_answer_coverage.json",{credentials:"same-origin"})
      .then(function(response){if(!response.ok)throw Error("Answer coverage unavailable");return response.json();})
      .then(function(payload){return Array.isArray(payload.answers)?payload.answers.filter(function(a){return a&&a.indexable;}):[];})
      .catch(function(e){answerCoveragePromise=null;throw e;});
    return answerCoveragePromise;
  }
  function append(role,paragraphs,links,cards) {
    var item=document.createElement("div");
    item.className="cw-assistant-message "+(role==="user"?"cw-assistant-user":"cw-assistant-bot");
    var label=document.createElement("strong");label.textContent=role==="user"?"You":"Coupon World research";item.appendChild(label);
    (paragraphs||[]).forEach(function(p){
      var text=document.createElement("p");text.textContent=p;item.appendChild(text);
    });
    (cards||[]).forEach(function(card){
      var entry=document.createElement("article");entry.className="cw-chat-phone";
      var name=document.createElement("strong");name.textContent=card.name;entry.appendChild(name);
      var feature=document.createElement("div");feature.textContent=card.feature;entry.appendChild(feature);
      var price=document.createElement("small");price.textContent=card.price;entry.appendChild(price);
      item.appendChild(entry);
    });
    (links||[]).filter(function(l){return l&&l.url;}).forEach(function(l){
      var a=document.createElement("a");a.textContent=l.label+" ↗";a.href=l.url;
      if(/^https:\/\//.test(l.url)){a.target="_blank";a.rel=(l.affiliate?"sponsored nofollow ":"")+"noopener noreferrer";}
      item.appendChild(a);
    });
    chat.appendChild(item);
    while(chat.children.length>13)chat.removeChild(chat.firstChild);
    // Start reading a long answer at its first line, not its last link.
    chat.scrollTop=role==="user"?chat.scrollHeight:item.offsetTop-chat.offsetTop-6;
    return item;
  }
  function respond(paragraphs, links, cards, spoken) {
    append("bot",paragraphs,links,cards);
    if(voiceToggle&&voiceToggle.checked&&root.speechSynthesis&&root.SpeechSynthesisUtterance) {
      root.speechSynthesis.cancel();
      var utterance=new root.SpeechSynthesisUtterance(paragraphs.concat((cards||[]).map(function(card){return card.name;})).join(". ").slice(0,450));
      utterance.lang=spoken||voiceLanguage.value||"hi-IN";
      root.speechSynthesis.speak(utterance);
    }
  }
  function catalogue() {
    if(categoryPromise)return categoryPromise;
    categoryPromise=fetch("/data/assistant_category_research.json",{credentials:"same-origin"})
      .then(function(response){if(!response.ok)throw Error("Category research unavailable");return response.json();})
      .then(function(payload){
        if(payload.mode!=="PUBLIC_RESEARCH_ASSISTANT_NO_OFFERS"||!Array.isArray(payload.records))throw Error("Invalid published catalogue");
        return payload.records;
      }).catch(function(e){categoryPromise=null;throw e;});
    return categoryPromise;
  }
  function overviewReply(request, matches) {
    var paragraphs=[];
    var links=[];
    if(request.budget!==null)paragraphs.push("₹"+request.budget.toLocaleString("en-IN")+" बजट पूछा गया है। टीवी, ईयरबड्स और एक्सेसरीज़ के लिए यहाँ विश्वसनीय लाइव कीमत उपलब्ध नहीं है; नीचे दिखे मॉडल बजट-अनुकूल होने की पुष्टि नहीं हैं।");
    if(!matches.length) {
      paragraphs.push("इस शर्त के लिए प्रकाशित कैटलॉग में पर्याप्त मिलान नहीं मिला। मैं कोई मॉडल या कीमत बनाकर नहीं बताऊँगा।");
      return {paragraphs:paragraphs,links:[{label:"टीवी रिसर्च",url:"/tvs/"},{label:"एक्सेसरी रिसर्च",url:"/accessories/"}]};
    }
    paragraphs.push("प्रकाशित रिसर्च में "+matches.length+" संबंधित मॉडल मिले। ये दस्तावेज़ी तथ्य हैं, प्रमाणित performance ranking नहीं।");
    matches.forEach(function(rec) {
      var fields=resultFields(rec,request.query,2);
      paragraphs.push(rec.brand+" "+rec.model+(fields.length?" — "+fields.map(function(f){return f.label+": "+f.value;}).join("; "):" — स्रोत-समर्थित तकनीकी जानकारी अभी सीमित है।"));
      var url=sourceUrl(rec.source_url)||fields[0]&&fields[0].url;
      if(url)links.push({label:rec.brand+" "+rec.model+" — research source",url:url});
      retailLinksForAnswer(rec,rec.brand+" "+rec.model).forEach(function(link){links.push(link);});
    });
    paragraphs.push("रिटेलर लिंक सिर्फ मॉडल के verified listing या saved search के लिए हैं; लाइव checkout price, stock, warranty और delivery की पुष्टि स्टोर पर ही करें। Amazon affiliate links पर Coupon World को commission मिल सकता है; कोई अतिरिक्त शुल्क नहीं।");
    if(!links.some(function(l){return l.label.includes("Amazon")||l.label.includes("Flipkart")||l.label.includes("Croma");})) paragraphs.push("इन मॉडल के लिए मौजूदा डेटा में सही retailer links नहीं हैं। वेबसाइट के TV/earbuds पेज पर उपलब्ध विकल्प देखें।");
    return {paragraphs:paragraphs,links:links};
  }
  function phoneReply(request,matches) {
    var condition=request.budget!==null?"₹"+request.budget.toLocaleString("en-IN")+" तक":"आपकी खोज में";
    var groups=classifyPhoneMatches(request,matches);
    if(request.budget!==null&&!groups.identity) {
      var priced=matches.filter(function(item){
        return item.rows&&item.rows.some(function(row){return row.research_reference;});
      }).slice(0,3);
      if(priced.length) return {
        paragraphs:[condition+" के बजट में ये विकल्प देखें। खरीदने से पहले आज की कीमत जाँच लें।"],
        cards:priced.map(function(item){
          var card=item.card, ref=card.research_budget_reference;
          var fields=resultFields(card,request.query,2);
          var day=String(ref.checked_at).match(/\d{4}-\d{2}-\d{2}/);
          return {name:displayName(card),
            feature:fields.map(function(field){return field.value;}).join(" · "),
            price:"₹"+ref.reference_price_inr.toLocaleString("en-IN")+" · "+ref.retailer+" पर "+(day?day[0]:ref.checked_at)+" को देखा गया"};
        }),
        links:[{label:"पूरी तुलना देखें",url:"#mobileResearchResults"}]
      };
    }
    if(!matches.length) return {
      paragraphs:[condition+" कीमत वाला फ़ोन अभी पक्का नहीं मिला। बजट थोड़ा बदलकर या किसी खास फ़ीचर के साथ फिर पूछें।"],
      links:[{label:"फ़ोन विकल्प देखें",url:"#mobileResearchResults"}]
    };
    var status=document.getElementById("mobileResearchSearchStatus");
    var fallback=!!(status&&/no exact catalogue match/i.test(status.textContent));
    var paragraphs=[],links=[{label:"इन मोबाइलों के प्रमाण और फ़िल्टर देखें",url:"#mobileResearchSearch"}];
    if(groups.identity) {
      if(groups.exact.length) {
        paragraphs.push("सटीक मॉडल मिला: "+(groups.exact[0].card.brand||"")+" "+(groups.exact[0].card.model||"")+". नीचे इससे अलग मॉडल केवल संबंधित विकल्प के रूप में दिखेंगे।");
      } else {
        paragraphs.push("आपने "+groups.identity+" माँगा था, लेकिन उस सटीक मॉडल की पुष्टि इन खोज परिणामों में नहीं हुई। दूसरे मॉडल को वही फोन बताकर नहीं दिखाऊँगा।");
      }
    } else {
      paragraphs.push(fallback?"सटीक मिलान नहीं मिला; पास के documented मॉडल: ":"मौजूदा शोध में "+matches.length+" संबंधित मोबाइल मॉडल:");
    }
    var visible=groups.identity?groups.exact.slice(0,1).concat(groups.related.slice(0,2)):matches.slice(0,3);
    var shopping=root.CouponWorldMobileResearch;
    visible.forEach(function(item) {
      var card=item.card||{}, fields=resultFields(card,request.query,2);
      var name=displayName(card);
      var isExact=!groups.identity||groups.exact.indexOf(item)>=0;
      paragraphs.push((groups.identity?(isExact?"सटीक मॉडल — ":"संबंधित विकल्प (अलग मॉडल) — "):"")+name+
        (fields.length?" — "+fields.map(function(f){return f.label+": "+f.value;}).join("; "):" — स्रोत-समर्थित विस्तृत विवरण अभी उपलब्ध नहीं है।"));
      // Never supply purchase links for a different model in an exact-model request.
      if(isExact&&shopping&&typeof shopping.retailerOptions==="function") {
        var choices=shopping.retailerOptions(card);
        choices.forEach(function(choice) {
          var safe=retailerOption({retailer:String(choice.retailer||"").toLowerCase(),url:choice.url,
            exact_model_link:choice.exact_model_link});
          if(safe)links.push({label:safe.exact_model_link?safe.retailer+" · exact-model listing for "+name+" (verify variant and price)":
            "Search "+safe.retailer+" for "+name+" (listing unverified)",
            url:safe.url,affiliate:safe.affiliate});
        });
      }
    });
    paragraphs.push("यह research coverage क्रम है, verified Top-3 खरीद सलाह नहीं। कीमत, स्टॉक और RAM/storage की पुष्टि स्टोर पर करें। केवल पहले से सहेजे गए मॉडल लिंक या retailer searches उपलब्ध हैं; Amazon affiliate links से Coupon World को commission मिल सकता है।");
    return {paragraphs:paragraphs,links:links};
  }
  async function ask(value) {
    var raw=String(value||"").trim().slice(0,240);
    if(!raw||pending)return;
    pending=true;
    input.value="";
    append("user",[raw]);
    var local=++turn;
    var greeting=/^(?:hi|hello|नमस्ते|हैलो|help|मदद|what can you do|क्या कर सकते हो)[?!. ]*$/i.test(raw);
    var heard=raw;
    // First ask the site's own knowledge: models, comparisons, technical words,
    // questions about Coupon World. Budget searches continue to the finder below.
    try {
      var knowledge=greeting||!root.CouponWorldKnowledge?null:await root.CouponWorldKnowledge.load();
      var known=knowledge&&knowledge.answer(raw,{products:lastProducts,hindi:!/^en/.test(voiceLanguage.value||"hi")});
      if(known){
        if(known.kind==="list"&&known.category){
          var stores=selectResearch(await catalogue().catch(function(){return [];}),parser.modulate(raw,null),known.category);
          stores.slice(0,2).forEach(function(record){known.links=known.links.concat(retailLinksForAnswer(record,record.brand+" "+record.model).filter(function(l){return l.affiliate;}));});
        }
        if(known.products.length)lastProducts=known.products;
        if(local===turn)respond(known.paragraphs,known.links,known.cards,known.hindi?"hi-IN":"en-IN");
        pending=false;
        return;
      }
      if(knowledge)heard=knowledge.repair(raw);
    } catch(_) { heard=raw; /* the finder below still works without the knowledge file */ }
    lastProducts=[];
    var request=parser.modulate(heard,session);
    session=request;
    try {
      if(greeting) {
        respond(["नमस्ते! फ़ोन, टीवी या ईयरबड का नाम बोलिए, दो मॉडल का फ़र्क पूछिए, या कोई टेक्निकल शब्द, जैसे OIS या Mini-LED।","जैसे: 'Galaxy A56 की बैटरी', 'पंद्रह हजार में कैमरा फोन', '8 फ़ुट दूर से कितने इंच का टीवी'।"]);
      } else if(request.category==="phones") {
        var research=root.CouponWorldMobileResearch;
        if(!research||typeof research.search!=="function") {
          respond(["मोबाइल सर्च अभी उपलब्ध नहीं है; कृपया नीचे मौजूदा मोबाइल रिसर्च देखें।"],[{label:"मोबाइल खोज",url:"#mobileResearchSearch"}]);
        } else {
          var searchQuery=typeof research.assistantQuery==="function" ? research.assistantQuery(request) : request.query;
          var matches=research.search(searchQuery);
          var status=document.getElementById("mobileResearchSearchStatus");
          // Core catalogue fetch starts on page load; do not make a duplicate fetch.
          if(!matches.length&&status&&/loading|लोड|research unavailable/i.test(status.textContent)) {
            var retries=0;
            while(retries<24&&local===turn) {
              await new Promise(function(resolve){setTimeout(resolve,150);});
              matches=research.search(searchQuery);
              if(matches.length||!/loading|लोड/i.test(status.textContent))break;
              retries++;
            }
          }
          if(local===turn) {
            if(request.budget!==null&&!requestedPhoneIdentity(request)&&typeof research.nearbyBudgetMatches==="function"&&matches.length<3) {
              var seen=new Set(matches.map(function(item){return item.card.model_key;}));
              matches=matches.concat(research.nearbyBudgetMatches(searchQuery).filter(function(item){
                return !seen.has(item.card.model_key);
              })).slice(0,3);
            }
            var phone=phoneReply(request,matches||[]);
            var directory=null;
            try { directory=await phoneDirectory(); } catch(_) { directory=null; }
            var named=directory?findNamedPhones(heard+" "+(request.baseQuery||""),directory):[];
            var identityGroups=classifyPhoneMatches(request,matches);
            var exactHit=!!(identityGroups.identity&&identityGroups.exact.length);
            if(named.length&&exactHit){
              // Exact model found by the research search: also link its own page.
              phone.links=[{label:named[0].entry.name+" — पूरी जानकारी",url:named[0].entry.url}].concat(phone.links||[]);
            }
            if(named.length&&!exactHit&&local===turn){
              // Name first: "Galaxy A56" is answered as the Galaxy A56 even if a budget was also said.
              var own=namedPhoneReply(request,named,research);
              phone={paragraphs:own.paragraphs,links:own.links.concat(phone.links||[]).slice(0,8)};
            } else if(!(matches&&matches.length)&&local===turn){
              // Nothing priced inside the budget: never stop at "not found".
              var brand=answerBrand(heard+" "+(request.baseQuery||""));
              var extra=[],extraLinks=[];
              if(brand){
                var brandMatches=research.search(brand+" phone").slice(0,3);
                if(brandMatches.length){
                  extra.push("इस बजट में पक्के दाम वाला "+brand+" फोन नहीं मिला। हमारी रिसर्च में "+brand+" के ये फोन हैं (दाम स्टोर पर देखें): "+
                    brandMatches.map(function(item){return displayName(item.card);}).join(", ")+"।");
                  brandMatches.forEach(function(item){
                    var hit=directory&&directory.phones&&directory.phones[item.card.model_key];
                    if(hit)extraLinks.push({label:hit.name+" — पूरी जानकारी",url:hit.url});
                  });
                }
              }
              var guide=budgetGuide(request.budget);
              if(guide)extraLinks.push({label:"₹"+guide[0].toLocaleString("en-IN")+" तक के फोन की गाइड",url:guide[1]});
              extraLinks.push({label:"सभी फोन एक जगह देखें",url:"/phones/all/"});
              phone={paragraphs:(extra.length?extra:phone.paragraphs).concat(extra.length?[]:["नीचे बजट गाइड और सभी फोन की सूची खोलें।"]),
                     links:extraLinks.concat(phone.links||[]),cards:phone.cards};
            }
            // If this exact question already has a source-checked answer page,
            // lead with it. Best-effort: never block or break the normal reply.
            try {
              var cov=await answerCoverage();
              var curated=core.matchAnswer(cov,request,raw);
              if(curated&&local===turn){
                phone.paragraphs.unshift(curated.isHindi
                  ? "इस सवाल का स्रोत-जाँचा जवाब हमारी साइट पर है — नीचे पूरा पेज खोलें।"
                  : "We have a source-checked answer page for this exact question — open it below.");
                phone.links.unshift({label:(curated.entry.title_en&&!curated.isHindi?curated.entry.title_en:curated.entry.title_hi)||(curated.isHindi?"पूरा जवाब देखें":"Read the full answer"),url:curated.route});
              }
            } catch(_) { /* coverage optional; fall back to research view */ }
            if(local===turn)respond(phone.paragraphs,phone.links,phone.cards);
          }
        }
      } else {
        var records=await catalogue();
        if(local===turn){
          var categories=request.category==="all"?["tvs","earbuds","accessories"]: [request.category];
          var chosen=[];
          categories.forEach(function(category){
            selectResearch(records,request,category).forEach(function(record){
              if(!chosen.includes(record))chosen.push(record);
            });
          });
          var result=overviewReply(request,chosen.slice(0,3));
          respond(result.paragraphs,result.links);
        }
      }
    } catch (_) {
      if(local===turn)respond(["मौजूदा रिसर्च फ़ाइल अभी नहीं खुल पा रही है। मैंने कोई विकल्प या कीमत अनुमान से नहीं बनाई।"],[{label:"कैटेगरी देखें",url:"/tvs/"},{label:"मोबाइल शोध",url:"#mobileResearchSearch"}]);
    } finally {
      pending=false;
    }
  }
  // Fetch the knowledge file as soon as someone shows interest, not on page load.
  function warm(){if(root.CouponWorldKnowledge)root.CouponWorldKnowledge.load().catch(function(){});}
  input.addEventListener("focus",warm,{once:true});
  microphone.addEventListener("click",warm,{once:true});
  form.addEventListener("submit",function(event){event.preventDefault();ask(input.value);});
  document.querySelectorAll("[data-cw-assistant-example]").forEach(function(button){
    button.addEventListener("click",function(){input.value=button.getAttribute("data-cw-assistant-example")||"";ask(input.value);});
  });
  var Recognition=root.SpeechRecognition||root.webkitSpeechRecognition;
  if(!Recognition) {
    microphone.disabled=true;
    microphone.title="Voice recognition is unsupported in this browser. Type your question instead.";
    if(notice)notice.textContent="Text chat works on all supported browsers. Microphone needs browser speech recognition and your permission.";
  } else {
    microphone.addEventListener("click",function(){
      if(recognizer){recognizer.stop();return;}
      try {
        recognizer=new Recognition();
        recognizer.lang=voiceLanguage.value||"hi-IN";
        recognizer.interimResults=false;
        recognizer.maxAlternatives=5;
        recognizer.onresult=function(e){
          var options=Array.prototype.map.call((e.results&&e.results[0])||[],function(a){return String(a.transcript||"").trim();}).filter(Boolean);
          if(!options.length)return;
          var send=function(words){input.value=words.slice(0,240);ask(input.value);};
          // Unclear speech gives several guesses; use the one that names something real.
          if(options.length>1&&root.CouponWorldKnowledge)root.CouponWorldKnowledge.load().then(function(k){send(k.pick(options));},function(){send(options[0]);});
          else send(options[0]);
        };
        recognizer.onerror=function(e){if(notice)notice.textContent="माइक से सुनना संभव नहीं हुआ ("+(e.error||"unknown")+"). आप लिखकर पूछ सकते हैं।";};
        recognizer.onend=function(){recognizer=null;microphone.setAttribute("aria-pressed","false");microphone.textContent="🎙 बोलें";};
        recognizer.start();microphone.setAttribute("aria-pressed","true");microphone.textContent="■ रोकें";
        if(notice)notice.textContent="Listening with your browser's speech service. Audio handling depends on your browser; Coupon World does not store recordings.";
      } catch(_) {
        recognizer=null;
        if(notice)notice.textContent="यह ब्राउज़र माइक्रोफोन चालू नहीं कर सका। कृपया लिखें।";
      }
    });
  }
  function reset(){session=null;lastProducts=[];}
  root.CouponWorldAssistant={ask:ask,reset:reset};
  // A question typed on another page arrives as /#cwAssistant?ask=...
  function askFromLink(){
    var found=/^#cwAssistant\?ask=(.+)$/.exec(root.location.hash),question="";
    if(!found)return;
    try{question=decodeURIComponent(found[1]).trim().slice(0,240);}catch(e){return;}
    if(!question)return;
    root.location.replace("#cwAssistant"); // the homepage box holding the assistant opens on this address
    for(var box=host;box;box=box.parentElement){if(box.tagName==="DETAILS")box.open=true;}
    input.value=question;
    root.setTimeout(function(){host.scrollIntoView();ask(question);},60);
  }
  root.addEventListener("hashchange",askFromLink);
  if(document.readyState==="complete")askFromLink();else root.addEventListener("load",askFromLink);
}(typeof window!=="undefined"?window:globalThis));
