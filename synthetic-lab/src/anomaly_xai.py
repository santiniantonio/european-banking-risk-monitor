"""Reference-only preprocessing, frozen query scorers and finite donor games."""
from hashlib import sha256
from itertools import permutations
from math import factorial
from statistics import median
import warnings
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor
from indicators import PAIRS
from peer_benchmarking import band, cuts, scale, quantile

MODELS = ('M0','M1','M2','M3')
MAIN, SECOND = 263,809


class SupportError(ValueError):
    """The frozen neighbourhood or density cannot be defined."""


class Transform:
    """The constructor sees only reference records, and never query coordinates."""
    def __init__(self, reference: dict, mode: str, p: int):
        if mode not in ('RAW','Q4') or p not in (2,3):
            raise ValueError('Unknown representation')
        self.names = list(PAIRS)[:p]
        self.mode = mode
        self.bounds = cuts({k:v['size'] for k,v in reference.items()})
        self.rows = {k:b for k,b in sorted(reference.items()) if self.complete(b)}
        self.maps = {g:self.parameters(g) for g in range(1,5)} if mode=='Q4' else {0:self.parameters(0)}

    def group(self, b: dict) -> int:
        return 0 if self.mode == 'RAW' else band(b['size'],self.bounds)

    def complete(self,b: dict) -> bool:
        return all(b['measures'][name]['value'] is not None for name in self.names)

    def parameters(self,g: int,omit=None):
        peers = [v for k,v in self.rows.items() if k != omit and self.group(v)==g]
        if len(peers)<8:
            return None
        stats = []
        for m in self.names:
            ys = [b['measures'][m]['value'] for b in peers]
            sd = quantile(ys,.75)-quantile(ys,.25) if self.mode=='RAW' else scale(ys)[0]
            if not sd:
                return None
            stats.append((median(ys),sd))
        return stats

    def vector(self,b: dict,omit=None):
        g = self.group(b)
        params = self.parameters(g,omit) if self.mode=='Q4' and omit is not None else self.maps[g]
        if not params or not self.complete(b):
            return None
        return [(b['measures'][m]['value']-loc)/s for m,(loc,s) in zip(self.names,params,strict=True)]


class Scorer:
    """Every reported point is a held query. Larger means more unusual within one score."""
    def __init__(self, matrix, seed=MAIN):
        self.x = np.asarray(matrix,dtype=float)
        if self.x.ndim!=2 or len(self.x)<=15 or not np.isfinite(self.x).all():
            raise SupportError('Insufficient financial support')
        if len(np.unique(self.x,axis=0))!=len(self.x):
            raise SupportError('Duplicate profiles. Review density before use.')
        self.forest = IsolationForest(n_estimators=200,random_state=seed,n_jobs=1).fit(self.x)
        self.lof = LocalOutlierFactor(n_neighbors=15,novelty=True,n_jobs=1).fit(self.x)
        self.fit_factor = -self.lof.negative_outlier_factor_

    def distances(self, q, omit=None):
        dist = np.linalg.norm(q[:,None,:]-self.x[None,:,:],axis=2)
        if omit is not None:
            dist[np.arange(len(q)),omit] = np.inf
        return np.mean(np.partition(dist,9,axis=1)[:,:10],axis=1)

    def score(self, z):
        return np.column_stack((np.sqrt(np.mean(z**2,axis=1)),self.distances(z),
                                -self.forest.score_samples(z),-self.lof.score_samples(z)))


def panel_indices(ids: list, slot: int) -> list:
    ordered=sorted(range(len(ids)),key=lambda i:sha256(ids[i].encode()).digest())
    return ordered[5*slot:5*(slot+1)]


def exact(values, p: int) -> np.ndarray:
    """Shape of values is queries by masks by scorers. Sum over every ordering."""
    out=np.zeros((len(values),p,values.shape[2]))
    for order in permutations(range(p)):
        mask=0
        for j in order:
            new=mask | (1 << j)
            out[:,j]+=values[:,new]-values[:,mask]
            mask=new
    return out/factorial(p)


def explain(score, q, donors):
    """All missing coordinates of a hybrid come from the same donor."""
    p=q.shape[1]
    masks=(np.arange(2**p)[:,None] & (1<<np.arange(p)))!=0
    hybrids=np.where(masks[None,:,None,:],q[:,None,None,:],donors[None,None,:,:])
    values=score(hybrids.reshape(-1,p)).reshape(len(q),2**p,len(donors),-1).mean(axis=2)
    phi=exact(values,p)
    raw=score(q)
    if not (np.allclose(values[:,-1],raw,atol=1e-9,rtol=1e-9) and
            np.allclose(values[:,0]+phi.sum(axis=1),raw,atol=1e-9,rtol=1e-9)):
        raise ArithmeticError('Inconsistent finite game')
    return values,phi


def fit_reference(ref: dict,mode: str,p: int):
    t=Transform(ref,mode,p)
    coords={k:t.vector(b,k) for k,b in t.rows.items()}
    keys=[k for k in coords if coords[k] is not None]
    engine=Scorer([coords[k] for k in keys])
    panels=[panel_indices(keys,i) for i in range(2)]
    state=sha256(repr((sorted(ref),t.bounds,t.maps,keys,panels)).encode())
    for arr in [engine.x,engine.fit_factor,engine.lof._lrd]:
        state.update(arr.tobytes())
    for tree in engine.forest.estimators_:
        for arr in [tree.tree_.feature,tree.tree_.threshold,tree.tree_.children_left,tree.tree_.n_node_samples]:
            state.update(arr.tobytes())
    return t,keys,engine,panels,state.hexdigest()


def evaluate(ref: dict, held: dict, mode: str, p: int, detail: bool):
    if set(ref)&set(held):
        raise ValueError('Query target present in reference')
    t,keys,engine,panels,fingerprint=fit_reference(ref,mode,p)
    points={k:t.vector(v) for k,v in sorted(held.items())}
    active=[k for k,v in points.items() if v is not None]
    meta=dict(n=len(keys), eligible=len(active), fingerprint=fingerprint,
              panels=[[keys[i] for i in panel] for panel in panels],
              unavailable=[k for k,v in points.items() if v is None], bounds=t.bounds)
    if not active:
        return {},meta,{}
    q=np.array([points[k] for k in active])
    scores=engine.score(q)
    results={m:dict(zip(active,scores[:,i].tolist())) for i,m in enumerate(MODELS)}
    if mode=='RAW' and p==3:
        challenger=IsolationForest(n_estimators=200,random_state=SECOND,n_jobs=1).fit(engine.x)
        results['seed']=dict(zip(active,(-challenger.score_samples(q)).tolist()))
    games=[explain(engine.score,q,engine.x[panel]) for panel in panels]
    a,b=[phi for _,phi in games]
    def leaders(phi):
        u=np.abs(phi)
        return np.isclose(u,u.max(axis=1,keepdims=True),rtol=0,atol=1e-10)
    swapped=np.any(leaders(a)!=leaders(b),axis=1)
    meta.update(games=int(swapped.size),changes=int(swapped.sum()),
                residual=float(max(np.max(abs(v[:,0]+phi.sum(axis=1)-scores)) for v,phi in games)))
    examples={}
    if detail:
        for i,k in enumerate(active):
            examples[k]=dict(vector=q[i].tolist(),models={
                m:dict(score=results[m][k],panels=[dict(base=float(v[i,0,j]),phi=phi[i,:,j].tolist(),
                    coalitions=v[i,:,j].tolist()) for v,phi in games]) for j,m in enumerate(MODELS)})
    return results,meta,examples
