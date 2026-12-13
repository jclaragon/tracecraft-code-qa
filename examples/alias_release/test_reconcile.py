import csv
import io
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

import reconcile as r

HERE = Path(__file__).resolve().parent


class ListingTests(unittest.TestCase):
    def setUp(self):
        box = tempfile.TemporaryDirectory()
        self.addCleanup(box.cleanup)
        self.path = Path(box.name)
        self.csv = self.path / 'sales.csv'
        self.original = HERE / 'source.csv'
        self.a = ['1', 'IN', 'shop', 'DEMO000001', '0018']

    def table(self, *rows):
        with self.csv.open('w', encoding='utf-8-sig', newline='') as f:
            csv.writer(f).writerows([r.FIELDS, *rows])
        return self.csv

    def archive(self, *members, filename='module_stocklinks-1.2.3.zip'):
        path = self.path / filename
        with ZipFile(path, 'w') as z:
            for name in members:
                z.writestr(name, 'Test marker only')
        return path

    def test_many_listings_preserve_zeroes(self):
        d = r.read_table(self.original)
        self.assertEqual(sum(x == '0018' for x in d.values()), 3)
        self.assertEqual(len(d), 5)

    def test_order_irrelevant(self):
        data = r.compare(self.original, HERE / 'export.csv')
        self.assertEqual((data['input_products'], data['unchanged'], data['changes']), (3, 5, []))

    def test_counts_can_match_while_mappings_differ(self):
        data = r.compare(self.original, HERE / 'changed.csv')
        self.assertEqual(data['input_rows'], data['output_rows'])
        self.assertEqual([v['status'] for v in data['changes']], ['remapped', 'missing', 'added'])

    def test_quoted_text_and_bom(self):
        data = r.read_table(self.table(['1', 'MX', 'Tienda, sur', 'DEMO000001', 'AÑO-1']))
        self.assertEqual(data[('1', 'MX', 'Tienda, sur', 'DEMO000001')], 'AÑO-1')

    def test_market_separation(self):
        self.assertEqual(len(r.read_table(self.table(self.a, ['1', 'MX', *self.a[2:]]))), 2)

    def test_no_silent_whitespace_changes(self):
        with self.assertRaisesRegex(ValueError, 'spaces'):
            r.read_table(self.table([*self.a[:-1], '0018 ']))

    def test_duplicate(self):
        with self.assertRaisesRegex(ValueError, 'Repeated'):
            r.read_table(self.table(self.a, self.a))

    def test_conflict(self):
        with self.assertRaisesRegex(ValueError, 'Ambiguous'):
            r.read_table(self.table(self.a, [*self.a[:-1], 'ALT']))

    def test_empty_and_malformed(self):
        for rows in ([], [self.a[:-1]], [[*self.a, 'x']], [[*self.a[:3], 'BAD', '001']]):
            with self.assertRaises(ValueError):
                r.read_table(self.table(*rows))

    def test_module_names(self):
        item = 'stocklinks/core/modules/modStockLinks.class.php'
        self.assertEqual(r.check_layout(self.archive(item))['descriptor'], item)

    def test_wrong_root(self):
        with self.assertRaisesRegex(ValueError, 'root'):
            r.check_layout(self.archive('htdocs/custom/stocklinks/core/modules/modStockLinks.class.php'))

    def test_wrong_name(self):
        with self.assertRaisesRegex(ValueError, 'descriptor'):
            r.check_layout(self.archive('stocklinks/core/modules/modOther.class.php'))

    def test_status(self):
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            for name, code in [('export.csv', 0), ('changed.csv', 1), ('missing.csv', 2)]:
                self.assertEqual(r.main([str(self.original), str(HERE / name)]), code)


if __name__ == '__main__':
    unittest.main()
