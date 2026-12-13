# Which emoji sizes have a telephone?

The monochrome font indexes in Pebble-dev contain **U+260E at sizes 18 and 24**. Sizes 14 and 28 omit that code point. All four Core Devices indexes contain it. This matters because [Pebble-dev's classifier](https://github.com/pebble-dev/pebble-firmware/blob/d8fd0b756854ba88bd4fc6040b8a827fe3cd9429/src/fw/applib/fonts/codepoint.c#L23-L35) explicitly lists U+260E as an emoji.

| Code point | Pebble-dev sizes | Core Devices sizes |
| --- | --- | --- |
| U+260E · black telephone | 18, 24 | 14, 18, 24, 28 |
| U+1F514 · bell | None | 14, 18, 24, 28 |
| U+231A · watch | None | 14, 18, 24, 28 |
| U+E437 · private use | 14, 18, 28 | None |

The bell and watch illustrate a separate consideration. The [range check](https://github.com/pebble-dev/pebble-firmware/blob/d8fd0b756854ba88bd4fc6040b8a827fe3cd9429/src/fw/applib/fonts/codepoint.c#L116-L128) includes the bell. The watch is outside those ranges and the explicit list. Check routing as well as font coverage when adding symbols.

## Before replacing a font

Across the four sizes, 68 private-use code points appear in at least one Pebble-dev index and in none of the four Core Devices indexes. Keep them in a regression list until the desired behavior for older messages is known. The index alone cannot tell us whether another font, remapping logic, or a fallback covers an absent entry on a watch.

| Nominal size | Pebble-dev entries | Core Devices entries | Shared | Only Pebble-dev | Only Core Devices |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 14 | 163 | 1,393 | 95 | 68 | 1,298 |
| 18 | 164 | 1,393 | 96 | 68 | 1,297 |
| 24 | 163 | 1,393 | 96 | 67 | 1,297 |
| 28 | 163 | 1,393 | 95 | 68 | 1,298 |

Counts exclude the common U+25AF fallback. Each row counts code points, including any aliases. This checks the source files specified in the [Pebble-dev map](https://github.com/pebble-dev/pebble-firmware/blob/d8fd0b756854ba88bd4fc6040b8a827fe3cd9429/resources/normal/base/resource_map.json#L140-L201) and [Core Devices map](https://github.com/coredevices/PebbleOS/blob/3b8ed309a29a2dc0998d675664b5c77d99b3e901/pebble/resources/normal/base/resource_map.json#L204-L266). It does not measure rendering, color, sequence handling or font style. No watch or emulator was used.

## Reproduce the comparison

Use Python 3.10 or later and local copies of [Pebble-dev at d8fd0b7](https://github.com/pebble-dev/pebble-firmware/tree/d8fd0b756854ba88bd4fc6040b8a827fe3cd9429) and [Core Devices at 3b8ed30](https://github.com/coredevices/PebbleOS/tree/3b8ed309a29a2dc0998d675664b5c77d99b3e901). The eight paths and their Git blob identifiers are in [sources.json](sources.json). From this directory run

```sh
python3 -B -m unittest -v test_compare
python3 -B compare.py /path/to/pebble-firmware /path/to/PebbleOS > differences.csv
```

Expect 1,366 records plus one header row. A 1 means present. A 0 means absent. Code points present in all eight files are omitted. The tool checks each input against its pinned Git blob and cross-checks two ways of reading the index. It runs offline with the standard library. The report contains no bitmap artwork or third-party font files.

Prepared with OpenAI Codex. The [PBF reader in PebbleOS](https://github.com/coredevices/PebbleOS/blob/3b8ed309a29a2dc0998d675664b5c77d99b3e901/pebble/tools/font/pbf_extract.py) documents the file layout used here.
