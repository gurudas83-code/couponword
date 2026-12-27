"""Separate India coupon directory; do not change homepage phone offers."""
from collections import defaultdict
from html import escape
import re
from time import monotonic
from urllib.error import HTTPError, URLError

from scripts.cuelinks_model_offers import allowed_offer, normalize, valid_offer
from scripts.cuelinks_phone_deals import strip_urgency

MARK = "<!-- CW_COUPONS_SHORTCUT -->"
SHORTCUT = ('<section class="container" aria-label="Other store coupons"><p>'
            '<a href="/coupons/"><strong>Coupons</strong></a><br>'
            '<small>Grocery, fashion and other store offers</small></p></section>')
HOLD = re.compile(r"\b(?:amazon|flipkart)\b", re.I)
EXCLUDE = re.compile(r"\b(?:smartphones?|handsets?|mobile phones?|gambling|casino|betting|alcohol|"
                     r"vape|tobacco|loan|investment|crypto|adult|prescription)\b", re.I)
CATS = (
    ("food", "Food & groceries", r"food|grocer|restaurant|beverage|meal|swiggy|zomato|bigbasket"),
    ("fashion", "Fashion & footwear", r"fashion|footwear|clothing|apparel|myntra|ajio"),
    ("home", "Home & living", r"home|furniture|garden|kitchen|decor"),
    ("beauty", "Beauty & personal care", r"beauty|cosmetic|personal care|skin care|skincare"),
    ("tech", "Electronics & accessories", r"electronic|accessor|computer|gadget|laptop|audio"),
    ("shopping", "Other shopping", r"retail|shopping|marketplace|stationery|books|toys|sport|gift"),
)

def plain(value):
    return " ".join(str(value or "").split())

def category(campaign, row):
    name = plain(campaign.get("name") or row.get("campaign_name"))
    title = plain(row.get("title"))
    cat = campaign.get("categories") or row.get("categories")
    labels = " ".join(plain(c.get("name") if isinstance(c,dict) else c)
                      for c in cat) if isinstance(cat,list) else ""
    if (not name or HOLD.search(" ".join((name, plain(campaign.get("domain")), plain(campaign.get("url")))))
            or EXCLUDE.search(" ".join((name, title,labels)))):
        return None
    signal = normalize(" ".join((labels,name,title)))
    return next((k for k,_,pattern in CATS if re.search(pattern,signal)),None)

def web_platform(c):
    p=c.get("platforms")
    if not isinstance(p,dict) or not all(isinstance(p.get(k),list) for k in ("allowed","disallowed")):
        return False
    web={"web","website","desktop web","mobile web","mobile site"}
    return bool(web & {normalize(x) for x in p["allowed"]}) and not bool(web & {normalize(x) for x in p["disallowed"]})

def collect(rows,today,cache,lookup):
    groups=defaultdict(list)
    seen=set()
    candidates=[r for r in rows if valid_offer(r,today)
                and not (HOLD.search(plain(r.get("campaign_name"))) or EXCLUDE.search(plain(r.get("title"))))]
    priority=re.compile(r"bigbasket|swiggy|zomato|myntra|ajio|croma|reliance",re.I)
    candidates.sort(key=lambda r:(not bool(priority.search(plain(r.get("campaign_name")))),
                                  not bool(plain(r.get("coupon_code"))),r["end_date"],r["id"]))
    deadline=monotonic()+75
    calls=0
    deferred=set()
    for r in candidates:
        cid=r["campaign_id"]
        if cid not in cache:
            if calls>=40 or monotonic()>=deadline:
                deferred.add(cid)
                continue
            try:
                calls+=1
                cache[cid]=lookup(cid)
            except HTTPError as e:
                cache[cid]={}
                if e.code in {401,403,429}:
                    deadline=0
            except (URLError,TimeoutError,ValueError,OSError):
                cache[cid]={}
        c=cache[cid]
        if not isinstance(c,dict) or not web_platform(c) or not allowed_offer(r,c):
            continue
        k=category(c,r)
        code=plain(r.get("coupon_code"))
        if not k or (code and not re.fullmatch(r"[A-Za-z0-9_.-]{1,60}",code)):
            continue
        name=plain(c.get("name") or r.get("campaign_name"))
        title=plain(strip_urgency(r["title"])) or ("Store coupon" if code else "Store deal")
        sig=(cid,code.casefold() or normalize(title))
        if sig in seen:
            continue
        seen.add(sig)
        groups[k].append((name,title,code,plain(r.get("terms")),r["end_date"],r["tracking_url"]))
    return groups,len(deferred)

STYLE='''*{box-sizing:border-box}body{margin:0;background:#f4f8f6;color:#142e37;font:1rem/1.55 system-ui,sans-serif}
main{max-width:65rem;margin:auto;padding:1.2rem}a{color:#005d53;text-underline-offset:.2em}a:focus-visible,summary:focus-visible{outline:3px solid #005d53;outline-offset:4px}
h1{font-size:clamp(2rem,6vw,3rem);line-height:1.13;margin-bottom:.35em}nav{display:flex;flex-wrap:wrap;gap:.5rem}
nav a,.card,.notice{background:#fff;border:1px solid #c0d9d2;border-radius:.75rem;padding:.6rem .9rem}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,17rem),1fr));gap:.8rem}.card{overflow-wrap:anywhere;padding:1rem}
h3{line-height:1.3}.merchant{margin:0;color:#005d53;font-weight:700}summary{cursor:pointer}
code{background:#dcf2e9;padding:.25rem .45rem;border-radius:.3rem;font-size:1em}[hidden]{display:none!important}'''

def content(groups,today,state,preview=False):
    nav,sections=[],[]
    n=sum(map(len,groups.values()))
    for k,label,_ in CATS:
        if not groups.get(k):
            continue
        nav.append(f'<a href="#{k}">{escape(label)}</a>')
        cards=[]
        for name,title,code,terms,end,link in groups[k]:
            cards.append(f'<article class="card" data-expiry="{escape(end)}"><p class="merchant">{escape(name)}</p>'
               f'<h3>{escape(title)}</h3><p>{"Coupon code" if code else "Deal · no code"} · Ends '
               f'<time datetime="{escape(end)}">{escape(end)}</time> (IST)</p>'
               +(f'<p><code>{escape(code)}</code></p>' if code else "")
               +(f'<details><summary>View terms</summary><p>{escape(terms)}</p></details>' if terms else "")
               +(f'<p><a href="{escape(link)}" rel="sponsored nofollow noopener noreferrer">Check offer at {escape(name)} ↗</a></p>'
                 if not preview else '<p><em>Demo only · no store link</em></p>')
               +'</article>')
        sections.append(f'<section id="{k}"><h2>{escape(label)}</h2><div class="grid">{"".join(cards)}</div></section>')
    status=(f'{n} offers · Cuelinks feed checked {today.isoformat()} (IST).' if n else
            'No verified offers are available right now.' if state=="complete" else
            'No offers shown: the latest feed could not be verified.')
    if preview:
        status='Layout preview only. These are not valid offers or codes.'
    return ('<h1>Coupons</h1><p>किराना, फैशन और दूसरे स्टोर के ऑफर</p>'
            '<p class="notice">Coupon World may earn a commission from qualifying purchases.</p>'
            f'<p id="coupons-feed-status" aria-live="polite">{escape(status)}</p>'
            +(f'<nav aria-label="Offer categories">{"".join(nav)}</nav>{"".join(sections)}' if sections else ""))

def publish(output,rows,today,state,cache,lookup):
    groups,deferred = collect(rows,today,cache,lookup) if state=="complete" else ({},0)
    home=output/"index.html"
    h=home.read_text(encoding="utf-8")
    if h.count(MARK)!=1:
        raise ValueError("Expected a single homepage Coupons placeholder")
    path=output/"coupons"/"index.html"
    path.parent.mkdir(exist_ok=True)
    path.write_text(f'''<!doctype html><html lang="en-IN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex,follow">
<link rel="canonical" href="https://coupon-world.in/coupons/"><title>Coupons | Coupon World</title>
<style>{STYLE}</style><main data-feed-date="{today.isoformat() if state=="complete" else ""}">
<a href="/">Coupon World home</a>{content(groups,today,state)}</main>
<script>(()=>{{const m=document.querySelector("main");
const p=Object.fromEntries(new Intl.DateTimeFormat("en-CA",{{timeZone:"Asia/Kolkata",year:"numeric",month:"2-digit",day:"2-digit"}}).formatToParts(new Date()).map(x=>[x.type,x.value]));
const today=p.year+"-"+p.month+"-"+p.day;
const feed=m.dataset.feedDate;
const stale=!feed||Date.parse(today)-Date.parse(feed)>86400000;
const cards=[...m.querySelectorAll("[data-expiry]")];
cards.forEach(x=>{{if(stale||x.dataset.expiry<today)x.remove()}});
m.querySelectorAll("section[id]").forEach(x=>{{if(!x.querySelector("article")){{x.hidden=true;m.querySelector('nav a[href="#'+x.id+'"]').hidden=true;}}}});
if(cards.length&&!m.querySelector("article"))document.getElementById("coupons-feed-status").textContent="No verified offers are available right now.";
}})()</script></html>''',encoding="utf-8")
    home.write_text(h.replace(MARK,SHORTCUT),encoding="utf-8")
    return sum(map(len,groups.values())),deferred
