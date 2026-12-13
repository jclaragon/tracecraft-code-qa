"""Offline sales sync acceptance demo. Never connects to an account."""
from datetime import datetime, timezone
from collections import Counter
from string import ascii_lowercase
import json


def field(row, name):
    value = row.get(name)
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError('Invalid field ' + name)
    return value


def map_sale(sale):
    price = sale.get('price')
    if type(price) is not int or not 0 <= price <= 2**53 - 1:
        raise ValueError('Invalid source price')
    code = field(sale, 'currency').lower()
    if len(code) != 3 or not all(c in ascii_lowercase for c in code):
        raise ValueError('Invalid currency')
    stamp = field(sale, 'created_at')
    date = datetime.fromisoformat(stamp[:-1]+'+00:00' if stamp.endswith('Z') else stamp)
    if date.tzinfo is None:
        raise ValueError('Timezone required')
    email = field(sale, 'email')
    if email.count('@') != 1 or not all(email.split('@')) or any(c.isspace() for c in email):
        raise ValueError('Invalid buyer email')
    return {'Sale ID':field(sale,'id'), 'Product ID':field(sale,'product_id'),
            'Buyer email':email, 'Sold UTC':date.astimezone(timezone.utc).isoformat(),
            'USD price cents':price, 'Sale currency':code.upper()}


def plan(pages):
    """Pages may overlap. Stop on conflicting copies, before planning any writes."""
    rows = {}
    for page in pages:
        if page.get('success') is not True or not isinstance(page.get('sales'), list):
            raise ValueError('Missing or failed sales page')
        for sale in page['sales']:
            mapped = map_sale(sale)
            key = mapped['Sale ID']
            if rows.setdefault(key, mapped) != mapped:
                raise ValueError('Conflicting copies of one sale')
    data = [{'fields': row} for row in rows.values()]
    return [{'performUpsert': {'fieldsToMergeOn':['Sale ID']}, 'records': data[i:i+10]}
            for i in range(0, len(data), 10)]


def simulate(table, requests):
    """Model the merge locally. This does not send a PATCH or model server billing."""
    counts = Counter(created=0, changed=0, unchanged=0)
    for request in requests:
        key, = request['performUpsert']['fieldsToMergeOn']
        for record in request['records']:
            fields = record['fields']
            row_id = fields[key]
            current = table.get(row_id)
            if current is None:
                counts['created'] += 1
                table[row_id] = fields.copy()
            elif any(current.get(k) != v for k,v in fields.items()):
                counts['changed'] += 1
                current.update(fields)
            else:
                counts['unchanged'] += 1
    return dict(counts, total=len(table))


def sample():
    one = dict(id='DEMO-001', email='buyer@example.com', product_id='guide',
               price=1499, currency='usd', created_at='2026-12-11T09:00:00Z')
    two = dict(one, id='DEMO-002', product_id='template', price=700, created_at='2026-12-11T09:15:00Z')
    three = dict(one, id='DEMO-003', email='another@example.org', price=0, created_at='2026-12-11T09:20:00Z')
    return [dict(success=True, sales=[one,two]), dict(success=True, sales=[two.copy(),three])]


def demo():
    fixtures, table = sample(), {}
    requests = plan(fixtures)
    first = simulate(table, requests)
    table['DEMO-001']['Private note'] = 'Keep me'
    repeat = simulate(table, requests)
    fixtures[0]['sales'][0]['email'] = 'updated@example.com'
    change = simulate(table, plan(fixtures))
    return dict(first=first, replay=repeat, correction=change,
                note_preserved=table['DEMO-001']['Private note']=='Keep me')


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2))
