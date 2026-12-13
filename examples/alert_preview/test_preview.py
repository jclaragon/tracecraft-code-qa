import unittest
from pathlib import Path
from preview import preview

sample = Path(__file__).with_name("example.md").read_text(encoding="utf-8")
head = "**Stock below reorder point**"
items = ["Puebla · 3 units", "León · 2 units"]


class PreviewTests(unittest.TestCase):
    def test_flat(self):
        self.assertEqual(preview(sample), {"content": head + "\n\nPuebla · 3 units\n\nLeón · 2 units"})

    def test_two_replies(self):
        self.assertEqual(preview(sample, threads=True), {"content": head, "thread": items})

    def test_windows_lines(self):
        self.assertEqual(preview(sample.replace("\n", "\r\n"), threads=True)["thread"], items)

    def test_single(self):
        self.assertEqual(preview("One", threads=True), {"content": "One"})

    def test_missing_sections(self):
        self.assertEqual(preview(" A\n<!--thread-->\n\n<!--   thread -->\n B \n", threads=True),
                         {"content": "A", "thread": ["B"]})

    def test_inline(self):
        self.assertEqual(preview("A <!-- thread --> B"), {"content": "A <!-- thread --> B"})

    def test_blank(self):
        with self.assertRaises(ValueError):
            preview(" \n<!-- thread -->\n  ")

    def test_limit(self):
        text = "\n<!-- thread -->\n".join(str(i) for i in range(21))
        self.assertEqual(len(preview(text, threads=True)["thread"]), 20)
        with self.assertRaises(ValueError):
            preview(text + "\n<!-- thread -->\n21", threads=True)


if __name__ == "__main__":
    unittest.main()
