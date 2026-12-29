"""Public controls. Scope is the frozen extract and its two static delivery formats."""
import copy
import json
import statistics as stat
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from compile_pages import DATA, ROOT, products
from contract import encode, manifest, validate
from verify import inventory, screen, verify

D=json.loads(DATA.read_bytes())


class PublicRelease(unittest.TestCase):
    def test_delivery(self):
        verify()
        self.assertEqual(DATA.read_bytes(),encode(D)+b'\n')
        self.assertEqual(manifest(D),json.loads((ROOT/'data/manifest.json').read_bytes()))
        for name,buf in products().items():
            self.assertEqual(buf,(ROOT/name).read_bytes())

    def test_all_rows(self):
        validate(D)
        self.assertEqual(sum(map(len,D.values())),1474)

    def test_observed_levels(self):
        v=[x[2] for x in D['TE1']]
        self.assertAlmostEqual(stat.median(v),18.003427245)
        self.assertAlmostEqual(stat.mean(v),22.704468121)
        self.assertAlmostEqual(stat.mean(sorted(v)[:-1]),19.90823,4)
        self.assertAlmostEqual(stat.median(dict(D['TE6']).values()),2.081816,5)
        self.assertEqual(sum(p==0 for n,p in D['TE6']),1)
        self.assertEqual(dict(D['TE6'])['Kommuninvest - Grupp'],0)
        self.assertEqual(max(D['TE1'],key=lambda x:x[2])[0],'Kommuninvest - Grupp')
        self.assertAlmostEqual(max(v),352.660867,6)
        self.assertNotIn('J.P. Morgan SE',dict(D['TE6']))
        self.assertEqual({k:v['period'] for k,v in manifest(D)['projections'].items() if k.startswith('TE')},
                         {'TE1':'202506','TE6':'202506'})

    def test_common_peers(self):
        for key,bank,expect,n,flips,move in [
          ('PEER1','BNP Paribas',[-555.21,-418.91,-142.95],[118,29,10],16,134.68),
          ('PEER6','DekaBank Deutsche Girozentrale',[17.30,33.25,27.98],[106,26,14],9,20.85)]:
            p={m:{x:(s,v) for x,j,s,_,v in D[key] if j==m} for m in ['ALL','Q4','K15']}
            self.assertEqual([round(x[bank][1],2) for x in p.values()],expect)
            self.assertEqual([x[bank][0] for x in p.values()],n)
            self.assertEqual(p['ALL'].keys()-p['K15'].keys(),
                             {'Kommuninvest - Grupp','MDB Group Limited','Kuntarahoitus Oyj'})
            pairs=[(p['Q4'][x][1],v) for x,(_,v) in p['K15'].items()]
            self.assertEqual(sum(a*b<0 for a,b in pairs),flips)
            self.assertEqual(round(stat.median(abs(a-b) for a,b in pairs),2),move)
            if key=='PEER1':
                self.assertAlmostEqual(p['K15'][bank][1]-p['Q4'][bank][1],275.95558789)
        self.assertAlmostEqual(dict(D['TE6'])['DekaBank Deutsche Girozentrale'],2.231559,6)

    def test_scenarios(self):
        self.assertEqual(sum(x[1]<0 for x in D['DROP']),4)
        self.assertTrue(all(x[2]>0 for x in D['DROP']))
        self.assertEqual([round(stat.median(x[i] for x in D['DROP']),2) for i in [1,2]],[295.98,532.66])
        self.assertAlmostEqual(stat.median(p for n,c,y,m,p in D['PATH'] if (y,m)==(202712,3)),12.96,2)
        er='Erste Group Bank AG'
        p={(y,m):x for n,c,y,m,x in D['PATH'] if n==er}
        self.assertEqual([round(p[t],5) for t in [(202412,1),(202412,11),(202712,2),(202712,3)]],
                         [15.26047,16.06095,18.15520,12.49347])
        self.assertEqual([round(x,2) for x in next(r for r in D['DROP'] if r[0]==er)[1:]],
                         [356.75,566.17,-216.07,-140.68])
        self.assertEqual(round(next(r[1] for r in D['DROP'] if r[0]=='DNB BANK ASA'),2),-11.32)

    def test_reject_mutations(self):
        for change in (lambda d:d.update(extra=[]), lambda d:d['TE6'].pop(),
              lambda d:d['TE1'][0].append('unexpected'), lambda d:d['TE1'].__setitem__(1,d['TE1'][0]),
              lambda d:d['TE6'][0].__setitem__(1,None), lambda d:d['PATH'][0].__setitem__(2,202401),
              lambda d:d['PATH'][0].__setitem__(3,9), lambda d:d['PEER6'][1].__setitem__(2,7),
              lambda d:d['DROP'][0].__setitem__(1,0), lambda d:d['PEER1'][2].__setitem__(4,True)):
            bad=copy.deepcopy(D)
            change(bad)
            with self.assertRaises(ValueError):
                validate(bad)

    def test_closed_boundary(self):
        allowed=inventory(ROOT)
        for bad in [allowed|{'notes.txt'},allowed-{'docs/index.html'}]:
            with self.assertRaises(ValueError):
                verify(bad)
        for s in ('https'+ '://nowhere.invalid', 'x@y'+'.invalid', 'fe'+'tch("x")',
                  'password'+'=example', 'anomaly'+'_score', 'C'+':/Us'+'ers/'+'sample'):
            with self.assertRaises(ValueError):
                screen(s,empirical=True)


if __name__=='__main__':
    unittest.main()
