"""Small invented examples independent of the empirical observations."""
from collections import Counter
import copy
from decimal import Decimal as D
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import rebuild_empirical as m


class SourceInputs(unittest.TestCase):
    def test_exact_edition(self):
        with tempfile.TemporaryDirectory() as name:
            folder=Path(name)
            with self.assertRaises(ValueError):
                m.sources(folder,False)
            for rec in json.loads((m.BASE/'data/sources.json').read_bytes()):
                file=folder/rec['path']
                file.parent.mkdir(exist_ok=True)
                file.write_bytes(b'wrong')
            with self.assertRaisesRegex(ValueError,'edition'):
                m.sources(folder,True)

    def test_typed_csv(self):
        with tempfile.TemporaryDirectory() as name:
            file=Path(name)/'input.csv'
            spec=(file,['Scope','Amount'])
            file.write_text('Scope,Amount\nx,\ny,0\nz,0.01\n')
            count=Counter()
            self.assertEqual(len(list(m.records(spec,count))),3)
            self.assertEqual(count,dict(records=3,blank=1,published_zero=1))
            for bad in ['wrong,Amount\n','Scope,Amount\nx,0,y']:
                file.write_text(bad)
                with self.assertRaises(ValueError):
                    list(m.records(spec,None))

    def test_duplicate_invalid_and_zero(self):
        v={}
        m.add(v,0,'0')
        m.add(v,1,' ')
        self.assertIsNone(v[1])
        self.assertEqual(v[0],D(0))
        for k,r in [(0,'2'),(2,'NaN'),(3,'Infinity')]:
            with self.assertRaises(ValueError):
                m.add(v,k,r)
        self.assertIsNone(m.eligible('No FINREP',{}))
        self.assertEqual(m.eligible('Yes - IFRS',{'2':D(0),'0':D(5)}),0)
        self.assertIsNone(m.eligible('Yes - NGAAP',{'0':D(2)}))
        for group,loan in [('No FINREP',{'2':D(0)}),('?',{}),('Yes - IFRS',{'0':D(1),'2':D(2)})]:
            with self.assertRaises(ValueError):
                m.eligible(group,loan)

    def test_denominator_and_fraction(self):
        self.assertEqual(m.ratio(D(7),D(20),D('0.35')),35)
        for v in [0,-5]:
            with self.assertRaises(ValueError):
                m.ratio(D(0),D(v))
        with self.assertRaises(ValueError):
            m.ratio(D(7),D(20),D('0.350002'))

    def test_groups_and_limits(self):
        size=dict(enumerate([1,2,2,2,4,5,6,6,12]))
        refs={(i,m):s for i,m,s in m.references(size)}
        self.assertEqual(refs[1,'Q4'],[0,2,3])
        self.assertEqual(refs[3,'K15'][:2],[1,2])
        self.assertIn(7,refs[1,'K15'])
        self.assertNotIn(8,refs[1,'K15'])
        self.assertTrue(all(i not in r for (i,_),r in refs.items()))
        with self.assertRaises(ValueError):
            list(m.references({0:1,1:0}))

    def test_no_backfill_and_minimum(self):
        size={i:1 for i in range(19)}
        names={i:(str(i),) for i in size}
        refs=[r for r in m.references(size) if r[:2]==(0,'K15')]
        self.assertEqual(refs[0][2],list(range(1,16)))
        self.assertEqual(m.peers(names,{k:k for k in size if k==0 or k>8},refs),[])
        self.assertEqual(m.peers(names,{k:k for k in size if k==0 or k>7},refs),
                         [['0','K15',8,11.5,-1150.0]])

    def test_context_and_signed_bridge(self):
        records=[]
        for year,code in m.SCENARIOS:
            cap=10 if code==11 else 12 if code==3 else 15
            for key,amount in zip(['2531006','2531007','2531008'],[cap,100,cap/100]):
                records.append(['ZZ','X','Group',str(year),key,str(code),'',str(amount)])
        def run(rows):
            with patch.object(m,'records',return_value=rows):
                return m.stress({'TRA_OTH.csv':None},{'X':('Group','ZZ',None)},None)
        path,drop,actual=run(records)
        self.assertEqual((len(path),actual['X']),(8,D('.15')))
        self.assertEqual(drop,[['Group',-200,300,200,0]])
        for bad in [records[1:],records+records[:1]]:
            with self.assertRaises(ValueError):
                run(bad)
        for pos,bad in [(6,'X'),(3,'202401'),(5,'4')]:
            fixture=copy.deepcopy(records)
            fixture[0][pos]=bad
            with self.assertRaises(ValueError):
                run(fixture)

    def test_exact_membership_and_signs(self):
        baseline=json.loads((m.BASE/'data/observations.json').read_bytes())
        for key,index,bad in [('TE1',0,'?'),('TE6',1,-1e-11),('PEER1',2,14),
                              ('PEER6',1,'ALL?'),('PATH',3,7),('DROP',1,-10000)]:
            obj=copy.deepcopy(baseline)
            if key=='TE6':
                next(row for row in obj[key] if row[1]==0)[index]=bad
            else:
                obj[key][0][index]=bad
            with self.assertRaises(ValueError):
                m.compare(obj,baseline)
