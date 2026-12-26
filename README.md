# UAE Retail Intelligence

**CodeAlpha Data Analytics Internship · Task 1 · Web Scraping**  
[Muhammed Irshad M K](https://github.com/irshad480) · 26 December 2026

I built a product dataset from [Open Food Facts UAE](https://ae-en.openfoodfacts.org/) to assess how many listings had enough detail to compare pack sizes and nutrition across brands.

## Data collection and cleaning

- Used Python, Requests and Beautiful Soup to extract 500 listings from 10 catalog pages and save the raw records as JSON.
- Removed 21 duplicate listings by barcode, leaving **479 unique products across 22 fields**.
- Inferred brands and pack sizes from listing titles, extracted nutrition data and measured missing or unknown values for each field.

## What can we compare?

**182 of 479 products (38.0%)** had a Nutri-Score. Of the 135 with a name, inferred brand and pack size, **78 (16.3% of the catalog)** also had a score. The earlier count of 79 included one brand recorded as “Unknown”. The original CSV retains that text for traceability.

![Field availability in the 479-product sample](docs/coverage.svg)

## Limits of the sample

Page 11 returned HTTP 401, so collection stopped after 10 pages. Score coverage varied from 66% on page 1 to 12% on page 9. Only 40 products carried a category hint. These records cannot establish how representative the scored subset is across categories or the UAE market.

## Project files

[Products](data/processed/uae_products_advanced.csv) · [Field quality](data/processed/quality_report.csv) · [Product checks](data/processed/product_checks.csv) · [Coverage comparison](data/processed/coverage_comparison.csv)

[Audit findings](docs/audit.md) · [Dictionary](docs/data_dictionary.md) · [Method and verification](docs/method.md)

Data from Open Food Facts contributors, shared under [ODbL 1.0](DATA_LICENSE.md).
