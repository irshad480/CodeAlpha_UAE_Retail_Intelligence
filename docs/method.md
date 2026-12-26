# Collection and validation notes

[Back to the project](../README.md) · [Saved pages](../data/raw/english_pages/) · [Field definitions](data_dictionary.md)

## Collection on 26 December 2026

The original run collected 50 entries from each of the first ten [English UAE catalog](https://ae-en.openfoodfacts.org/) pages. The first page used the site root. Later pages used numeric paths such as `/2`. The HTML included a JavaScript variable named `products` with a JSON array. Each checkpoint preserves that array alongside the page URL and UTC time.

Page 11 returned HTTP 401. A later run loaded the ten checkpoints and received the same response on page 11. The response does not establish a universal page limit. The current script limits new collection to ten pages as a project choice. It uses a named user agent, checks robots.txt, waits at least ten seconds between page requests, disables redirects and stops on any non-200 response. Check current site terms and access rules before a live run. For larger research projects, consider the [official data downloads](https://world.openfoodfacts.org/data).

## Reconciliation

| Page | Entries | New barcodes | Running unique count |
| ---: | ---: | ---: | ---: |
| 1 | 50 | 50 | 50 |
| 2 | 50 | 50 | 100 |
| 3 | 50 | 50 | 150 |
| 4 | 50 | 48 | 198 |
| 5 | 50 | 43 | 241 |
| 6 | 50 | 48 | 289 |
| 7 | 50 | 47 | 336 |
| 8 | 50 | 48 | 384 |
| 9 | 50 | 50 | 434 |
| 10 | 50 | 45 | 479 |

The 21 repeated entries were removed by comparing product codes as strings. The first occurrence supplies the full row, including page and timestamp. There is no merging of fields across duplicates.

## Extraction checks

A rebuild from the original checkpoints retained all 479 barcodes in the original order. Comparing the rebuilt dataset with the first export identified the following changes.

- **18 Nutri-Scores and 47 Green-Scores** changed when the parser used the displayed title instead of the generic attribute grade. This also preserves Green-Score A+ and F.
- **One additive count** changed from 10 to 25. The icon filename for barcode `4800016551840` shows 10, while the attribute title reports 25.
- **11 product names, 47 inferred brands and 24 inferred quantities** changed after preserving ordinary hyphens, recognizing additional package units and excluding bare numbers from brand names. The display label remains available for review.
- **Status coverage** excludes explicit unknown labels. Tentative assessments remain visible in the dataset. Numeric measurements retain their original precision where available.

The [test fixture](../tests/fixtures/catalog.html) contains one real product excerpt from the Arabic UAE catalog. It tests how the scraper finds embedded JSON. The published dataset uses only the ten English catalog checkpoints. Automated tests simulate HTTP errors and crawler restrictions locally.

## Interpreting the snapshot

The chart in the README counts non-empty values in each of four fields. The final bar counts the intersection of all four. Only 136 rows contain a name, brand and pack size together. Requiring a Nutri-Score reduces this to 79. Inspect the excluded records before drawing conclusions about product groups.

The catalog is community-maintained, and the sample follows page order. A product's presence in the UAE catalog does not establish its country of manufacture, current stock or commercial popularity.
