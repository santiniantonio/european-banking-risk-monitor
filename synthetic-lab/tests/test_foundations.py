"""Offline fixture checks."""
import copy
import unittest
from generator import generate
from data_quality import validate, sql_audit
from integrity import encode, scan


class Foundations(unittest.TestCase):
    def test_from_seed(self):
        data = generate()
        validate(data)
        self.assertEqual(encode(generate()), encode(data))
        scan(encode(data).decode())
        self.assertEqual(list(sql_audit(data)['mismatch']), ['SIM-042'])

    def test_schema(self):
        for sheet, column, value in [('balances','basis','unclear'),('balances','name','Cell 0'),
                ('balances','key','SIM-500'),('balances','year',1),('balances','gross',-5),
                ('balances','unit','mixed'),('balances','npl',float('nan')),('balances','tier1',True),
                ('balances','extra',0),('paths','context','baseline'),('paths','year',3),
                ('paths','trea',0),('paths','source','unlabelled')]:
            with self.subTest(field=column), self.assertRaises(ValueError):
                data = generate()
                data[sheet][0][column] = value
                validate(data)

    def test_duplicates(self):
        for name in ('balances','paths'):
            data = generate()
            data[name][1] = copy.deepcopy(data[name][0])
            with self.assertRaises(ValueError):
                validate(data)
