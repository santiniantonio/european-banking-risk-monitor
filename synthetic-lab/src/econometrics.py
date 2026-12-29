"""Cross-section of generated scenarios. No variable selection."""
import math
from statistics import fmean
import numpy as np
from scipy.stats import t


def fit(x, y) -> dict:
    """Full rank OLS, HC3 and exact deletion changes by the hat matrix identity."""
    x,y = np.asarray(x,dtype=float),np.asarray(y,dtype=float)
    n,p = x.shape
    if (y.shape != (n,) or not np.isfinite(x).all() or not np.isfinite(y).all()
        or n <= p+1 or not np.all(x[:,0]==1) or np.linalg.matrix_rank(x)!=p
        or np.linalg.cond(x)>1e9):
        raise ValueError('Invalid or unidentified design')
    q,r = np.linalg.qr(x,mode='reduced')
    weights = np.linalg.solve(r,q.T)
    beta = weights@y
    residual = y-x@beta
    h = (q*q).sum(axis=1)
    rss = residual@residual
    tss = ((y-y.mean())**2).sum()
    if h.max()>=1-1e-10 or min(tss,rss)<1e-18:
        raise ValueError('Degenerate inference')
    delta = weights*(residual/(1-h))
    cov = delta@delta.T
    se = np.sqrt(np.diag(cov))
    if min(se)<1e-12:
        raise ValueError('No estimable uncertainty')
    df = n-p
    critical = t.ppf(.975,df)
    r2 = 1-rss/tss
    loo = beta[:,None]-delta
    coef = [dict(beta=float(b),se=float(s),t=float(b/s),p=float(2*t.sf(abs(b/s),df)),
                 low=float(b-critical*s),high=float(b+critical*s),
                 omit_min=float(min(l)),omit_max=float(max(l)))
            for b,s,l in zip(beta,se,loo,strict=True)]
    return dict(n=n,df=df,rank=p,cond=float(np.linalg.cond(x)),coef=coef,
                r2=float(r2),adjusted=float(1-(1-r2)*(n-1)/df), cov=cov.tolist(),
                leverage=h.tolist(),residual=residual.tolist(),
                cook=((residual**2*h)/(p*(rss/df)*(1-h)**2)).tolist())


def model(banks: dict, outcomes: dict, mismatch: dict) -> dict:
    candidates = [k for k in banks if banks[k]['measures']['NPL']['value'] is not None]
    used = [k for k in candidates if k not in mismatch]
    excluded = [k for k in banks if k not in used]
    x = [[1,math.log(outcomes[k]['opening']),banks[k]['measures']['NPL']['value']] for k in used]
    y = [outcomes[k]['D'] for k in used]
    ols = fit(x,y)
    return dict(**ols,keys=used,excluded=excluded,flow=[len(banks),len(candidates),len(used)],
                doubling=ols['coef'][1]['beta']*math.log(2),includedMean=fmean(y),
                excludedMean=fmean(outcomes[k]['D'] for k in excluded) if excluded else None,
                actualMean=fmean(outcomes[k]['actualD'] for k in used))
