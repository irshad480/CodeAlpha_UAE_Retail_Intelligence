# UAE catalog audit · v1.1

## Critical corrections

The original export retains all 479 barcodes and all 22 columns. Reports now separate empty, unknown and inferred values. No independent brand field was supplied. Of 479 rows, 255 contain inferred brands, 223 are blank and one explicitly says “Unknown”. Barcode `0717273508620` had that placeholder, a pack size and a score. Counting only available values changes the three-field count from 136 to 135 and the four-field count from 79 to 78.

| Sample | Products | With a score | Score coverage |
| --- | ---: | ---: | ---: |
| All products | 479 | 182 | 38.0% |
| Name, inferred brand and pack size | 135 | 78 | 57.8% |
| Inferred brand available | 255 | 116 | 45.5% |
| Blank brand | 223 | 65 | 29.1% |

The full sample includes the placeholder record. Rows overlap. Scores appear more frequently among products with inferred brands. This describes differences in available information and cannot explain why scores are missing.

## Recommended checks before analysis

**Category coverage.** The snapshots have no general category field. Green-Score notes sometimes name an excluded category. These hints are selective and cannot stand in for a complete taxonomy.

| Source hint | All 479 | Scored 182 | Four fields 78 |
| --- | ---: | ---: | ---: |
| Waters | 29 | 21 | 5 |
| Sodas | 8 | 4 | 3 |
| Energy drinks | 2 | 2 | 1 |
| Fresh fruits | 1 | 1 | 1 |
| No label | 439 | 154 | 68 |

Water hints account for 6.1% of the catalog and 11.5% of scored rows. Because 439 rows lack hints, actual category differences remain unresolved. Page order also matters. The first page contributed 33 scored products out of 50, compared with 6 out of 50 on page 9. Avoid projecting nutrition results to the full market.

**Brand and unit checks.** Keep the title alongside the inference. For example, “Pepsi – Cola – 400” yields “Cola” as a candidate brand and no unit. Validate such candidates before ranking brands. Of 212 pack descriptions, 187 convert to a single metric amount and 25 require review. A serving size is not necessarily a pack size. Only 70 of the 78 four-field rows have a single normalized metric amount. Compare mass and volume separately.

**Exceptions.** Of 479 codes, 478 pass the length and check-digit test. Preserve the 26-digit identifier as text for review. Barcode `6281048103104` reports 21 g saturated fat and 3.5 g total fat per 100 g. Exclude that pair from nutrient comparisons until checked against the label. No source values were silently corrected.

## Optional follow-up

For category-level nutrition claims, obtain a dated category mapping keyed by barcode, document unmatched products and rerun the comparison. Keep the original sample fixed. Further collection is unnecessary for demonstrating the scraping workflow.
