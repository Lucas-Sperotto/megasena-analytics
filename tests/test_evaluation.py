import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from megasena.evaluation import evaluate, block_interval, read_finance, scenario, dataset_digest

ROWS=[(i,"2020-01-01",tuple(range(i,i+6))) for i in range(1,9)]

class EvaluationTests(unittest.TestCase):
    def test_bootstrap_constant(self):
        self.assertEqual(block_interval([2,2,2],20,2,42),[2,2])
    def test_reproducible_and_paired(self):
        args=(ROWS,3,8,2,[42,43],19,2,99,("uniform","balanced"))
        a=evaluate(*args)
        self.assertEqual(a,evaluate(*args))
        self.assertEqual(a["dataset_sha256"],dataset_digest(ROWS))
        for r in a["strategies"].values(): self.assertEqual(r["tickets"],24)
        self.assertEqual(set(a["strategies"]["balanced"]["paired_vs_uniform"]),{"mean_hits","any4plus","winning_ticket_rate"})
    def test_no_future_leakage(self):
        lengths=[]
        def fake(history,games,strategy,rng):
            lengths.append(len(history)); return [(1,2,3,4,5,6)]
        with patch("megasena.evaluation.generate",fake):
            evaluate(ROWS,3,5,1,[42],9,2,99,("uniform",))
        self.assertEqual(lengths,[2,3,4])
    def test_window_digest(self):
        a=evaluate(ROWS,3,5,1,[42],9,2,99,("uniform",))
        b=evaluate(ROWS[:5],3,5,1,[42],9,2,99,("uniform",))
        self.assertEqual(a,b)
    def test_finance_missing(self):
        with self.assertRaises(ValueError):
            evaluate(ROWS,3,5,1,[42],9,2,99,("uniform",),{})
    def test_money_and_roi(self):
        f={i:(600,{4:10000,5:20000,6:30000}) for i in range(3,6)}
        with patch("megasena.evaluation.generate",return_value=[(3,4,5,6,7,8)]):
            a=evaluate(ROWS,3,5,1,[42],9,2,99,("uniform",),f)
        r=a["strategies"]["uniform"]["financial"]
        self.assertEqual(r["cost_cents"],1800)
        self.assertEqual(r["gross_cents"],60000)
        self.assertAlmostEqual(r["roi"],58200/1800)
    def test_finance_csv(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"finance.csv"
            p.write_text("contest,cost,prize4,prize5,prize6\n1,6.00,100.01,500,1000\n")
            self.assertEqual(read_finance(p)[1],(600,{4:10001,5:50000,6:100000}))
            p.write_text("contest,cost,prize4,prize5,prize6\n1,6.001,100,500,1000\n")
            with self.assertRaises(ValueError): read_finance(p)
    def test_scenario(self):
        a=scenario("6","0","0","0")
        self.assertEqual(a["expected_roi"],-1)
        self.assertEqual(a["loss_probability"],1)
        self.assertEqual(a["net_sd_cents"],0)
