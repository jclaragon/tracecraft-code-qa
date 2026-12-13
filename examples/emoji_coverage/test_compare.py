import io
import struct
import unittest

from compare import SIZES, compare
from coverage_index import entries, inspect


def fixture(codes, version=3, wide=True, short=True):
    # One synthetic bucket. The trailing bytes stand in for unused glyph data.
    width = 4 if wide else 2
    header = struct.pack("<BBHHBB", version, 14, len(codes), 0x25AF, 1, width)
    if version == 3:
        header += bytes([10, int(short)])
    bucket = struct.pack("<BBH", 0, len(codes), 0)
    fields = "<" + ("I" if wide else "H") + ("H" if short and version == 3 else "I")
    return header + bucket + b"".join(struct.pack(fields, c, 0) for c in codes) + b"\x00" * 6


class IndexTests(unittest.TestCase):
    def test_32_bit_codepoint(self):
        self.assertEqual(entries(fixture([0x1F514]))["codes"], [0x1F514])

    def test_wide_offsets(self):
        self.assertTrue(entries(fixture([0x25AF], short=False))["fallback_in_index"])

    def test_v2(self):
        self.assertEqual(entries(fixture([0x260E], 2, False))["codes"], [0x260E])

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            entries(fixture([0x260E, 0x260E]))

    def test_truncation(self):
        with self.assertRaises(ValueError):
            entries(fixture([0x260E])[:15])

    def test_revision(self):
        with self.assertRaises(ValueError):
            inspect(fixture([0x260E]), "0" * 40)

    def test_difference_only(self):
        a = {s: {66} for s in SIZES}
        b = {s: {65, 66} for s in SIZES}
        a[18].add(65)
        stream = io.StringIO()
        compare(a, b, stream)
        self.assertEqual(stream.getvalue().splitlines()[1:], ["U+0041,0,1,0,0,1,1,1,1"])


if __name__ == "__main__":
    unittest.main()
