/* Coupon World answer engine: understands unclear speech and answers from the
   site's own published facts (data/assistant_knowledge.json). Runs in the
   browser; no paid AI service, and an unrecorded fact is reported as unrecorded. */
(function (root) {
  "use strict";
  var NUMBERS = ("शून्य एक दो तीन चार पांच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस " +
    "बीस इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस " +
    "चालीस इकतालीस बयालीस तैंतालीस चौवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ " +
    "साठ इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उनासी " +
    "अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे").split(" ");
  var EXTRA_NUMBERS = {"पाँच":5,"छः":6,"छ":6,"छे":6,"पन्द्रह":15,"पंदरह":15,"चौदा":14,"तेरा":0,"सोला":16,"अड़सठ":68,"वन":1,"टू":2,"थ्री":3,"फोर":4,"फाइव":5,"सिक्स":6,"सेवन":7,"एट":8,"नाइन":9,"टेन":10,"इलेवन":11,"ट्वेल्व":12,"थर्टीन":13,"फोर्टीन":14,"फिफ्टीन":15,"सिक्सटीन":16,"सेवनटीन":17,"एटीन":18,"नाइनटीन":19,"ट्वेंटी":20,"थर्टी":30,"फोर्टी":40,"फिफ्टी":50,"सिक्सटी":60,"सेवेंटी":70,"एटी":80,"नाइंटी":90,"उनहतर":69,"उन्हत्तर":69,"पैसठ":65,"तैतालीस":43,"पचीस":25,
    eleven:11,twelve:12,thirteen:13,fourteen:14,fifteen:15,sixteen:16,seventeen:17,eighteen:18,nineteen:19,twenty:20,thirty:30,forty:40,fifty:50,sixty:60,seventy:70,eighty:80,ninety:90,
    one:1,two:2,three:3,four:4,five:5,six:6,seven:7,eight:8,nine:9,ten:10,
    gyarah:11,barah:12,terah:13,chaudah:14,chauda:14,pandrah:15,pandra:15,solah:16,satrah:17,atharah:18,unnis:19,bees:20,ikkis:21,pachees:25,pacchis:25,pachis:25,chabbis:26,tees:30,battis:32,paintis:35,chhattis:36,chattis:36,chalis:40,tetalis:43,taintalis:43,pachas:50,pachpan:55,chhappan:56,chappan:56,saath:60,painsath:65,adsath:68,unhattar:69,sattar:70,pachattar:75,assi:80};
  delete EXTRA_NUMBERS["तेरा"];
  var LETTERS = {"ए":"a","बी":"b","सी":"c","डी":"d","ई":"e","एफ":"f","जी":"g","एच":"h","आई":"i","जे":"j","के":"k","एल":"l","एम":"m","एन":"n","ओ":"o","पी":"p","क्यू":"q","आर":"r","एस":"s","टी":"t","यू":"u","वी":"v","डब्ल्यू":"w","एक्स":"x","वाई":"y","जेड":"z"};
  // Words people say -> the token used for matching. Latin and Devanagari together.
  var WORDS = {
    samsung:"सैमसंग सैमसुंग samsang samsumg", galaxy:"गैलेक्सी गैलक्सी galexy galxy", apple:"एप्पल ऐपल एपल", iphone:"आईफोन आइफोन आयफोन ifone iphon", oneplus:"वनप्लस वनप्लेस oneplas", redmi:"रेडमी redme redmee radmi", xiaomi:"शाओमी शियोमी श्याओमी mi xiomi shaomi", poco:"पोको", vivo:"विवो वीवो", iqoo:"आईकू आइकू आईक्यू iqo", oppo:"ओप्पो opo", realme:"रियलमी रीयलमी रियलमि realmi riyalmi reame relme reelme", motorola:"मोटोरोला मोटो moto", nothing:"नथिंग", google:"गूगल", pixel:"पिक्सल पिक्सेल", lava:"लावा", infinix:"इनफिनिक्स इन्फिनिक्स", tecno:"टेक्नो techno", itel:"आईटेल", nokia:"नोकिया", honor:"हॉनर ऑनर", hmd:"एचएमडी", karbonn:"कार्बन karbon", cmf:"सीएमएफ", huawei:"हुआवेई", asus:"आसुस", jio:"जियो", micromax:"माइक्रोमैक्स", lenovo:"लेनोवो", acer:"एसर",
    sony:"सोनी", lg:"एलजी", tcl:"टीसीएल", hisense:"हाइसेंस", haier:"हायर", vw:"वीडब्ल्यू", lumio:"लुमियो", bravia:"ब्राविया", panasonic:"पैनासोनिक", toshiba:"तोशिबा", philips:"फिलिप्स", onida:"ओनिडा", vu:"", boat:"बोट", noise:"नॉइज़ नॉइस नॉयज", jbl:"जेबीएल", skullcandy:"स्कलकैंडी", airpods:"एयरपॉड्स एयरपॉड airpod", boult:"बोल्ट", bose:"बोस",
    note:"नोट not nota", nord:"नॉर्ड नोर्ड", narzo:"नार्जो नारज़ो", reno:"रेनो leno लेनो", pro:"प्रो plo प्लो परो", max:"मैक्स", plus:"प्लस", ultra:"अल्ट्रा", mini:"मिनी", lite:"लाइट lait", neo:"नियो", edge:"एज", fusion:"फ्यूजन फ्यूज़न", turbo:"टर्बो", power:"पावर powel पावल", fold:"फोल्ड", flip:"फ्लिप", find:"फाइंड", signature:"सिग्नेचर", air:"एयर", enco:"एनको", ce:"सीई", fe:"एफई", gt:"जीटी", curve:"कर्व", prime:"प्राइम", spark:"स्पार्क", camon:"कैमन", pova:"पोवा", hot:"हॉट", smart:"स्मार्ट", zero:"ज़ीरो", razr:"रेज़र", agni:"अग्नि", blaze:"ब्लेज़", shark:"शार्क", bold:"बोल्ड", storm:"स्टॉर्म", yuva:"युवा", virat:"विराट", rebel:"रेबेल",
    phone:"फोन मोबाइल स्मार्टफोन मोबाईल mobile smartphone phones mobiles fone phon", tv:"टीवी टेलीविजन टेलिविजन television tvs tivi teevee", earbuds:"ईयरबड्स ईयरबड इयरबड्स इयरबड एयरबड्स earbud earphones earphone headphones headphone ईयरफोन इयरफोन हेडफोन", buds:"बड्स बड bud", charger:"चार्जर adapter एडाप्टर", watch:"वॉच घड़ी smartwatch स्मार्टवॉच", laptop:"लैपटॉप", tablet:"टैबलेट टेबलेट tab", fridge:"फ्रिज",
    battery:"बैटरी बैट्री बेटरी batery battry batry betri", charging:"चार्जिंग charge चार्ज", camera:"कैमरा कैमरे कैमेरा camra kamra cemera kaimra photo फोटो photography picture तस्वीर", selfie:"सेल्फी", front:"फ्रंट", display:"डिस्प्ले स्क्रीन screen disply skrin", processor:"प्रोसेसर prosesar procesor chip चिप चिपसेट chipset", ram:"रैम", storage:"स्टोरेज memory मेमोरी", price:"कीमत दाम rate रेट प्राइस भाव kimat keemat daam dam prise", update:"अपडेट updates अपडेट्स", speaker:"स्पीकर speakers", sound:"साउंड आवाज़ awaz awaaz", gaming:"गेमिंग गेम game games गेम्स खेलने", weight:"वजन wajan vajan भारी", colour:"रंग कलर color colors colours rang", network:"नेटवर्क signal सिग्नल", design:"डिजाइन डिज़ाइन", size:"साइज़ साइज आकार saiz", port:"पोर्ट ports", box:"बॉक्स डिब्बे डिब्बा", sim:"सिम", android:"एंड्रॉयड एंड्रॉइड", zoom:"ज़ूम जूम", wireless:"वायरलेस", mic:"माइक microphone", jack:"जैक",
    inch:"इंच inches इन्च", feet:"फुट फीट फ़ुट फूट foot ft", metre:"मीटर meter meters metres", door:"दूर दूरी distance duri", hour:"घंटे घंटा ghante ghanta hours",
    difference:"फर्क अंतर फ़र्क fark farak antar diff", compare:"तुलना मुकाबला comparison muqabla tulna vs versus बनाम वर्सेस", better:"बेहतर behtar", meaning:"मतलब अर्थ matlab mtlb arth means", best:"बेस्ट सबसे sabse", cheapest:"सस्ता सस्ती सस्ते sasta sasti saste cheap lowest", fast:"tez तेज़ तेज teji fastest", biggest:"बड़ी बड़ा बड़े badi bada bade zyada ज्यादा सर्वाधिक highest largest most", cheapest:"सस्ता सस्ती सस्ते sasta sasti cheap", buy:"kharid खरीद खरीदूं खरीदना खरीदें लेना लूं लूँ kharidu kharidna lena lun lu", good:"अच्छा अच्छी अच्छे acha accha achha achi acchi",
    waterproof:"वॉटरप्रूफ वाटरप्रूफ watarproof", water:"पानी paani pani", android_:""
  };
  delete WORDS.android_;
  // Ordinary words that must never be "corrected" into a product or a term.
  var STOP = ("का की के को में मे से पर है हैं हो होता होती होते था थी हूं हूँ और या तो भी ही ये यह वो वह इस उस इसका उसका इसकी उसकी इसके इसमें उसमें कैसा कैसी कैसे कितना कितनी कितने कौन कौनसा कौनसी कौनसे क्या क्यों क्यूं कब कहां कहाँ कर करें करो करता करती करना रहा रही रहे गया गई एक सब कुछ कोई मुझे मुझको मेरा मेरी मेरे हमारा आप आपका तुम अपना अपने जी हां हाँ नहीं ना मत बताओ बताइए बताना बता बोलो दिखाओ दिखाइए चाहिए चाहता चाहती वाला वाली वाले तक अंदर नीचे ऊपर कम ज़रा जरा भाई यार अरे सुनो अच्छा बहुत बारे काम साथ लिए बिना दो सही ठीक घर कमरे कमरा जल्दी होगा होगी सकता सकते सकती लेते लेता लेती लेकर देते देता देती देना दे ले लो करते करवा बनाते बनता बनाना जाता जाती जाते जाए जाएगा होने होकर रखना रखता चलाना चलाने चलते देखना देखने देखें बजट पुराना नया नई नए अभी आज कल फिर जब तब अगर लेकिन पर मगर इतना इतनी उतना ज्यादातर हमेशा क्योंकि इनमें उनमें इनका उनका वहां यहां यहाँ वहाँ लोग बच्चे बच्चों पापा मम्मी मां माँ बेटे बेटी पत्नी सपोर्ट मोटा मोटी मोटे पतला पतली चुनें चुने चुनना पता लगाना मिलेगा मिलेगी मिलता मिलती आता आती आते चलेगा चलेगी चलता लगा लगता लगेगा रखे समझाओ समझाइए खत्म रोज दिन साल हजार हज़ार लाख रुपये रुपए रुपया " +
    "ka ki ke ko mein me main se par pe hai hain ho hota hoti hote tha thi hu hoon aur ya to bhi hi ye yeh yah vo wo woh is us iska uska iski iske isme usme kaisa kaisi kaise kitna kitni kitne kaun kon kaunsa konsa kaunsi konsi kya kyu kyun kyon kab kahan kar kare karo karta karna raha rahi gaya ek sab kuch koi mujhe mera meri mere aap aapka tum apna ji haan nahi nahin na mat batao bataiye batana bata bolo dikhao chahiye vala vali vale wala wali wale tak andar niche neeche upar kam jara zara bhai yaar yar are suno bahut bare baare kaam sath liye bina do sahi theek thik ghar kamre kamra jaldi hoga hogi sakta sakte lete leta leti dete deta dena de le lo karte banate banta jata jati jate jaye jayega hone rakhna chalana chalane chalte dekhna dekhne budget purana naya nayi naye abhi aaj kal phir jab tab agar lekin magar itna itni hamesha kyunki inme unme yahan wahan log bachche papa mummy maa beta beti support supported karti works working mota moti mote patla patli chune choose select pata lagana milega milegi milta aata aati aate chalega chalta laga lagta lagega samjhao khatam roz din saal hajar hazar lakh rupaye rupees rs " +
    "the a an of in on at for with to is are was be it this that these those what which who why how when where does do did can could will would should i my me you your and or but not no yes has have had get got tell show give about any there than then its from under below within upto up by as if so much many long need want please hey hello hi ok okay phone's vs work works mean use used new more less very").split(/\s+/);
  var QUESTION_WORDS=/(^| )(kya|kaise|kaisa|kaisi|kyu|kyun|kyon|kitna|kitni|kitne|kab|kaun|kon|konsa|kaunsa|hai|hain|batao|bata|chahiye|wala|wali|wale|ka|ki|ke|ko|mein|se|hota|hoti|karo|karna|matlab|bhai|lena|aur|sabse|kharidu|accha|acha|nahi|ho|jata|jati|fark|farak|tak)( |$)/;

  function fold(value) {
    return String(value == null ? "" : value).normalize("NFKC").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f\u093c]/g, "").normalize("NFC")
      .replace(/[०-९]/g, function (c) { return String(c.charCodeAt(0) - 0x966); });
  }
  var ENGLISH = /(^| )(what|which|how|why|does|is|are|the|with|for|under|best|can|should|do|i|tell|explain|difference|between|good|will|any|have|has|much|many|it|this|my|a|on|of|in)( |$)/;
  function isHindi(value, fallback) {
    // The model suffix in “iPhone SE 2022” is not a Hindi postposition.
    var raw = String(value || "").replace(/\biphone se (?=2022\b|3\b)/ig, "iphone "), words = " " + raw.toLowerCase().replace(/[^a-z0-9 ]+/g, " ") + " ";
    if (fallback !== undefined && !/[\u0900-\u097f]/.test(raw) && !QUESTION_WORDS.test(words) && !ENGLISH.test(words)) return fallback;
    return /[\u0900-\u097f]/.test(raw) || QUESTION_WORDS.test(" " + raw.toLowerCase().replace(/[^a-z0-9 ]+/g, " ").replace(/\s+/g, " ") + " ");
  }
  /* --- sound-alike matching ------------------------------------------- */
  var CONSONANTS = {"क":"k","ख":"kh","ग":"g","घ":"gh","ङ":"n","च":"ch","छ":"ch","ज":"j","झ":"jh","ञ":"n","ट":"t","ठ":"th","ड":"d","ढ":"dh","ण":"n","त":"t","थ":"th","द":"d","ध":"dh","न":"n","प":"p","फ":"ph","ब":"b","भ":"bh","म":"m","य":"y","र":"r","ल":"l","व":"v","श":"sh","ष":"sh","स":"s","ह":"h","ळ":"l"};
  var VOWELS = {"अ":"a","आ":"a","इ":"i","ई":"i","उ":"u","ऊ":"u","ऋ":"ri","ए":"e","ऐ":"e","ओ":"o","औ":"o","ऑ":"o","ऍ":"e","ा":"a","ि":"i","ी":"i","ु":"u","ू":"u","ृ":"ri","े":"e","ै":"e","ो":"o","ौ":"o","ॉ":"o","ॅ":"e","ं":"n","ँ":"n","ः":"h"};
  function latin(word) {
    var out = "";
    for (var i = 0; i < word.length; i++) {
      var c = word[i], next = word[i + 1];
      if (CONSONANTS[c]) { out += CONSONANTS[c]; if (next && CONSONANTS[next]) out += "a"; else if (next === "ं" || next === "ँ") out += "a"; }
      else if (VOWELS[c]) out += VOWELS[c];
      else if (c !== "्") out += c;
    }
    return out;
  }
  function sounds(word) {
    var s = /[\u0900-\u097f]/.test(word) ? latin(word) : word;
    return s.replace(/ph/g, "f").replace(/sh/g, "S").replace(/ch/g, "C").replace(/th/g, "T").replace(/([kgdbj])h/g, "$1").replace(/ck/g, "k")
      .replace(/c(?=[eiy])/g, "s").replace(/[cq]/g, "k").replace(/x/g, "ks").replace(/w/g, "v").replace(/z/g, "j")
      .replace(/y(?=[^aeiou]|$)/g, "i").replace(/[aeiou]+/g, function (v) { return v[0]; }).replace(/(.)\1+/g, "$1");
  }
  var NEAR = {};
  // Childlike or slurred speech: s/t, r/l, k/t, g/d and similar swaps cost little.
  "st.35 sS.15 sT.25 St.4 rl.3 ry.45 ly.4 kt.4 gd.4 tT.1 td.35 Td.35 pf.3 bv.3 vf.4 jd.5 js.4 Cs.35 Ct.4 CS.3 Cj.35 nm.4 kg.35 pb.35 rd.45 nl.45".split(" ").forEach(function (p) { NEAR[p[0] + p[1]] = NEAR[p[1] + p[0]] = Number(p.slice(2)); });
  function vowel(c) { return "aeiou".indexOf(c) >= 0; }
  function weight(c) { return vowel(c) ? .25 : c === "h" || c === "n" ? .6 : .9; }
  function distance(a, b) {
    var rows = [[0]], i, j;
    for (j = 1; j <= b.length; j++) rows[0][j] = rows[0][j - 1] + weight(b[j - 1]);
    for (i = 1; i <= a.length; i++) {
      rows[i] = [rows[i - 1][0] + weight(a[i - 1])];
      for (j = 1; j <= b.length; j++) {
        var x = a[i - 1], y = b[j - 1];
        var swap = x === y ? 0 : vowel(x) && vowel(y) ? .15 : vowel(x) !== vowel(y) ? 1.1 : (NEAR[x + y] || 1);
        rows[i][j] = Math.min(rows[i - 1][j - 1] + swap, rows[i - 1][j] + weight(x), rows[i][j - 1] + weight(y));
      }
    }
    var total = 0;
    for (i = 0; i < b.length; i++) total += weight(b[i]);
    return rows[a.length][b.length] / Math.max(total, .9);
  }

  function build(knowledge) {
    var stop = Object.create(null), exact = Object.create(null), heard = [], numberWords = Object.create(null);
    STOP.forEach(function (w) { stop[fold(w)] = 1; });
    NUMBERS.forEach(function (w, i) { if (i) numberWords[fold(w)] = i; });
    Object.keys(EXTRA_NUMBERS).forEach(function (w) { numberWords[fold(w)] = EXTRA_NUMBERS[w]; });
    // Short everyday words that are also product names: exact matches only.
    var EXACT_ONLY = /^(spark|hot|bold|storm|zero|smart|curve|air|find|edge|prime|blaze|yuva|shark|fold|flip|box|port|size|sim|jack|mic|sound|good|buy|watch|agni|virat|rebel|note|max|mini|lite|neo|power|front|zoom|network|design|weight|colour|feet|metre|door|hour|bose|boat|boult|honor|itel|jio|vw|vu|lg|best|biggest|cheapest|compare|better)$/;
    function learn(word, canon) {
      word = fold(word);
      if (!word || exact[word]) return;
      exact[word] = canon;
      if (word.length >= 3 && !/\d/.test(word) && !EXACT_ONLY.test(canon) && word !== "moto" && word !== "मोटो") heard.push([sounds(word), canon]);
    }
    Object.keys(WORDS).forEach(function (canon) {
      learn(canon, canon);
      WORDS[canon].split(" ").forEach(function (w) { learn(w, canon); });
    });
    delete stop["not"]; // "redmi not 14" is decided by context below
    var engine = {stop: stop, exact: exact};

    function rawTokens(value) {
      return fold(value).replace(/(\d),(?=\d{2,3}\b)/g, "$1").replace(/\+/g, " plus ").replace(/&/g, " and ").replace(/[’']s\b/g, "")
        .replace(/(?:two|to|टू|दो|2) (?:point|पॉइंट|प्वाइंट|पॉइन्ट) (one|वन|एक|1|zero|जीरो|0)(?= |$)/g, function (m, d) { return /one|वन|एक|1/.test(d) ? "2·1" : "2·0"; }).replace(/(\d)\.(\d)/g, "$1·$2").replace(/[^a-z0-9\u0900-\u097f·]+/g, " ").replace(/·/g, ".")
        // "note14" -> "note 14", "120hz" -> "120 hz", but keep a56 / 13r / ip68 together.
        .replace(/([a-z]{3,})(\d)/g, "$1 $2").replace(/(\d)(hz|mah|gb|tb|mp|inch|watt|fps|mm|nm|ft)\b/g, "$1 $2").replace(/([\u0900-\u097f])(\d)/g, "$1 $2").replace(/(\d)([\u0900-\u097f])/g, "$1 $2")
        .trim().split(/\s+/).filter(Boolean);
    }
    function unstammer(tokens) {
      var out = [];
      tokens.forEach(function (token, i) {
        token = token.replace(/^([a-z\u0900-\u097f])\1{2,}/, "$1").replace(/([a-z\u0900-\u097f])\1{2,}/g, "$1");
        var next = tokens[i + 1];
        if (next && !/\d/.test(token)) {
          if (next === token) return;
          // Spelt letters (एम ए एच) and real short terms are not a stammer.
          if ((LETTERS[token] && LETTERS[next]) || termWords[token]) { out.push(token); return; }
          var a = sounds(token), b = sounds(next);
          // "सै सै सैमसंग", "ba ba battery": a short start of the next word is a stammer.
          if (a.length <= 3 && b.length > a.length && a[0] === b[0] && (b.indexOf(a) === 0 || (!stop[token] && a.length <= 2 && !/^[a-z]$/.test(token)))) return;
        }
        out.push(token);
      });
      return out;
    }
    var remembered = Object.create(null);
    function lookup(token) {
      if (remembered[token] === undefined) remembered[token] = search(token);
      return remembered[token];
    }
    function search(token) {
      if (exact[token]) return exact[token];
      if (stop[token] || real[token] || token.length < 3 || /\d/.test(token)) return null;
      var forms = [token], folded = token.replace(/^(.{1,3}?)\1+/, "$1");
      if (folded !== token) {
        if (exact[folded]) return exact[folded];
        forms.unshift(folded);
      }
      var best = null, second = 9;
      forms.forEach(function (form) {
        var s = sounds(form);
        heard.forEach(function (row) {
          if (Math.abs(row[0].length - s.length) > 3) return;
          var d = distance(s, row[0]);
          // "एमोलेड" and "amoled" are one word in two scripts, not two rival guesses.
          var rival = function (a, b) { return a[1] !== b[1] && distance(a[2], b[2]) > .2; };
          if (!best || d < best[0]) { if (best && rival(best, [0, row[1], row[0]])) second = best[0]; best = [d, row[1], row[0]]; }
          else if (d < second && rival(best, [0, row[1], row[0]])) second = d;
        });
      });
      if (!best) return null;
      var solid = best[2].replace(/[aeiou]/g, "").length;
      var limit = solid <= 2 ? .1 : solid === 3 ? .17 : .23;
      return best[0] <= limit && second - best[0] >= .02 ? best[1] : null;
    }
    /* Returns canonical tokens plus what was changed on the way. */
    function understand(value, plain) {
      var tokens = plain ? rawTokens(value) : unstammer(rawTokens(value)), out = [], fixed = [], known = 0;
      tokens.forEach(function (token, i) {
        var prev = out[out.length - 1] || "", next = tokens[i + 1] || "";
        if (numberWords[token] !== undefined) {
          var n = numberWords[token];
          var unit = /^(हजार|hajar|hazar|thousand|लाख|lakh|सौ|इंच|inch|inches|फुट|फीट|feet|foot|ft|मीटर|जीबी|gb|जी|g|हर्ट्ज|hz|एमपी|mp|मेगापिक्सल|वाट|वॉट|w|k|के)$/.test(next);
          var named = !!prev && !stop[prev] && !/^\d/.test(prev);
          if (n > 10 || unit || named) {
            if (/^\d+$/.test(prev) && Number(prev) >= 20 && Number(prev) % 10 === 0 && n < 10 && !unit) out[out.length - 1] = String(Number(prev) + n);
            else if (/^[1-9]00$/.test(prev)) out[out.length - 1] = String(Number(prev) + n);
            else out.push(String(n));
            return;
          }
        }
        if ((token === "सौ" || token === "hundred") && /^[1-9]$/.test(prev)) { out[out.length - 1] = prev + "00"; return; }
        if (LETTERS[token] && (LETTERS[token] !== "k" || /^\d/.test(next)) && (/^\d/.test(next) || numberWords[next] || /^\d+$/.test(prev) || /^[a-z]$/.test(prev) || LETTERS[next])) { out.push(LETTERS[token]); return; }
        if (token === "not") { out.push(/^\d/.test(next) || numberWords[next] ? "note" : "not"); return; }
        if (exact[token]) { out.push(exact[token]); return; }
        if (termWords[token] || stop[token] || /\d/.test(token) || plain) { out.push(token); return; }
        var guess = lookup(token);
        if (guess) { out.push(guess); fixed.push([token, guess]); } else out.push(token);
      });
      // "one plus" -> oneplus, "real me" -> realme, "i phone" -> iphone, "gorilla glass" stays.
      var text = " " + out.join(" ") + " ";
      text = text.replace(/ (?:one|1|वन) plus /g, " oneplus ").replace(/ real me /g, " realme ").replace(/ i phone /g, " iphone ").replace(/ ear (?:bud|buds|phone) /g, " earbuds ").replace(/ red ?mi /g, " redmi ").replace(/ i ?qoo /g, " iqoo ")
        .replace(/ ip (\d\d) /g, " ip$1 ")
        // "se" is also Hindi for "from": a phone only right after iPhone and before a question word.
        .replace(/ iphone (?:se|एसई) (?:(?:2022|3) (?:iphone se 3 )?|(?=(?:ka|ki|ke|me|mein|का|की|के|में|मे|battery|camera|price) )|$)/g, " iphone se3 ").replace(/ (\d) (?:g|जी) /g, " $1g ").replace(/ ([48]) (?:k|के) /g, " $1k ")
        .replace(/ (?:refresh|रिफ्रेश|रिफ़्रेश) (?:price|lite|late|let|रेट|लेट) /g, " refresh hz ")
        .replace(/ earbuds jack /g, " jack ").replace(/ (?:storage|sd|एसडी|microsd|माइक्रो) (?:card|कार्ड) /g, " microsd ").replace(/ (?:frame|फ्रेम) price /g, " fps ").replace(/ (?:hz) hz /g, " hz ");
      text = text.replace(/ ([a-z]{1,2}) (\d{1,3}[a-z]?)(?= )(?! (?:gb|tb|mah|hz|inch|mp|w|watt|feet|metre|हजार|hajar|hazar|thousand|k|lakh|लाख|साल|saal|year) )/g, function (m, a, b) { return /^(?:in|at|of|to|me|se|ka|ki|ke|ko|rs|is|on|or|tv|hd|mp|gb|vs|by|up|mi|lg|vw|do|pe|ya|i|ii)$/.test(a) ? m : " " + a + b; });
      text = text.replace(/ ([a-z]{0,2}\d{1,3}) ([aertxcs])(?= )/g, " $1$2");
      // Letters spelt one by one: "h d m i" -> hdmi, "o i s" -> ois.
      text = text.replace(/ ((?:[a-z] ){2,6}[a-z])(?= )/g, function (m, run) { var w = run.replace(/ /g, ""); return termWords[w] || exact[w] ? " " + w : m; });
      out = text.trim().split(/\s+/).filter(Boolean);
      out.forEach(function (t) { if (exact[t] || termWords[t] || /\d/.test(t)) known++; });
      return {tokens: out, text: " " + out.join(" ") + " ", fixed: fixed, known: known, raw: value, unknown: out.filter(function (t) { return !exact[t] && !termWords[t] && !stop[t] && !/^\d/.test(t); })};
    }

    /* --- vocabulary from the glossary and product names ---------------- */
    var termWords = Object.create(null);
    knowledge.terms.forEach(function (term) {
      term.a.forEach(function (alias) {
        rawTokens(alias).forEach(function (word) {
          if (stop[word] || exact[word] || /\d/.test(word) || word.length < 2) return;
          termWords[word] = 1;
          // A misheard glossary word is mapped to the alias word itself.
          if (word.length >= 4) heard.push([sounds(word), word]);
        });
      });
    });
    knowledge.site.forEach(function (s) { s.a.forEach(function (a) { rawTokens(a).forEach(function (w) { if (!exact[w] && !stop[w]) termWords[w] = 1; }); }); });
    ["phones", "tvs", "buds"].forEach(function (g) {
      knowledge[g].forEach(function (row) {
        rawTokens(row.n).forEach(function (w) { if (/^[a-z]{2,}$/.test(w) && !exact[w] && !stop[w]) { exact[w] = w; if (w.length >= 7) heard.push([sounds(w), w]); } });
      });
    });
    // Any ordinary word that our own pages use is a real word, not a mishearing.
    var real = Object.create(null), guideIndex = Object.create(null);
    function guideKey(value) {
      return fold(value).replace(/(\d),(?=\d{2,3}\b)/g, "$1").replace(/[?？!।,]+/g, " ").replace(/\s+/g, " ").trim();
    }
    function readWords(value) { fold(value).split(/[^a-z\u0900-\u0963\u0970-\u097f]+/).forEach(function (w) { if (w.length > 2) real[w] = 1; }); }
    ["qe", "qh"].forEach(function (k) {
      knowledge.general[k].forEach(function (r) {
        readWords(r[0] + " " + r[1]);
        var key = guideKey(r[0]);
        if (key in guideIndex && (!guideIndex[key] || guideIndex[key][1] !== r[1])) guideIndex[key] = null;
        else guideIndex[key] = r;
      });
      ["phones", "tvs", "buds"].forEach(function (g) { knowledge[g].forEach(function (x) { (x[k] || []).forEach(function (r) { readWords(r[0] + " " + r[1]); }); }); });
    });
    knowledge.terms.forEach(function (t) { readWords(t.hi + " " + t.en); });
    var phrase = function (alias) { return understand(alias, true).text; };
    var aliases = [];
    knowledge.terms.forEach(function (term) { term.a.forEach(function (a) { aliases.push([phrase(a), term]); }); });
    aliases.sort(function (a, b) { return b[0].length - a[0].length; });
    var siteAliases = [];
    knowledge.site.forEach(function (s) { s.a.forEach(function (a) { siteAliases.push([phrase(a), s]); }); });
    siteAliases.sort(function (a, b) { return b[0].length - a[0].length; });

    var FAMILY = /^(samsung|galaxy|apple|iphone|oneplus|redmi|xiaomi|poco|vivo|iqoo|oppo|realme|motorola|nothing|google|pixel|lava|infinix|tecno|itel|nokia|honor|hmd|karbonn|cmf|ai|boltt|mivi|sony|lg|tcl|hisense|haier|vw|lumio|acer|noise|jbl|skullcandy|huawei|asus|jio|micromax|lenovo|boat|boult|bose|panasonic|toshiba|philips|onida|vu)$/;
    var VARIANT = /^(pro|plus|ultra|max|lite|fe|mini|power|neo|turbo|air|edge|fold|flip|fusion|prime|curve|ce|signature|note|narzo|reno|nord|find)$/;
    function index(row, extra) {
      var tokens = understand(row.n.replace(/\((?=[^)]*\d)[^)]{5,}\)/g, " ").replace(/\((\w+)\)/g, "$1"), true).tokens;
      var core = tokens.filter(function (t) { return !FAMILY.test(t) && !/^(5g|4g|phone|earbuds|with|anc|and)$/.test(t) && !(extra && extra.test(t)); });
      return {row: row, tokens: tokens, core: core, family: tokens.filter(function (t) { return FAMILY.test(t); }), g5: tokens.indexOf("5g") >= 0};
    }
    var phones = knowledge.phones.map(function (r) { return index(r); });
    var buds = knowledge.buds.map(function (r) { return index(r, /^buds$/); });
    var tvs = knowledge.tvs.map(function (r) {
      var x = index(r); x.size = Number((r.s.Size || "").replace(/\D+.*/, "")) || Number((r.t.match(/(\d+) inch/) || [])[1]) || 0;
      x.code = fold(r.s["Model code"] || (r.n.match(/\(([^)]+)\)/) || [])[1] || "").replace(/[^a-z0-9]/g, "");
      x.core = x.core.filter(function (t) { return t !== String(x.size) && !/^(tv|led|smart|inch|series|20\d\d)$/.test(t); });
      return x;
    });
    function has(q, word) { return q.tokens.indexOf(word) >= 0; }
    function hasAny(q, words) { return words.split(" ").some(function (w) { return has(q, w); }); }

    /* Which products does this part of the question name? */
    function match(list, tokens, families) {
      var set = Object.create(null); tokens.forEach(function (t) { set[t] = 1; });
      families.forEach(function (t) { set[t] = 1; });
      var hits = list.filter(function (x) {
        if (!x.core.length || !x.core.every(function (t) { return set[t]; })) return false;
        var strong = x.core.some(function (t) { return /^[a-z]{1,2}\d{1,3}[a-z]?$/.test(t); }) || (x.core.length > 1 && x.core.some(function (t) { return /[a-z]{3}/.test(t); }) && x.core.some(function (t) { return /\d/.test(t); }));
        var named = x.family.some(function (t) { return set[t]; });
        var other = tokens.some(function (t) { return FAMILY.test(t) && t !== "xiaomi" && x.family.indexOf(t) < 0; });
        if (other && !named) return false;
        // "Galaxy" on its own never points at an OPPO; bare "15" needs its brand.
        return named || strong;
      });
      if (!hits.length) return [];
      var size = Math.max.apply(null, hits.map(function (x) { return x.core.length; }));
      hits = hits.filter(function (x) { return x.core.length === size; });
      // "iphone 15" must not be read as "Redmi 15" when both words appear.
      var withFamily = hits.filter(function (x) { return x.family.filter(function (t) { return set[t]; }).length; });
      if (withFamily.length) hits = withFamily;
      return hits.sort(function (a, b) {
        return Number(b.g5 === !!set["5g"]) - Number(a.g5 === !!set["5g"]) || Number(b.row.u.indexOf("#") < 0) - Number(a.row.u.indexOf("#") < 0) || a.row.n.length - b.row.n.length;
      });
    }
    function segments(q) {
      var parts = [[]];
      q.tokens.forEach(function (t) {
        if (/^(compare|and|aur|और|ya|या|or|better|से|se)$/.test(t)) parts.push([]); else parts[parts.length - 1].push(t);
      });
      return parts.filter(function (p) { return p.length; });
    }
    function named(q, list) {
      var found = [], families = [], leftover = [];
      segments(q).forEach(function (part) {
        // Amounts and sizes are not model numbers.
        part = part.filter(function (t, i) { return !(/^\d/.test(t) && (/^(gb|tb|mah|hz|mp|w|watt|inch|feet|metre|hour|हजार|hajar|hazar|thousand|lakh|लाख|k|साल|saal|year|years|rupees|rs)$/.test(part[i + 1] || "") || Number(t) >= 1000)); });
        var mine = part.filter(function (t) { return FAMILY.test(t); });
        if (mine.length) families = mine;
        var hits = match(list, part, mine.length ? [] : families.concat(found.length ? found[found.length - 1].family : []));
        if (hits.length) {
          hits[0].twins = hits.slice(1, 4);
          leftover = leftover.concat(part.filter(function (t) { return VARIANT.test(t) && hits[0].tokens.indexOf(t) < 0; }));
          if (found.indexOf(hits[0]) < 0) found.push(hits[0]);
        }
      });
      found.leftover = leftover;
      return found;
    }

    /* --- phrases -------------------------------------------------------- */
    function date(iso, hi) {
      var m = String(iso).split("-"), en = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" "), h = "जनवरी फ़रवरी मार्च अप्रैल मई जून जुलाई अगस्त सितंबर अक्टूबर नवंबर दिसंबर".split(" ");
      return Number(m[2]) + " " + (hi ? h : en)[Number(m[1]) - 1] + " " + m[0];
    }
    function rupees(n) { return "₹" + Number(n).toLocaleString("en-IN"); }
    function num(n) { return Number(n).toLocaleString("en-IN"); }
    function link(row, hi) { return {label: row.n + (hi ? " — पूरी जानकारी" : " — full details"), url: hi && row.h ? "/hi" + row.u : row.u}; }
    function termLink(t, hi) { return {label: t.n + (hi ? " — विस्तार से पढ़ें" : " — read more"), url: hi && t.h ? "/hi" + t.u : t.u}; }
    function fact(row, key) { var v = row.s && row.s[key]; return v === undefined || v === null || v === "" ? null : v; }
    function highlight(row, hi, test) { return ((hi ? row.li : row.le) || row.le || []).filter(function (l) { return test.test(l); }).map(function (l) { return l.replace(/^[^:]+:\s*/, ""); })[0] || null; }
    var yes = function (v) { return /^(yes|true|हाँ)/i.test(String(v)); };
    function cameras(row, hi) {
      var h = highlight(row, hi, /^(Cameras?|कैमरा|कैमरे)/); if (h) return h;
      var parts = [];
      if (fact(row, "main")) parts.push(num(row.s.main) + " MP " + (hi ? "मुख्य" : "main") + (yes(fact(row, "ois")) ? " (OIS)" : ""));
      if (fact(row, "uw")) parts.push(num(row.s.uw) + " MP " + (hi ? "अल्ट्रावाइड" : "ultrawide"));
      if (fact(row, "tele")) parts.push(num(row.s.tele) + " MP " + (hi ? "टेलीफ़ोटो" : "telephoto"));
      return parts.join(", ") || fact(row, "cams");
    }
    function screen(row, hi) {
      var h = highlight(row, hi, /^(Display|स्क्रीन|डिस्प्ले)/); if (h) return h;
      var p = []; if (fact(row, "inch")) p.push(row.s.inch + (hi ? " इंच" : "-inch")); if (fact(row, "panel")) p.push(row.s.panel); if (fact(row, "hz")) p.push(row.s.hz + " Hz");
      return p.join(" ") || null;
    }
    function power(row, hi) {
      if (fact(row, "mah")) return num(row.s.mah) + " mAh" + (fact(row, "w") ? ", " + row.s.w + " W" + (hi ? " तक चार्जिंग" : " max charging") : "");
      return highlight(row, hi, /^(Battery|बैटरी)/);
    }
    function chip(row, hi) { return highlight(row, hi, /^(Processor|प्रोसेसर)/) || fact(row, "chip"); }
    function price(row, hi) {
      if (!row.p) return null;
      var v = row.p[3] ? " (" + row.p[3] + ")" : "";
      return hi ? row.p[1] + " पर " + rupees(row.p[0]) + v + ", " + date(row.p[2], true) + " को देखा गया" : rupees(row.p[0]) + v + " at " + row.p[1] + ", checked " + date(row.p[2], false);
    }
    var FIELDS = [
      ["price", /\b(price|mrp)\b| कितने का | kitne ka | kitne ki | कितने की /, "दाम", "price", price],
      ["front", /\b(selfie|front)\b/, "सेल्फी कैमरा", "selfie camera", function (r) { return fact(r, "front") ? num(r.s.front) + " MP" : null; }],
      ["uw", /\b(ultrawide|wide)\b/, "अल्ट्रावाइड कैमरा", "ultrawide camera", function (r) { return fact(r, "uw") ? num(r.s.uw) + " MP" : null; }],
      ["tele", /\b(zoom|telephoto|periscope)\b/, "टेलीफ़ोटो (ज़ूम) कैमरा", "telephoto (zoom) camera", function (r) { return fact(r, "tele") ? num(r.s.tele) + " MP" : null; }],
      ["ois", /\bois\b/, "OIS", "OIS", function (r, hi) { var v = fact(r, "ois"); return v === null ? null : yes(v) ? (hi ? "हाँ, मुख्य कैमरे में OIS है" : "Yes, the main camera has OIS") : /^no/i.test(v) ? (hi ? "नहीं है" : "No") : v; }],
      ["camera", /\bcamera\b/, "कैमरा", "cameras", cameras],
      ["w", /\b(charging|watt|w|charger)\b/, "चार्जिंग", "charging", function (r, hi) { return fact(r, "w") ? (hi ? "अधिकतम " + r.s.w + " W तार से" : "up to " + r.s.w + " W wired") : null; }],
      ["battery", /\b(battery|mah|backup)\b/, "बैटरी", "battery", power],
      ["hz", /\b(hz|refresh)\b/, "रिफ्रेश रेट", "refresh rate", function (r) { return fact(r, "hz") ? r.s.hz + " Hz" : null; }],
      ["display", /\b(display|amoled|lcd|oled|size|resolution|inch)\b/, "स्क्रीन", "display", screen],
      ["chip", /\b(processor|snapdragon|dimensity|mediatek|exynos|gaming|speed|performance)\b/, "प्रोसेसर", "processor", chip],
      ["ip", /\b(ip|ip\d\d|waterproof|water|dust|rating)\b/, "पानी-धूल से बचाव", "water and dust rating", function (r) { return fact(r, "ip"); }],
      ["update", /\b(update|security|android|software|upgrade|saal|years?)\b| साल /, "अपडेट", "updates", function (r, hi) {
        var p = []; if (fact(r, "osup")) p.push(hi ? r.s.osup + " Android अपग्रेड" : r.s.osup + " Android upgrades"); if (fact(r, "sec")) p.push(hi ? r.s.sec + " साल सिक्योरिटी अपडेट" : r.s.sec + " years of security updates");
        if (p.length) return p.join(", ") + (hi ? " (गिनती लॉन्च से)" : " (counted from launch)"); return fact(r, "os"); }],
      ["net", /\b(5g|4g|network|band|bands)\b/, "नेटवर्क", "network", function (r) { return fact(r, "net"); }]
    ];
    // Less common questions are answered from the full sheet on the phone's own page:
    // [words asked, Hindi label, English label, row label, words that must appear in other rows]
    var SHEET = [
      [/ (nfc) /, "NFC", "NFC", /^nfc$/i, /\bnfc\b/i], [/ (esim|sim) /, "SIM", "SIM", /^sim|^sim slots/i, /\be?sim\b/i], [/ (microsd|expandable) /, "मेमोरी कार्ड", "memory card", /expan|sim slots/i, /micro ?sd|memory.card/i],
      [/ (jack|3\.5) /, "हेडफ़ोन जैक", "headphone jack", /headphone/i, /3\.5|headphone|jack/i], [/ (weight|gram|gm) /, "वज़न", "weight", /^weight$/i, /\d ?g\b/i], [/ (fingerprint|फिंगरप्रिंट) /, "फ़िंगरप्रिंट", "fingerprint reader", /fingerprint/i, /fingerprint/i],
      [/ (box|डिब्बे) /, "डिब्बे के सामान", "what is in the box", /in box|box/i, /in the .*box/i], [/ (speaker|sound|stereo) /, "स्पीकर", "speakers", /speaker/i, /speaker/i], [/ (nits|brightness|ब्राइटनेस|निट्स|sunlight|धूप|dhoop) /, "चमक", "brightness", /brightness/i, /nits/i],
      [/ (wireless|वायरलेस|qi|qi2|magsafe) /, "वायरलेस चार्जिंग", "wireless charging", /wireless charging/i, /wireless|qi2|magsafe/i], [/ (ufs|emmc) /, "स्टोरेज की किस्म", "storage type", /storage (technology|type)/i, /ufs|emmc/i],
      [/ (ram) /, "RAM", "RAM", /physical ram|india memory|ram and storage|india versions/i, /\d ?gb/i], [/ (storage|128|256|512|variant|variants) /, "स्टोरेज", "storage", /storage options|india memory|ram and storage|india versions|physical ram/i, null],
      [/ (video|4k|वीडियो) /, "वीडियो", "video", /video/i, /4k|1080p/i], [/ (wifi|wi) /, "Wi-Fi", "Wi-Fi", /^wi-?fi/i, /wi-?fi/i], [/ (bluetooth|ब्लूटूथ) /, "Bluetooth", "Bluetooth", /^bluetooth/i, /bluetooth|\bbt ?\d/i],
      [/ (gorilla|glass|ग्लास|गोरिल्ला|शीशा) /, "स्क्रीन का शीशा", "screen glass", /protection$/i, /gorilla|glass/i], [/ (mota|patla|मोटा|पतला|thickness|dimensions|slim) /, "नाप", "dimensions", /dimension/i, null], [/ (usb|type) /, "USB", "USB", /^usb/i, /usb/i]
    ];
    function sheet(r, label, value) {
      var x = r.x || {}, keys = Object.keys(x), hit = keys.filter(function (k) { return label.test(k); });
      if (!hit.length && value) hit = keys.filter(function (k) { return value.test(x[k]); });
      return hit.slice(0, 2).map(function (k) { return x[k]; }).filter(function (v, i, all) { return all.indexOf(v) === i; }).join("; ") || null;
    }
    var BACKUP = {front: /^(front|selfie) camera/i, uw: /ultrawide/i, tele: /telephoto/i, ois: /^ois$|stabili/i, camera: /^(rear camera system|main camera|rear camera|cameras?)$/i, w: /^(wired charging|charging|battery and charging)$/i, battery: /^(battery capacity|battery|battery and charging)$/i,
      hz: /refresh rate/i, display: /^(display|display details|display type|display technology)$/i, chip: /^(chipset|processor)$/i, ip: /^(ip rating|ingress protection|durability|build and sensors)$/i, update: /security|software/i, net: /^network|connectivity/i};
    FIELDS.forEach(function (f) {
      var first = f[4];
      if (BACKUP[f[0]]) f[4] = function (r, hi) { return first(r, hi) || sheet(r, BACKUP[f[0]], null); };
    });
    function fieldsIn(q, own) {
      var text = q.text;
      own.forEach(function (x) { x.tokens.forEach(function (t) { text = text.replace(" " + t + " ", " "); }); });
      var out = FIELDS.filter(function (f) { return f[1].test(text); });
      // "selfie camera" or "zoom camera" asks one thing, not two.
      if (out.some(function (f) { return /^(front|uw|tele)$/.test(f[0]); })) out = out.filter(function (f) { return f[0] !== "camera"; });
      if (/ gaming /.test(text)) out = FIELDS.filter(function (f) { return /^(chip|hz|battery)$/.test(f[0]); });
      if (out.length > 1) out = out.filter(function (f) { return f[0] !== "net"; });
      if (/ charger /.test(text)) out = out.filter(function (f) { return f[0] !== "battery"; });
      return out;
    }

    /* --- the site's own question-and-answer text ------------------------ */
    var LIGHT = /^(phone|good|best|better|buy|biggest|meaning|tv|earbuds|5g|size|which)$/;
    function bag(value, clean) {
      var seen = Object.create(null);
      return understand(value, !!clean).tokens.filter(function (t) { if (stop[t] || t.length < 2 || seen[t]) return false; seen[t] = 1; return true; });
    }
    var bags = Object.create(null);
    function bagOf(question) { return bags[question] || (bags[question] = bag(question, true)); }
    var frequency = null;
    function rarity(word) {
      if (!frequency) {
        frequency = Object.create(null);
        ["qe", "qh"].forEach(function (k) { knowledge.general[k].forEach(function (r) { bagOf(r[0]).forEach(function (w) { frequency[w] = (frequency[w] || 0) + 1; }); }); });
      }
      return (LIGHT.test(word) ? .35 : 1) * Math.log(1 + 400 / (1 + (frequency[word] || 0)));
    }
    // A similar question about a different budget, capacity or model can mislead.
    function numbers(value) { return guideKey(value).match(/\d+(?:\.\d+)?/g) || []; }
    function closest(rows, words, need, question) {
      if (!words.length) return null;
      var best = null, total = 0, digits = question === undefined ? null : numbers(question).join("|");
      words.forEach(function (w) { total += rarity(w); });
      rows.forEach(function (row) {
        if (digits !== null && numbers(row[0]).join("|") !== digits) return;
        var own = bagOf(row[0]), shared = 0, all = 0, count = 0;
        own.forEach(function (w) { var r = rarity(w); all += r; if (words.indexOf(w) >= 0) { shared += r; count++; } });
        if (!count || own.every(function (w) { return words.indexOf(w) < 0 || LIGHT.test(w); })) return;
        var score = .65 * shared / total + .35 * shared / (all || 1);
        if (!best || score > best.score) best = {score: score, row: row, count: count};
      });
      return best && best.score >= need ? best : null;
    }
    function ownQuestion(x, q, hi, need) {
      var words = bag(q.raw).filter(function (w) { return x.tokens.indexOf(w) < 0; });
      return closest((hi && x.row.qh) || x.row.qe || [], words, need) || (hi && x.row.qe && x.row.qh ? closest(x.row.qe, words, need) : null);
    }

    /* --- answers -------------------------------------------------------- */
    function heardAs(q, products, hi) {
      // Say what was understood only when a product name itself had to be repaired.
      if (!products.length || !q.fixed.some(function (f) { return products.some(function (x) { return x.tokens.indexOf(f[1]) >= 0; }); })) return [];
      var name = products.map(function (x) { return x.row.n; }).join(hi ? " और " : " and ");
      return [hi ? "मैंने इसे " + name + " समझा।" : "I took this as " + name + "."];
    }
    function overview(x, hi, lead) {
      var r = x.row, p = lead.slice(), v = hi ? r.vi : r.ve, d = (hi ? r.di : r.de) || [];
      if (v) p.push(v);
      var bits = [[hi ? "स्क्रीन" : "Display", screen(r, hi)], [hi ? "प्रोसेसर" : "Processor", chip(r, hi)], [hi ? "बैटरी" : "Battery", power(r, hi)], [hi ? "कैमरा" : "Cameras", cameras(r, hi)], ["IP", fact(r, "ip")]].filter(function (b) { return b[1]; });
      if (d[0] && d[0].length) p.push((hi ? "लें अगर: " : "Buy it if: ") + d[0].slice(0, 2).join(" "));
      if (d[1] && d[1].length) p.push((hi ? "न लें अगर: " : "Skip it if: ") + d[1].slice(0, 2).join(" "));
      if (!bits.length && !v) p.push(hi ? r.n + " हमारी सूची में है, पर इसके स्पेसिफिकेशन अभी पक्के स्रोत से दर्ज नहीं हैं।" : r.n + " is on our list, but its specifications are not yet recorded from a reliable source.");
      return {kind: "product", paragraphs: p.length ? p : [hi ? r.n + " की मुख्य बातें:" : "Key facts for " + r.n + ":"],
        cards: bits.length ? [{name: r.n, feature: bits.map(function (b) { return b[0] + ": " + b[1]; }).join(" · "), price: price(r, hi) || (hi ? "दाम: स्टोर पर देखें" : "Price: check the store")}] : [], links: [link(r, hi)], products: [x]};
    }
    function specs(x, fields, hi, lead) {
      var r = x.row, p = lead.slice(), used = fields.slice(0, 3);
      used.forEach(function (f) {
        var v = f[4](r, hi);
        if (f[0] === "price") {
          p.push(v ? (hi ? r.n + ": " + v + "। आज का दाम स्टोर पर देखें, बैंक ऑफ़र अलग हो सकता है।" : r.n + ": " + v + ". Check today's price at the store; bank offers differ.")
            : (hi ? r.n + " का जाँचा हुआ दाम अभी दर्ज नहीं है। मॉडल के पेज से सीधे स्टोर की लिस्टिंग खोलें।" : "No checked price is recorded for " + r.n + ". Open the store listing from its page."));
        } else if (v) p.push(r.n + ": " + f[hi ? 2 : 3] + " — " + v + (hi ? "।" : "."));
        else p.push(hi ? r.n + " में " + f[2] + " की जानकारी हमारे स्रोत में दर्ज नहीं है, इसलिए अंदाज़े से नहीं बताऊँगा।" : "Our source does not record the " + f[3] + " for " + r.n + ", so I will not guess.");
      });
      if (used.length === 1) {
        var tip = advice(used[0][0], r, hi); if (tip) p.push(tip);
      }
      return {kind: "spec", paragraphs: p, cards: [], links: [link(r, hi)], products: [x]};
    }
    // One plain sentence on what the figure means for the buyer.
    function advice(key, r, hi) {
      var s = r.s || {};
      if (key === "battery" && s.mah) return hi ? "mAh से घंटे तय नहीं होते। अपने इस्तेमाल से मिलता हुआ बैटरी टेस्ट देखें।" : "Capacity alone cannot predict hours. Look for a battery test that matches your use.";
      if (key === "hz" && s.hz) return s.hz >= 120 ? (hi ? "स्क्रॉल चिकना दिखेगा; हर गेम इतने पर नहीं चलता।" : "Scrolling looks smooth; not every game runs that fast.") : s.hz >= 90 ? (hi ? "60 Hz से चिकना, 120 Hz से थोड़ा कम।" : "Smoother than 60 Hz, a little less than 120 Hz.") : "";
      if (key === "ip" && s.ip) return /6[89]/.test(s.ip) ? (hi ? "साफ़ पानी में डूबने की लैब जाँच वाली रेटिंग है; पानी से खराबी अक्सर वारंटी में नहीं आती।" : "This covers lab immersion in fresh water; water damage is often outside warranty.") : /IP67/.test(s.ip) ? (hi ? "मतलब 1 मीटर साफ़ पानी में 30 मिनट की लैब जाँच।" : "That means a lab test of 30 minutes in 1 metre of fresh water.") : (hi ? "यह छींटों या पानी की धार तक के लिए है, डुबाने के लिए नहीं।" : "This is for splashes or jets, not for dipping in water.");
      if (key === "w" && s.w) return hi ? "पूरी रफ़्तार के लिए चार्जर और केबल भी इसी क्षमता के होने चाहिए।" : "Charger and cable must support the same power for full speed.";
      return "";
    }
    function lead(a, b, key, hi, label, unit) {
      var x = fact(a.row, key), y = fact(b.row, key);
      if (x === null || y === null) return "";
      if (Number(x) === Number(y)) return "";
      var win = Number(x) > Number(y) ? a : b;
      return hi ? label + ": " + win.row.n + " आगे (" + num(Math.max(x, y)) + unit + " बनाम " + num(Math.min(x, y)) + unit + ")।" : label + ": " + win.row.n + " leads (" + num(Math.max(x, y)) + unit + " vs " + num(Math.min(x, y)) + unit + ").";
    }
    function compare(list, hi, q) {
      var a = list[0], b = list[1], p = heardAs(q, list, hi), diffs = [
        lead(a, b, "mah", hi, hi ? "बैटरी" : "Battery", " mAh"), lead(a, b, "w", hi, hi ? "चार्जिंग" : "Charging", " W"), lead(a, b, "hz", hi, hi ? "स्क्रीन की चिकनाई" : "Refresh rate", " Hz"),
        lead(a, b, "uw", hi, hi ? "अल्ट्रावाइड" : "Ultrawide", " MP"), lead(a, b, "sec", hi, hi ? "सिक्योरिटी अपडेट" : "Security updates", hi ? " साल" : " years")].filter(Boolean);
      p.push(diffs.length ? diffs.join(" ") : (hi ? "दर्ज आँकड़ों में इन दोनों में बड़ा फ़र्क नहीं दिखता; नीचे चिप और कैमरा मिलाएँ।" : "The recorded figures are close; compare the chip and cameras below."));
      var v = list.slice(0, 2).map(function (x) { return (hi ? x.row.vi : x.row.ve) || ""; }).filter(Boolean);
      v.forEach(function (t) { p.push(t); });
      return {kind: "compare", paragraphs: p, cards: list.slice(0, 3).map(function (x) {
        var r = x.row;
        return {name: r.n, feature: [screen(r, hi), chip(r, hi), power(r, hi), cameras(r, hi), fact(r, "ip")].filter(Boolean).join(" · "), price: price(r, hi) || (hi ? "दाम: स्टोर पर देखें" : "Price: check the store")};
      }), links: list.slice(0, 3).map(function (x) { return link(x.row, hi); }), products: list.slice(0, 2)};
    }
    var TV_LABELS = {Size: "साइज़", Panel: "पैनल", Resolution: "रेज़ोल्यूशन", Refresh: "रिफ्रेश रेट", HDR: "HDR", OS: "स्मार्ट OS", HDMI: "HDMI", Sound: "आवाज़", "Gaming input": "गेमिंग", "Noise cancelling (ANC)": "ANC", Drivers: "ड्राइवर", "Bluetooth version": "Bluetooth", "IP rating": "IP रेटिंग", Codecs: "कोडेक", "Dual connection": "दो डिवाइस से जुड़ना", "Battery with case, ANC off": "केस के साथ बैटरी (ANC बंद)", "Battery with case, ANC on": "केस के साथ बैटरी (ANC चालू)", "Earbuds alone, ANC off": "सिर्फ़ ईयरबड (ANC बंद)", "Earbuds alone, ANC on": "सिर्फ़ ईयरबड (ANC चालू)", "Claimed ANC depth": "ANC की गहराई (कंपनी का दावा)"};
    var ROWS = [[/ (hdmi|port|earc|arc|ps5|xbox) /, /hdmi|gaming/i], [/ (hz|refresh|cricket|gaming) /, /refresh|gaming/i], [/ (sound|speaker|watt) /, /sound|driver/i], [/ (hdr|dolby|vision) /, /hdr/i], [/ (os|android|software|smart|app) /, /^os$/i], [/ (display|panel|qled|oled|led) /, /panel|resolution/i], [/ (resolution|4k|uhd|hd) /, /resolution/i], [/ (size|stand|weight) /, /stand|^size/i],
      [/ (battery|backup|hour|charging|playback) /, /battery|playback|earbuds alone|charg/i], [/ (anc|noise|cancellation) /, /anc|noise/i], [/ (bluetooth) /, /bluetooth|connection/i], [/ (ip|ip\d\d|water|waterproof) /, /ip rating|resistance/i], [/ (driver|drivers) /, /driver/i], [/ (codec|ldac|aac|aptx|lhdc) /, /codec/i], [/ (mic|call|calls) /, /mic|call/i], [/ (dual|multipoint|connection|laptop) /, /dual|connection/i]];
    function table(x, q, hi) {
      var r = x.row, p = heardAs(q, [x], hi), text = " " + q.tokens.filter(function (t) { return x.tokens.indexOf(t) < 0; }).join(" ") + " ";
      var wanted = ROWS.filter(function (w) { return w[0].test(text); });
      var label = function (k) { return hi ? TV_LABELS[k] || k : k; };
      var all = Object.keys(r.s).filter(function (k) { return k !== "Model code"; });
      var faq = ownQuestion(x, q, hi, .5);
      if (wanted.length) {
        var keys = all.filter(function (k) { return wanted.some(function (w) { return w[1].test(k); }); });
        if (keys.length) keys.slice(0, 4).forEach(function (k) { p.push(label(k) + ": " + r.s[k]); });
        else if (!faq) p.push(hi ? "यह जानकारी " + r.n + " के स्रोत में दर्ज नहीं है, इसलिए अंदाज़े से नहीं बताऊँगा।" : "Our source does not record this for " + r.n + ", so I will not guess.");
        if (p.length && p[0].indexOf(r.n) < 0) p.unshift(r.n);
      }
      if (faq && (!wanted.length || faq.score >= .6)) p.push(faq.row[0] + " " + faq.row[1]);
      if (/ price /.test(q.text)) p.push(hi ? "आज का दाम और स्टॉक मॉडल के पेज पर दिए स्टोर लिंक से देखें।" : "Check today's price and stock through the store links on its page.");
      if (!p.length || p.length === (q.fixed.length ? 1 : 0)) p.push(hi ? r.n + " की मुख्य बातें:" : "Key facts for " + r.n + ":");
      return {kind: "product", paragraphs: p, cards: wanted.length ? [] : [{name: r.n, feature: all.slice(0, 7).map(function (k) { return label(k) + ": " + r.s[k]; }).join(" · "), price: hi ? "दाम: स्टोर पर देखें" : "Price: check the store"}], links: [link(r, hi)], products: [x]};
    }
    // Facts about our own catalogue that only this site can state.
    var COUNTS = {
      ois: [function (r) { return yes(fact(r, "ois")); }, "OIS"], ip: [function (r) { return /IP6[89]/.test(fact(r, "ip") || ""); }, "IP68 या IP69", "IP68 or IP69"],
      refresh_rate: [function (r) { return fact(r, "hz") >= 120; }, "120 Hz या ऊपर", "120 Hz or more"], amoled: [function (r) { return /oled/i.test(fact(r, "panel") || ""); }, "AMOLED/OLED स्क्रीन", "an AMOLED/OLED screen"],
      telephoto: [function (r) { return fact(r, "tele") > 0; }, "टेलीफ़ोटो कैमरा", "a telephoto camera"], mah: [function (r) { return fact(r, "mah") >= 6000; }, "6000 mAh या बड़ी बैटरी", "a battery of 6000 mAh or more"],
      fast_charging: [function (r) { return fact(r, "w") >= 67; }, "67 W या तेज़ चार्जिंग", "67 W or faster charging"], ultrawide: [function (r) { return fact(r, "uw") > 0; }, "अल्ट्रावाइड कैमरा", "an ultrawide camera"], ltpo: [function (r) { return /ltpo/i.test((fact(r, "panel") || "") + (r.le || []).join(" ")); }, "LTPO स्क्रीन", "an LTPO screen"]
    };
    function countLine(term, hi) {
      var c = COUNTS[term.id]; if (!c) return "";
      var list = phones.filter(function (x) { return c[0](x.row); });
      if (list.length < 3) return "";
      var own = list.filter(function (x) { return x.row.u.indexOf("#") < 0; }).slice(0, 60), pick = [0, .4, .8].map(function (k) { return own[Math.floor(k * own.length)]; }).filter(Boolean).map(function (x) { return x.row.n; });
      return hi ? "हमारी साइट के " + phones.length + " फ़ोन में से " + list.length + " में " + c[1] + " दर्ज है, जैसे " + pick.join(", ") + "।" : "Of the " + phones.length + " phones on our site, " + list.length + " are recorded with " + (c[2] || c[1]) + ", for example " + pick.join(", ") + ".";
    }
    function define(terms, hi) {
      var p = [], links = [];
      terms.slice(0, 2).forEach(function (t) { var body = hi ? t.hi : t.en; p.push(body.indexOf(t.n.split(" ")[0]) >= 0 && body.indexOf(t.n.split(" ")[0]) < 30 ? body : t.n + ": " + body); links.push(termLink(t, hi)); });
      if (terms.length === 1) { var c = countLine(terms[0], hi); if (c) p.push(c); }
      return {kind: "term", paragraphs: p, cards: [], links: links, products: []};
    }
    function termsIn(q, own) {
      var text = q.text, found = [];
      (own || []).forEach(function (x) { x.tokens.forEach(function (t) { text = text.replace(" " + t + " ", " "); }); });
      aliases.forEach(function (a) { if (text.indexOf(a[0]) >= 0) { if (found.indexOf(a[1]) < 0) found.push(a[1]); text = text.replace(a[0], " ¦ "); } });
      var order = function (t) { return Math.min.apply(null, t.a.map(function (a) { var i = q.text.indexOf(phrase(a)); return i < 0 ? 999 : i; })); };
      found.sort(function (a, b) { return order(a) - order(b); });
      // "OLED" next to QLED, Mini-LED or a TV means the television kind.
      if (found.some(function (t) { return /^(qled|mini_led)$/.test(t.id); }) || has(q, "tv")) found = found.map(function (t) { return t.id === "amoled" && !has(q, "amoled") ? knowledge.terms.filter(function (x) { return x.id === "oled_tv"; })[0] : t; });
      return found;
    }
    function difference(a, b, hi) {
      var row = knowledge.diff.filter(function (d) { return (d[0] === a.id && d[1] === b.id) || (d[1] === a.id && d[0] === b.id); })[0];
      if (!row) return define([a, b], hi);
      return {kind: "difference", paragraphs: [row[hi ? 2 : 3]], cards: [], links: [termLink(a, hi), termLink(b, hi)].filter(function (l, i, all) { return i === 0 || l.url !== all[0].url; }), products: []};
    }
    var CHOOSE = [
      [["पहले बजट तय करें, फिर एक चीज़ चुनें जो रोज़ सबसे ज़्यादा चाहिए: कैमरा, बैटरी या गेमिंग।", "फिर चार बातें मिलाएँ: असली RAM (वर्चुअल नहीं) कम से कम 6 GB, स्टोरेज 128 या 256 GB, बचे हुए सिक्योरिटी अपडेट, और वही वेरिएंट जिसका दाम देख रहे हैं।"], ["Set a budget, then pick the one thing you need daily: camera, battery or gaming.", "Then check four things: real RAM (not virtual) of at least 6 GB, 128 or 256 GB storage, the security updates still left, and that the price is for the same variant."], "/hi/guides/smartphone-buying-guide/", "/guides/smartphone-buying-guide/"],
      [["पहले बैठने की दूरी से साइज़ तय करें: 8 फ़ुट पर 55 इंच, 10 फ़ुट पर 65 इंच।", "धूप वाले कमरे में Mini-LED या चमकीला QLED, अंधेरे कमरे में OLED देखें। PS5 या क्रिकेट के लिए नेटिव 120 Hz, और साउंडबार के लिए eARC पोर्ट जाँचें।"], ["Start with seating distance: 55 inches for 8 feet, 65 inches for 10 feet.", "Choose Mini-LED or bright QLED for sunny rooms and OLED for dark ones. Check native 120 Hz for PS5 or cricket and an eARC port for a soundbar."], "/tvs/how-to-choose/", "/tvs/how-to-choose/"],
      [["बस या दफ़्तर के शोर के लिए ANC वाले, सिर्फ़ कॉल के लिए ENC और अच्छे माइक वाले देखें।", "फिर ये मिलाएँ: ANC चालू रखकर एक बार में कितने घंटे, पसीने के लिए IP54 या ऊपर, और लैपटॉप के साथ चलाना हो तो दो डिवाइस से जुड़ने की सुविधा।"], ["For bus or office noise choose ANC; for calls look for ENC and good microphones.", "Then compare hours per charge with ANC on, IP54 or better for sweat, and dual connection if you also use a laptop."], "/hi/guides/earbuds-buying-guide/", "/guides/earbuds-buying-guide/"]
    ];
    var IP = {
      ip54: ["धूल से सीमित बचाव और हर तरफ़ से पानी के छींटे।", "limited dust protection and splashes from any side."],
      ip55: ["धूल से सीमित बचाव और हल्की पानी की धार।", "limited dust protection and low-pressure water jets."],
      ip64: ["धूल से पूरा बचाव और पानी के छींटे।", "full dust protection and splashes."],
      ip65: ["धूल से पूरा बचाव और हल्की पानी की धार; डुबाने के लिए नहीं।", "full dust protection and low-pressure jets, not dipping."],
      ip66: ["धूल से पूरा बचाव और तेज़ पानी की धार; डुबाने के लिए नहीं।", "full dust protection and strong jets, not dipping."],
      ip67: ["धूल से पूरा बचाव और 1 मीटर पानी में 30 मिनट तक की जाँच।", "full dust protection and a 30-minute test in 1 metre of water."],
      ip68: ["धूल से पूरा बचाव और 1 मीटर से ज़्यादा गहरे पानी में डूबने की जाँच; गहराई और समय कंपनी बताती है।", "full dust protection and immersion deeper than 1 metre; the maker states depth and time."],
      ip69: ["धूल से पूरा बचाव और पास से तेज़ गर्म पानी की धार। यह डूबने की जाँच नहीं है, इसलिए IP69 अकेला IP68 की जगह नहीं लेता।", "full dust protection and close, hot, high-pressure jets. It is not an immersion test, so IP69 alone does not replace IP68."]
    };
    // Keep every part of the model name. Short names are safe only when unique
    // across the whole catalogue, including phones without a checked pack.
    var fullNames = Object.create(null), packNames = Object.create(null);
    function modelKey(value) {
      return fold(value).replace(/\+/g, " plus ").replace(/[^a-z0-9\u0900-\u0963]+/g, " ").trim();
    }
    function registerPackName(name, x) {
      if (!name) return;
      packNames[name] = name in packNames && packNames[name] !== x ? null : x;
    }
    phones.forEach(function (x) {
      var name = modelKey(x.row.n), brand = modelKey(x.row.b);
      fullNames[name] = name in fullNames ? null : x;
      var options = [name];
      if (brand && name.indexOf(brand + " ") === 0) options.push(name.slice(brand.length + 1));
      if (name.indexOf("samsung galaxy ") === 0) options.push(name.slice("samsung galaxy ".length));
      options.forEach(function (v) {
        registerPackName(v, x);
        if (/ 5g$/.test(v)) registerPackName(v.slice(0, -3), x);
      });
    });

    function chargerPack(raw, hi) {
      var t = " " + modelKey(raw) + " ";
      if (!/ (?:charger|adapter|adaptor|charjar|चार्जर|एडाप्टर|अडैप्टर|एडॉप्टर) /.test(t) ||
          !/ (?:box|boxed|included|include|includes|comes? with|bundled|dabbe|dibb[eay]|saath|sath|साथ|डिब्बे|डब्बे|बॉक्स|पैक) /.test(t)) return null;
      if (/ (?:vs|or|aur|या|और|compatible|instead|replacement|warranty|खरीदें|fake) /.test(t)) return null;
      var name = t.trim().replace(/^(?:(?:does|do|is|the|a|an|kya|क्या|with|in|which|what|come|comes|charger|adapter|included|box|में) )+/, "");
      name = name.replace(/ (?:के|का|साथ|में|को|पर|डिब्बे|बॉक्स|चार्जर|अडैप्टर|एडाप्टर|ke|ka|me|mein|mai|main|box|come|comes|include|includes|with|in|charger|adapter|adaptor|does|has|is|pack|संग|की|फोन|क्या|kya|sath|saath)(?: |$).*$/, "");
      var x = name in fullNames ? fullNames[name] : packNames[name], p = x && x.row.pack;
      if (!p) return null;
      var yes = p.state === "yes", no = p.state === "no";
      var line = hi ? (yes ? "जाँचे गए भारतीय पैक में चार्जर मिलता है।" : no ? "जाँचे गए भारतीय पैक में चार्जर नहीं मिलता।" :
        "बॉक्स की सूची से चार्जर की पुष्टि नहीं हुई। सिर्फ़ केबल लिखी हो तो अडैप्टर शामिल मत मानें।") :
        (yes ? "The Indian pack we checked includes a charger." : no ? "The Indian pack we checked excludes the charger." :
        "The box list does not confirm a charger. A cable alone does not establish that an adapter is included.");
      var notes = [x.row.n + " — " + line];
      if (yes) notes.push(p.watts ? (hi ? "साथ मिले अडैप्टर की रेटिंग " + p.watts + " W है।" : "Supplied adapter rating is " + p.watts + " W.") :
        (hi ? "साथ मिले चार्जर की वॉट रेटिंग की पुष्टि नहीं हुई।" : "The supplied adapter wattage is unconfirmed."));
      if (p.limit) notes.push(hi ? "फ़ोन की वायर्ड चार्जिंग सीमा " + p.limit + " W है।" : "The phone supports wired charging up to " + p.limit + " W.");
      notes.push(hi ? "खरीदने से पहले विक्रेता की बॉक्स लिस्ट और वेरिएंट मिलाएँ।" : "Confirm the exact variant and seller's box list before paying.");
      return {kind: "guide", paragraphs: notes, cards: [], products: [x], links: [
        {label: hi ? "पैक और स्रोत जाँचें" : "Check pack and source", url: (hi ? "/hi" : "") + "/guides/charger-in-box/#" + p.jump}, link(x.row, hi)]};
    }

    function tvSize(q, hi) {
      var sizing = knowledge.tvSizing;
      var raw = fold(q.raw).replace(/′′/g, '"'), t = q.text;
      // Preserve feet and inch marks which normal speech tokenisation drops.
      if (/\d\s*['′″"]/.test(raw)) {
        t = understand(raw.replace(/(\d)\s*['′]\s*/g, "$1 ft ").replace(/(\d)\s*["″]/g, "$1 inch "), false).text;
      }
      t = t.replace(/ (\d+(?:\.\d+)?) ?m(?= )/g, " $1 metre");
      var measure = / (\d+(?:\.\d+)?) (feet|metre)(?: (?:and |और |aur )?(\d+(?:\.\d+)?) ?(?:inch|in))?(?= )/;
      var m = t.match(measure), panel = t.match(/ (\d{2,3}) inch /);
      var link = {label: hi ? "टीवी साइज़ कैलकुलेटर" : "TV size calculator", url: (hi ? "/hi" : "") + "/tvs/tv-size-calculator/"};
      function result(lines) {
        return {kind: "size", paragraphs: lines, cards: [], links: [link], products: []};
      }
      function screenInfo(diagonal) {
        var cm = Math.round(diagonal * 0.8716 * 2.54) + " × " + Math.round(diagonal * 0.4903 * 2.54);
        return hi ? "16:9 स्क्रीन की चौड़ाई × ऊँचाई लगभग " + cm + " सेमी होगी। फ्रेम, स्टैंड और खाली जगह का नाप अलग से जाँचें।" :
          "A 16:9 screen is about " + cm + " cm (width × height). Check the frame, stand and available space separately.";
      }
      if (panel && / (?:width|height|wide|tall|dimensions|चौडाई|चौडा|लंबाई|ऊंचाई|ऊँचाई|chaudai|lambai) /.test(t)) {
        return result([(hi ? panel[1] + " इंच तिरछा माप है। " : panel[1] + " inches is the diagonal. ") + screenInfo(Number(panel[1]))]);
      }
      if (m && / (?:tv|inch|size|door) /.test(t)) {
        var extra = Number(m[3] || 0), base = Number(m[1]);
        // A separate TV diagonal, e.g. "8 feet 55 inch TV", is not extra distance.
        var diagonal = extra >= 24 ? extra : 0;
        if (diagonal) extra = 0;
        var feet = (m[2] === "metre" ? base / .3048 : base) + extra / 12;
        if (!sizing || (t.match(/ (feet|metre)(?= )/g) || []).length !== 1 ||
            / (?:wall|room|दीवार|कमरा|कमरे) /.test(t) || /\d\s*[-–]\s*\d|\d\s+(?:to|se|से|or|या|aur|और)\s+\d/.test(raw)) {
          return result([hi ? "सही साइज़ के लिए कैलकुलेटर में बैठने की दूरी और खाली दीवार का नाप भरें।" :
            "Enter one seating distance and the available wall dimensions in the calculator to check the fit."]);
        }
        if (base < (m[2] === "metre" ? .6096 : 2) || feet > 40 || extra > 11 || !Number.isInteger(extra) ||
            (extra && (!Number.isInteger(base) || m[2] !== "feet")) || /(?:^|\s)-\d/.test(raw)) {
          return result([hi ? "दूरी 2 से 40 फ़ुट के बीच रखें। पूरे फ़ुट के साथ 0 से 11 इंच दें या सिर्फ़ दशमलव फ़ुट लिखें।" :
            "Use 2 to 40 feet. Give whole feet plus 0 to 11 inches, or decimal feet alone."]);
        }
        var target = feet * 12 * sizing.factor, size = sizing.sizes.filter(function (s) { return s <= target; }).pop() || sizing.sizes[0];
        var display = m[2] === "metre" ? base + (hi ? " मीटर" : " m") : base + (hi ? " फ़ुट" : " ft") + (extra ? " " + extra + (hi ? " इंच" : " in") : "");
        var lines = [hi ? display + " की दूरी पर रोज़ देखने के लिए " + size + " इंच से शुरुआत करें, अगर दीवार पर जगह हो।" :
          "For " + display + ", start with a " + size + "-inch TV for everyday viewing, if wall space allows."];
        if (target < size) lines.push(hi ? "यह हमारी सूची का सबसे छोटा साइज़ है। इतनी दूरी के लिए इससे छोटा भी देख सकते हैं।" : "This is our smallest listed size and exceeds the distance target.");
        if (diagonal && diagonal !== size) lines.push(hi ? "आपके बताए " + diagonal + " इंच के मॉडल का नाप कैलकुलेटर में मिलाएँ।" : "Check the " + diagonal + "-inch option you mentioned in the calculator.");
        return result(lines.concat(screenInfo(size)));
      }
      if (sizing && panel && has(q, "door")) {
        var away = Math.ceil(Number(panel[1]) / sizing.factor / 12 * 10) / 10;
        return result([hi ? panel[1] + " इंच के लिए हमारे कैलकुलेटर में करीब " + away + " फ़ुट शुरुआती दूरी है।" :
          "For " + panel[1] + " inches, our calculator suggests starting at about " + away + " feet."]);
      }
      return null;
    }
    function shortlist(list, q, hi, kind) {
      var text = q.text, brand = q.tokens.filter(function (t, i) { return FAMILY.test(t) && !(t === "noise" && !/^\d/.test(q.tokens[i + 1] || "") && / (cancelling|cancellation|cancel|कैंसिलेशन|कैंसलेशन|canceling) /.test(q.text)); })[0], size = Number((text.match(/ (\d\d) (?:inch|tv) /) || text.match(/ tv (\d\d) /) || (kind === "tv" && text.match(/ (32|42|43|50|55|65|75) /)) || [])[1]) || 0, notes = [];
      var rows = list.filter(function (x) {
        var s = Object.keys(x.row.s).map(function (k) { return k + " " + x.row.s[k]; }).join(" ").toLowerCase();
        if (brand && x.family.indexOf(brand) < 0) return false;
        if (kind === "tv") {
          if (size && Math.abs(x.size - size) > 1) return false;
          if (/ mini /.test(text) && !/mini/.test(s + x.row.n.toLowerCase())) return false;
          if (/ oled /.test(text) && !/oled/.test(s)) return false;
          if (/ qled /.test(text) && !/qled/.test(s)) return false;
          if (/ (ps5|xbox|gaming|120) /.test(text) && !/1[24]\d hz|4k120|4k 1[24]/.test(s)) return false;
          if (/ google /.test(text) && !/google tv/.test(s)) return false;
        } else {
          var anc = String(x.row.s["Noise cancelling (ANC)"] || Object.keys(x.row.s).filter(function (k) { return /noise control/i.test(k); }).map(function (k) { return x.row.s[k]; })[0] || "");
          if (brand !== "noise" && / (anc|noise|cancellation|cancelling) /.test(text) && (!anc || /^no\b|no active/i.test(anc))) return false;
          if (/ (dual|multipoint|laptop) /.test(text) && !/yes|two|dual|multipoint/i.test(String(x.row.s["Dual connection"] || ""))) return false;
        }
        return true;
      });
      if (!rows.length) return null;
      // "Bravia 3", "C6K": a said series narrows the list when the site has it.
      var score = function (x) { return x.core.filter(function (t) { return has(q, t) && t !== "oled" && t !== "qled"; }).length; }, top = Math.max.apply(null, rows.map(score));
      if (top > 0) rows = rows.filter(function (x) { return score(x) === top; });
      if (rows.length === 1 && top > 0) return table(rows[0], q, hi);
      var show = rows.slice(0, 4), n = rows.length;
      notes.push(hi ? "हमारी साइट पर इससे मिलते " + n + " मॉडल हैं" + (n > 4 ? "; पहले चार ये हैं।" : "।") + " यह रैंकिंग नहीं है।" : n + (n === 1 ? " model" : " models") + " on our site match" + (n === 1 ? "es" : "") + (n > 4 ? "; here are four." : ".") + " This is not a ranking.");
      return {kind: "list", category: kind === "tv" ? "tvs" : "earbuds", paragraphs: notes, cards: show.map(function (x) {
        var s = x.row.s, keys = kind === "tv" ? ["Panel", "Refresh", "HDR", "OS"] : ["Noise cancelling (ANC)", "Battery with case, ANC off", "IP rating"];
        return {name: x.row.n, feature: keys.filter(function (k) { return s[k]; }).map(function (k) { return (hi ? TV_LABELS[k] || k : k) + ": " + s[k]; }).join(" · "), price: hi ? "दाम: स्टोर पर देखें" : "Price: check the store"};
      }), links: show.map(function (x) { return link(x.row, hi); }).concat([{label: hi ? (kind === "tv" ? "सभी टीवी" : "सभी ईयरबड्स") : (kind === "tv" ? "All TVs" : "All earbuds"), url: kind === "tv" ? (hi ? "/hi/tvs/" : "/tvs/") : "/accessories/earbuds-20/"}]), products: []};
    }
    /* "Which phone has the biggest battery", "IP69 phones", "7000 mAh phone". */
    function filterPhones(q, hi, cap) {
      var t = q.text, tests = [], sort = null, label = [], up = false;
      var brand = q.tokens.filter(function (w) { return FAMILY.test(w); })[0];
      var m = t.match(/ (\d{4,5}) mah /); if (m) { tests.push(function (r) { return fact(r, "mah") >= Number(m[1]); }); label.push(num(m[1]) + (hi ? " mAh या बड़ी बैटरी" : " mAh or bigger battery")); sort = "mah"; }
      var ip = t.match(/ ip(\d\d) /); if (ip) { tests.push(function (r) { return new RegExp("IP" + ip[1]).test(fact(r, "ip") || ""); }); label.push("IP" + ip[1]); }
      if (!ip && / waterproof /.test(t)) { tests.push(function (r) { return /IP6[89]/.test(fact(r, "ip") || ""); }); label.push(hi ? "IP68 या IP69 रेटिंग" : "IP68 or IP69 rating"); }
      var hz = t.match(/ (90|120|144|165) hz /); if (hz) { tests.push(function (r) { return fact(r, "hz") >= Number(hz[1]); }); label.push(hz[1] + (hi ? " Hz या ऊपर" : " Hz or more")); }
      var w = t.match(/ (\d{2,3}) ?(?:w|watt|वाट|वॉट) /); if (w) { tests.push(function (r) { return fact(r, "w") >= Number(w[1]); }); label.push(w[1] + (hi ? " W या तेज़ चार्जिंग" : " W or faster charging")); sort = sort || "w"; }
      if (/ ois /.test(t)) { tests.push(function (r) { return yes(fact(r, "ois")); }); label.push("OIS"); }
      if (/ (amoled|oled) /.test(t)) { tests.push(function (r) { return /oled/i.test(fact(r, "panel") || ""); }); label.push("AMOLED"); }
      if (/ (telephoto|zoom|periscope) /.test(t)) { tests.push(function (r) { return fact(r, "tele") > 0; }); label.push(hi ? "टेलीफ़ोटो कैमरा" : "telephoto camera"); sort = sort || "tele"; }
      if (/ (best|biggest) /.test(t) && !tests.length) {
        if (/ (battery|mah) /.test(t) && / biggest /.test(t)) { sort = "mah"; label.push(hi ? "सबसे बड़ी बैटरी (mAh)" : "biggest battery (mAh)"); }
        else if (/ (charging|fast) /.test(t)) { sort = "w"; label.push(hi ? "सबसे तेज़ चार्जिंग (W)" : "fastest charging (W)"); }
        else if (/ update /.test(t)) { sort = "sec"; label.push(hi ? "सबसे लंबे सिक्योरिटी अपडेट" : "longest security updates"); }
        else if (/ (hz|refresh|smooth) /.test(t)) { sort = "hz"; label.push(hi ? "सबसे ज़्यादा रिफ्रेश रेट (Hz)" : "highest refresh rate (Hz)"); }
        if (sort) tests.push(function (r) { return fact(r, sort) > 0; });
      }
      var cheapest = / cheapest /.test(t);
      // "samsung ke kitne phone", "vivo ke phone dikhao": a brand alone is a list too.
      var brandOnly = !tests.length && !cheapest && !cap && brand && !/ (?:best|camera|gaming|battery|display) /.test(t) && / (?:kitne|kitni|कितने|कितनी|list|लिस्ट|sabhi|sare|saare|सभी|सारे|dikhao|दिखाओ|how many|all) /.test(t);
      var everything = !tests.length && !cheapest && !cap && !brand && has(q, "phone") && / (?:kitne|कितने|how many) /.test(t);
      if (!tests.length && !cheapest && !brandOnly && !everything) return null;
      if (/ (5g) /.test(t)) { tests.push(function (r) { return /^5g\b/i.test(fact(r, "net") || ""); }); label.push("5G"); }
      if (cheapest || cap) tests.push(function (r) { return r.p && r.budgetOk && !r.o; });
      if (cheapest) { sort = "price"; up = true; label.push(hi ? "सबसे कम देखा गया दाम" : "lowest price seen"); }
      if (cap) {
        var strict = / (?:under|below|less than|से कम|se kam) /.test(t);
        tests.push(function (r) { return strict ? r.p[0] < cap : r.p[0] <= cap; });
        label.push(hi ? rupees(cap) + (strict ? " से कम" : " तक") : (strict ? "under " : "up to ") + rupees(cap));
      }
      if (brand) { var shown = phones.filter(function (x) { return x.family.indexOf(brand) >= 0; })[0]; if (shown) label.unshift(shown.row.b); }
      if (everything) label.push(hi ? "सभी फ़ोन" : "All phones");
      var value = function (r) { return sort === "price" ? r.p[0] : fact(r, sort); };
      var rows = phones.filter(function (x) { return (!brand || x.family.indexOf(brand) >= 0) && tests.every(function (f) { return f(x.row); }); });
      if (!rows.length) return {kind: "list", paragraphs: [hi ? label.join(", ") + " वाला कोई फ़ोन हमारे रिकॉर्ड में नहीं मिला। हो सकता है ऐसा फ़ोन हो, पर उसका आँकड़ा यहाँ दर्ज नहीं है।" : "No phone in our records has " + label.join(", ") + ". One may exist, but we have not recorded it."], cards: [], links: [{label: hi ? "सभी फ़ोन" : "All phones", url: "/phones/all/"}], products: []};
      rows = rows.slice().sort(function (a, b) { return (sort ? (value(b.row) - value(a.row)) * (up ? -1 : 1) : 0) || (cap && a.row.p && b.row.p ? a.row.p[0] - b.row.p[0] : 0) || Number(b.row.u.indexOf("#") < 0) - Number(a.row.u.indexOf("#") < 0); });
      var show = rows.slice(0, 5);
      return {kind: "list", paragraphs: [hi ? label.join(", ") + ": हमारे रिकॉर्ड में " + rows.length + " फ़ोन। " + (up || cap ? "दाम साथ लिखी तारीख के हैं, आज का दाम स्टोर पर देखें। " : "") + (up ? "सस्ते पहले:" : sort ? "सबसे ज़्यादा वाले पहले:" : "कुछ नाम:") : label.join(", ") + ": " + rows.length + " phones in our records. " + (up || cap ? "Prices are from the date shown; check today's price at the store. " : "") + (up ? "Cheapest first:" : sort ? "Highest first:" : "Some of them:")],
        cards: show.map(function (x) { return {name: x.row.n, feature: [power(x.row, hi), screen(x.row, hi), fact(x.row, "ip")].filter(Boolean).join(" · "), price: price(x.row, hi) || (hi ? "दाम: स्टोर पर देखें" : "Price: check the store")}; }), links: show.map(function (x) { return link(x.row, hi); }), products: []};
    }
    /* "Which phone is new", "upcoming phones": only launches the makers confirmed. */
    function news(q, hi) {
      if (!/ (?:naya|naye|nayi|नया|नये|नए|नयी|new|latest|upcoming|launch|launched|लॉन्च|लांच) /.test(q.text) && !/ (?:aane|आने) (?:wala|wale|वाला|वाले) /.test(q.text)) return null;
      var brand = q.tokens.filter(function (t) { return FAMILY.test(t); })[0];
      var rows = (knowledge.news || []).filter(function (r) { return !brand || fold(r.n).indexOf(brand) >= 0; });
      if (!rows.length) return null;
      var today = new Date().toISOString().slice(0, 10), out = rows.filter(function (r) { return r.d && r.d <= today; }).slice(0, 4), soon = rows.filter(function (r) { return !r.d || r.d > today; }).slice(0, 4), p = [];
      if (out.length) p.push((hi ? "हाल में भारत में लॉन्च: " : "Recently launched in India: ") + out.map(function (r) { return r.n + " (" + date(r.d, hi) + ")"; }).join(", ") + (hi ? "।" : "."));
      if (soon.length) p.push((hi ? "आने वाले, कंपनी ने पक्का किया है: " : "Coming, confirmed by the maker: ") + soon.map(function (r) { return r.n + " (" + (r.d ? date(r.d, hi) : /^\d{4}$/.test(r.w) ? r.w : hi ? "तारीख नहीं बताई" : "date not announced") + ")"; }).join(", ") + (hi ? "।" : "."));
      return {kind: "news", paragraphs: p, cards: [], links: [{label: hi ? "नए और आने वाले फ़ोन" : "New and upcoming phones", url: "/phones/upcoming-india/"}].concat(out.map(function (r) { return {label: r.n, url: r.u}; }).filter(function (l) { return l.url !== "/phones/upcoming-india/"; })), products: []};
    }
    function spokenBudget(text) {
      var m = text.match(/ (\d+(?:\.\d+)?) (हजार|hajar|hazar|hazaar|thousand|k|lakh|लाख) /);
      if (m) return Number(m[1]) * (/lakh|लाख/.test(m[2]) ? 100000 : 1000);
      m = text.match(/ (\d{2,3})k /); if (m) return Number(m[1]) * 1000;
      m = text.replace(/ \d{4,5} mah /g, " ").match(/ (\d{4,6}) /); return m ? Number(m[1]) : 0;
    }
    function missing(q, hi) {
      // A model name was clearly said, but the site has no such model.
      var brand = q.tokens.filter(function (t) { return FAMILY.test(t); })[0]; if (!brand) return null;
      var at = q.tokens.map(function (t, i) { return /^(?:[a-z]{1,2})?\d{1,3}[a-z]?$/.test(t) && !/^(4g|5g|ip\d\d|4k|8k)$/.test(t) && !/^(gb|tb|mah|hz|mp|w|watt|inch|feet|metre|हजार|hajar|hazar|thousand|lakh|लाख|k|tak|तक|साल|saal|year|years)$/.test(q.tokens[i + 1] || "") ? i : -1; }).filter(function (i) { return i >= 0; })[0];
      if (at === undefined) return null;
      var family = phones.filter(function (x) { return x.family.indexOf(brand) >= 0; }); if (!family.length) return null;
      var said = q.tokens[at], n = Number(said.replace(/\D/g, "")), letters = said.replace(/\d.*/, "");
      var near = family.map(function (x) {
        var best = 99; x.core.forEach(function (t) { var d = Number((t.match(/\d+/) || [])[0]); if (isNaN(d)) return; best = Math.min(best, Math.abs(d - n) + (t.replace(/\d.*/, "") === letters ? 0 : 6)); });
        return [best - x.core.filter(function (t) { return has(q, t); }).length, x];
      }).sort(function (a, b) { return a[0] - b[0] || b[1].row.n.length - a[1].row.n.length; }).slice(0, 3).map(function (r) { return r[1]; });
      var title = q.tokens.filter(function (t, i) { return FAMILY.test(t) || VARIANT.test(t) || i === at; }).join(" ");
      return {kind: "missing", paragraphs: [hi ? "\"" + title + "\" नाम का फ़ोन हमारी साइट पर दर्ज नहीं है, इसलिए उसके बारे में अंदाज़ा नहीं लगाऊँगा। इससे मिलते फ़ोन ये हैं; इनमें से कोई था तो उसका नाम बोलें।" : "\"" + title + "\" is not on our site, so I will not guess about it. These are the closest names; say one of them if that is what you meant."],
        cards: near.map(function (x) { return {name: x.row.n, feature: [screen(x.row, hi), power(x.row, hi)].filter(Boolean).join(" · "), price: price(x.row, hi) || (hi ? "दाम: स्टोर पर देखें" : "Price: check the store")}; }), links: near.map(function (x) { return link(x.row, hi); }), products: []};
    }

    /* Main entry. `memory` is {products:[...]} from the previous answer. */
    engine.answer = function (raw, memory) {
      memory = memory || {};
      var hi = isHindi(raw, memory.hindi), q = understand(raw, false), text = q.text;
      var budget = / (?:\d+(?:\.\d+)?) (?:हजार|hajar|hazar|hazaar|thousand|k|lakh|लाख) | \d{2,3}k | (?:under|below|within|upto|budget) \d{4,6} | \d{4,6} (?:me|mein|में|tak|तक|ke|के|rupees|rs|wala|tk|से|se) | (?:₹|rs) ?\d{4,6} /.test(text.replace(/ \d{4,5} mah /g, " "));
      var budWord = hasAny(q, "earbuds buds airpods enco"), tvWord = hasAny(q, "tv bravia") || / \d\d inch /.test(text);
      if (/ tws /.test(text)) budWord = true;
      if (budWord && has(q, "jack")) budWord = false;
      if (!tvWord && !budWord && hasAny(q, "lg tcl hisense haier vw lumio acer")) tvWord = true;
      if (!tvWord && !budWord && has(q, "sony") && !named(q, buds).length) tvWord = true;
      var meaning = hasAny(q, "meaning difference") || / (?:kya|क्या|kise|किसे|what) (?:hota|hoti|hote|होता|होती|होते|hai|है|is|are|h|kehte|कहते) /.test(text) || /(?:^| )what (?:is|are|does) /.test(text) || / (?:explain|समझाओ|samjhao|define|full form|यानी|yani) /.test(text) || / (?:kya|क्या) (?:$|cheez|cheej|चीज) /.test(text) || / (?:kyu|kyun|kyon|kaise|क्यों|क्यूं|कैसे|why|how) /.test(text);
      function done(reply) { if (reply) { reply.hindi = hi; reply.understood = q.tokens.join(" "); } return reply; }

      // Exact FAQ answers take precedence over category, site and keyword matches.
      var key = guideKey(raw), published = guideIndex[key];
      if (!published && /\b(?:ep[ -]?)?t2510[nx]?(?:\b|[bw][a-z]{4}\b)/.test(fold(raw)) &&
          /cable|केबल|तार/.test(fold(raw))) {
        var cable = guideIndex[guideKey("EP-T2510N or EP-T2510X: which one comes with a cable?")];
        if (cable) return done({kind: "guide", paragraphs: [hi ?
          "Samsung India के अनुसार EP-T2510N में केबल नहीं मिलती। EP-T2510X में USB-C से USB-C केबल मिलती है। खरीदने से पहले डिब्बे का पूरा कोड देखें।" : cable[1]],
          cards: [], links: [{label: hi ? "दोनों पैक की जानकारी" : cable[0], url: cable[2] + "#cwq-models"}], products: []});
      }
      if (!published && / (?:bgmi|बीजीएमआई) /.test(text) && / (?:college|कॉलेज|कालेज) /.test(text) &&
          !/\d/.test(text) && !named(q, phones).length && !budWord && !tvWord &&
          !/ (?:fps|charging|charger|heat|heating|lag|network|battery) /.test(text)) {
        published = guideIndex[guideKey(hi ? "BGMI और कॉलेज, दोनों के लिए कौन सा लें?" : "Which one should I buy for BGMI and college?")];
      }
      if (published) return done({kind: "guide", paragraphs: [published[1]], cards: [], links: [{label: published[0], url: published[2]}], products: []});
      if ((knowledge.clarify || []).some(function (question) { return guideKey(question) === key; })) {
        return done({kind: "unknown", paragraphs: [hi ? "किस फ़ोन या बजट की बात कर रहे हैं? मॉडल या बजट भी लिखें।" :
          "Which phones or budget do you mean? Add the model names or a price limit so I can check the right guide."],
          cards: [], links: [], products: []});
      }

      // 1. Questions about Coupon World.
      var site = siteAliases.filter(function (a) { return text.indexOf(a[0]) >= 0; })[0];
      if (site && !(site[1].id === "price_live" && named(q, phones).length)) return done({kind: "site", paragraphs: [hi ? site[1].hi : site[1].en], cards: [], links: [{label: hi ? "Coupon World के बारे में" : "About Coupon World", url: site[1].u}], products: []});

      var pack = chargerPack(raw, hi); if (pack) return done(pack);
      var size = tvSize(q, hi); if (size) return done(size);

      // A capacity alone cannot predict runtime. Do not turn hours into a phone filter.
      if (/ \d{4,5} mah /.test(text) && / (?:charging|charge|चार्ज) /.test(text) &&
          / (?:hour|time|long|minutes|minute|देर|समय|मिनट|der|samay) /.test(text) &&
          !budget && !budWord && !tvWord && !named(q, phones).length) {
        return done({kind: "guide", paragraphs: [hi ? "सिर्फ़ mAh और चार्जर के वॉट से समय तय नहीं होता। फ़ोन और केबल का सपोर्ट जाँचें। अपने मॉडल का पूरा चार्ज होने का टेस्ट देखें।" :
          "The battery capacity and adapter wattage alone cannot predict charge time. Check phone and cable compatibility and a full-charge test for the model."],
          cards: [], links: [{label: hi ? "चार्जर गाइड" : "Charger guide", url: (hi ? "/hi" : "") + "/guides/charger-in-box/"}], products: []});
      }
      if (/ \d{4,5} mah /.test(text) && / (?:hour|runtime|life|last|lasts|backup|चलेगी|चलती|चलेगा|देर|दिन|chalegi|chalega|chalti|der|din) /.test(text) &&
          !budget && !budWord && !tvWord && !named(q, phones).length && !/ (?:charging|charge|चार्ज) /.test(text) &&
          !q.tokens.some(function (word) { return FAMILY.test(word); })) {
        return done({kind: "guide", paragraphs: [hi ? "सिर्फ़ mAh से घंटे तय नहीं होते। एक ही टेस्ट में अलग फ़ोन के नतीजे मिलाएँ। गेम, स्क्रीन की चमक और नेटवर्क से समय बदलता है।" :
          "Capacity alone cannot predict hours. Compare phones in the same test. Games, screen brightness and signal strength change the result."],
          cards: [], links: [{label: hi ? "बैटरी के टेस्ट देखें" : "Compare battery tests", url: (hi ? "/hi" : "") + "/seo/battery-mah-vs-real-runtime.html"}], products: []});
      }

      // The same question is already answered on one of our guides.
      var asked = bag(raw), clean = bag(raw, true), bank = hi ? knowledge.general.qh : knowledge.general.qe, bare = meaning && / (?:hota|hoti|hote|होता|होती|होते|meaning|what is|what are) /.test(text) && clean.length <= 3;
      var direct = bare || budget || has(q, "cheapest") ? null : [closest(bank, asked, .8, raw), closest(bank, clean, .8, raw)].filter(Boolean).sort(function (a, b) { return b.score - a.score; })[0];
      if (direct && direct.count >= 2 && !(named(q, phones).length + named(q, buds).length)) return done({kind: "guide", paragraphs: [direct.row[1]], cards: [], links: [{label: direct.row[0], url: direct.row[2]}], products: []});

      // A budget with a measurable wish ("15000 में सबसे बड़ी बैटरी") is a list, not a guess.
      var free = !budWord && !tvWord && !meaning && !named(q, phones).length;
      if (free) {
        var fresh = !budget && news(q, hi); if (fresh) return done(fresh);
        var picked = budget || / (?:cheapest|kitne|कितने|sabhi|सभी|list|dikhao|दिखाओ|how many|all) /.test(text) ? filterPhones(q, hi, budget ? spokenBudget(text) : 0) : null;
        if (picked) return done(picked);
      }

      // 3. Named products.
      var list = tvWord && !budWord ? [] : budWord ? named(q, buds) : named(q, phones);
      if (budWord && !list.length && !hasAny(q, "earbuds")) list = named(q, phones);
      if (!list.length && !budWord && !tvWord) list = named(q, buds).filter(function (x) { return x.family.some(function (f) { return has(q, f); }) && x.core.some(function (t) { return t.length >= 5; }); });
      if (!budWord) {
        var squeezed = fold(raw).replace(/[^a-z0-9]/g, ""), coded = tvs.filter(function (x) { return x.code.length > 5 && squeezed.indexOf(x.code) >= 0; });
        if (coded.length) return done(table(coded[0], q, hi));
        if (tvWord) {
          var tvSizeSaid = Number((text.match(/ (\d\d) (?:inch|tv) /) || text.match(/ (?:tv) (\d\d) /) || [])[1]) || 0;
          var tvHits = match(tvs, q.tokens, []).filter(function (x) { return x.family.some(function (f) { return has(q, f); }) && (!tvSizeSaid || Math.abs(x.size - tvSizeSaid) <= 1); });
          if (tvHits.length === 1 && tvHits[0].core.length) return done(table(tvHits[0], q, hi));
        }
      }
      if (!list.length && !tvWord && !budWord && !budget && !meaning) { var absent = missing(q, hi); if (absent) return done(absent); }
      var terms = termsIn(q, list), budgetPhone = budget && !list.length;
      if (list.length >= 2) {
        return done(list[0].row.v !== undefined || phones.indexOf(list[0]) >= 0 ? compare(list, hi, q) : {kind: "compare", paragraphs: heardAs(q, list, hi).concat([hi ? "दोनों की दर्ज बातें साथ में:" : "Recorded facts side by side:"]), cards: list.slice(0, 3).map(function (x) { return {name: x.row.n, feature: Object.keys(x.row.s).slice(0, 7).map(function (k) { return (hi ? TV_LABELS[k] || k : k) + ": " + x.row.s[k]; }).join(" · "), price: hi ? "दाम: स्टोर पर देखें" : "Price: check the store"}; }), links: list.slice(0, 3).map(function (x) { return link(x.row, hi); }), products: list});
      }
      var one = list[0];
      if (!one && memory.products && memory.products.length && !budget && !tvWord && !meaning && q.tokens.length <= 7 && !q.tokens.some(function (t) { return FAMILY.test(t); }) && (fieldsIn(q, []).length || / (?:iska|iski|iske|isme|इसका|इसकी|इसके|इसमें|its|it) /.test(text)) && !/ (best|biggest|phone|earbuds) /.test(text)) one = memory.products[0];
      if (one) {
        if (buds.indexOf(one) >= 0 || tvs.indexOf(one) >= 0) return done(table(one, q, hi));
        var note = heardAs(q, [one], hi);
        if (list.leftover && list.leftover.length) note = [hi ? "\"" + list.leftover.join(" ") + "\" वाला मॉडल हमारी साइट पर नहीं है; सबसे पास " + one.row.n + " है।" : "The \"" + list.leftover.join(" ") + "\" version is not on our site; the closest is " + one.row.n + "."];
        var fields = fieldsIn(q, [one]), plain = fields.length === 1 && fields[0][0] === "camera" && bag(q.raw).filter(function (w) { return one.tokens.indexOf(w) < 0; }).join() === "camera", faq = plain ? null : ownQuestion(one, q, hi, fields.length ? .78 : .5);
        if (faq) return done({kind: "faq", paragraphs: note.concat([one.row.n + " · " + faq.row[0], faq.row[1]]), cards: [], links: [link(one.row, hi)], products: [one]});
        var extra = SHEET.filter(function (f) { return f[0].test(q.text); }).slice(0, 2);
        if (extra.length && !fields.some(function (f) { return /^(price|front|uw|tele|ois)$/.test(f[0]); })) {
          var said = extra.map(function (f) {
            var v = sheet(one.row, f[3], f[4]);
            return v ? one.row.n + ": " + f[hi ? 1 : 2] + " — " + v + (hi ? "।" : ".") : hi ? one.row.n + " के लिए " + f[1] + " की जानकारी हमारे स्रोत में दर्ज नहीं है, इसलिए पक्का नहीं कहूँगा।" : "Our source does not record " + f[2] + " for " + one.row.n + ", so I cannot confirm it.";
          });
          return done({kind: "spec", paragraphs: note.concat(said), cards: [], links: [link(one.row, hi)], products: [one]});
        }
        if (fields.length) {
          if (terms.length === 1 && meaning && !/^(price|battery|camera|display)$/.test(fields[0][0])) { var both = specs(one, fields, hi, note); both.paragraphs.push(terms[0].n + ": " + (hi ? terms[0].hi : terms[0].en)); return done(both); }
          // After a comparison, "और बैटरी?" means both phones.
          if (!list.length && memory.products.length > 1 && phones.indexOf(memory.products[1]) >= 0) {
            var pair = memory.products.slice(0, 2).map(function (x) { return specs(x, fields.slice(0, 1), hi, []); });
            return done({kind: "spec", paragraphs: pair.map(function (s) { return s.paragraphs[0]; }), cards: [], links: pair.map(function (s) { return s.links[0]; }), products: memory.products});
          }
          return done(specs(one, fields, hi, note));
        }
        return done(overview(one, hi, note));
      }

      // "How do I choose earbuds / a TV / a phone?"
      if (/ (?:chune|choose|select|चुनें|चुने|चुनना) /.test(text) || (/ (?:dekhna|dekhe|check|देखना|देखें) /.test(text) && / (?:kya|क्या|what) /.test(text) && (tvWord || budWord || has(q, "phone")))) {
        var pick = budWord ? 2 : tvWord ? 1 : has(q, "phone") ? 0 : -1;
        if (pick >= 0) return done({kind: "guide", paragraphs: CHOOSE[pick][hi ? 0 : 1], cards: [], links: [{label: hi ? "पूरी गाइड" : "Full guide", url: CHOOSE[pick][hi ? 2 : 3]}], products: []});
      }

      // 4. Two IP codes, then words and differences.
      var ips = q.tokens.filter(function (t, i, all) { return IP[t] && all.indexOf(t) === i; });
      if (ips.length && !budget && (ips.length > 1 || meaning || q.tokens.length <= 2)) {
        var ipTerm = knowledge.terms.filter(function (t) { return t.id === "ip"; })[0];
        return done({kind: "term", paragraphs: ips.slice(0, 3).map(function (t) { return t.toUpperCase() + ": " + IP[t][hi ? 0 : 1]; }).concat([hi ? "जाँच साफ़ पानी में नए फ़ोन की होती है; पानी से खराबी अक्सर वारंटी में नहीं आती।" : "Tests use fresh water on a new phone; water damage is often outside warranty."]), cards: [], links: [termLink(ipTerm, hi)], products: []});
      }
      var lister = !budget && !meaning && !has(q, "difference") && (q.tokens.some(function (t) { return FAMILY.test(t); }) || / \d\d (?:inch|tv) | tv \d\d /.test(text) || (budWord && / (?:anc|noise|cancellation|cancelling|dual|multipoint|laptop) /.test(text)));
      if (lister && tvWord) { var early = shortlist(tvs, q, hi, "tv"); if (early) return done(early); }
      if (lister && budWord) { var earlyBuds = shortlist(buds, q, hi, "buds"); if (earlyBuds) return done(earlyBuds); }

      var shopping = budget || / (?:chahiye|चाहिए|dikhao|दिखाओ|konsa|kaunsa|कौनसा|कौन|which|list|suggest) /.test(text) || (has(q, "phone") && !meaning) || hasAny(q, "best biggest");
      if (terms.length >= 2 && (has(q, "difference") || has(q, "compare") || has(q, "better") || / (?:ya|या|or|और|aur) /.test(text)) && !budget) return done(difference(terms[0], terms[1], hi));
      var phoneList = !budWord && !tvWord && !budget && !meaning && (has(q, "phone") || hasAny(q, "best biggest waterproof") || / (?:wala|wale|wali|वाला|वाले|वाली) /.test(text)) ? filterPhones(q, hi) : null;
      if (phoneList) return done(phoneList);
      if (!shopping || meaning) {
        // Exact guide question first when it covers more than the bare term.
        var words = bag(raw), general = closest(hi ? knowledge.general.qh : knowledge.general.qe, words, terms.length ? .72 : .6, raw);
        if (general && general.count >= 2 && !(terms.length === 1 && meaning && words.length <= 3)) return done({kind: "guide", paragraphs: [general.row[1]], cards: [], links: [{label: general.row[0], url: general.row[2]}], products: []});
        if (terms.length && !budgetPhone) return done(define(terms.slice(0, 1), hi));
      }

      // 5. Lists of TVs and earbuds, then unknown models.
      if (tvWord && !(memory.products && 0)) { var t = shortlist(tvs, q, hi, "tv"); if (t && (!budget)) return done(t); }
      if (budWord && !budget) { var b = shortlist(buds, q, hi, "buds"); if (b) return done(b); }
      if (!budget && !tvWord && !budWord) { var gone = missing(q, hi); if (gone) return done(gone); }
      if (budget || shopping && hasAny(q, "phone best tv earbuds charger camera battery gaming")) return null;
      if (tvWord || budWord || hasAny(q, "charger") || / (?:power bank|powerbank) /.test(text)) return null;

      // 6. Nearest guide answer, otherwise an honest "did not understand".
      var loose = closest(hi ? knowledge.general.qh : knowledge.general.qe, bag(raw), .5, raw);
      if (loose && loose.count >= 2) return done({kind: "guide", paragraphs: [loose.row[1]], cards: [], links: [{label: loose.row[0], url: loose.row[2]}], products: []});
      if (terms.length) return done(define(terms.slice(0, 1), hi));
      if (q.tokens.some(function (x) { return FAMILY.test(x); }) || hasAny(q, "phone camera battery gaming display processor ram storage charging")) return null;
      return done({kind: "unknown", paragraphs: [hi ? "यह बात मैं पक्के तौर पर नहीं समझ पाया, इसलिए गलत जवाब नहीं दूँगा। फ़ोन, टीवी या ईयरबड का नाम, बजट या कोई टेक्निकल शब्द बोलकर देखें।" : "I am not sure I understood, so I will not give a wrong answer. Try a phone, TV or earbud name, a budget, or a technical word.",
        hi ? "जैसे: \"Galaxy A56 की बैटरी\", \"iPhone 17 और Pixel 10 में फ़र्क\", \"OIS क्या होता है\", \"8 फ़ुट दूर से कितने इंच का टीवी\"।" : "For example: \"Galaxy A56 battery\", \"iPhone 17 vs Pixel 10\", \"what is OIS\", \"TV size for 8 feet\"."], cards: [], links: [{label: hi ? "सभी फ़ोन" : "All phones", url: "/phones/all/"}, {label: hi ? "टीवी" : "TVs", url: hi ? "/hi/tvs/" : "/tvs/"}, {label: hi ? "ईयरबड्स" : "Earbuds", url: "/accessories/earbuds-20/"}], products: []});
    };
    engine.understand = function (raw) { return understand(raw, false); };
    /* Text for the older budget search, with only misheard words repaired. */
    engine.repair = function (raw) {
      var q = understand(raw, false);
      if (!q.fixed.length && unstammer(rawTokens(raw)).length === rawTokens(raw).length) return raw;
      var fixes = Object.create(null); q.fixed.forEach(function (f) { fixes[f[0]] = f[1]; });
      return unstammer(rawTokens(raw)).map(function (t) { return fixes[t] || t; }).join(" ");
    };
    /* Speech services return several guesses; keep the one we understand best. */
    engine.pick = function (options) {
      var best = options[0], top = -1;
      options.forEach(function (option, i) {
        var q = understand(option, false), score = q.known * 2 - q.fixed.length * .6 - q.unknown.length - i * .3 + (named(q, phones).length + named(q, buds).length ? 2 : 0) + (termsIn(q).length ? 1 : 0);
        if (i === 0 || score > top) { top = score; best = option; }
      });
      return best;
    };
    return engine;
  }
  var loading = null;
  function load() {
    if (loading) return loading;
    loading = root.fetch("/data/assistant_knowledge.json", {credentials: "same-origin", cache: "no-cache"})
      .then(function (r) { if (!r.ok) throw Error("Knowledge unavailable"); return r.json(); })
      .then(function (data) { if (data.mode !== "PUBLISHED_FACTS_ONLY_V1") throw Error("Unknown knowledge file"); return build(data); })
      .catch(function (e) { loading = null; throw e; });
    return loading;
  }
  root.CouponWorldKnowledge = {build: build, load: load, isHindi: isHindi, distance: function (a, b) { return distance(sounds(fold(a)), sounds(fold(b))); }};
}(typeof window !== "undefined" ? window : globalThis));
