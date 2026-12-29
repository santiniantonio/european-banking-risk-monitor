"""A flat, closed file catalogue and public screening rules."""
from pathlib import Path
import hashlib
import re
import json

FILES = set("""README.md
NOTICE.md
.gitignore
requirements.txt
docs/architecture.md
docs/methodology.md
docs/data_dictionary.md
docs/sources.md
docs/limitations.md
docs/model_risk_and_governance.md
src/generator.py
src/data_quality.py
src/indicators.py
src/peer_benchmarking.py
src/stress_analysis.py
src/econometrics.py
src/anomaly_xai.py
src/comparison.py
src/presentation.py
src/integrity.py
scripts/reproduce.py
dashboard/shell.html
dashboard/style.css
dashboard/app.js
tests/test_no_real_data.py
tests/test_foundations.py
tests/test_analytics.py
tests/test_models.py
synthetic_data/ledger.json
examples/results.json
dashboard/index.html
CHECKSUMS.txt""".split())
DERIVED = {'CHECKSUMS.txt','dashboard/index.html','synthetic_data/ledger.json','examples/results.json'}
DENY = [
    r'(?<![A-Z0-9])(?<!\d\.)[A-Z0-9]{18}[0-9]{2}(?![A-Z0-9])',
    r'(?i)(?:[A-Z]:[\\/]|/(?:home|users|root|tmp|var|etc|opt|mnt)/|\\\\\w+\\)',
    r'(?i)\b(?:password|token|secret|api[_-]?key|authorization|access[_-]?key)\b[\s"\x27]*[:=]\s*\S+',
    r'(?i)(?:https?|wss?|ftp|file)://|(?:src|href)\s*=\s*["\x27]//|www\.',
    r'(?i)\b(?:ghp_|sk-|AKIA)[a-z0-9_-]{12,}|BEGIN [^ ]* ?PRIVATE KEY',
    r'(?i)\b[\w.+-]{1,64}@[\w.-]+\.[a-z]{2,}\b|(?i:<!--|/\*|#|//)\s*(?:private|customer|author=|confidential)\b',
    r'(?i)\b(?:file_name|owner_email|author_email|exif|private_path)\s*[:=]',
    r'(?i)\b(?:fetch|WebSocket|XMLHttpRequest|sendBeacon|importScripts|eval)\s*\(',
    r'(?i)\b(?:[a-z0-9-]+\.)+(?:com|org|io|net|invalid|dev|cloud|edu|eu)\b|(?:\d{1,3}\.){3}\d{1,3}:\d+',
    r'(?i)\b(?:data:(?:text|application|image)|srcdoc\s*=|atob\s*\()'
]


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def encode(obj) -> bytes:
    return (json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(',',':'),
                       allow_nan=False)+'\n').encode()


def scan(s: str) -> None:
    # The long JSON payload has no addresses. Skip costly e-mail parsing
    # only when neither its delimiter nor any comment introducer is present.
    for n, rx in enumerate(DENY):
        if n == 5 and not any(mark in s for mark in ('@','<!--','/*','#','//')):
            continue
        if re.search(rx, s):
            raise ValueError(f'Prohibited text pattern {n}')


def inventory(root: Path) -> set[str]:
    permitted = {str(k.as_posix()) for f in FILES for k in Path(f).parents}
    seen = set()
    for p in root.rglob('*'):
        key = p.relative_to(root).as_posix()
        if p.is_symlink() or p.is_junction():
            raise ValueError('Linked entry')
        if key == '.git' or key.startswith('.git/'):
            continue
        if p.is_dir() and key in permitted:
            continue
        if not p.is_file() or key not in FILES or p.stat().st_nlink != 1:
            raise ValueError('Unexpected file or directory')
        seen.add(key)
    return seen


def manifest(root: Path) -> bytes:
    return ''.join(f"{sha((root/p).read_bytes())}  {p}\n"
                   for p in sorted(FILES-{'CHECKSUMS.txt'})).encode()


def verify(root: Path) -> None:
    if inventory(root) != FILES or (root/'CHECKSUMS.txt').read_bytes() != manifest(root):
        raise ValueError('File set or digest mismatch')
