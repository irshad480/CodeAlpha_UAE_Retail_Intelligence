"""Coverage diagnostics for a single catalog run, using first-seen records only."""
import re
import unicodedata
from collections import Counter
from decimal import Decimal

INFERRED = {"brand_inferred", "package_quantity_inferred"}
CONTEXT = {"source", "source_page", "catalog_market", "scraped_at"}


def origin(key, value):
    value = value.strip().casefold()
    if not value:
        return "missing"
    if value in {"unknown", "n/a", "not specified"} or (
        key.endswith("_status") and "unknown" in value
    ):
        return "explicit_unknown"
    if key in INFERRED:
        return "inferred"
    if key == "product_name":
        return "parsed"
    return "metadata" if key in CONTEXT else "source"


def audit(rows):
    report = []
    for key in rows[0]:
        counts = Counter(origin(key, r[key]) for r in rows)
        usable = len(rows) - counts["missing"] - counts["explicit_unknown"]
        report.append({
            "column": key, "total_records": str(len(rows)),
            "non_null": str(len(rows) - counts["missing"]),
            **{k: str(counts[k]) for k in ("source", "parsed", "inferred", "metadata",
                                         "missing", "explicit_unknown")},
            "available": str(usable),
            "completeness_pct": f"{100 * usable / len(rows):.2f}",
        })
    return report


def gtin(code):
    if not re.fullmatch(r"[0-9]+", code) or len(code) not in (8, 12, 13, 14):
        return "nonstandard"
    total = sum(int(d) * (1 if i % 2 == 0 else 3) for i, d in enumerate(reversed(code)))
    return "check_digit_ok" if total % 10 == 0 else "review_check_digit"


def pack(text):
    """Normalize unambiguous metric sizes only. Avoid guessing multipack totals."""
    if not text:
        return "", "", "missing"
    match = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s*(mg|g|gm|gr|grams?|kg|ml|مل|cl|l|ltr|litres?|liters?)",
                         text.strip().lower())
    if not match or Decimal(match[1].replace(",", ".")) <= 0:
        return "", "", "review"
    unit = match[2]
    mass = unit in {"mg", "g", "gr", "gm", "gram", "grams", "kg"}
    factor = {"mg": Decimal("0.001"), "kg": 1000, "cl": 10}.get(unit, 1000 if unit.startswith("l") else 1)
    value = Decimal(match[1].replace(",", ".")) * factor
    return format(value.normalize(), "f"), "g" if mass else "ml", "metric"


def category(product):
    for group in product.get("attribute_groups") or []:
        for attr in group.get("attributes") or []:
            if attr.get("id") == "ecoscore":
                note = attr.get("description_short") or ""
                prefix = "Not yet applicable for the category:"
                if note.startswith(prefix):
                    return note[len(prefix):].strip()
    return ""


def details(rows, pages):
    first = {}
    occurrences = Counter()
    for page in pages:
        for product in page["products"]:
            code = str(product["code"]).strip()
            first.setdefault(code, product)
            occurrences[code] += 1
    if list(first) != [r["barcode"] for r in rows]:
        raise ValueError("Barcode order differs from first appearances")
    result = []
    for r in rows:
        code = r["barcode"]
        brand = origin("brand_inferred", r["brand_inferred"])
        key = unicodedata.normalize("NFKC", r["brand_inferred"]).casefold()
        size, unit, status = pack(r["package_quantity_inferred"])
        scored = r["nutri_score"] in set("ABCDE")
        named_pack = bool(r["product_name"] and brand == "inferred" and r["package_quantity_inferred"])
        nutrients = [float(v) for k, v in r.items() if k.endswith("_100g") and v]
        fat, saturated = r["fat_g_100g"], r["saturated_fat_g_100g"]
        issue = any(not 0 <= x <= 100 for x in nutrients) or (
            fat and saturated and float(saturated) > float(fat))
        result.append(dict(
            barcode=code, source_page=r["source_page"], occurrences=str(occurrences[code]),
            gtin_check=gtin(code), name_origin=origin("product_name", r["product_name"]),
            brand_origin=brand, brand_key=" ".join(key.split()) if brand == "inferred" else "",
            pack_origin=origin("package_quantity_inferred", r["package_quantity_inferred"]),
            pack_value=size, pack_unit=unit, pack_check=status,
            nutrition_check="review" if issue else ("no_flag" if nutrients else "no_values"),
            category_hint=category(first[code]), has_score=str(int(scored)),
            has_name_brand_pack=str(int(named_pack)), all_four=str(int(named_pack and scored)),
        ))
    return result


def compare(records):
    result = []
    for key in ("category_hint", "source_page", "brand_origin", "pack_check"):
        groups = sorted({r[key] for r in records}, key=int if key == "source_page" else str)
        totals = [len(records), sum(int(r["has_score"]) for r in records),
                  sum(int(r["all_four"]) for r in records)]
        for label in groups:
            group = [r for r in records if r[key] == label]
            counts = [len(group), sum(int(r["has_score"]) for r in group),
                      sum(int(r["all_four"]) for r in group)]
            row = dict(dimension=key, group=label or "No category label")
            for name, n, total in zip(("catalog", "scored", "all_four"), counts, totals):
                row[name] = str(n)
                row[name + "_share_pct"] = f"{100*n/total:.2f}" if total else ""
            row["score_coverage_pct"] = f"{100*counts[1]/counts[0]:.2f}"
            result.append(row)
    return result
