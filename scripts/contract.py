"""Data contract for the descriptive extract. Ratios in percent, differences in bp."""
from collections import Counter, defaultdict
from math import isfinite
from statistics import median
import hashlib
import json
import re

TE = '2025-12-04'
ST = '2025-08-01'
P = 'institution reference eligible_count median_pct signed_bp'
FIELDS = {
    'TE1': ('institution domicile cet1_pct', 119),
    'TE6': ('institution npl_pct', 107),
    'PEER1': (P, 354), 'PEER6': (P, 318),
    'PATH': ('participant domicile period scenario cet1_pct', 512),
    'DROP': ('participant depletion_bp gap_bp capital_bp trea_bp', 64)
}
SCENARIOS = {(202412, 1), (202412, 11)} | {(y, s) for y in (202512,202612,202712) for s in (2,3)}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def encode(x):
    return json.dumps(x, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()


def manifest(data):
    out = {}
    for k, (columns, n) in FIELDS.items():
        stress = k in ('PATH','DROP')
        out[k] = dict(columns=columns.split(), rows=n,
            exercise='2025 EU-wide stress test' if stress else '2025 EU-wide Transparency Exercise',
            vintage=ST if stress else TE, period='202412-202712' if stress else '202506',
            basis='accounting loans' if k.endswith('6') else 'transitional',
            sha256=hashlib.sha256(encode(data[k])).hexdigest())
    return dict(edition=1, projections=out,
                scenarios={'1':'actual','11':'restated','2':'baseline','3':'adverse'})


def close(x, expected):
    require(abs(x-expected)<1e-8, 'Arithmetic reconciliation error')


def validate(data):
    require(type(data) is dict and list(data)==list(FIELDS), 'Projection set or order')
    for key,(names,n) in FIELDS.items():
        require(type(data[key]) is list and len(data[key])==n, key+' population')
        for r in data[key]:
            require(type(r) is list and len(r)==len(names.split()), key+' schema')
            for label,x in zip(names.split(), r):
                if label in ('institution','participant'):
                    require(type(x) is str and x and x==x.strip() and not re.search(r'[<>\x00-\x1f]',x),'Name')
                elif label=='domicile':
                    require(type(x) is str and re.fullmatch('[A-Z]{2}',x), 'Domicile')
                elif label in ('scenario','period','eligible_count'):
                    require(type(x) is int, label)
                elif label=='reference':
                    require(x in ('ALL','Q4','K15'),label)
                else:
                    require(type(x) in (float,int) and isfinite(x),label)
    levels = {'1':{n:v for n,_,v in data['TE1']},'6':dict(data['TE6'])}
    require(len(levels['1'])==119 and len(levels['6'])==107 and levels['6'].keys()<levels['1'].keys(),'TE keys')
    require(all(0<=x<=100 for x in levels['6'].values()),'NPL domain')
    for s,values in levels.items():
        peers = data['PEER'+s]
        elig = len(values)
        require(Counter(r[1] for r in peers)==dict(ALL=elig,Q4=elig,K15=elig-3),'Peer coverage')
        require(len(set((n,m) for n,m,*_ in peers))==len(peers),'Peer duplicate')
        for n,m,count,mid,gap in peers:
            require(n in values and 8<=count<elig,'Peer target or count')
            close(gap,100*(values[n]-mid))
            if m=='ALL':
                require(count==elig-1,'Target exclusion')
                close(mid,median(x for other,x in values.items() if n!=other))
            else:
                require(count<=(15 if m=='K15' else 29),'Reference size')
    paths = defaultdict(dict)
    homes = {}
    for name,c,y,m,pct in data['PATH']:
        require(homes.setdefault(name,c)==c and (y,m) not in paths[name],'Path key')
        paths[name][y,m]=pct
    require(len(paths)==64 and set(paths)=={r[0] for r in data['DROP']},'ST roster')
    for name,d,g,cap,trea in data['DROP']:
        p=paths[name]
        require(p.keys()==SCENARIOS,'Scenario grid')
        o,b,a=p[202412,11],p[202712,2],p[202712,3]
        close(d,100*(o-a))
        close(g,100*(b-a))
        close(g-d,100*(b-o))
        close(cap+trea,-d)
