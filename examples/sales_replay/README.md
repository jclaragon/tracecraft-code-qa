# Can the same sales export run twice?

**Three sales should still be three rows after a rerun.** Two purchases by the same customer are separate sales. A record repeated at the boundary between two pages should appear once.

This is a self-directed, AI-assisted Python demonstration using fictional [Gumroad sales](https://gumroad.com/api) and a local model of [Airtable's merge operation](https://airtable.com/developers/web/api/update-multiple-records). No credentials, packages, live connections or personal data are required.

| Input | Rows created | Rows changed | Rows unchanged | Total rows |
| --- | ---: | ---: | ---: | ---: |
| Two pages with one overlapping sale | 3 | 0 | 0 | 3 |
| Repeat both pages | 0 | 0 | 3 | 3 |
| Correct one email at the source | 0 | 1 | 2 | 3 |

A manually added note survives the correction. The fixture includes two purchases from the same email and one free item. The model counts changes in field values. Actual Airtable writes and usage can differ.

## Reproduce the result

Use Python 3.9 or newer in this folder.

```sh
python3 replay.py
python3 -m unittest -v
```

Compare the first output against [expected.json](expected.json). The ten tests cover overlapping pages, replay, corrections, time zones, missing fields, zero prices, field selection, conflicting copies, failed pages and batch sizes.

## What to check before a real deployment

- Use a single seller and an empty test table. If the target contains data, check for duplicate Sale IDs and resolve conflicts first.
- Map the sales API's sale ID to a text field used for matching. Write only the six mapped fields. Keep source price as an integer and currency separate. Agree on display units for each currency before calculating any totals.
- Process every page in the agreed range. Stop on failed reads or inconsistent copies. Submit at most ten records per batch. Advance the saved position only after confirming each batch.
- Verify a new test sale, run the import again, compare IDs and counts, then check recovery from an interrupted run. Inspect the result in the buyer's own test table.

The included demo starts with two pages in memory and ends with a simulated table. Live authentication, scheduling, retry handling, refunds and server-side validation are outside this sample.
