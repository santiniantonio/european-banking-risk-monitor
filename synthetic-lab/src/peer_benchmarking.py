"""Build the structural reference once, then apply indicator eligibility."""
from bisect import bisect_left
from math import log, isclose
from statistics import median
from indicators import PAIRS


def quantile(values, p: float) -> float:
    v = sorted(values)
    i = p*(len(v)-1)
    j = int(i)
    return v[j] + (i-j)*(v[min(j+1,len(v)-1)]-v[j])


def cuts(exposures: dict) -> list:
    if not exposures or min(exposures.values()) <= 0:
        raise ValueError('Positive structural support required')
    return [quantile(exposures.values(),q) for q in (.25,.5,.75)]


def band(size, bounds):
    return 1+bisect_left(bounds, size)


def scale(v: list[float]) -> tuple:
    m = median(v)
    mad = median(abs(y-m) for y in v)
    if mad:
        return 1.4826*mad, 'MAD'
    spread = quantile(v,.75)-quantile(v,.25)
    return (spread/1.349,'IQR') if spread else (None,'No dispersion')


def shortlist(target: str, size: float, pool: dict, method: str, bounds: list) -> list:
    if size <= 0:
        raise ValueError('Missing structural size')
    candidates = [k for k in sorted(pool) if k != target]
    if method == 'ALL':
        return candidates
    if method == 'Q4':
        return [k for k in candidates if band(pool[k],bounds)==band(size,bounds)]
    if method != 'K15':
        raise ValueError('Unsupported reference')
    # Symmetric multiplier avoids reciprocal log round-off on exact ties.
    mult = {k:max(pool[k],size)/min(pool[k],size) for k in candidates}
    return sorted((k for k in candidates if mult[k] <= 3),key=lambda k:(log(mult[k]),k))[:15]


def compare(x, candidates: list, levels: dict) -> dict:
    ys = [levels[k] for k in candidates if levels[k] is not None]
    out = dict(slots=len(candidates), n=len(ys), gap=None, median=None, percentile=None,
               z=None, scale=None, status='Target unavailable' if x is None else 'Below eight')
    if x is None or len(ys)<8:
        return out
    m = median(ys)
    s,label = scale(ys)
    return dict(out, gap=100*(x-m), median=m, z=(x-m)/s if s else None, scale=label,
                status='Available', percentile=100*(sum(y<x for y in ys)+.5*ys.count(x))/len(ys))


def benchmarks(banks: dict) -> dict:
    sizes = {k:b['size'] for k,b in banks.items()}
    bounds = cuts(sizes)
    panels = {m:{k:b['measures'][m]['value'] for k,b in banks.items()} for m in PAIRS}
    results = {}
    for k,size in sizes.items():
        sets = {method:shortlist(k,size,sizes,method,bounds) for method in ('ALL','Q4','K15')}
        results[k] = {m:{s:compare(v[k],lst,v) for s,lst in sets.items()} for m,v in panels.items()}
        for fits in results[k].values():
            q,l = fits['Q4'],fits['K15']
            if None not in (q['gap'],l['gap']):
                if not isclose(l['gap']-q['gap'],100*(q['median']-l['median']),abs_tol=1e-8):
                    raise ArithmeticError('Inconsistent comparison')
    return dict(cuts=bounds, results=results, inversions={
        m:[k for k,r in results.items() if (r[m]['K15']['gap'] or 0)*(r[m]['Q4']['gap'] or 0)<0]
        for m in PAIRS})
