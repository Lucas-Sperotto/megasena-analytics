"""Sensitivity diagnostics and multiplicity regression tests."""
from math import comb
import random
import unittest

from megasena.analysis import probability, UNIVERSE
from megasena.inference import adjust, binomial_upper_tail, infer, metrics, overlap_sensitivity


class InferenceSensitivityTests(unittest.TestCase):
    def test_exact_rare_tail(self):
        for k in range(6):
            expected=sum(comb(5,j)*0.2**j*0.8**(5-j) for j in range(k,6))
            self.assertAlmostEqual(binomial_upper_tail(5,0.2,k),expected)
        self.assertAlmostEqual(probability(5)+probability(6),325/50063860)

    def test_seven_bins(self):
        draws=[set(range(1,7)),set(range(2,8)),set(range(2,8))]
        statistic, rare, counts, expected=overlap_sensitivity(draws)
        self.assertEqual(counts,[0,0,0,0,0,1,1])
        self.assertEqual(rare,2)
        self.assertAlmostEqual(sum(expected),2)
        self.assertAlmostEqual(statistic,sum((o-e)**2/e for o,e in zip(counts,expected)))
        self.assertGreater(statistic,metrics(draws)["overlap_distribution"])

    def test_by(self):
        raw={"a":0.01,"b":0.04,"c":0.03}
        by=adjust(raw,"by")
        bh=adjust(raw,"bh")
        for k in raw:
            self.assertAlmostEqual(by[k],min(1,bh[k]*(1+1/2+1/3)))
        self.assertEqual(adjust({},"by"),{})

    def test_legacy_mc_unchanged(self):
        history=[set(range(1,7)),set(range(2,8)),set(range(20,26))]
        reps=9
        seed=17
        obs=metrics(history)
        rng=random.Random(seed)
        exceed=dict.fromkeys(obs,0)
        for _ in range(reps):
            sample=[set(rng.sample(UNIVERSE,6)) for _ in history]
            for k,v in metrics(sample).items():
                exceed[k]+=v>=obs[k]
        result=infer(history,reps,seed)
        self.assertEqual(set(result["global_tests"]),set(obs))
        for k in obs:
            self.assertEqual(result["global_tests"][k]["p"],(exceed[k]+1)/(reps+1))
        sensitivity=result["sensitivity"]
        self.assertTrue(sensitivity["exploratory"])
        self.assertEqual(len(sensitivity["expanded_holm"]),5)
        self.assertAlmostEqual(sensitivity["joe_marginal"]["statistic"],obs["uniformity"]*59/54)
        self.assertTrue(all("by" in row for row in result["numbers"]+result["pairs"]))

if __name__=="__main__":
    unittest.main()
