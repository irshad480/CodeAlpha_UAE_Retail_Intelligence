# Data dictionary

[Back to the project](../README.md) · [Products](../data/processed/uae_products_advanced.csv) · [Quality report](../data/processed/quality_report.csv)

The CSV uses UTF-8 with a byte order mark, comma delimiters and a header row. Each row represents the first appearance of a distinct source barcode in page order. Empty cells represent missing or unparsed values. A numeric zero is a reported measurement or count.

| Column | Type | Meaning |
| --- | --- | --- |
| `barcode` | Text | Original product code. Preserve leading zeros and the entire length. No check digit validation is assumed. |
| `product_display_name` | Text | Full catalog display label, with outer whitespace removed. |
| `product_name` | Text | First segment of the label before a separated en or em dash. |
| `brand_inferred` | Text | First remaining segment with letters after removing a recognized trailing quantity. May include a variant or description. |
| `package_quantity_inferred` | Text | Trailing size or count with a recognized unit. May contain multiple packs. No unit conversion. |
| `nutri_score` | Text | Known displayed Nutri-Score, A through E. |
| `nova_group` | Integer | NOVA processing group 1 through 4 from a known attribute's icon. |
| `green_score` | Text | Known displayed Green-Score, A+ or A through F. |
| `salt_g_100g` | Decimal | Grams of salt per 100 g. |
| `fat_g_100g` | Decimal | Grams of fat per 100 g. |
| `sugar_g_100g` | Decimal | Grams of sugars per 100 g. |
| `saturated_fat_g_100g` | Decimal | Grams of saturated fat per 100 g. |
| `additives_count` | Integer | Count in the attribute title. “Without additives” maps to zero. |
| `vegan_status` | Text | Source assessment, including tentative and unknown labels. |
| `vegetarian_status` | Text | Source assessment, including tentative and unknown labels. |
| `palm_oil_status` | Text | Presence, absence, possible presence or unknown status. |
| `product_url` | URL | Link to the source listing. |
| `image_url` | URL | Small front image link, if available. |
| `catalog_market` | Text | United Arab Emirates, the catalog in which the listing appeared. |
| `source` | Text | Open Food Facts. |
| `source_page` | Integer | First observed page, numbered from 1. |
| `scraped_at` | Timestamp | ISO 8601 UTC capture time of the first observed page. |

## How to read the quality report

Each row describes one column. For every column, `non_null + missing = total_records`. The `explicit_unknown` count is a subset of non-empty status values. Completeness is `100 × (non_null − explicit_unknown) / total_records`, rounded to two decimal places.

For example, all 479 records contain text for vegan status, but 389 say the status is unknown. The remaining 90 include tentative labels, so the 18.79% coverage measures available assessments. It does not measure the percentage of vegan products.

Nutrient fields require explicit grams per 100 g. A qualitative rating alone, a missing quantity or a measurement per 100 ml leaves the cell blank. Product names, brands and pack sizes remain in the original language. Review inferred values before grouping brands or converting sizes.
