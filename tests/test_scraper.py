"""Run with python -m unittest discover -s tests -v. No network is needed."""

import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from catalog import PRODUCTS, amount, audit, build, export, name_parts, verify
from scraper import collect, parse, read_pages

FIXTURE = Path(__file__).parent / "fixtures" / "catalog.html"


def response(body, status=200):
    return Mock(status_code=status, content=body.encode("utf-8"))


class CatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = list(read_pages())
        with redirect_stdout(io.StringIO()):
            cls.rows = build(cls.pages)
        cls.by_code = {r["barcode"]: r for r in cls.rows}

    def test_snapshot(self):
        self.assertEqual([len(p["products"]) for p in self.pages], [50] * 10)
        self.assertEqual(len(self.rows), 479)
        self.assertEqual(len(self.by_code), 479)
        self.assertEqual(len(self.rows[0]), 22)
        self.assertEqual(sum(c.startswith("0") for c in self.by_code), 54)
        self.assertEqual(max(map(len, self.by_code)), 26)
        with redirect_stdout(io.StringIO()):
            verify(self.rows)

    def test_first_barcode_occurrence_wins(self):
        first = {"scraped_at": "one", "products": [{"code": "0001"}]}
        second = {"scraped_at": "two", "products": [{"code": "0001"}]}
        with redirect_stdout(io.StringIO()):
            rows = build([first, second])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["scraped_at"], "one")
        self.assertEqual(rows[0]["barcode"], "0001")

    def test_labels_override_generic_grades_and_icon_caps(self):
        self.assertEqual(self.by_code["6281007120401"]["nutri_score"], "B")
        self.assertEqual(self.by_code["5053827185806"]["green_score"], "D")
        self.assertEqual(self.by_code["4800016551840"]["additives_count"], "25")
        self.assertTrue({"A+", "F"} <= {r["green_score"] for r in self.rows})

    def test_quantity_is_not_a_brand(self):
        self.assertEqual(name_parts("Aqua fresh – 1.5 liter"), ("Aqua fresh", "", "1.5 liter"))
        self.assertEqual(name_parts("Bread – 500"), ("Bread", "", ""))
        self.assertEqual(name_parts("Milk - plain – Farm – 1 l"), ("Milk - plain", "Farm", "1 l"))

    def test_nutrient_units_and_zeros(self):
        def grams(text):
            return amount({"status": "known", "description_short": text})
        self.assertEqual(grams("1,25 g / 100 g"), "1.25")
        self.assertEqual(grams("0 g / 100 g"), "0")
        self.assertEqual(grams("7 g / 100 ml"), "")
        self.assertEqual(grams("low quantity"), "")

    def test_unknown_is_not_complete(self):
        report = {r["column"]: r for r in audit(self.rows)}
        self.assertEqual(report["vegan_status"]["explicit_unknown"], "389")
        self.assertEqual(report["vegan_status"]["completeness_pct"], "18.79")
        self.assertEqual(report["product_name"]["missing"], "37")

    def test_export_is_protected_and_drift_detected(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            export(folder, self.rows)
            with self.assertRaises(FileExistsError):
                export(folder, self.rows)
            (folder / PRODUCTS).write_text("wrong header\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                verify(self.rows, folder)

    def test_parse_real_html_excerpt(self):
        result = parse(FIXTURE.read_text(encoding="utf-8"))
        self.assertEqual([p["code"] for p in result], ["80177173"])
        with self.assertRaises(ValueError):
            parse("<html><p>No catalog</p></html>")

    @patch("scraper.time.sleep")
    @patch("scraper.requests.Session")
    def test_stop_on_401_and_keep_first_page(self, factory, sleep):
        session = factory.return_value.__enter__.return_value
        session.get.side_effect = [
            response("User-agent: *\nAllow: /\nCrawl-delay: 12"),
            response(FIXTURE.read_text(encoding="utf-8")),
            response("Unauthorized", 401),
        ]
        with TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            folder = Path(tmp) / "raw"
            with self.assertRaisesRegex(ValueError, "HTTP 401"):
                collect(folder, 3)
            self.assertEqual(len(list(read_pages(folder, 1))), 1)
            self.assertFalse((folder / "page_002.json").exists())
            self.assertEqual(session.get.call_count, 3)
            sleep.assert_called_with(12)

    @patch("scraper.requests.Session")
    def test_robots_denial_stops_before_html(self, factory):
        session = factory.return_value.__enter__.return_value
        session.get.return_value = response("User-agent: *\nDisallow: /")
        with TemporaryDirectory() as tmp, self.assertRaisesRegex(ValueError, "disallows"):
            collect(Path(tmp) / "raw", 1)
        self.assertEqual(session.get.call_count, 1)


if __name__ == "__main__":
    unittest.main()
