"""Rebuild six descriptive tables from local 2025 EBA files. No downloads or estimation."""
from __future__ import annotations
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D, localcontext
import hashlib
import json
from math import log, isfinite
from pathlib import Path
from statistics import median, mean, quantiles
from contract import SCENARIOS, encode, manifest, require, validate

BASE = Path(__file__).resolve().parents[1]
JUNE, DEC = '202506', '202412'
LIMIT = D('0.01')  # basis points, compared to reported percentages before rounding
COMPARE = 1e-8     # percentage points or basis points, absolute
HEADING = ['Country','Desc_country','LEI_Code','Name']


def sha(file):
    with file.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def sources(root, include_counts):
    """Enforce exact editions before parsing any tables."""
    inputs = {}
    for spec in json.loads((BASE/'data/sources.json').read_bytes()):
        if spec['role']=='totals' and not include_counts:
            continue
        file=root/spec['path']
        require(file.is_file() and file.resolve().is_relative_to(root.resolve()),
                'Missing or external file: '+spec['path'])
        require(file.stat().st_size==spec['bytes'] and sha(file)==spec['sha256'],
                'Source edition mismatch: '+spec['path'])
        inputs[file.name]=(file,spec.get('columns'))
    return inputs


def roster(item, transparency):
    from openpyxl import load_workbook
    sheet='List of Institutions' if transparency else 'ListOfBanks'
    book=load_workbook(item[0],read_only=True,data_only=True)
    try:
        values=book[sheet].iter_rows(min_row=2 if transparency else 1,values_only=True)
        heading=HEADING+(['Finrep'] if transparency else [])
        require(list(next(values)[:len(heading)])==heading,'Roster schema')
        out={}
        for row in values:
            country,_,key,name,scope=row[:5]
            if not key and not name:
                continue
            if transparency and country=='OT' and name=='All other banks':
                continue
            require(key and name and country and key not in out,'Roster key')
            if transparency:
                require(scope in ('Yes - IFRS','Yes - NGAAP','No FINREP'),'Reporting scope')
            out[key]=(name.strip(),country.strip(),scope if transparency else None)
        require(len(out)==(119 if transparency else 64),'Incomplete institution list')
        return out
    finally:
        book.close()


def records(item,counts):
    file,columns=item
    with file.open('r',encoding='utf-8-sig',newline='') as stream:
        reader=csv.reader(stream,strict=True)
        require(next(reader)==columns,'CSV schema mismatch')
        pos=columns.index('Amount')
        for row in reader:
            require(len(row)==len(columns),'CSV width')
            if counts is not None:
                counts['records']+=1
                amt=row[pos].strip()
                if not amt:
                    counts['blank']+=1
                elif D(amt)==0:
                    counts['published_zero']+=1
            yield row


def add(bucket,key,text):
    require(key not in bucket,'Duplicate source dimension')
    value=D(text) if text.strip() else None
    require(value is None or value.is_finite(),'Invalid amount')
    bucket[key]=value


def ratio(a,b,check=None):
    if a is None or b is None:
        return None
    require(b>0,'Undefined ratio: non-positive denominator')
    pct=100*a/b
    if check is not None:
        require(abs(pct-check*100)*100<=LIMIT,'Reported ratio mismatch')
    return pct


def eligible(group,loan):
    if group=='No FINREP':
        require(not loan or all(v is None for v in loan.values()),'Out-of-scope loan observation')
        return None
    require(group in ('Yes - IFRS','Yes - NGAAP'),'Unknown loan basis')
    level=ratio(loan.get('2'),loan.get('0'))
    require(level is None or 0<=level<=100,'Loan share outside range')
    return level


def transparency(inputs,people,counts):
    cap,loans=defaultdict(dict),defaultdict(dict)
    for r in records(inputs['tr_oth.csv'],counts):
        k,_,year,item=r[:4]
        if year not in (JUNE,DEC) or item not in ('2520102','2520138','2520140'):
            continue
        if k not in people:
            require(k.lower()=='x'*20,'Unexpected TE aggregate')
            continue
        require(r[5:9]==['0']*4 and r[14]=='Capital','Capital dimensions')
        add(cap[k,year],item,r[9])
    for r in records(inputs['tr_cre.csv'],counts):
        k,_,year,item=r[:4]
        if year not in (JUNE,DEC) or item!='2520603' or r[10] not in ('0','2'):
            continue
        if k not in people:
            require(k.lower()=='x'*20,'Unexpected credit aggregate')
            continue
        require(r[5:10]==['0']*5 and r[11]=='0' and r[13]=='17' and r[15]=='NPE',
                'Credit dimensions or reporting scope')
        add(loans[k,year],r[10],r[12])
    bank={}
    for k,(_,_,scope) in people.items():
        for year in (JUNE,DEC):
            a,b,c=(cap[k,year].get(m) for m in ['2520102','2520138','2520140'])
            require(None not in (a,b,c),'Missing capital input')
            bank[k,year]=(a,b,c,ratio(a,b,c),eligible(scope,loans[k,year]))
    return bank


def references(size):
    """Structural neighbours are selected before checking indicator availability."""
    require(len(size)>1 and all(isfinite(x) and x>0 for x in size.values()),'Invalid size')
    cuts=quantiles(size.values(),n=4,method='inclusive')
    groups={k:bisect_left(cuts,x) for k,x in size.items()}
    for k,v in size.items():
        others=sorted(set(size)-{k})
        yield k,'ALL',others
        yield k,'Q4',[x for x in others if groups[x]==groups[k]]
        near=sorted((abs(log(size[x])-log(v)),x) for x in others)[:15]
        yield k,'K15',[x for d,x in near if size[x]*3>=v and size[x]<=3*v]


def peers(names,levels,groups):
    rows=[]
    for bank,method,others in groups:
        valid=[levels[k] for k in others if k in levels]
        if bank not in levels or len(valid)<8:
            continue
        middle=median(valid)
        rows.append([names[bank][0],method,len(valid),middle,100*(levels[bank]-middle)])
    return sorted(rows)


def stress(inputs,names,counts):
    seen=defaultdict(dict)
    for r in records(inputs['TRA_OTH.csv'],counts):
        _,k,_,year,code,scenario,characteristic,amount=r
        if code not in ('2531006','2531007','2531008'):
            continue
        require(k in names and characteristic=='' and (int(year),int(scenario)) in SCENARIOS,
                'Stress dimension')
        add(seen[k,int(year),int(scenario)],code,amount)
    paths,bridges,actual=[],[],{}
    for k,(name,country,_) in names.items():
        money={}
        for y,s in sorted(SCENARIOS):
            c,t,r=(seen[k,y,s].get(m) for m in ('2531006','2531007','2531008'))
            require(None not in (c,t,r),'Missing scenario or component')
            money[y,s]=(c,t)
            paths.append([name,country,y,s,float(ratio(c,t,r))])
            if s==1:
                actual[k]=r
        c0,t0=money[202412,11]
        c1,t1=money[202712,3]
        cb,tb=money[202712,2]
        a,b,d,e=c0/t0,c1/t0,c0/t1,c1/t1
        capital=5000*((b-a)+(e-d))
        exposure=5000*((d-a)+(e-b))
        bridges.append([name,float(10000*(a-e)),float(10000*(cb/tb-e)),float(capital),float(exposure)])
    return sorted(paths),sorted(bridges),actual


def formal(key):
    return (len(key)==20 and key.isascii() and key.isalnum() and key[-2:].isdecimal()
            and int(''.join(str(int(x,36)) for x in key))%97==1)


def selection(bank,te,st,actual,bridges):
    """December-only published-key restrictions. Nothing identifying leaves this function."""
    common=te.keys() & st.keys()
    diffs={k:10000*(actual[k]-bank[k,DEC][2]) for k in common}
    discrep={k for k,d in diffs.items() if abs(d)>1}
    available={k for k in common if te[k][2]=='Yes - IFRS' and bank[k,DEC][4] is not None}
    comparable=available-discrep
    sample={k for k in comparable if formal(k)}
    levels={n:dep for n,dep,*_ in bridges}
    def avg(keys):
        return mean(levels[st[k][0]] for k in sorted(keys))
    incl,excl=avg(sample),avg(st.keys()-sample)
    cap,trea=[sum(bank[k,JUNE][i] for k in te) for i in (0,1)]
    return dict(flow=[len(x) for x in (st,common,available,comparable,sample)],
                over_one_bp=len(discrep),te_key_flags=sum(not formal(k) for k in te),
                overlap_flags=sum(not formal(k) for k in common),
                pooled_cet1_pct=float(ratio(cap,trea)),
                included_bp=incl,excluded_bp=excl,difference_bp=excl-incl)


def construct(inputs,include_counts=False,observer=None):
    with localcontext() as ctx:
        ctx.prec=50
        counts=Counter() if include_counts else None
        te,st=roster(inputs['TR_Metadata.xlsx'],True),roster(inputs['Metadata_TR.xlsx'],False)
        b=transparency(inputs,te,counts)
        size={k:float(b[k,JUNE][1]) for k in te}
        cet={k:float(b[k,JUNE][3]) for k in te}
        npl={k:float(b[k,JUNE][4]) for k in te if b[k,JUNE][4] is not None}
        groups=list(references(size))
        paths,drops,actual=stress(inputs,st,counts)
        if observer:
            observer(groups,cet,npl)
        data=dict(TE1=sorted([[te[k][0],te[k][1],v] for k,v in cet.items()]),
                  TE6=sorted([[te[k][0],v] for k,v in npl.items()]),
                  PEER1=peers(te,cet,groups),PEER6=peers(te,npl,groups),PATH=paths,DROP=drops)
        validate(data)
        summary=selection(b,te,st,actual,drops)
        if include_counts:
            for filename in ('TRA_CRE_IRB.csv','TRA_CRE_STA.csv'):
                for _ in records(inputs[filename],counts):
                    pass
            summary['cells']=dict(counts)
        return data,summary


def compare(actual,expected):
    require(list(actual)==list(expected),'Projection order or keys')
    report={}
    for k,values in actual.items():
        cols=manifest(actual)['projections'][k]['columns']
        largest=0.0
        for row,ref in zip(values,expected[k],strict=True):
            for field,a,b in zip(cols,row,ref,strict=True):
                if field.endswith(('_pct','_bp')):
                    require(abs(a-b)<=COMPARE and (a>0)==(b>0) and (a<0)==(b<0),'Value or sign drift')
                    largest=max(largest,abs(a-b))
                else:
                    require(a==b and type(a)==type(b),'Key, cohort or type drift')
        report[k]={'rows':len(values),'max_abs_unit_error':largest}
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-root',type=Path,required=True)
    parser.add_argument('--output-dir',type=Path,required=True)
    parser.add_argument('--count-cells',action='store_true',help='Also require both other credit CSVs')
    args=parser.parse_args()
    dest=args.output_dir.resolve()
    require(not dest.exists() and not dest.is_relative_to(BASE) and
            not dest.is_relative_to(args.source_root.resolve()),'Choose a new external directory')
    inputs=sources(args.source_root,args.count_cells)
    data,summary=construct(inputs,args.count_cells)
    result=encode(data)+b'\n'
    # Only the comparator reads the frozen reference. Construction has finished.
    reference=(BASE/'data/observations.json').read_bytes()
    checks=compare(data,json.loads(reference))
    report=dict(comparison=checks,summary=summary,sha256=hashlib.sha256(result).hexdigest(),
                identical_bytes=result==reference)
    dest.mkdir(parents=True,exist_ok=False)
    (dest/'observations.json').write_bytes(result)
    (dest/'reconciliation.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
