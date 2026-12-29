"""Rebuild the complete offline example and require exact replay of all outputs."""
import sys
sys.dont_write_bytecode = True

from importlib.metadata import version
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from integrity import DERIVED, encode, manifest, verify


def main() -> None:
    verify(ROOT)
    if sys.version_info[:3] != (3,12,10):
        raise SystemExit('Verification requires CPython 3.12.10')
    for line in (ROOT/'requirements.txt').read_text(encoding='utf8').splitlines():
        pkg, pin = line.split('==')
        if version(pkg) != pin:
            raise SystemExit(f'Expected {pkg} {pin}')
    from presentation import analyse, assemble
    from threadpoolctl import threadpool_limits

    with threadpool_limits(limits=1):
        ledger, report = analyse()
        products = {'synthetic_data/ledger.json':encode(ledger),
                    'examples/results.json':encode(report)}
        products['dashboard/index.html'] = assemble(ROOT,products['examples/results.json'])
        if set(products) != DERIVED-{'CHECKSUMS.txt'}:
            raise RuntimeError('Incomplete output set')
        for path, data in products.items():
            if data != (ROOT/path).read_bytes():
                raise RuntimeError('Replay drift at '+path)
        # Re-emit only after all reconstructed outputs agree.
        for path, data in products.items():
            (ROOT/path).write_bytes(data)
        suite = unittest.defaultTestLoader.discover(str(ROOT/'tests'))
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        if not result.wasSuccessful() or result.skipped:
            raise SystemExit('Tests incomplete')
    verify(ROOT)
    (ROOT/'CHECKSUMS.txt').write_bytes(manifest(ROOT))
    verify(ROOT)
    print('Synthetic replay verified. Byte-identical outputs and complete catalogue.')
    print('Paired attribution games',report['ml']['games'],'warnings',len(report['ml']['warnings']))
    print('Withheld',report['ml']['withheld'])


if __name__ == '__main__':
    main()
