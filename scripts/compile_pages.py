"""Build static pages from tracked templates, data and an isolated teaching application."""
import base64
import hashlib
import json
from pathlib import Path
import sys
sys.dont_write_bytecode=True
from contract import encode, validate

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT/'synthetic-lab'
DATA = ROOT/'data/observations.json'
SRC = ROOT/'src'
PUBLIC = 'https://santiniantonio.github.io/european-banking-risk-monitor/'
PAPER = 'research/EBRM_Working_Paper.pdf'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def csp(text):
    return 'sha256-'+base64.b64encode(hashlib.sha256(text.encode()).digest()).decode()


def source(name):
    return (SRC/name).read_text(encoding='utf8')


def template(name, values):
    text=source(name)
    for k,v in values.items():
        marker='[['+k+']]'
        if text.count(marker)!=1:
            raise ValueError('Template token '+k)
        text=text.replace(marker,v)
    return text.encode()


def brand():
    return source('brand.svg').strip()


def header(active):
    prefix='' if active=='home' else '../'
    links=[('home','index.html','Home'),
           ('empirical','empirical/index.html','Empirical<span class="long"> Dashboard</span>'),
           ('synthetic','synthetic/index.html','<span class="long">Synthetic </span>Quant Lab'),
           ('paper',PAPER,'<span class="long">Working </span>Paper')]
    h=f'<header class="site"><div class="sitebar"><a class="ebrm" href="{prefix}index.html" aria-label="EBRM home">{brand()}EBRM</a>'
    h+='<div role="navigation" aria-label="Portfolio" class="portal">'
    for key,path,label in links:
        mark=' aria-current="page"' if key==active else ''
        h+=f'<a href="{prefix}{path}"{mark}>{label}</a>'
    return h+'</div></div>'


def home(data):
    target='BNP Paribas'
    x=next(r[2] for r in data['TE1'] if r[0]==target)
    p={(n,m):(size,v,g) for n,m,size,v,g in data['PEER1']}
    gaps=[(p[n,'Q4'][2],p[n,m][2]) for n,m in p if m=='K15']
    count=sum(a*b<0 for a,b in gaps)
    maxgap=max(abs(p[target,m][2]) for m in ['ALL','Q4','K15'])
    rows=''
    for m in ['ALL','Q4','K15']:
        n,level,gap=p[target,m]
        end=4+92*abs(gap)/maxgap
        rows+=(f'<strong>{m}</strong><span>{n}</span>'
               f'<svg viewBox="0 0 100 20" preserveAspectRatio="none" aria-hidden="true">'
               f'<path d="M4 2V18" stroke="white" stroke-width="1.5"/>'
               f'<path d="M4 10H{end:.4f}" stroke="#79e6d9" stroke-width="5"/></svg>'
               f'<span title="{level:.8f}%">{level:.2f}%</span>'
               f'<span title="{gap:+.2f} bp">{gap:+.0f}</span>')
    css=source('site.css')+source('home.css')
    return template('home.html',dict(ROOT=PUBLIC,URL=PUBLIC,OG=PUBLIC+'assets/preview.png',
        HEADER=header('home')+'</header>',CSS=css,CSS_HASH=csp(css),COUNT=f'{count} of {len(gaps)}',
        PCT=f'{100*count/len(gaps):.1f}%',BNP=f'{x:.2f}',ROWS=rows,
        MOVE=f"{p[target,'K15'][2]-p[target,'Q4'][2]:.2f}"))


def standalone():
    # Independent shell parity check against the laboratory's own replay.
    panel=LAB/'dashboard'
    js=(panel/'app.js').read_text(encoding='utf8')
    css=(panel/'style.css').read_text(encoding='utf8')
    payload=(LAB/'examples/results.json').read_bytes()
    return template('../synthetic-lab/dashboard/shell.html',dict(STYLE_HASH=csp(css),SCRIPT_HASH=csp(js),
                     STYLE=css,SCRIPT=js,DATA=payload.decode(),DATA_HASH=sha(payload)))


def lab_page(raw):
    # The standalone shell contains exactly one replaceable masthead.
    page=raw.decode()
    old=page[page.index('<header>'):page.index('</header>')+9]
    style=page.split('<style>')[1].split('</style>')[0]
    newstyle=style+source('site.css')
    changes=[
        (old,header('synthetic')+'<div class="notice">Synthetic Data — Portfolio Demo / Educational only</div></header>'),
        ('<title>Synthetic Quant Lab','<link rel="icon" type="image/svg+xml" href="../assets/favicon.svg"><title>Synthetic Quant Lab'),
        ("default-src 'none';","default-src 'none'; img-src 'self';"),
        (csp(style),csp(newstyle)),('<style>'+style+'</style>','<style>'+newstyle+'</style>')]
    for old,new in changes:
        if page.count(old)!=1:
            raise ValueError('Lab shell contract')
        page=page.replace(old,new)
    return page.encode()


def products():
    frozen=DATA.read_bytes()
    data=json.loads(frozen)
    validate(data)
    study=(ROOT/'data/study.json').read_bytes()
    css=source('empirical.css')+source('site.css')+source('plots.css')
    js=source('site.js')+source('plots.js')+source('empirical.js')
    app=template('frame.html',dict(JS_HASH=csp(js),CSS_HASH=csp(css),CSS=css,JS=js,
                  DIGEST=sha(frozen),DATA=frozen.decode(),STUDY=study.decode(),
                  STUDY_HASH=sha(study),HEADER=header('empirical')))
    icon='<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -5 52 49"><rect x="-4" y="-5" width="52" height="49" fill="#102540"/>'+brand().split('>',1)[1]
    core=standalone()
    return {'docs/index.html':home(data),'docs/empirical/index.html':app,
            'docs/synthetic/index.html':lab_page(core),'docs/.nojekyll':b'',
            'docs/assets/favicon.svg':icon.encode(),'synthetic-lab/dashboard/index.html':core}


if __name__=='__main__':
    for name,payload in products().items():
        target=ROOT/name
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(payload)
