# Find a supplier from two fragments

Type **Hus Nag** or **Nag Hus**. Both searches return the same three rows in the same order. The second row is the reason a single phrase match or a separate AND per field misses useful suppliers.

| Rank | Supplier ID | Supplier name | Group | Match |
| --- | --- | --- | --- | --- |
| 1 | SUP-001 | **Hus**sain **Nag**aria | Equipment | Both word starts in one name |
| 2 | **HUS**-004 | West Tools | **Nag**pur | Spans two fields |
| 3 | SUP-007 | Ma**hus** Ma**nag**ar | Equipment | Inside words |

Hussain Traders and Nagaria Supplies each match just one token. Neither appears. A disabled copy and a copy outside the example's selected scope also stay out.

## Try it offline

Use Python 3.9+ with an SQLite build that supports the FTS5 trigram tokenizer. Everything runs in memory using synthetic data and the standard library.

```sh
python3 example.py
python3 compare.py
```

The first run checks **28 cases** on 50,000 suppliers. The second checks **544 combinations** of two fragments, token order and scope against literal SQL, then checks both sides of the 500-row cutoff. To try another input in a Python shell, run the following.

```python
from example import build, search
db = build()
print(search(db, "Nag Hus", enabled=True))          # ('ok', [1, 4, 7])
print(search(db, "Nag Hus", enabled=True, size=1))  # ('ok', [1])
print(search(db, "Atlas", enabled=True))            # ('refine', [])
print(search(db, "Nag Hus"))                       # ('delegate', [])
db.close()
```

## What the test decides

- Keep the current lookup when the option is off. The sample signals this with `delegate`.
- Match all distinct fragments. Each can occur in any one of the three fields. Fold case, normalize Unicode and search for literal text, including % and underscores.
- Rank a whole field match first, then word starts, then interior fragments. Break ties by title and numeric ID. Rank **before** taking a page. For instance, the full query `Hussain Nagaria` selects only row 1.
- Request a narrower query for invalid lengths, more than five distinct tokens or more than 500 matching rows in scope. The demo accepts 3–32 characters per fragment and up to 90 characters per query. The cap bounds the number of rows ranked. Index work can still be high for very common substrings.

[Saved timings and query plan](measurements.json) cover a selective two-token query and a warm, in-memory database. The scan baseline uses a Python normalization function for each field. These numbers apply only to this fixture. They cannot predict Frappe response times.

## How this maps to Frappe

[Issue 35316](https://github.com/frappe/frappe/issues/35316) is about the Link dropdown. The standard path in [v15](https://github.com/frappe/frappe/blob/c159607a478244b706e9a4ca1650cadee19a99c1/frappe/desk/search.py#L184-L194) and [develop](https://github.com/frappe/frappe/blob/064a1bbdbfd0a363835b9451f0eda0741d0668b7/frappe/desk/search.py#L293-L309) builds a whole-text pattern for each searchable field. Sorting a single page after fetching it would miss matches beyond that page.

This is a standalone behavior test. SQLite is a way to check an indexed implementation against a scan. A real integration needs the site's database, current field selection and visibility rules, index updates when records change, and native query plans for common and rare terms. Custom queries and translated labels have separate paths. They need explicit coverage before expanding past ordinary Supplier links.

Built with AI assistance. No live site access or supplier records were used.
