# UAE Retail Intelligence

**CodeAlpha Data Analytics Internship · Task 1 · Web Scraping**  
[Muhammed Irshad M K](https://github.com/irshad480) · 26 December 2026

I built a product dataset from [Open Food Facts UAE](https://ae-en.openfoodfacts.org/) to assess how many listings had enough detail to compare pack sizes and nutrition across brands.

## Data collection and cleaning

- Used Python, Requests and Beautiful Soup to extract 500 listings from 10 catalog pages and save the raw records as JSON.
- Removed 21 duplicate listings by barcode, leaving **479 unique products across 22 fields**.
- Inferred brands and pack sizes from listing titles, extracted nutrition data and measured missing or unknown values for each field.

## Key finding

Of the 479 products, **136 (28.4%)** had a name, brand and pack size. Only **79 (16.5%)** also had a Nutri-Score. A pack size comparison can include 57 more products if it does not require a Nutri-Score.

## Data limitations

Collection stopped when page 11 returned **HTTP 401 Unauthorized**. These findings cover only the first 10 catalog pages and may not represent the wider UAE retail market.

## Project files

[Product dataset](data/processed/uae_products_advanced.csv) · [Quality report](data/processed/quality_report.csv) · [Data dictionary](docs/data_dictionary.md) · [Collection notes](docs/method.md)

Data from Open Food Facts contributors, shared under [ODbL 1.0](DATA_LICENSE.md).
