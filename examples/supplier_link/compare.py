"""Check the indexed path against literal SQL, including the 500-row cutoff."""
from itertools import combinations
from example import build, search


def compare():
    if not __debug__:
        raise RuntimeError("These checks require assertions")
    db = build(513)
    terms = ("hus", "nag", "sup", "west", "nagaria", "east", "north", "50%", "A_B",
             '"Box"', "南山供", "Café", "parts", "Depot", "Managar", "010", "and")
    count = 0
    for scope in ["east", "west"]:
        for pair in combinations(terms, 2):
            q = " ".join(pair)
            expected = search(db, q, enabled=True, scope=scope, indexed=False)
            for text in [q, " ".join(reversed(pair))]:
                assert search(db,text,enabled=True,scope=scope)==expected, (scope,text,expected)
                count += 1
    assert search(db, "Atlas", enabled=True) == ("refine", [])
    db.execute("UPDATE supplier SET enabled=0 WHERE id=13")
    assert search(db, "Atlas", enabled=True, offset=499) == ("ok", [513])
    db.close()
    print(f"Passed {count} pair comparisons and the 500/501 boundary checks.")


if __name__ == "__main__":
    compare()
