# Did every sale reach the table?

Two exports can each contain three rows while one sale is missing. Download [check.html](check.html) with GitHub's **Download raw file** button and open the saved file in your browser. Compare the broken and clean examples. The page also works offline with two of your own CSV files.

![Sales check with one missing ID and one duplicate in three fictional rows](check-preview.png)

## Compare your own exports

1. Export data for the same shop, period, time zone and sale statuses from both tools. Keep only the Sale ID column in each file. Preserve leading zeros and exact case.
2. Choose the two files and select the ID column in each. Use UTF-8, commas and a header row. Each file can have up to 10,000 data rows, 128 columns and 2 MB. IDs can have up to 150 characters with no surrounding spaces.
3. Select **Compare IDs**. Counts cover all rows. The preview shows up to 100 IDs with exceptions first. A repeated ID missing from the other side belongs to both categories.
4. Investigate flagged sales before editing data. **Clear files** removes the inputs and report. Each demo button also clears your files.

The page reads only the files you select, in local browser memory. It makes no network calls or changes to the exports. It compares ID counts only. Check amounts, currencies, timestamps and email fields separately, and run a new test sale to verify that the live connection works.

## Can the same sales export run twice?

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

Compare the first output against [expected.json](expected.json). The original ten tests cover overlapping pages, replay, corrections, time zones, missing fields, zero prices, field selection, conflicting copies, failed pages and batch sizes.

## What if the connection drops after a write?

Run `python3 recovery.py` for a separate, AI-assisted simulation with **1,000 fictional sales**. The source has 11 pages and 1,010 entries. Adjacent pages share one sale, so the importer plans 100 batches of 10 unique records.

| Stage | Measured result |
| --- | --- |
| Last acknowledged write | Batch 42 |
| Simulated loss of the response to batch 43 | 430 rows already in the local database |
| Reopen the database and resume at batch 43 | 58 batches processed, 1,000 unique rows |
| Replay the entire source | 0 rows changed |
| Correct one buyer email | 1 row changed, manual note preserved |

The test compares all six mapped fields for every sale after recovery, replay and correction. A separate checkpoint holds a fingerprint of the planned data and the last confirmed batch number. The importer stops if the source changes during recovery, a cursor repeats, two records disagree, a page fails, the seller changes or the backfill exceeds 1,000 distinct sales.

The simulation uses temporary SQLite storage with a unique key and a separate column for manual notes. Actual Airtable tables can contain duplicate IDs, so check them before connecting a production import. The figures above measure local data changes. A repeat API request can still count toward [Airtable usage](https://support.airtable.com/articles/7735693959-Managing-API-call-limits-in-Airtable).

To reproduce the interruption test at each of the 100 batch boundaries, run the following in this folder.

```sh
python3 -c "from recovery import demo; print(sum(demo(i)['unique_sales'] == 1000 for i in range(1, 101)))"
```

## Which amount is this?

The six fields include **USD price cents** from the top-level `price` and **Sale currency** from the separate top-level `currency` code. Keep these columns separate when displaying a price. The code alone does not tell you what the buyer paid in local currency.

In the [Gumroad sales API](https://gumroad.com/api), an optional `buyer_presentment` object describes local charges. For example, a synthetic sale with `price = 999` and a JPY `buyer_presentment.total_cents = 1441` has a US$9.99 accounting price and a ¥1,441 buyer charge. This example only writes the accounting price. Neither figure measures net proceeds.

If you used the earlier sample, rename **Source price** to **USD price cents** and **Currency** to **Sale currency** in the test table before comparing the examples. The values have not changed.

## What to check before a real deployment

- Use a single seller and an empty test table. If the target contains data, check for duplicate Sale IDs and resolve conflicts first.
- Map the sales API's sale ID to a text field used for matching. Write only the six mapped fields. Use an integer column for USD cents. Agree on any additional buyer charge fields before calculating totals.
- Process every page in the agreed range. Stop on failed reads or inconsistent copies. Submit at most ten records per batch. Advance the saved position only after confirming each batch.
- Verify a new test sale, run the import again, compare IDs and counts, then check recovery from an interrupted run. Inspect the result in the buyer's own test table.

Both demos run offline. Live authentication, scheduling, network retries, refund reconciliation and server-side validation require a separate integration test.
