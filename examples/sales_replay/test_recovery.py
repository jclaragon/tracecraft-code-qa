import json
from pathlib import Path
import tempfile
import unittest
from recovery import demo, source, deliver, prepare, fingerprint


class TestRecovery(unittest.TestCase):
    def test_crash_after_batch_43(self):
        result = demo()
        self.assertEqual(result['unique_sales'], 1000)
        self.assertEqual(result['replay_changes'], 0)
        self.assertEqual(result['correction_changes'], 1)
        self.assertTrue(result['manual_note_preserved'])

    def test_first_and_final_interruption(self):
        for cut in (1, 100):
            result = demo(cut)
            self.assertEqual(result['saved_through_batch'], cut - 1)
            self.assertEqual(result['resumed_batches'], 101 - cut)

    def test_over_budget(self):
        with self.assertRaisesRegex(ValueError, "exceeds"):
            prepare(source(1001)[1].__getitem__, 'demo')

    def test_empty(self):
        self.assertEqual(prepare(lambda key: dict(success=True, sales=[]), 'demo'),[])

    def test_invalid_pages_stop_before_writes(self):
        for mode in ('cycle', 'mixed', 'conflict', 'missing', 'failed'):
            with self.subTest(mode=mode):
                _, pages = source()
                second = pages[pages[None]['next_page_key']]
                if mode == 'cycle':
                    second['next_page_key'] = pages[None]['next_page_key']
                if mode == 'mixed':
                    second['sales'][0]['seller_id'] = 'other'
                if mode == 'conflict':
                    second['sales'][0]['price'] += 1
                if mode == 'missing':
                    second.pop('next_page_key')
                    second['next_page_url'] = '/not-used'
                if mode == 'failed':
                    second['success'] = False
                with self.assertRaises(ValueError):
                    prepare(pages.__getitem__, 'demo')

    def test_source_drift(self):
        _, pages = source()
        first = prepare(pages.__getitem__, 'demo')
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'pos.json'
            path.write_text(json.dumps({'run': fingerprint(first), 'batches': 42}))
            pages[None]['sales'][0]['price'] += 1
            with self.assertRaisesRegex(ValueError, "Source changed"):
                deliver(None, prepare(pages.__getitem__, 'demo'), path)
