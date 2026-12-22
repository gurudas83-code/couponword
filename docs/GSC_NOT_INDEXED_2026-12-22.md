# Search Console "not indexed": what was found and changed (22 December 2026)

Export of 22 December: 25 indexed, 371 not indexed (64 crawled, 296 discovered,
7 not found, 4 noindex). The export has counts only, no addresses, so pages were
matched from the built site, the sitemap history and the owner's Valid export.

| Reason | Found | Change |
| --- | --- | --- |
| Not found (7) | Retired shop listings and three old guides | Five with a true successor forward to it. Goods we no longer cover stay 404, which is correct |
| noindex (4) | Deliberate duplicates, plus EB12, which Google had indexed | EB12 is indexable again. 23 finished new-phone pages were also held at noindex and are released |
| Crawled, not indexed (64) | 22 guide pages carried one identical price list; phone listings duplicated phone pages | Each guide has a table for its own question; 22 listings forward to the phone's page |
| Discovered, not crawled (296) | Mostly young pages; several sitemap entries had no date | Sitemap dates come from the page itself; weakly linked pages gained links |

Code: `python/index_focus.py`. Tests: `test_index_focus.py`.
Sitemap inclusion does not mean Google has indexed a page.
