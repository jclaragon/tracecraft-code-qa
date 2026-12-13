"""Offline backfill recovery test. No credentials, network calls or third-party packages."""
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
import tempfile

from replay import plan


def source(count=1000):
    """Generate synthetic pages, with an overlapping sale at each boundary."""
    records = []
    for i in range(count):
        stamp = datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(minutes=i)
        records.append(dict(id=f"S{i:04}", email=f"demo{i%217}@example.org",
                            product_id=f"SKU-{i%7}", created_at=stamp.isoformat(),
                            price=0 if i % 25 == 0 else 451+i,
                            currency=["usd", "jpy", "mxn"][i%3],
                            seller_id="demo", private_fixture_only="ignore me"))
    pages = {}
    start = 0
    key = None
    while start < count:
        page = dict(success=True, sales=[dict(r) for r in records[start:start+100]])
        pages[key] = page
        start += len(page['sales'])
        if start < count:
            start -= 1
            key = f"next-{start}"
            page['next_page_key'] = key
    return records, pages


def prepare(get_page, seller):
    pages, seen = [], set()
    key = None
    while True:
        if key in seen or len(seen) >= 1000:
            raise ValueError("Repeated cursor or too many pages")
        seen.add(key)
        page = get_page(key)
        if not isinstance(page, dict) or page.get('success') is not True or not isinstance(page.get('sales'), list):
            raise ValueError("Incomplete page")
        if len(page['sales']) > 100 or any(s.get('seller_id') != seller for s in page['sales']):
            raise ValueError("Unexpected seller or page size")
        pages.append(page)
        key = page.get('next_page_key')
        if not key:
            if page.get('next_page_url') or key not in ('', None):
                raise ValueError("Unexpected pagination")
            break
        if not isinstance(key, str) or not key.strip():
            raise ValueError("Invalid page key")
    requests = plan(pages)
    if sum(len(batch['records']) for batch in requests) > 1000:
        raise ValueError("Backfill exceeds agreed limit")
    return requests


def fingerprint(requests):
    return hashlib.sha256(json.dumps(requests, sort_keys=True).encode()).hexdigest()


def read_target(db):
    return {sid: (json.loads(data), note) for sid, data, note in db.execute('SELECT id, data, note FROM sales')}


def deliver(db, requests, checkpoint, interrupt=0):
    """Model an acknowledged batch and an independent local checkpoint."""
    token = fingerprint(requests)
    done = 0
    if checkpoint.exists():
        saved = json.loads(checkpoint.read_text())
        if saved.get('run') != token:
            raise ValueError("Source changed. Reconcile before resuming")
        done = saved['batches']
        if type(done) is not int or not 0 <= done <= len(requests):
            raise ValueError("Unexpected checkpoint")
    for number, request in enumerate(requests[done:], done+1):
        fields = [r['fields'] for r in request['records']]
        if request['performUpsert']['fieldsToMergeOn'] != ['Sale ID'] or not 1 <= len(fields) <= 10:
            raise ValueError("Unexpected batch")
        pairs = [(r['Sale ID'], json.dumps(r, sort_keys=True)) for r in fields]
        with db:
            db.executemany("""INSERT INTO sales (id,data) VALUES (?,?)
                ON CONFLICT(id) DO UPDATE SET data=excluded.data WHERE data<>excluded.data""", pairs)
        if number == interrupt:
            raise TimeoutError("Simulated lost acknowledgement after write")
        for key, data in pairs:
            if db.execute('SELECT data FROM sales WHERE id=?', (key,)).fetchone() != (data,):
                raise RuntimeError("Verification failed")
        pending = checkpoint.with_suffix('.tmp')
        pending.write_text(json.dumps({'run': token, 'batches': number}))
        pending.replace(checkpoint)
    return len(requests)-done


def reconcile(original, db):
    rows = read_target(db)
    if len(rows) != len(original):
        raise RuntimeError("Incorrect row count")
    for s in original:
        expected = {'Sale ID': s['id'], 'Product ID': s['product_id'], 'Buyer email': s['email'],
                    'Sold UTC': s['created_at'], 'USD price cents': s['price'], 'Sale currency': s['currency'].upper()}
        if rows[s['id']][0] != expected:
            raise RuntimeError("Unexpected field or value")
    if rows["S0007"][1] != "Manual note":
        raise RuntimeError("Manual note lost")


def demo(interrupt=43):
    if not 1 <= interrupt <= 100:
        raise ValueError("Expected batch 1 through 100")
    original, pages = source()
    batches = prepare(pages.__getitem__, "demo")
    with tempfile.TemporaryDirectory() as temporary:
        folder = Path(temporary)
        checkpoint = folder/'checkpoint.json'
        database = folder/'target.sqlite'
        db = sqlite3.connect(database)
        try:
            db.execute('CREATE TABLE sales (id TEXT PRIMARY KEY, data TEXT NOT NULL, note TEXT)')
            try:
                deliver(db, batches, checkpoint, interrupt=interrupt)
            except TimeoutError:
                confirmed = json.loads(checkpoint.read_text())['batches'] if checkpoint.exists() else 0
                written = len(read_target(db))
                if (confirmed, written) != (interrupt - 1, interrupt * 10):
                    raise RuntimeError("Unexpected stop")
            else:
                raise RuntimeError("Expected an interruption")
            with db:
                db.execute("UPDATE sales SET note='Manual note' WHERE id='S0007'")
        finally:
            db.close()
        db = sqlite3.connect(database)
        try:
            resumed = deliver(db, batches, checkpoint)
            reconcile(original, db)
            before = db.total_changes
            deliver(db, batches, folder/'repeat.json')
            repeat_changes = db.total_changes - before
            reconcile(original, db)
            before = db.total_changes
            original[7]['email'] = pages[None]['sales'][7]['email'] = 'updated@example.org'
            deliver(db, prepare(pages.__getitem__, "demo"), folder/'correct.json')
            correction_changes = db.total_changes - before
            reconcile(original, db)
            if (repeat_changes, correction_changes, resumed) != (0, 1, 101 - interrupt):
                raise RuntimeError("Unexpected changes")
            return dict(source_pages=len(pages), incoming_rows=sum(len(p['sales']) for p in pages.values()),
                        batches=len(batches), saved_through_batch=confirmed, rows_at_interruption=written,
                        resumed_batches=resumed, unique_sales=len(read_target(db)), replay_changes=repeat_changes,
                        correction_changes=correction_changes, manual_note_preserved=True, fields_checked_per_sale=6)
        finally:
            db.close()


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2))
