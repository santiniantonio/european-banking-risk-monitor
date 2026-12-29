"""Closed examples and full synthetic reconciliations."""
import unittest
import numpy as np
from generator import generate
from data_quality import sql_audit
from indicators import indicators
from peer_benchmarking import band, benchmarks, compare, cuts, quantile, shortlist
from stress_analysis import decompose, stress
from econometrics import fit, model


class Analytics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        d = generate()
        cls.checks = sql_audit(d)
        cls.banks,cls.totals = indicators(d['balances'],cls.checks)
        cls.paths = stress(d['paths'])

    def test_scopes(self):
        def n(i):
            return self.banks[f'SIM-{i:03}']['measures']['NPL']
        self.assertEqual(n(2)['value'],0)
        self.assertEqual(n(4)['status'],'Missing input')
        self.assertEqual(n(10)['status'],'Outside scope')
        self.assertEqual(n(31)['status'],'Zero denominator')
        self.assertTrue(all(n(i)['value'] is None for i in [4,10,31]))
        self.assertEqual(self.totals['NPL']['n'],91)
        self.assertEqual(n(2)['lineage'],['B-002.npl','B-002.gross'])
        self.assertGreater(self.banks['SIM-001']['measures']['CET1']['value'],50)

    def test_quartiles(self):
        self.assertEqual(quantile([1,4,8,16],.25),3.25)
        b = cuts(dict(enumerate([1,2,2,4,6])))
        self.assertEqual(band(2,b),1)
        self.assertNotIn(1,shortlist(1,2,{1:2,2:2},'Q4',b))

    def test_no_backfill(self):
        pool = {1:9,2:3,3:27,4:28,5:2}
        self.assertEqual(shortlist(1,9,pool,'K15',cuts(pool)),[2,3])
        pool = dict.fromkeys(range(18),10)
        keys = shortlist(0,10,pool,'K15',cuts(pool))
        self.assertEqual(keys,list(range(1,16)))
        v = {i:None if i<=8 else i for i in pool}
        self.assertIsNone(compare(1,keys,v)['gap'])
        v[8]=8
        self.assertEqual(compare(1,keys,v)['n'],8)
        self.assertEqual(compare(1,keys,v)['status'],'Available')
        self.assertNotIn(0,shortlist(0,10,pool,'ALL',[]))

    def test_scales(self):
        q = compare(4,range(8),dict(enumerate([4]*8)))
        self.assertEqual((q['percentile'],q['gap'],q['z']),(50,0,None))
        w = compare(3,range(8),dict(enumerate([2]*5+[4]*3)))
        self.assertEqual(w['scale'],'IQR')
        self.assertAlmostEqual(w['z'],1.349/2)
        a = compare(6,range(8),dict(enumerate([2,2,3,3,5,5,6,6])))
        self.assertAlmostEqual(a['z'],2/(1.4826*1.5))
        self.assertEqual(a['gap'],200)

    def test_inversions(self):
        r = benchmarks(self.banks)
        self.assertTrue(r['inversions']['CET1'])
        self.assertEqual(r['results']['SIM-001']['CET1']['K15']['slots'],0)

    def test_accounts(self):
        with self.assertRaises(ValueError):
            decompose(2,0,3,4,.2)
        example = decompose(10,80,7,100,.16)
        self.assertAlmostEqual(example['capital'],-337.5)
        self.assertAlmostEqual(example['exposure'],-212.5)
        self.assertTrue(any(r['D']<0<r['G'] for r in self.paths.values()))
        for r in self.paths.values():
            self.assertAlmostEqual(r['G'],r['B']+r['D'],8)
            self.assertAlmostEqual(r['capital']+r['exposure'],-r['D'],8)
            self.assertAlmostEqual(r['D']-r['actualD'],100*(r['path'][1]-r['path'][0]),8)

    def test_toy_fit(self):
        # Centred x, residual vector [1,-2,2,-2,1], slope 3.
        u = np.arange(-2,3)
        x = np.column_stack((np.ones(5),u))
        y = 12+3*u+[1,-2,2,-2,1]
        f = fit(x,y)
        np.testing.assert_allclose([r['beta'] for r in f['coef']],[12,3])
        v = (np.array([1,-2,2,-2,1])/(1-.2-u*u/10))**2
        np.testing.assert_allclose(f['cov'],np.diag([v.sum()/25,(v*u*u).sum()/100]),atol=1e-12)
        self.assertAlmostEqual(f['r2'],90/104)
        self.assertAlmostEqual(f['adjusted'],1-14/104*4/3)
        self.assertAlmostEqual(f['coef'][1]['high'],3+3.182446305*float(f['coef'][1]['se']),7)
        with self.assertRaises(ValueError):
            fit(np.ones((5,2)),y)
        with self.assertRaises(ValueError):
            fit(x,12+3*u)

    def test_case_deletion(self):
        est = model(self.banks,self.paths,self.checks['mismatch'])
        self.assertEqual(est['flow'],[100,91,90])
        self.assertEqual(est['df'],87)
        vals = [self.paths[k]['D'] for k in est['keys']]
        self.assertAlmostEqual(sum(est['residual']),0)
        self.assertAlmostEqual(np.mean(vals),est['includedMean'])
        self.assertAlmostEqual(est['doubling'],est['coef'][1]['beta']*np.log(2))
        x = np.array([[1,np.log(self.paths[k]['opening']),self.banks[k]['measures']['NPL']['value']]
                      for k in est['keys']])
        alt = [np.linalg.lstsq(np.delete(x,j,0),np.delete(vals,j),rcond=None)[0] for j in range(len(x))]
        for j,r in enumerate(est['coef']):
            self.assertAlmostEqual(r['omit_min'],min(b[j] for b in alt),7)
            self.assertAlmostEqual(r['omit_max'],max(b[j] for b in alt),7)
