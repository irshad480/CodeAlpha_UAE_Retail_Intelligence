"""Turn Open Food Facts catalog records into a barcode-level CSV and field audit."""

import csv
import re
from collections.abc import Iterable
from pathlib import Path
from urllib.parse import urljoin

BASE = "https://ae-en.openfoodfacts.org/"
ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw" / "english_pages"
PROCESSED = ROOT / "data" / "processed"
PRODUCTS = "uae_products_advanced.csv"
QUALITY = "quality_report.csv"
NUTRIENTS = {
    "salt_g_100g": "low_salt",
    "fat_g_100g": "low_fat",
    "sugar_g_100g": "low_sugars",
    "saturated_fat_g_100g": "low_saturated_fat",
}
# A unit is required. A bare number could be a size, a count or part of a name.
SIZE = re.compile(
    r"\d\s*(?:kg|mg|g|gm|gr|grams?|ml|cl|l|ltr|lit(?:er|re)s?|oz|lb|مل|"
    r"pcs|p|sticks?|slices?|capsules?|tablets?|lozenges?|gâteaux)\b", re.I
)


def name_parts(display: str) -> tuple[str, str, str]:
    """Separate catalog fields, retaining ordinary hyphens inside product names."""
    parts = [p.strip() for p in re.split(r"\s+[–—]\s*", display)]
    name, *tail = parts
    quantity = ""
    if tail and SIZE.search(tail[-1]):
        quantity = tail.pop().lstrip("–— ").strip()
    brand = tail[0] if tail and any(c.isalpha() for c in tail[0]) else ""
    return name, brand, quantity


def known_title(attribute: dict) -> str:
    return (attribute.get("title") or "").strip() if attribute.get("status") == "known" else ""


def score(attribute: dict, pattern: str) -> str:
    # The generic attribute "grade" can differ from the label on the product.
    match = re.fullmatch(pattern, known_title(attribute), re.I)
    return match[1].upper() if match else ""


def amount(attribute: dict) -> str:
    """Accept only an explicit grams-per-100-grams measurement."""
    if attribute.get("status") != "known":
        return ""
    text = (attribute.get("description_short") or "").strip()
    match = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s*g\s*/\s*100\s*g", text, re.I)
    return match[1].replace(",", ".") if match else ""


def additives(attribute: dict) -> str:
    title = known_title(attribute)
    if title.lower() == "without additives":
        return "0"
    match = re.fullmatch(r"(\d+)\s+additives?", title, re.I)
    return match[1] if match else ""


def flatten(product: dict, page: int, timestamp: str) -> dict[str, str]:
    attrs = {
        attr["id"]: attr
        for group in product.get("attribute_groups") or []
        for attr in group.get("attributes") or []
        if attr.get("id")
    }
    code = str(product.get("code") or "").strip()
    if not re.fullmatch(r"[0-9]+", code):
        raise ValueError(f"Page {page} contains a missing or non-numeric product code")
    display = (product.get("product_display_name") or "").strip()
    name, brand, quantity = name_parts(display)
    nova = attrs.get("nova", {})
    group = re.search(r"nova-group-([1-4])\b", nova.get("icon_url") or "")
    return {
        "barcode": code,
        "product_display_name": display,
        "product_name": name,
        "brand_inferred": brand,
        "package_quantity_inferred": quantity,
        "nutri_score": score(attrs.get("nutriscore", {}), r"Nutri-Score\s+([A-E])"),
        "nova_group": group[1] if group and nova.get("status") == "known" else "",
        "green_score": score(attrs.get("ecoscore", {}), r"Green-Score\s+(A\+|[A-F])"),
        **{column: amount(attrs.get(key, {})) for column, key in NUTRIENTS.items()},
        "additives_count": additives(attrs.get("additives", {})),
        "vegan_status": attrs.get("vegan", {}).get("title") or "",
        "vegetarian_status": attrs.get("vegetarian", {}).get("title") or "",
        "palm_oil_status": attrs.get("palm_oil_free", {}).get("title") or "",
        "product_url": urljoin(BASE, product.get("url") or f"product/{code}"),
        "image_url": product.get("image_front_small_url") or "",
        "catalog_market": "United Arab Emirates",
        "source": "Open Food Facts",
        "source_page": str(page),
        "scraped_at": timestamp,
    }


def build(pages: Iterable[dict]) -> list[dict[str, str]]:
    products = {}
    total = 0
    for number, page in enumerate(pages, 1):
        records = page["products"]
        if not isinstance(records, list) or not records:
            raise ValueError(f"Missing product list on page {number}")
        for product in records:
            row = flatten(product, number, page["scraped_at"])
            products.setdefault(row["barcode"], row)
            total += 1
    if not products:
        raise ValueError("No products were found")
    print(f"{total} entries | {total - len(products)} repeats | {len(products)} unique barcodes")
    return list(products.values())


def audit(rows: list[dict]) -> list[dict]:
    report = []
    total = len(rows)
    for key in rows[0]:
        values = [row[key].strip() for row in rows if row[key].strip()]
        unknown = sum("unknown" in v.lower() for v in values) if key.endswith("_status") else 0
        report.append({
            "column": key,
            "total_records": str(total),
            "non_null": str(len(values)),
            "missing": str(total - len(values)),
            "explicit_unknown": str(unknown),
            "completeness_pct": f"{100 * (len(values) - unknown) / total:.2f}",
        })
    return report


def export(directory: Path, rows: list[dict]) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    for name, records in [(PRODUCTS, rows), (QUALITY, audit(rows))]:
        with (directory / name).open("x", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)


def verify(rows: list[dict], directory: Path = PROCESSED) -> None:
    for name, expected in [(PRODUCTS, rows), (QUALITY, audit(rows))]:
        with (directory / name).open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            if reader.fieldnames != list(expected[0]) or list(reader) != expected:
                raise ValueError(f"{name} differs from the saved pages. Run --rebuild to compare.")
    print(f"Verified both CSVs and all {len(rows[0])} product columns.")
