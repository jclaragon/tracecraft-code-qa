import unittest
from replay import sample, plan, map_sale, simulate, demo


class TestReplay(unittest.TestCase):
    def setUp(self):
        self.pages = sample()
        self.sale = self.pages[0]['sales'][0]

    def test_two_purchases_one_buyer(self):
        rows = plan(self.pages)[0]['records']
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]['fields']['Buyer email'], rows[1]['fields']['Buyer email'])
        self.assertNotEqual(rows[0]['fields']['Sale ID'], rows[1]['fields']['Sale ID'])

    def test_replay_and_correction(self):
        result = demo()
        self.assertEqual(result['first'], dict(created=3, changed=0, unchanged=0, total=3))
        self.assertEqual(result['replay'], dict(created=0, changed=0, unchanged=3, total=3))
        self.assertEqual(result['correction'], dict(created=0, changed=1, unchanged=2, total=3))
        self.assertTrue(result['note_preserved'])

    def test_zero_price(self):
        self.assertEqual(map_sale(dict(self.sale, price=0))['USD price cents'], 0)

    def test_local_charge_does_not_replace_price(self):
        for currency, total in [('jpy', 1441), ('mxn', 19510)]:
            with self.subTest(currency=currency):
                charge = dict(currency=currency, total_cents=total)
                row = map_sale(dict(self.sale, price=999, currency='usd', buyer_presentment=charge))
                self.assertEqual(row['USD price cents'], 999)
                self.assertEqual(row['Sale currency'], 'USD')
                self.assertNotIn(total, row.values())

    def test_source_currency_is_an_independent_code(self):
        row = map_sale(dict(self.sale, price=0, currency='mxn'))
        self.assertEqual((row['USD price cents'], row['Sale currency']), (0, 'MXN'))

    def test_conflict(self):
        self.pages[1]['sales'][0]['price'] += 1
        with self.assertRaises(ValueError):
            plan(self.pages)

    def test_excluded_fields(self):
        payload = map_sale(dict(self.sale, zip_code='FAKE', license_key='DEMO'))
        self.assertEqual(set(payload), {'Sold UTC','Sale ID','Product ID','Buyer email','USD price cents','Sale currency'})

    def test_integer_amount(self):
        for price in [-2, False, 1.99, None, 2**53]:
            with self.assertRaises(ValueError):
                map_sale(dict(self.sale,price=price))

    def test_bad_records(self):
        for data in [dict(id=''),dict(product_id=' '),dict(email='@'),dict(currency='1AB'),dict(created_at='2026-01-09')]:
            with self.assertRaises(ValueError):
                map_sale(dict(self.sale,**data))

    def test_utc(self):
        self.assertEqual(map_sale(dict(self.sale, created_at='2026-01-01T00:10:00+01:00'))['Sold UTC'],
                         '2025-12-31T23:10:00+00:00')

    def test_pages(self):
        self.assertEqual(plan([dict(success=True, sales=[])]), [])
        with self.assertRaises(ValueError):
            plan(self.pages+[dict(success=False, sales=[])])

    def test_batches(self):
        requests = plan([dict(success=True,sales=[dict(self.sale, id=str(i)) for i in range(21)])])
        self.assertEqual([len(r['records']) for r in requests], [10,10,1])
        self.assertTrue(all(r['performUpsert']=={'fieldsToMergeOn':['Sale ID']} for r in requests))
        self.assertEqual(simulate({},requests)['total'],21)


if __name__ == '__main__':
    unittest.main()
