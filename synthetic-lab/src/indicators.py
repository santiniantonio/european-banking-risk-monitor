"""Indicator units are percentage levels. Status travels with each observation."""
from statistics import median, fmean
from math import isclose

PAIRS = {'CET1': ('cet','trea'), 'Leverage': ('tier1','exposure'), 'NPL': ('npl','gross')}


def measure(row: dict, label: str) -> dict:
    x, y = PAIRS[label]
    value = None
    if label == 'NPL' and row['scope'] == 'outside':
        status = 'Outside scope'
    elif row[x] is None or row[y] is None:
        status = 'Missing input'
    elif row[y] <= 0:
        status = 'Zero denominator'
    else:
        status = 'Observed' if row[x] else 'Reported zero'
        value = 100 * row[x] / row[y]
    return dict(value=value, status=status, numerator=row[x], denominator=row[y],
                lineage=[row['row']+'.'+k for k in (x,y)])


def indicators(rows: list, checks: dict) -> tuple[dict,dict]:
    banks = {r['key']: dict(name=r['name'], zone=r['zone'], size=r['trea'],
              measures={m:measure(r,m) for m in PAIRS}) for r in rows}
    totals = {}
    for m in PAIRS:
        entries = [b['measures'][m] for b in banks.values() if b['measures'][m]['value'] is not None]
        levels = [v['value'] for v in entries]
        pool = 100*sum(v['numerator'] for v in entries)/sum(v['denominator'] for v in entries)
        n, avg, weighted = checks['sql'][m]
        if n != len(levels) or not all(isclose(v,w,abs_tol=1e-10) for v,w in
                                       [(fmean(levels),avg),(pool,weighted)]):
            raise ArithmeticError('SQL and ratio summary disagree')
        totals[m] = dict(n=n, mean=fmean(levels), median=median(levels), pooled=pool)
    return banks, totals
