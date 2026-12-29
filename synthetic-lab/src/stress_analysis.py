"""Hypothetical scenario endpoints and symmetric accounting decomposition."""
from generator import CONTEXTS


def decompose(c0: float, t0: float, c1: float, t1: float, base: float) -> dict:
    if min(t0,t1) <= 0:
        raise ValueError('Nonpositive exposure')
    d = 10000*(c0/t0-c1/t1)
    g = 10000*(base-c1/t1)
    b = 10000*(base-c0/t0)
    cap = 5000*(c1-c0)*(1/t0+1/t1)
    size = 5000*(c0+c1)*(1/t1-1/t0)
    if abs(g-b-d)>1e-8 or abs(cap+size+d)>1e-8:
        raise ArithmeticError('Scenario identities failed')
    return dict(D=d, G=g, B=b, capital=cap, exposure=size)


def stress(rows: list) -> dict:
    out = {}
    for offset in range(0,len(rows),8):
        path = rows[offset:offset+8]
        if ([(r['context'],r['year']) for r in path] != CONTEXTS
                or len({r['key'] for r in path})!=1 or any(r['trea']<=0 for r in path)):
            raise ValueError('Incompatible path')
        levels = [100*r['cet']/r['trea'] for r in path]
        start,end = path[1],path[-1]
        split = decompose(start['cet'],start['trea'],end['cet'],end['trea'],levels[4]/100)
        out[start['key']] = dict(**split, path=levels, opening=start['trea'],
                                 actualD=100*(levels[0]-levels[7]),
                                 rows=[r['row'] for r in path])
    return out
