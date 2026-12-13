"""Compare two listing exports and optionally check an external module's ZIP layout."""
import argparse
import csv
import json
from pathlib import Path
import re
import sys
from zipfile import BadZipFile, ZipFile

FIELDS = ['entity', 'marketplace', 'seller', 'asin', 'product_ref']


def read_table(path):
    mapping = {}
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        rows = csv.reader(f, strict=True)
        if next(rows, []) != FIELDS:
            raise ValueError('Expected columns in order: ' + ','.join(FIELDS))
        for row in rows:
            if not row:
                continue
            if len(row) != len(FIELDS) or any(not value.strip() for value in row):
                raise ValueError(f'Missing or extra field on line {rows.line_num}')
            if any(v != v.strip() for v in row):
                raise ValueError(f'Check leading or trailing spaces on line {rows.line_num}')
            entity, market, seller, asin, product = row
            if not re.fullmatch('[A-Z0-9]{10}', asin, re.ASCII):
                raise ValueError(f'Expected a 10-character uppercase listing ID on line {rows.line_num}')
            key = (entity, market, seller, asin)
            if key in mapping:
                kind = 'Repeated listing' if mapping[key] == product else 'Ambiguous product'
                raise ValueError(f'{kind} on line {rows.line_num}')
            mapping[key] = product
    if not mapping:
        raise ValueError('Empty export cannot prove a match')
    return mapping


def compare(before, after):
    expected, actual = read_table(before), read_table(after)
    changes = []
    for key in sorted(expected.keys() | actual.keys()):
        a, b = expected.get(key), actual.get(key)
        if a == b:
            continue
        state = 'added' if a is None else 'missing' if b is None else 'remapped'
        changes.append(dict(zip(FIELDS[:-1], key), status=state, before=a, after=b))
    return {'input_rows': len(expected), 'output_rows': len(actual),
            'input_products': len({(k[0], ref) for k, ref in expected.items()}),
            'unchanged': sum(actual.get(k) == v for k, v in expected.items()),
            'changes': changes}


def check_layout(archive):
    path = Path(archive)
    found = re.fullmatch(r'module_([a-z][a-z0-9]*)-([0-9]+(?:\.[0-9]+){0,2})\.zip', path.name)
    if not found:
        raise ValueError('Use a single module named module_name-x.y.zip or module_name-x.y.z.zip')
    name, version = found.groups()
    with ZipFile(path) as z:
        entries = [item.filename for item in z.infolist() if not item.is_dir()]
    prefix = name + '/'
    if not entries or any(not e.startswith(prefix) for e in entries):
        raise ValueError(f'Expected the single directory {prefix} at the ZIP root')
    candidates = [e for e in entries
                  if e.startswith(prefix + 'core/modules/mod') and e.endswith('.class.php')
                  and e.count('/') == 3 and e.split('/')[-1][3:-10].lower() == name]
    if len(candidates) != 1:
        raise ValueError(f'Expected one matching descriptor in {prefix}core/modules/')
    return {'module': name, 'version': version, 'descriptor': candidates[0],
            'files': len(entries), 'scope': 'Filename and member names only'}


def main(args=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('before', type=Path)
    cli.add_argument('after', type=Path)
    cli.add_argument('--module-zip', type=Path)
    opts = cli.parse_args(args)
    try:
        result = compare(opts.before, opts.after)
        if opts.module_zip:
            result['layout'] = check_layout(opts.module_zip)
    except (OSError, ValueError, csv.Error, BadZipFile) as e:
        print(str(e), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 1 if result['changes'] else 0


if __name__ == '__main__':
    sys.exit(main())
