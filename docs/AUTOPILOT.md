# Autopilot: how the site runs without daily work

## The daily round (IST)
| Time | What happens | Who |
|---|---|---|
| 08:50 | Data and tests, live pages, and the Render backend | GitHub, `research-quality.yml` |
| 09:45, 21:45 | Reports a failed main job in one issue | GitHub, `actions-health.yml` |
| 13:09 | Phone sources, links and answers | GitHub, `mobile-integrity-6h.yml` |
| 14:13 | Health and repairs, new and upcoming phones, missing specifications, 10 old product pages, questions buyers ask | scheduled task "Coupon World daily work" |
| 15:10 | Master check, including the live site | GitHub, `master-check.yml` |
| 17:00 | The site is rebuilt, so prices past their age limit are hidden | GitHub, `public-pages-artifact.yml` |

Sunday 09:51: every page Google has indexed and 20 phone pages are read and corrected, with research (scheduled task "Coupon World weekly page audit and research").

The retailer source monitor, the research monitor and the coupon bot run by hand only since 31 December 2026.

GitHub can start its jobs late.

## Where a new product goes
- Phone: one entry in `data/new_phones.json`, plus its dated launch price in `data/india_product_launch_prices.json`. Without that price the release stops.
- TV, earbuds, charger, power bank: one entry in `data/new_gadgets.json`. No prices there.
- Phone not launched yet: `data/india_upcoming_phones.json`.

The page, the hub link and the sitemap entry are made from the entry.

## TV pages
Every TV in the catalogue has the same page in English and Hindi: six boxes, a list of buyer needs, questions, and links to every other TV. The words are made by `python/tv_facts_page.py` from `data/tv_facts.json`; dated prices come from the price files. To correct a specification, change that TV's entry in `data/tv_facts.json`. A new catalogue TV needs an entry there, or the build stops. TV model pages are kept out of Google (`HIDDEN` in `python/retired_pages.py`).

Twelve guide pages, in English and Hindi, use the same tap-to-open boxes (`PAGES` in `python/box_pages.py`). It runs last, moves finished parts into boxes and stops the build if a word would be lost. A new section on such a page goes into the last box until it is named in one of the lists there.

## How old pages stay fresh
`python scripts/refresh_queue.py --limit 10` lists the product pages that have waited longest. Each is compared with the maker's India page, and the result goes into `data/page_rechecks.json`. At 10 a day, all 338 products are covered in about 34 days.

## The master check
`python scripts/master_check.py` builds the site and runs everything below. A failure in any check except 14 blocks the change.

1. **Data files:** every file opens; every new phone, gadget and recheck entry is complete, has the maker's https page and no future date.
2. **Build:** the whole site builds.
3. **Page count and sitemap:** no sudden loss of pages; every sitemap address has a page; no repeats.
4. **Links, pictures and files:** nothing on our own domain leads nowhere.
5. **Headings, titles, claims, text and Amazon tag:** one main heading, no repeated title, no made-up urgency, no broken text, our tag on every Amazon link.
6. **What the release looks for:** the built pages already hold the markers that the release checks on the live site, and retired pages stay gone.
7. **Private files:** none published.
8. **Public content and budget rules:** `quality_audit.py`.
9. **Titles, descriptions, canonicals and AI search:** `page_seo_ai_audit.py`.
10. **Sitemap, robots and homepage:** `quality_gate.py`.
11. **Research evidence:** `research_quality_gate.py`.
12. **Release tests:** every Python test named in the release and quality workflows.
13. **Search, comparison and assistant tests:** every node script named there.
14. **Older tests outside the release:** shown as a note only; 25 were already failing on 30 December 2026.
15. **Live site** (daily, or with `--live`): main pages and 30 random addresses open.

The list for 12 and 13 is read from the workflows, so a new release test joins this check by itself. The browser journey test, `browser-qa.yml`, still runs separately on every change.
