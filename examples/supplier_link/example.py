"""An offline test of order-independent Link search. Uses synthetic data only."""
import json
import sqlite3
import sys
from statistics import median
from time import perf_counter
from unicodedata import normalize

FIELDS = ("code", "label", "category")
MAX_CANDIDATES = 500
BASE = """SELECT s.id, s.code, s.label, s.category FROM supplier AS s
WHERE s.enabled=1 AND s.scope=?"""
LOOKUP = """SELECT s.id, s.code, s.label, s.category
FROM grams CROSS JOIN supplier AS s ON s.id=grams.rowid
WHERE s.enabled=1 AND s.scope=? AND grams MATCH ? LIMIT ?"""


def fold(text):
    return normalize("NFC", text.casefold())


def build(n=50000):
    if n < 12:
        raise ValueError("Use at least 12 suppliers")
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE supplier (id INTEGER PRIMARY KEY, code TEXT, label TEXT,
                               category TEXT, enabled INT, scope TEXT);
        CREATE VIRTUAL TABLE grams USING fts5(code,label,category, tokenize='trigram case_sensitive 1');
    """)
    examples = [
        ("SUP-001", "Hussain Nagaria", "Equipment", 1, "east"),
        ("SUP-002", "Hussain Traders", "Transport", 1, "east"),
        ("SUP-003", "Nagaria Supplies", "Logistics", 1, "east"),
        ("HUS-004", "West Tools", "Nagpur", 1, "east"),
        ("SUP-005", "Hussain Nagaria", "Closed", 0, "east"),
        ("SUP-006", "Hussain Nagaria", "Other scope", 1, "west"),
        ("SUP-007", "Mahus Managar", "Equipment", 1, "east"),
        ("SUP-008", "Café Aragón", "Retail", 1, "east"),
        ("SUP-009", '50% A_B "Box" OR North', "Retail", 1, "east"),
        ("SUP-010", "New House", "Supplies", 1, "east"),
        ("SUP-011", "North", "Retail", 1, "east"),
        ("SUP-012", "南山供应商", "采购中心", 1, "east"),
    ]
    db.executemany("INSERT INTO supplier VALUES(?,?,?,?,?,?)", (
        (i,) + (examples[i-1] if i <= len(examples) else
                (f"SUP-{i:06}", f"Atlas Parts {i:06}", f"Depot {i%32:02}", 1, "east"))
        for i in range(1, n+1)))
    db.create_function("fold", 1, fold, deterministic=True)
    db.execute("INSERT INTO grams(rowid, code, label, category) "
               "SELECT id,fold(code),fold(label),fold(category) FROM supplier")
    db.commit()
    return db


def terms(text):
    if len(text)>90 or "\x00" in text:
        return ()
    parts = tuple(sorted(set(fold(text).split())))
    if 1 <= len(parts) <= 5 and all(3 <= len(p) <= 32 for p in parts):
        return parts
    return ()


def rank(row, tokens):
    fields = [fold(f) for f in row[1:]]
    if any(not any(t in f for f in fields) for t in tokens):
        return None
    exact = any(tuple(sorted(f.split())) == tokens for f in fields)
    words = [w for field in fields for w in field.split()]
    prefix = all(any(w.startswith(t) for w in words) for t in tokens)
    return (0 if exact else 1 if prefix else 2, fields[1], row[0])


def search(db, text, *, enabled=False, scope="east", offset=0, size=10, indexed=True):
    if not enabled:
        return "delegate", []
    tokens = terms(text)
    if not tokens:
        return "refine", []
    if not 1 <= size <= 20 or offset < 0:
        raise ValueError("Invalid page")
    if indexed:
        match = " AND ".join('"' + t.replace('"', '""') + '"' for t in tokens)
        rows = db.execute(LOOKUP, (scope, match, MAX_CANDIDATES+1))
    else:
        # Independent literal-substring SQL baseline on the same visible rows.
        clause = "(" + " OR ".join(f"instr(fold(s.{f}),?)>0" for f in FIELDS) + ")"
        query = BASE + (" AND " + clause)*len(tokens) + " LIMIT ?"
        args = [scope] + [t for t in tokens for _ in FIELDS] + [MAX_CANDIDATES+1]
        rows = db.execute(query, args)
    matches = [rank(row, tokens) for row in rows]
    if len(matches)>MAX_CANDIDATES:
        return "refine", []
    if None in matches:
        raise ValueError("Index and source have diverged")
    return "ok", [key[2] for key in sorted(matches)[offset:offset+size]]


def check(db):
    cases = [
        ("Hus Nag", [1,4,7]), ("Nag Hus", [1,4,7]), ("  HUS   nag hus ", [1,4,7]),
        ("hussain nagaria", [1]), ("NAGARIA HUSSAIN", [1]),
        ("Hus Nag Equ", [1,7]), ("Nag Wes", [4]), ("nag traders", []),
        ("cafe\u0301 arag", [8]), ("50% A_B", [9]), ('"box"', [9]),
        ("采购中 南山供", [12]), ("Hus Sup Tra", [2]), ("OR North", []),
    ]
    for q, expected in cases:
        result = ("refine" if q=="OR North" else "ok", expected)
        for indexed in (True, False):
            assert search(db,q,enabled=True,indexed=indexed) == result, q
    assert search(db,"Hus Nag") == ("delegate",[])
    assert search(db,"Nag Hus",enabled=True,scope="west") == ("ok",[6])
    assert search(db,"Hus Nag",enabled=True,offset=1,size=1) == ("ok",[4])
    assert search(db,"North",enabled=True) == ("ok",[11,9])
    for q in ("", "Hus Na", "Hus Nag aaa bbb ccc ddd", "x"*33, "Hus\x00Nag", "Atlas"):
        assert search(db,q,enabled=True)==("refine",[]), q
    assert search(db,"Hus Nag",enabled=True,offset=2,size=1) == ("ok",[7])
    assert search(db,"Hus Nag",enabled=True,offset=3,size=1) == ("ok",[])
    assert search(db,"SUP",enabled=True,scope="north") == ("ok",[])
    assert search(db,"Parts 050000",enabled=True) == ("ok",[50000])
    return len(cases)+14


def run():
    if not __debug__:
        raise RuntimeError("Run without Python optimization to enable the tests.")
    start = perf_counter()
    db = build()
    build_ms = 1000 * (perf_counter()-start)
    count = check(db)
    times = {}
    for indexed, mode in [(True,"trigram"),(False,"literal_scan")]:
        elapsed = []
        for i in range(23):
            q = ("Hus Nag", "Nag Hus")[i%2]
            start = perf_counter()
            assert search(db,q,enabled=True,indexed=indexed) == ("ok",[1,4,7])
            if i >= 2:
                elapsed.append(1000*(perf_counter()-start))
        times[mode] = round(median(elapsed),4)
    print(json.dumps(dict(python=sys.version.split()[0], sqlite=sqlite3.sqlite_version,
        synthetic_suppliers=db.execute("SELECT count(*) FROM supplier").fetchone()[0],
        checks=count,first_page_ids=[1,4,7], sample_count=21, warmups=2,
        median_ms=times,build_and_insert_ms=round(build_ms,2),
        query_plan=[r[-1] for r in db.execute("EXPLAIN QUERY PLAN "+LOOKUP, ("east",'"hus" AND "nag"',501))]),
        indent=2))
    db.close()


if __name__ == "__main__":
    run()
