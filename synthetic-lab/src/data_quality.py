"""Closed schemas, logical and physical keys, and an independent SQL audit."""
import math
import sqlite3
from generator import SIZE, SEED, CONTEXTS, ZONES

COMMON = set('row key source unit basis year cet trea'.split())
BALANCE = COMMON | set('name zone scope tier1 exposure gross npl'.split())
PATH = COMMON | {'context'}


def require(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def validate(data: dict) -> None:
    """Reject alternate namespaces, periods, aggregates, dimensions or units."""
    require(type(data) is dict and set(data) == {'version','seed','balances','paths'}
            and data['version'] == 'toy-v1' and type(data['seed']) is int
            and data['seed'] == SEED, 'Unexpected ledger')
    physical, logical = set(), set()
    for name, columns in [('balances', BALANCE), ('paths', PATH)]:
        sheet = data[name]
        stock = name == 'balances'
        require(type(sheet) is list and len(sheet) == SIZE * (1 if stock else 8), 'Cardinality')
        for n, r in enumerate(sheet):
            require(type(r) is dict and set(r) == columns, 'Schema')
            i, j = (n+1, 0) if stock else (1 + n//8, n % 8)
            row = f'B-{i:03}' if stock else f'S-{i:03}-{j}'
            sig = (r['source'], r['key'], r['year'], r.get('context'))
            require(r['row'] not in physical and sig not in logical, 'Duplicate key')
            physical.add(r['row'])
            logical.add(sig)
            require(r['key'] == f'SIM-{i:03}' and r['row'] == row and
                    r['source'] == ('TOY-B' if stock else 'TOY-S'), 'Identity or lineage')
            require(r['unit'] == 'MU' and type(r['year']) is int and
                    r['basis'] == ('book' if j == 0 else 'scenario'), 'Unit, date or basis')
            for k in (['cet','trea','tier1','exposure','gross','npl'] if stock else ['cet','trea']):
                v = r[k]
                if v is None and k in ('npl','gross'):
                    continue
                require(type(v) in (float,int) and math.isfinite(v) and v >= 0, 'Amount')
            require(r['trea'] > 0, 'TREA must be positive')
            if stock:
                require(r['name'] == f'Demo Bank {i:03}' and r['zone'] == ZONES[(i-1)%4]
                        and r['year'] == 0 and r['tier1'] >= r['cet']
                        and r['exposure'] > 0, 'Balance sheet')
                if r['scope'] == 'outside':
                    require(r['gross'] is None and r['npl'] is None, 'Outside scope')
                else:
                    require(r['scope'] == 'loans' and r['gross'] is not None
                            and (r['npl'] is None or r['npl'] <= r['gross']), 'Loan scope')
            else:
                require((r['context'],r['year']) == CONTEXTS[j], 'Scenario context')


def sql_audit(data: dict) -> dict:
    """Independent pooled ratios, eligibility and actual discrepancies in memory."""
    validate(data)
    db = sqlite3.connect(':memory:')
    try:
        db.execute('CREATE TABLE book (id TEXT PRIMARY KEY, c REAL,t REAL,k REAL,l REAL,n REAL,b REAL)')
        db.execute('CREATE TABLE path (id TEXT, tag TEXT, yr INTEGER,c REAL,t REAL,PRIMARY KEY(id,tag,yr))')
        db.executemany('INSERT INTO book VALUES (?,?,?,?,?,?,?)',
                       [(r['key'],r['cet'],r['trea'],r['tier1'],r['exposure'],r['npl'],r['gross'])
                        for r in data['balances']])
        db.executemany('INSERT INTO path VALUES (?,?,?,?,?)',
                       [(r['key'],r['context'],r['year'],r['cet'],r['trea']) for r in data['paths']])
        gaps = dict(db.execute("""SELECT b.id,10000*(p.c/p.t-b.c/b.t)
            FROM path p JOIN book b USING(id) WHERE p.tag='actual'
            AND abs(p.c/p.t-b.c/b.t)>1e-10 ORDER BY b.id"""))
        out = {}
        for label, x, y in [('CET1','c','t'),('Leverage','k','l'),('NPL','n','b')]:
            out[label] = db.execute(f"""SELECT count(*), avg(100*{x}/{y}),100*sum({x})/sum({y})
             FROM book WHERE {x} IS NOT NULL AND {y}>0""").fetchone()
        return dict(mismatch=gaps, sql=out)
    finally:
        db.close()
