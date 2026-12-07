import random
import tempfile
import unittest
from pathlib import Path
from megasena.data import connect,store,load,normalize
from megasena.analysis import probability,generate,coverage,describe,backtest,simulate,audit,TOTAL,STRATEGIES

def payload(i,nums):
    return {"numero":i,"dataApuracao":f"{i:02d}/01/2020","listaDezenas":nums}

class LabTests(unittest.TestCase):
    def test_probabilities(self):
        self.assertEqual(TOTAL,50063860)
        self.assertAlmostEqual(sum(probability(k) for k in range(7)),1)
        self.assertEqual(probability(6),1/TOTAL)
    def test_store(self):
        with tempfile.TemporaryDirectory() as d:
            db=connect(Path(d)/"test.sqlite")
            store(db,payload(1,[1,2,3,4,5,6]),1)
            store(db,payload(1,[1,2,3,4,5,6]),1)
            self.assertEqual(len(load(db)),1)
            with self.assertRaises(ValueError): store(db,payload(1,[2,3,4,5,6,7]))
            with self.assertRaises(ValueError): store(db,payload(2,[1,2,3,4,5,5]))
            store(db,payload(3,[1,2,3,4,5,6]))
            with self.assertRaises(ValueError): load(db)
            db.close()
    def test_strategies(self):
        for name in STRATEGIES:
            a=generate([(1,2,3,4,5,6)],20,name,random.Random(42))
            self.assertEqual(len(set(a)),20)
            self.assertTrue(all(len(set(g))==6 and min(g)>=1 and max(g)<=60 for g in a))
            self.assertEqual(coverage(a)[6],20)
    def test_descriptive(self):
        d=describe([(1,2,3,4,5,6),(1,3,5,7,9,11)])
        self.assertEqual(sum(d["frequencies"].values()),12)
        self.assertEqual(d["previous_overlap"],{3:1})
        self.assertEqual(d["overdue"][1],0)
    def test_backtest(self):
        rows=[(i,"2020-01-01",tuple(range(i,i+6))) for i in range(1,7)]
        b=backtest(rows,3,2,42,("uniform","frequency"))
        for v in b["strategies"].values(): self.assertEqual(v["tickets"],8)
    def test_simulation(self):
        a=simulate(1000,1,42)
        self.assertEqual(sum(a["hits"].values()),1000)
        self.assertEqual(a["hits"],simulate(1000,2,42)["hits"])
    def test_audit(self):
        a=audit([(1,2,3,4,5,6)]*10,19,42)
        self.assertTrue(0<a["p_monte_carlo"]<=1)
