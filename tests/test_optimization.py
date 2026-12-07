import importlib.util
import itertools
import math
import unittest
from megasena.analysis import probability, TOTAL
from megasena.optimization import candidates, unrank, Problem, optimize, exact_events, metrics

class OptimizationTests(unittest.TestCase):
    def test_unrank(self):
        nums=tuple(range(1,10))
        self.assertEqual([unrank(nums,i) for i in range(math.comb(9,6))],list(itertools.combinations(nums,6)))
    def test_candidates(self):
        a=candidates(range(1,61),300,42)
        self.assertEqual(a,candidates(range(1,61),300,42))
        self.assertEqual(len(set(a)),300)
        self.assertEqual(len(candidates(range(1,9),100,42)),28)
    def test_coverage(self):
        games=[(1,2,3,4,5,6),(1,2,3,4,5,7)]
        m=metrics(games,range(1,8),(0,0,1,1))
        self.assertEqual(m["coverage"][4]["unique"],25)
        self.assertEqual(m["coverage"][5]["unique"],11)
        self.assertEqual(m["coverage"][4]["redundancy"],5)
        self.assertEqual(m["mean_hamming"],2)
        self.assertAlmostEqual(m["mean_jaccard_distance"],2/7)
        self.assertEqual(m["jackpot_probability"],2/TOTAL)
    def test_full_cover(self):
        games=list(itertools.combinations(range(1,8),6))
        self.assertTrue(metrics(games,range(1,8),(0,0,1,1))["coverage"][5]["full_cover"])
    def test_exact_event_single(self):
        r=exact_events([(1,2,3,4,5,6)])
        for k in (4,5,6):
            self.assertAlmostEqual(r[k]["probability"],sum(probability(i) for i in range(k,7)))
        self.assertEqual(r[4]["outcomes"],21790)
    def test_union_disjoint(self):
        r=exact_events([(1,2,3,4,5,6),(7,8,9,10,11,12)])
        self.assertEqual(r[4]["outcomes"],43580)
        self.assertEqual(r[6]["outcomes"],2)
    def test_union_overlapping(self):
        r=exact_events([(1,2,3,4,5,6),(1,2,3,4,5,7)])
        self.assertLess(r[4]["outcomes"],43580)
        self.assertGreater(r[4]["outcomes"],21790)
        self.assertEqual(r[6]["outcomes"],2)
    def test_comparison(self):
        args=(range(1,11),3,40,(0,0,1,1),"compare",10,42)
        a=optimize(*args)
        self.assertEqual(a,optimize(*args))
        for r in a["results"].values():
            self.assertEqual(len(set(r["games"])),3)
            self.assertLessEqual(r["objective"],r["objective_upper_bound"])
        for m in ("genetic","anneal"):
            self.assertGreaterEqual(a["results"][m]["objective"],a["results"]["greedy"]["objective"])
    def test_exact(self):
        pool=candidates(range(1,9),28,42)
        p=Problem(pool,2,(0,0,1,1))
        optimum=max(p.score(ids) for ids in itertools.combinations(range(len(pool)),2))
        self.assertEqual(p.score(p.exact()),optimum)
    @unittest.skipUnless(importlib.util.find_spec("scipy"),"optional solver")
    def test_milp_matches_exact(self):
        p=Problem(candidates(range(1,8),7,42),2,(0,0,1,1))
        ids,info=p.milp(30)
        self.assertTrue(info["optimal"])
        self.assertEqual(p.score(ids),p.score(p.exact()))
    def test_validation(self):
        with self.assertRaises(ValueError): optimize([1,1,2,3,4,5])
        with self.assertRaises(ValueError): optimize(games=31,events=True)
        with self.assertRaises(ValueError): optimize(weights=(0,0,0,0))
        with self.assertRaises(ValueError): exact_events([(1,2,3,4,5,6)]*2)
        with self.assertRaises(ValueError): optimize(games=10,limit=100,method="exact")
