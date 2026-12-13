"""Check the four monochrome PBF indexes in each of two local source trees."""
import argparse
import csv
import json
import sys
from pathlib import Path

from coverage_index import inspect


SIZES = (14, 18, 24, 28)
PINS = Path(__file__).with_name("sources.json")


def read_side(root, files):
    rows = {}
    for item in files:
        size = item["height"]
        font = inspect((root / item["path"]).read_bytes(), item["sha"])
        if font["height"] != size or font["fallback"] != 0x25AF:
            raise ValueError("Unexpected font metadata")
        rows[size] = set(font["codes"]) - {font["fallback"]}
    if sorted(rows) != list(SIZES):
        raise ValueError("Expected the four nominal font sizes")
    return rows


def compare(left, right, output):
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["unicode", *[f"{side}_{s}" for side in ("pebble_dev", "core") for s in SIZES]])
    all_rows = [side[s] for side in (left, right) for s in SIZES]
    for cp in sorted(set.union(*all_rows)):
        flag = [int(cp in codes) for codes in all_rows]
        if min(flag) != max(flag):
            writer.writerow([f"U+{cp:04X}", *flag])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pebble_dev_root", type=Path)
    parser.add_argument("coredevices_root", type=Path)
    args = parser.parse_args()
    pins = json.loads(PINS.read_text())
    a = read_side(args.pebble_dev_root, pins[0]["files"])
    b = read_side(args.coredevices_root, pins[1]["files"])
    compare(a, b, sys.stdout)


if __name__ == "__main__":
    main()
