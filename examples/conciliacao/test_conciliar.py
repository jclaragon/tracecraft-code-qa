import io
import unittest
from conciliar import ROOT, HEADER, read_csv, reconcile, render


def fixture(path):
    return read_csv(io.StringIO((ROOT / path).read_text(encoding='utf-8')))


def single(**fields):
    row = dict(id='001', data='2026-11-01', entidade='Cliente', montante='10,01', moeda='EUR', referencia='FT-1')
    row.update(fields)
    return read_csv(io.StringIO(';'.join(HEADER) + '\n' + ';'.join(row.values())))[0]


class Checks(unittest.TestCase):
    def setUp(self):
        self.bank = fixture('movimentos.csv')
        self.bills = fixture('faturas.csv')
        self.output = reconcile(self.bank, self.bills)

    def test_all_entries_preserved(self):
        self.assertEqual([m for m, *_ in self.output], self.bank)
        self.assertEqual([r[1] for r in self.output], ['suggest','review','review','review','missing','review','review','suggest'])

    def test_multiple_invoices(self):
        self.assertEqual(self.output[1][2], [(60, 'F02'), (60, 'F03')])

    def test_competing_transactions_both_held(self):
        for _,state,options,_ in self.output[2:4]:
            self.assertEqual((state, options), ('review', [(100,'F04')]))

    def test_cross_currency(self):
        result = reconcile([single()], [single(moeda='USD')])
        self.assertEqual(result[0][1:3], ('review', []))

    def test_window(self):
        for date, state in [('2026-10-01','suggest'),('2026-09-30','review'),('2026-11-02','review')]:
            self.assertEqual(reconcile([single()], [single(data=date)])[0][1], state)

    def test_reference_collisions(self):
        second = single(id='2', montante='11,00')
        self.assertEqual(reconcile([single()], [single(),second])[0][1], 'review')

    def test_partial(self):
        self.assertEqual(reconcile([single()], [single(montante='10,02')])[0][1], 'review')
        self.assertEqual(single()['cents'], 1001)

    def test_unknown_party(self):
        self.assertEqual(reconcile([single()], [single(entidade='Outra')])[0][1], 'missing')

    def test_invalid(self):
        for invalid in [{'data':'2026-02-29'},{'montante':'0,00'},{'montante':'1.23'},{'id':''},{'montante':'-1,23'}]:
            with self.assertRaises(ValueError):
                single(**invalid)

    def test_duplicate_identifiers(self):
        data = (ROOT/'faturas.csv').read_text(encoding='utf-8').replace('F02;', 'f01;')
        with self.assertRaises(ValueError):
            read_csv(io.StringIO(data))

    def test_report(self):
        page = render(self.output)
        self.assertEqual(page.count('<details>'), 1)
        self.assertIn('Sem candidato', page)
        self.assertNotIn('mailto:', page)
        self.assertEqual(page, (ROOT/'amostra.html').read_text(encoding='utf-8'))

    def test_display(self):
        page = render(reconcile([single(entidade='A & <B>')], []))
        self.assertIn('A &amp; &lt;B&gt;', page)
        self.assertNotIn('A & <B>', page)


if __name__ == '__main__':
    unittest.main()
