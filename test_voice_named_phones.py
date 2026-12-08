"""Voice/typed questions that name a phone are answered as that phone.

Runs the real browser scripts (assets/cw-query-parser.js and the pure core of
assets/cw-research-assistant.js) in Node, the same way test_mobile_query_answers does.
"""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent

DIRECTORY = {"phones": {
    "samsung|galaxy a56 5g": {"name": "Samsung Galaxy A56 5G", "brand": "Samsung", "url": "/phones/samsung-galaxy-a56-5g/"},
    "samsung|galaxy f05": {"name": "Samsung Galaxy F05", "brand": "Samsung", "url": "/phones/samsung-galaxy-f05/"},
    "redmi|note 14 5g": {"name": "Redmi Note 14 5G", "brand": "Redmi", "url": "/phones/redmi-note-14-5g/"},
    "redmi|13 5g": {"name": "Redmi 13 5G", "brand": "Redmi", "url": "/phones/redmi-13-5g/"},
    "redmi|note 13 5g": {"name": "Redmi Note 13 5G", "brand": "Redmi", "url": "/phones/redmi-note-13-5g/"},
    "xiaomi|14": {"name": "Xiaomi 14", "brand": "Xiaomi", "url": "/phones/all/#xiaomi-14"},
    "oppo|reno14": {"name": "OPPO Reno14", "brand": "OPPO", "url": "/phones/all/#oppo-reno14"},
    "apple|iphone 17": {"name": "Apple iPhone 17", "brand": "Apple", "url": "/phones/apple-iphone-17/"},
    "apple|iphone 17 pro": {"name": "Apple iPhone 17 Pro", "brand": "Apple", "url": "/phones/apple-iphone-17-pro/"},
    "vivo|t4x 5g": {"name": "vivo T4x 5G", "brand": "vivo", "url": "/phones/vivo-t4x-5g/"},
}}

JS = r"""
const fs=require('fs'), vm=require('vm');
const sandbox={window:{}};
vm.runInNewContext(fs.readFileSync('assets/cw-query-parser.js','utf8'),sandbox);
vm.runInNewContext(fs.readFileSync('assets/cw-research-assistant.js','utf8'),sandbox);
const P=sandbox.window.CouponWorldQueryParser, C=sandbox.window.CouponWorldAssistantCore;
const input=JSON.parse(fs.readFileSync(0,'utf8'));
const out={named:{},parsed:{},identity:{}};
for(const q of input.named){const r=P.modulate(q,null);out.named[q]=C.findNamedPhones(q+' '+r.baseQuery,input.directory).map(h=>[h.entry.name,h.exact]);}
for(const q of input.parsed){const r=P.modulate(q,null);out.parsed[q]=[r.category,r.budget,r.baseQuery];}
for(const q of input.identity){out.identity[q]=C.requestedPhoneIdentity({baseQuery:q});}
const first=P.modulate('20000 mein camera phone',null);
out.carry={model:P.modulate('Samsung Galaxy A56',first).budget, follow:P.modulate('aur 5g wala',first).budget};
process.stdout.write(JSON.stringify(out));
"""


class VoiceNamedPhoneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        payload = {
            "directory": DIRECTORY,
            "named": ["सैमसंग गैलेक्सी ए 56", "samsung a56", "a56 phone", "galaxy a 56 under 20000",
                      "oppo reno 14", "redmi 13 5g", "redmi note 13", "redmi note 14 pro",
                      "iphone 17", "iphone 17 pro", "exact model T4X phone under 20000",
                      "camera phone under 20000", "samsung 5g mobile 20k ke andar"],
            "parsed": ["सैमसंग गैलेक्सी ए 56", "वनप्लस नॉर्ड 4 का कैमरा", "8 gb ram phone under 15 k", "phone in 15000"],
            "identity": ["samsung 5g mobile", "realme 8 128 phone", "samsung galaxy a56"],
        }
        result = subprocess.run(["node", "-e", JS], input=json.dumps(payload), text=True, encoding="utf-8",
                                capture_output=True, cwd=ROOT, timeout=60, check=True)
        cls.out = json.loads(result.stdout)

    def test_named_phone_is_found(self):
        n = self.out["named"]
        for q in ("सैमसंग गैलेक्सी ए 56", "samsung a56", "a56 phone", "galaxy a 56 under 20000"):
            self.assertEqual(n[q], [["Samsung Galaxy A56 5G", True]], q)
        self.assertEqual(n["oppo reno 14"], [["OPPO Reno14", True]])
        self.assertEqual(n["redmi 13 5g"], [["Redmi 13 5G", True]])
        self.assertEqual(n["redmi note 13"], [["Redmi Note 13 5G", True]])
        self.assertEqual(n["iphone 17"], [["Apple iPhone 17", True]])
        self.assertEqual(n["iphone 17 pro"], [["Apple iPhone 17 Pro", True]])
        self.assertEqual(n["exact model T4X phone under 20000"], [["vivo T4x 5G", True]])

    def test_never_answers_a_different_phone_as_the_asked_one(self):
        n = self.out["named"]
        # "Redmi Note 14 Pro" is not in the list: the closest model is marked as not exact.
        self.assertEqual(n["redmi note 14 pro"], [["Redmi Note 14 5G", False]])
        self.assertNotIn("Xiaomi 14", [x[0] for x in n["oppo reno 14"]])
        self.assertEqual(n["camera phone under 20000"], [])
        self.assertEqual(n["samsung 5g mobile 20k ke andar"], [])

    def test_hindi_voice_words_and_model_codes(self):
        p = self.out["parsed"]
        self.assertEqual(p["सैमसंग गैलेक्सी ए 56"], ["phones", None, "samsung galaxy a56"])
        self.assertIn("oneplus nord 4", p["वनप्लस नॉर्ड 4 का कैमरा"][2])
        self.assertEqual(p["8 gb ram phone under 15 k"][1], 15000)
        self.assertIn("8 gb", p["8 gb ram phone under 15 k"][2])
        self.assertEqual(p["phone in 15000"][1], 15000)

    def test_spec_words_are_not_model_identities(self):
        i = self.out["identity"]
        self.assertEqual(i["samsung 5g mobile"], "")
        self.assertEqual(i["realme 8 128 phone"], "")
        self.assertEqual(i["samsung galaxy a56"], "samsung galaxy a56")

    def test_budget_is_not_carried_into_a_named_phone_question(self):
        self.assertIsNone(self.out["carry"]["model"])
        self.assertEqual(self.out["carry"]["follow"], 20000)


if __name__ == "__main__":
    unittest.main()
