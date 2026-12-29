"""Generic, offline boundary tests. All adversarial examples are invented."""
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from data_quality import validate
from generator import generate
from integrity import FILES, encode, inventory, manifest, scan, sha, verify


class Boundary(unittest.TestCase):
    def test_namespace_and_build(self):
        ledger = generate()
        validate(ledger)
        self.assertEqual((ROOT/'synthetic_data/ledger.json').read_bytes(),encode(ledger))
        html = (ROOT/'dashboard/index.html').read_text(encoding='utf8')
        match = re.search(r'data-sum="([0-9a-f]{64})">(.+?)</script>',html,re.S)
        self.assertIsNotNone(match)
        blob = match.group(2).encode()
        self.assertEqual(match.group(1),sha(blob))
        self.assertEqual(blob,(ROOT/'examples/results.json').read_bytes())
        out = json.loads(blob)
        self.assertEqual(set(out['banks']),{row['key'] for row in ledger['balances']})
        for row in ledger['balances']:
            self.assertRegex(row['key'],r'^SIM-[0-9]{3}$')
            self.assertEqual(out['banks'][row['key']]['name'],'Demo Bank '+row['key'][-3:])
        self.assertEqual(set(out['paths']),set(out['banks']))

    def test_closed_catalogue(self):
        verify(ROOT)
        for key in sorted(FILES):
            if key != '.gitignore':
                self.assertIn(Path(key).suffix,{'.md','.py','.txt','.js','.html','.css','.json'})
            text = (ROOT/key).read_text(encoding='utf8')
            self.assertNotIn(chr(0),text)
            scan(text)

    def test_artificial_markers(self):
        invented = ['Z'*18+'00', '7'*20, 'X'+':'+chr(92)+'fabricated',
                    'pass'+'word'+' = '+'example', 'gh'+'p_'+'a'*15,
                    'https'+':'+'//'+'unit', 'host'+'.invalid', 'unit'+'@'+'a'+'.example',
                    '<!-- '+'private'+' -->', 'ex'+'if'+' = camera',
                    'fetch'+'(sample)', 'data'+':text/plain,abc']
        for i, bad in enumerate(invented):
            with self.subTest(n=i), self.assertRaises(ValueError):
                scan('<script>'+json.dumps({'sample':bad})+'</script>')

    def test_closed_world_and_removal(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            for key in FILES:
                f = root/key
                f.parent.mkdir(parents=True,exist_ok=True)
                f.write_bytes(b'fiction')
            (root/'CHECKSUMS.txt').write_bytes(manifest(root))
            verify(root)
            for ending in ('csv','db','duckdb','parquet','pdf','zip','pkl','log','bundle','env','png'):
                x = root/('.extra.'+ending)
                x.write_bytes(b'fiction')
                with self.assertRaises(ValueError):
                    inventory(root)
                x.unlink()
            f = root/'README.md'
            f.write_bytes(b'alteration')
            with self.assertRaises(ValueError):
                verify(root)
            f.unlink()
            with self.assertRaises(ValueError):
                verify(root)
            f.write_bytes(b'fiction')
            verify(root)


if __name__ == '__main__':
    unittest.main()
