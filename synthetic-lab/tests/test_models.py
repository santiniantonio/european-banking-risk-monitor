"""Adversarial checks on artificial records only."""
import unittest
from copy import deepcopy
import numpy as np
from generator import generate
from indicators import indicators
from data_quality import sql_audit
from anomaly_xai import exact, explain, Scorer, evaluate, SupportError
from comparison import splits, overlap


class Models(unittest.TestCase):
    def test_support(self):
        for matrix in (np.ones((17,2)),np.arange(28).reshape(14,2)):
            with self.assertRaises(SupportError):
                Scorer(matrix)

    def test_orientation(self):
        a=np.arange(20,dtype=float)
        x=np.column_stack([a,a+.5])
        m=Scorer(x)
        q=np.array([[3.,4.],[53.,80.]])
        s=m.score(q)
        self.assertAlmostEqual(s[0,0],np.sqrt(12.5))
        self.assertAlmostEqual(s[0,1],np.mean(sorted(np.linalg.norm(x-q[0],axis=1))[:10]))
        self.assertAlmostEqual(m.distances(x[:1],[0])[0],np.sqrt(2)*5.5)
        self.assertEqual(m.forest.n_estimators,200)
        np.testing.assert_allclose(s[:,2],-m.forest.score_samples(q))
        np.testing.assert_allclose(s[:,3],-m.lof.score_samples(q))
        np.testing.assert_allclose(m.fit_factor,-m.lof.negative_outlier_factor_)
        self.assertTrue(s[1,3]>s[0,3])

    def test_jaccard(self):
        self.assertIsNone(overlap({1:1},{2:0},10)['j'])
        a={1:5,2:5,3:1,4:40}
        b={1:3,2:1,3:2,5:50}
        z=overlap(a,b,10)
        self.assertEqual((z['n'],z['left'],z['right'],z['j']),(3,2,1,.5))
        many={k:k for k in range(21)}
        self.assertEqual(overlap(many,many,5)['left'],2)

    def test_games(self):
        game=np.array([2.,4.,3.,6.]).reshape(1,4,1)
        np.testing.assert_allclose(exact(game,2).ravel(),[2.5,1.5])
        def toy(x):
            return (2+2*x[:,0]+x[:,1]+x[:,0]*x[:,1])[:,None]
        v,a=explain(toy,np.ones((1,2)),np.zeros((2,2)))
        np.testing.assert_allclose(v,game)
        v,b=explain(toy,np.ones((1,2)),np.array([[1.,0.]]))
        self.assertNotEqual(abs(a).argmax(),abs(b).argmax())
        v,c=explain(lambda x:(x @ np.array([3,-2,7]))[:,None],np.ones((1,3)),np.zeros((2,3)))
        np.testing.assert_allclose(c.ravel(),[3,-2,7])

    def test_holdout(self):
        data=generate()
        banks,_=indicators(data['balances'],sql_audit(data))
        assignments=list(splits(banks))
        self.assertEqual(len(assignments),15)
        for k in banks:
            self.assertEqual(sum(k in r[3] for r in assignments),3)
        held=assignments[0][3]
        ref={k:b for k,b in banks.items() if k not in held}
        q={k:banks[k] for k in held}
        changed=deepcopy(q)
        k=next(k for k in held if q[k]['measures']['NPL']['value'] is not None)
        changed[k]['size']*=4
        changed[k]['measures']['NPL']['value']+=42
        for mode in ('RAW','Q4'):
            old,meta,_=evaluate(ref,q,mode,3,False)
            new,m2,_=evaluate(ref,changed,mode,3,False)
            self.assertEqual(meta['fingerprint'],m2['fingerprint'])
            self.assertEqual(meta['panels'],m2['panels'])
            self.assertFalse(set(sum(meta['panels'],[]))&set(q))
            self.assertNotEqual(old['M0'][k],new['M0'][k])
            one,_,_=evaluate(ref,{k:q[k]},mode,3,False)
            for m in old:
                self.assertAlmostEqual(old[m][k],one[m][k],9)
                for other in set(old[m])-{k}:
                    self.assertAlmostEqual(old[m][other],new[m][other],9)
        with self.assertRaises(ValueError):
            evaluate(ref,ref,'RAW',2,False)
