# UAE Retail Intelligence

**CodeAlpha Data Analytics Internship · Task 1 · Web Scraping**  
[Muhammed Irshad M K](https://github.com/irshad480) · [Portfolio](https://irshad480.github.io/)

How many UAE catalog products have enough detail to compare pack sizes and nutrition across brands? I collected product listings from [Open Food Facts UAE](https://ae-en.openfoodfacts.org/) and built a dataset with one row per barcode.

**79 of 479 products (16.5%)** have a product name, an inferred brand, an inferred pack size and a Nutri-Score together. A comparison that requires all four fields would leave out 400 products. I kept those records so each analysis can use the fields it actually needs.

[Product dataset](data/processed/uae_products_advanced.csv) · [Quality report](data/processed/quality_report.csv) · [Field definitions](docs/data_dictionary.md) · [Collection notes](docs/method.md)

![Of 479 products, 442 have names, 256 have inferred brands, 212 have inferred sizes, 182 have Nutri-Scores and 79 have all four.](docs/coverage.svg)

## How the scraper works

1. Requests retrieves public HTML from the English-language UAE catalog. Beautiful Soup locates the script containing the product list. Python decodes its JSON without executing JavaScript.
2. Each page is saved with its source URL and UTC collection time. The [10 saved pages](data/raw/english_pages/) contain 500 entries.
3. The scraper keeps the first occurrence of each barcode, removing 21 repeated entries. It extracts product details, scores, nutrient quantities, source links and collection metadata into 22 columns.
4. A separate report measures missing values and explicit unknowns. The default command checks both CSVs against the saved pages without contacting the site.

For example, the listing **Digestive biscuits – McVities – 200 g** yields the name *Digestive biscuits*, inferred brand *McVities* and inferred quantity *200 g*. A listing with only a name and size leaves the brand blank.

## Run in VS Code on Windows

1. Extract the ZIP to a new location. Open the folder that contains this README and `setup.cmd`.
2. With Python 3.13 installed, double-click **setup.cmd**. It creates or reuses one local `.venv`, installs the two dependencies, checks the data and runs the tests. Installing packages requires internet access.
3. Open the same folder in VS Code. Install the recommended Python extensions. Press **Ctrl+Shift+P**, choose **Python: Select Interpreter** and select `.venv\Scripts\python.exe`.
4. Press **F5** with **Verify UAE dataset (offline)** selected. No account, API key or fresh scrape is needed.

Expected output

```text
500 entries | 21 repeats | 479 unique barcodes
Verified both CSVs and all 22 product columns.
```

If VS Code underlines `requests` or `bs4`, check the selected interpreter and reopen the terminal. The commands below run directly through the project environment, so PowerShell activation is optional.

```powershell
.\.venv\Scripts\python.exe scraper.py
.\.venv\Scripts\python.exe scraper.py --rebuild
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

<details>
<summary>Manual setup for macOS or Linux</summary>

Use Python 3.10 or later. The project was tested with Python 3.13.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scraper.py
.venv/bin/python -m unittest discover -s tests -v
```

</details>

## Working with the files

| Path | Purpose |
| --- | --- |
| [scraper.py](scraper.py) | Parses HTML, saves checkpoints and runs the command-line interface |
| [catalog.py](catalog.py) | Extracts fields, deduplicates barcodes and builds the quality report |
| [data/raw/english_pages](data/raw/english_pages/) | Ten original JSON checkpoints, unchanged |
| [data/processed](data/processed/) | Product CSV and field-level quality report |
| [tests](tests/) | Offline tests with a real HTML excerpt and simulated HTTP responses |
| [docs](docs/) | Data dictionary, collection history and field coverage chart |

**Excel users** should import the CSV through **Data → From Text/CSV → Transform Data** and set `barcode` to **Text** before loading. Remove any automatic number conversion for that column. Of the 479 codes, 54 start with zero and one has 26 digits.

The `--rebuild` option writes a fresh copy under `runs/<timestamp>/processed/`. To test collection on one new public page after checking the site's current access rules, run `.\.venv\Scripts\python.exe scraper.py --live 1`. Live runs save their own raw and processed files under `runs/`. Neither mode overwrites the published snapshot.

## Scope and attribution

The original collection stopped when page 11 returned HTTP 401. This snapshot covers the first ten pages on 26 December 2026. It cannot establish market share, store availability, sales or prices. Brand and pack size are estimates from display text. The source includes multilingual names and some non-food entries.

Contains data from [Open Food Facts](https://world.openfoodfacts.org/) contributors, available under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The derived database is shared under the same license. See [data reuse and attribution](DATA_LICENSE.md).
