"""One bounded, read-only QuickCommerce research pass; never a public price feed."""
import argparse
import collections
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.error import HTTPError
from urllib.request import Request,urlopen
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"python"))
from quickcommerce_flipkart_adapter import QuickCommerceFlipkartConnector

IST=ZoneInfo("Asia/Kolkata")
BASE="https://api.quickcommerceapi.com"
DAY="2026-12-21"
CAP=900
PIN="110001"
HOSTS={"Amazon":{"www.amazon.in","amazon.in"},"Flipkart":{"www.flipkart.com","flipkart.com"},"Croma":{"www.croma.com","croma.com"}}
STOP={401,402,403,407,423,429}
FIELDS={"id","item_id","name","title","brand","quantity","currency","available","offer_price","page_price","price","mrp","deeplink","product_url","url","price_basis","price_type","model_code","coupon_required","card_required","exchange_required","conditional_price"}
def stamp():return datetime.now(IST)
def load():
 p=json.loads(Path("data/price_research_dec21_bounded_manifest.json").read_text())
 assert p["date_ist"]==DAY and p["cap"]==CAP and p["pin"]==PIN
 assert p["counts"]=={"phones":257,"tvs":64,"earbuds":20}
 q=p["work"]; assert len(q)<=CAP
 assert len({(r["key"],r["store"]) for r in q})==len(q)
 for r in q:
  assert r["store"] in HOSTS and r["category"] in ("phone","tv","earbud") and r["key"].strip()
  if "item_id" in r:
   pattern={"Croma":r"\d{5,9}","Amazon":r"[A-Z0-9]{10}","Flipkart":r"[A-Z0-9]{13,16}"}[r["store"]]
   assert re.fullmatch(pattern,r["item_id"])
  else:assert r["store"]!="Croma" and r["query"].strip() and len(r["query"])<150
 return p
def free_balance():
 key=os.environ.get("QUICKCOMMERCE_API_KEY")
 if not key: return None
 request=Request(BASE+"/v1/credits",headers={"X-API-Key":key,"Accept":"application/json"})
 with urlopen(request,timeout=12) as res:
  v=json.load(res)
 summary=v.get("summary") or (v.get("data") or {}).get("summary") or {}
 bal=summary.get("total_available")
 return bal if type(bal) is int and bal>=0 else None
def norm(s):return re.findall(r"[a-z0-9]+",str(s).casefold())
def strict_candidate(raw,row):
 out={k:v for k,v in raw.items() if k in FIELDS and type(v) in (str,int,float,bool) and (type(v) is not float or math.isfinite(v))}
 link=str(out.get("deeplink") or out.get("product_url") or out.get("url") or "")
 u=urlsplit(link)
 if u.scheme!="https" or u.hostname not in HOSTS[row["store"]] or u.username or u.password:return None
 # Reject incompatible seller variants; candidates remain non-public pending SKU review.
 name=str(out.get("name") or out.get("title") or "")
 if not name or re.search(r"renewed|refurbish|pre.owned|open.box|compatible with|case for",name,re.I):return None
 if row["store"]=="Croma" and not u.path.rstrip("/").endswith("/p/"+row["item_id"]):return None
 if "item_id" in row and row["store"]=="Amazon" and not re.search(r"/(?:dp|gp/product)/"+re.escape(row["item_id"])+r"(?:/|$)",u.path):return None
 if "item_id" in row and row["store"]=="Flipkart":
  from urllib.parse import parse_qs
  if parse_qs(u.query).get("pid")!=[row["item_id"]]:return None
 code=row.get("code")
 if code and row["category"]=="tv":
  if not re.search(r"(?<![A-Za-z0-9])"+re.escape(code)+r"(?![A-Za-z0-9])",name,re.I):return None
 else:
  text=set(norm(name))
  req=set(norm(row["name"]))-{"gb","ram","in","tws","4g","5g"}
  if not req or not req <= text:return None
  # Do not attribute a named Pro/Plus/Max/Lite SKU to a base model.
  distinguishing={"pro","plus","max","lite","ultra","neo","turbo","5g","4g"}
  if (text & (distinguishing-{"5g","4g"})) - (set(norm(row["name"])) & distinguishing):return None
 out["publishable"]=False
 return out
def lookup(row):
 # Existing transport bounds all calls to exact one provider endpoint and PIN.
 c=QuickCommerceFlipkartConnector(pincode=PIN)
 endpoint,values=("item",{"item_id":row["item_id"]}) if "item_id" in row else ("search",{"q":row["query"]})
 try:
  payload,observed=c.fetch_observation(endpoint,row["store"],**values)
  if not isinstance(payload,dict) or payload.get("status")!="success":
   error=str(payload.get("error_code","")) if isinstance(payload,dict) else ""
   return {**row,"status":"provider_error","halt":True,"error_type":error[:32]}
  data=payload.get("data")
  if not isinstance(data,dict):return {**row,"status":"invalid_provider_response","halt":True}
  raw=data.get("items" if endpoint=="item" else "products")
  if not isinstance(raw,list):return {**row,"status":"invalid_provider_response","halt":True}
  found=[v for obj in raw if isinstance(obj,dict) and (v:=strict_candidate(obj,row))]
  return {**row,"observed_at":observed,"status":"review_candidates" if found else "no_exact_candidate","candidates":found[:5]}
 except HTTPError as e:return {**row,"status":"http_error","http_status":e.code,"halt":e.code in STOP}
 except (ValueError,TypeError,OSError,RuntimeError) as e:return {**row,"status":"provider_or_network_error","error_type":type(e).__name__,"halt":True}
def persist(records, plan, counts, reason):
 out=Path("private-price-research-dec21.cms")
 temp=out.with_suffix(".tmp")
 obj={"summary":{**counts,"stop_reason":reason,"checked_ist":stamp().isoformat()},"records":records,
      "not_queryable":plan["no_target"],"reused":plan["reused"],"public_use":False,"pincode":PIN}
 blob=json.dumps(obj,ensure_ascii=False,allow_nan=False).encode()
 subprocess.run(["openssl","cms","-encrypt","-binary","-aes-256-cbc","-outform","DER","-out",str(temp),"data/price_research_dec21_recipient.pem"],input=blob,check=True)
 temp.replace(out)
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("--live",action="store_true");args=ap.parse_args(); plan=load()
 if not args.live:
  assert strict_candidate({"name":"Samsung Galaxy A56 5G Awesome Olive 8GB 128GB","id":"325048","deeplink":"https://www.croma.com/test/p/325048"},{"store":"Croma","item_id":"325048","category":"phone","name":"Samsung Galaxy A56 5G"})
  assert strict_candidate({"name":"Samsung Galaxy A56 Pro 5G","deeplink":"https://www.amazon.in/dp/1234567890"},{"store":"Amazon","category":"phone","name":"Samsung Galaxy A56 5G"}) is None
  assert strict_candidate({"name":"Samsung Galaxy A56 5G","deeplink":"https://www.croma.com/test/p/325048"},{"store":"Croma","item_id":"325049","category":"phone","name":"Samsung Galaxy A56 5G"}) is None
  print("Offline plan verified:",len(plan["work"]),"paid maximum attempts")
  return
 if stamp().date().isoformat()!=DAY:raise SystemExit("Approved India date ended; no billable calls made")
 try: balance=free_balance()
 except (HTTPError,ValueError,TypeError,OSError) as e:
  print("No paid requests: credit preflight failed:",type(e).__name__);raise SystemExit(2)
 if balance is None:raise SystemExit("No paid requests: provider balance not confirmed")
 cap=min(balance,CAP,len(plan["work"]));rec=[];attempt=0;reason="planned_complete"
 def state():
  return {"cap":cap,"opening_credits":balance,"attempted":attempt,"confirmed_responses":sum(r["status"] in ("review_candidates","no_exact_candidate") for r in rec),
   "candidate_keys":len({r["key"] for r in rec if r["status"]=="review_candidates"}),"counts":dict(collections.Counter(r["status"] for r in rec))}
 persist(rec,plan,state(),"started")
 with ThreadPoolExecutor(max_workers=4) as pool:
  for i in range(0,cap,4):
   if stamp().date().isoformat()!=DAY:
    reason="approved_day_ended";break
   batch=plan["work"][i:min(i+4,cap)]
   attempt+=len(batch)
   results=list(pool.map(lookup,batch))
   rec.extend(results)
   if any(x.get("halt") for x in results):reason="provider_stop";break
   if attempt % 24==0:
    persist(rec,plan,state(),"in_progress")
    print(json.dumps(state()),flush=True)
 persist(rec,plan,state(),reason)
 print(json.dumps({**state(),"stop_reason":reason}),flush=True)
if __name__=="__main__":main()
