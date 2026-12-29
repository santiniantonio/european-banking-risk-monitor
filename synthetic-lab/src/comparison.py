"""Prespecified repeated splits. The counting unit is a paired list comparison."""
from math import ceil
from random import Random
from statistics import median
from itertools import combinations
import warnings
from anomaly_xai import MODELS, evaluate, SupportError
from peer_benchmarking import quantile

BUDGETS = (5,10,15)
DESIGNS = [('RAW',2),('RAW',3),('Q4',2),('Q4',3)]


def overlap(a: dict, b: dict, pct: int) -> dict:
    keys=sorted(set(a)&set(b))
    if not keys:
        return dict(n=0,status='No common observations',j=None)
    rank=ceil(len(keys)*pct/100)
    def select(data):
        cut=sorted((data[k] for k in keys),reverse=True)[rank-1]
        return {k for k in keys if data[k]>=cut}
    x,y=select(a),select(b)
    return dict(n=len(keys),status='Available',left=len(x),right=len(y),
                intersection=len(x&y),union=len(x|y),j=len(x&y)/len(x|y))


def comparisons(observations: dict):
    for mode,p in DESIGNS:
        for m,z in combinations(MODELS,2):
            yield 'Scorer',(mode,p,m),(mode,p,z)
    for m in MODELS:
        for p in (2,3):
            yield 'Reference',('RAW',p,m),('Q4',p,m)
        for mode in ('RAW','Q4'):
            yield 'Feature set',(mode,2,m),(mode,3,m)
    yield 'Forest seed',('RAW',3,'M2'),('RAW',3,'seed')


def splits(keys):
    for repeat,seed in enumerate((871,872,873)):
        order=sorted(keys)
        Random(seed).shuffle(order)
        for fold in range(5):
            yield repeat,seed,fold,sorted(order[fold::5])


def experiment(banks: dict) -> dict:
    audits,examples,pairs=[],{},[]
    for rep,seed,fold,held in splits(banks):
        ref={k:v for k,v in banks.items() if k not in held}
        queries={k:banks[k] for k in held}
        results={}
        entry=dict(seed=seed,repeat=rep+1,fold=fold+1,held=held,fits={})
        for mode,p in DESIGNS:
            tag=f'{mode}-{p}'
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter('always')
                try:
                    scores,meta,details=evaluate(ref,queries,mode,p,rep==0)
                except SupportError as exc:
                    scores,meta,details={},dict(status=str(exc)),{}
            meta['warnings']=[str(w.message) for w in caught]
            entry['fits'][tag]=meta
            if rep==0:
                for k,r in details.items():
                    examples.setdefault(k,{})[tag]=dict(**r,fold=fold+1)
            for m,table in scores.items():
                results[mode,p,m]=table
        audits.append(entry)
        for family,a,b in comparisons(results):
            for pct in BUDGETS:
                stat=overlap(results.get(a,{}),results.get(b,{}),pct)
                pairs.append(dict(family=family,designs=[a,b],rep=rep+1,fold=fold+1,
                                  budget=pct,**stat))
    summary={}
    for pct in BUDGETS:
        out={}
        for family in ('Scorer','Reference','Feature set','Forest seed'):
            group=[r for r in pairs if r['family']==family and r['budget']==pct]
            js=[r['j'] for r in group if r['j'] is not None]
            ns=[r['n'] for r in group if r['j'] is not None]
            out[family]=dict(pairs=len(js),missing=len(group)-len(js),
                             median=median(js),q1=quantile(js,.25),q3=quantile(js,.75),
                             support=[min(ns),max(ns)]) if js else dict(pairs=0,missing=len(group))
        summary[str(pct)]=out
    fits=[m for f in audits for m in f['fits'].values()]
    return dict(folds=audits, examples=examples, comparisons=pairs, summary=summary,
                games=sum(f.get('games',0) for f in fits),changes=sum(f.get('changes',0) for f in fits),
                warnings=[s for f in fits for s in f['warnings']],
                withheld=[f['status'] for f in fits if 'status' in f],
                residual=max((f['residual'] for f in fits if 'residual' in f),default=None))
