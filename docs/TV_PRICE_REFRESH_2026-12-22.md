# TV catalogue prices on 22 December 2026

The English and Hindi catalogues share 27 priced listings for 23 of the 64 TVs. The other 41 TVs had no listed amount. This refresh covered the existing amounts only.

| Store | Exact identifier | Delivery PIN | Checked | Changed | Unavailable at check |
|---|---|---|---:|---:|---:|
| Flipkart | TV product PID | 110001 | 20 | 11 | 7 |
| Reliance Digital | Product URL slug | 110001 | 2 | 0 | 1 |
| Croma | Product ID | 400049 | 5 | 1 | 3 |

The listing amount comes from the QuickCommerce item price field. Each result matched the existing retailer identifier, link, model record and screen size. The source files retain the time in IST and the availability at that PIN. A dated price can remain visible with an unavailable label. Stock, delivery and final payment can change. The budget filter still uses the primary dated amount. Croma remains a separate reference.

The [first pass](https://github.com/gurudas83-code/couponword/actions/runs/50988410605) matched the items but discarded text-formatted amounts. The [corrected check](https://github.com/gurudas83-code/couponword/actions/runs/50988942341) read 26 amounts and reported one HTTP 503. A [single follow-up](https://github.com/gurudas83-code/couponword/actions/runs/50989329560) resolved Samsung UA43UE81AFULXL. No recurring TV requests were added.
