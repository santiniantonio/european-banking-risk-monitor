"""Assemble synthetic evidence without importing the browser layer."""
from pathlib import Path
import base64
import hashlib
from generator import generate, SEED
from indicators import indicators
from data_quality import validate, sql_audit
from peer_benchmarking import benchmarks
from stress_analysis import stress
from econometrics import model
from comparison import experiment
from integrity import encode


def analyse():
    data = generate()
    validate(data)
    checks = sql_audit(data)
    banks, totals = indicators(data['balances'],checks)
    peers = benchmarks(banks)
    paths = stress(data['paths'])
    ols = model(banks,paths,checks['mismatch'])
    ml = experiment(banks)
    return data,dict(label='Synthetic Data — Portfolio Demo / Educational only',
                     version='toy-v1',seed=SEED,banks=banks,checks=checks,
                     totals=totals,peers=peers,paths=paths,ols=ols,ml=ml)


def assemble(root: Path, payload: bytes) -> bytes:
    def read(name):
        return (root/'dashboard'/name).read_text(encoding='utf8')
    def key(data):
        return 'sha256-'+base64.b64encode(hashlib.sha256(data.encode()).digest()).decode()
    script=read('app.js')
    style=read('style.css')
    content=payload.decode().replace('<',r'\u003c')
    tokens={'[[SCRIPT_HASH]]':key(script),'[[STYLE_HASH]]':key(style),
            '[[STYLE]]':style,'[[SCRIPT]]':script,'[[DATA]]':content,
            '[[DATA_HASH]]':hashlib.sha256(content.encode()).hexdigest()}
    html=read('shell.html')
    for k,v in tokens.items():
        if html.count(k)!=1:
            raise ValueError('Template token mismatch')
        html=html.replace(k,v)
    return html.encode()
