"""Demonstração local de conferência. Apenas saídas positivas, uma entidade por ficheiro."""
import csv
import datetime as dt
import re
import unicodedata
from collections import defaultdict
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HEADER = 'id data entidade montante moeda referencia'.split()
LABELS = {'suggest': 'Proposta', 'review': 'Rever', 'missing': 'Sem candidato'}


def normal(text):
    return ' '.join(unicodedata.normalize('NFC', text).casefold().split())


def read_csv(stream):
    rows, seen = [], set()
    reader = csv.DictReader(stream, delimiter=';', strict=True)
    if reader.fieldnames != HEADER:
        raise ValueError('Cabeçalho incorreto')
    for number, r in enumerate(reader, 2):
        if None in r or None in r.values():
            raise ValueError(f'Número de campos inválido na linha {number}')
        r = {k: v.strip() for k, v in r.items()}
        if (not r['id'] or normal(r['id']) in seen or not r['entidade']
                or not re.fullmatch('[A-Z]{3}', r['moeda'])
                or not re.fullmatch(r'[0-9]{1,12},[0-9]{2}', r['montante'])
                or not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', r['data'])):
            raise ValueError(f'Campo inválido ou ID repetido na linha {number}')
        seen.add(normal(r['id']))
        r['cents'] = int(r['montante'].replace(',', ''))
        if not r['cents']:
            raise ValueError('O montante deve ser positivo')
        r['day'] = dt.date.fromisoformat(r['data'])
        rows.append(r)
    return rows


def reconcile(bank, bills):
    """Require a unique one-to-one suggestion. Preserve alternatives for review."""
    index, candidates, users = defaultdict(list), defaultdict(list), defaultdict(set)
    refs = defaultdict(set)
    for f in bills:
        vendor = normal(f['entidade'])
        index[vendor, f['moeda']].append(f)
        if f['referencia']:
            refs[vendor, normal(f['referencia'])].add(f['id'])
    for m in bank:
        vendor, ref = normal(m['entidade']), normal(m['referencia'])
        for f in index[vendor, m['moeda']]:
            equal = m['cents'] == f['cents']
            same_ref = bool(ref and ref == normal(f['referencia']))
            days = (m['day'] - f['day']).days
            near = 0 <= days <= 31
            if not (same_ref or (equal and near)):
                continue
            score = 40 * equal + 40 * same_ref + 20 * near
            candidates[m['id']].append((score, f['id']))
            users[f['id']].add(m['id'])
    out = []
    for m in bank:
        options = sorted(candidates[m['id']], key=lambda v: (-v[0], v[1]))
        ref_ids = refs.get((normal(m['entidade']), normal(m['referencia'])), set())
        if len(options) > 1 or len(ref_ids) > 1:
            state, why = 'review', 'Existem várias faturas possíveis.'
        elif not options and ref_ids:
            state, why = 'review', 'Referência conhecida noutra moeda.'
        elif not options:
            state, why = 'missing', 'Confirmar a falta do documento antes de pedir uma cópia.'
        elif len(users[options[0][1]]) > 1:
            state, why = 'review', 'A mesma fatura aparece em vários movimentos.'
        elif options[0][0] < 100:
            state, why = 'review', 'Rever o valor, a referência ou o intervalo de datas.'
        else:
            state, why = 'suggest', 'Montante, referência e datas compatíveis. Aguardar validação.'
        out.append((m, state, options, why))
    return out


def render(items):
    cards = ''.join(f'<button data-filter="{k}" aria-pressed="false"><span>{label}</span>'
                    f'<b>{sum(s == k for _,s,_,_ in items)}</b></button>' for k,label in LABELS.items())
    rows = []
    for m, state, options, why in items:
        shortlist = ' · '.join(f'{escape(i)} ({score})' for score,i in options) or '—'
        id_, name, amount, date, cur, ref = [escape(m[key]) for key in
                                            ['id','entidade','montante','data','moeda','referencia']]
        note = ''
        if state == 'missing':
            note = (f'<details><summary>Ver rascunho</summary>Bom dia, não conseguimos identificar o '
                    f'documento relativo ao pagamento de {amount} {cur} a {name} em {date}. '
                    'Poderia confirmar se já o enviou ou disponibilizar uma cópia pelo canal habitual? '
                    'Muito obrigado.</details>')
        rows.append(f'<tr data-state="{state}"><td>{id_}<small>{date}</small></td>'
                    f'<td><strong>{name}</strong><small>{ref or "Sem referência"}</small></td>'
                    f'<td>{amount} {cur}</td><td>{shortlist}</td><td>'
                    f'<b class="{state}">{LABELS[state]}</b><small>{why}</small>{note}</td></tr>')
    source = (ROOT / 'modelo.html').read_text(encoding='utf-8')
    return source.replace('<!--cards-->', cards).replace('<!--total-->', str(len(items))).replace('<!--rows-->', ''.join(rows))


if __name__ == '__main__':
    with (ROOT / 'movimentos.csv').open(encoding='utf-8-sig', newline='') as m, \
         (ROOT / 'faturas.csv').open(encoding='utf-8-sig', newline='') as f:
        print(render(reconcile(read_csv(m), read_csv(f))), end="")
