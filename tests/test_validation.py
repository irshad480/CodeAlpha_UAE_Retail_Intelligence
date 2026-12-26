import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from catalog import build
from scraper import read_pages
from validation import audit, compare, details, gtin, pack


class QualityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = list(read_pages())
        cls.rows = build(cls.pages)
        cls.checks = details(cls.rows, cls.pages)

    def test_provenance_balances(self):
        for row in audit(self.rows):
            self.assertEqual(sum(int(row[k]) for k in
                                 ('source', 'parsed', 'metadata', 'inferred', 'missing', 'explicit_unknown')), 479)
            if row['column'] == 'brand_inferred':
                self.assertEqual([row[k] for k in ('source','inferred','missing','explicit_unknown')],
                                 ['0','255','223','1'])

    def test_placeholder_and_intersections(self):
        row = next(r for r in self.checks if r['barcode'] == '0717273508620')
        self.assertEqual((row['brand_origin'], row['brand_key'], row['all_four']), ('explicit_unknown', '', '0'))
        for k,n in [('has_score',182),('has_name_brand_pack',135),('all_four',78),('occurrences',500)]:
            self.assertEqual(sum(int(r[k]) for r in self.checks), n)

    def test_pack(self):
        self.assertEqual(pack('1,5 L'), ('1500','ml','metric'))
        self.assertEqual(pack('50 cl'), ('500','ml','metric'))
        self.assertEqual(pack('100 mg'), ('0.1','g','metric'))
        for s in ('0 g','12 x 50g','20 slices / 30g per serving','400'):
            self.assertEqual(pack(s)[2], 'review')

    def test_category_and_groups(self):
        data = compare(self.checks)
        for key in {r['dimension'] for r in data}:
            for field,n in [('catalog',479),('scored',182),('all_four',78)]:
                self.assertEqual(sum(int(r[field]) for r in data if r['dimension']==key), n)
        self.assertEqual(next(x['catalog'] for x in data if x['group']=='No category label'), '439')

    def test_quality_flags(self):
        self.assertEqual(gtin('0717273508621'), 'review_check_digit')
        self.assertEqual(gtin('004'), 'nonstandard')
        self.assertEqual([r['barcode'] for r in self.checks if r['nutrition_check']=='review'],
                         ['6281048103104'])

    def test_page_loop(self):
        with TemporaryDirectory() as tmp:
            for i in (1,2):
                page = dict(self.pages[i-1], products=self.pages[0]['products'])
                (Path(tmp)/f'page_{i:03}.json').write_text(json.dumps(page))
            with self.assertRaisesRegex(ValueError, 'Repeated page'):
                list(read_pages(Path(tmp), 2))
