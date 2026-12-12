import importlib.util
import math
import os
import random
import unittest
from unittest.mock import patch
from megasena.ml import features,normalize,score,evaluate_ml,anomaly

rng=random.Random(42)
ROWS=[(i,"2020-01-01",tuple(sorted(rng.sample(range(1,61),6)))) for i in range(1,51)]

class MLTests(unittest.TestCase):
    def test_features_no_future(self):
        hist=[r[2] for r in ROWS]
        a,s,y=features(hist,5)
        b,t,z=features(hist[:25],5)
        self.assertEqual(a[:26],b)
        self.assertEqual(s[:26],t)
        self.assertEqual(y[:25],z)
        self.assertAlmostEqual(sum(r[0] for r in a[25]),6)
    def test_normalization(self):
        for raw in ([0]*60,[1]*60,[.01]*30+[.8]*30):
            p=normalize(raw)
            self.assertAlmostEqual(sum(p),6,places=9)
            self.assertTrue(all(0<x<1 for x in p))
        with self.assertRaises(ValueError): normalize([float("nan")]*60)
    def test_uniform_scores(self):
        r=score([.1]*60,[1]*6+[0]*54)
        self.assertAlmostEqual(r["brier"],.09)
        self.assertAlmostEqual(r["log_loss"],-.1*math.log(.1)-.9*math.log(.9))
    def test_walk_forward(self):
        a=evaluate_ml(ROWS,30,35,("uniform","bayes"),lookback=5,refit=3,reps=9,block=2)
        b=evaluate_ml(ROWS[:35],30,35,("uniform","bayes"),lookback=5,refit=3,reps=9,block=2)
        self.assertEqual(a,b)
        self.assertEqual([t["last_target_contest"] for t in a["training_trace"]],[29,32])
        for name in a["models"]:
            self.assertEqual(len(a["models"][name]["forecasts"]),6)
            for f in a["models"][name]["forecasts"]: self.assertAlmostEqual(sum(f["probabilities"]),6)
    def test_train_slices(self):
        seen=[]
        def fit(name,x,y,seed):
            seen.append((len(x),len(y))); return object()
        with patch("megasena.ml.classical_fit",fit),patch("megasena.ml.classical_predict",return_value=[.1]*60):
            evaluate_ml(ROWS,30,35,("uniform","logistic"),lookback=5,refit=3,train_window=20,reps=9,block=2)
        self.assertEqual(seen,[(20,20),(20,20)])
    @unittest.skipUnless(importlib.util.find_spec("sklearn"),"optional ML dependency")
    def test_classical(self):
        a=evaluate_ml(ROWS,30,31,("uniform","bayes","logistic","forest","mlp","ensemble"),lookback=5,refit=50,reps=9,block=2)
        self.assertEqual(len(a["models"]),6)
        self.assertTrue(all(math.isfinite(v["metrics"]["brier"]["mean"]) for v in a["models"].values()))
        self.assertEqual(len(anomaly(ROWS,30,31)["scores"]),2)
    @unittest.skipUnless(importlib.util.find_spec("xgboost"),"optional XGBoost")
    def test_xgboost(self):
        if not importlib.util.find_spec("sklearn"): self.skipTest("requires sklearn")
        a=evaluate_ml(ROWS,30,31,("uniform","xgboost"),lookback=5,reps=9,block=2)
        self.assertEqual(len(a["models"]["xgboost"]["forecasts"]),2)
    @unittest.skipUnless(importlib.util.find_spec("torch"),"optional PyTorch")
    def test_deep(self):
        a=evaluate_ml(ROWS,30,31,("uniform","lstm","gru","transformer"),lookback=5,epochs=1,reps=9,block=2)
        for m in ("lstm","gru","transformer"):
            self.assertAlmostEqual(sum(a["models"][m]["forecasts"][0]["probabilities"]),6)
    def test_device_metadata(self):
        a=evaluate_ml(ROWS,30,31,("uniform","bayes"),lookback=5,reps=9,block=2,device="cpu")
        self.assertEqual(a["device_requested"],"cpu")
        self.assertEqual(a["device_resolved"],"cpu")
        self.assertEqual(a["training_devices"],{})
        self.assertIsNone(a["accelerator"])
        with self.assertRaises(ValueError):
            evaluate_ml(ROWS,30,31,("uniform",),lookback=5,reps=9,block=2,device="invalid")

    @unittest.skipUnless(os.environ.get("MEGASENA_TEST_CUDA")=="1","requires explicit GPU test")
    def test_ml_cuda(self):
        import torch
        from megasena.ml_deep import fit
        self.assertTrue(torch.cuda.is_available())
        for name in ("lstm","gru","transformer"):
            model=fit(name,[[[0.]*60]*5]*2,[[0.]*60]*2,42,1,device="cuda")
            self.assertEqual(next(model.parameters()).device.type,"cuda")
        a=evaluate_ml(ROWS,30,31,("uniform","bayes","xgboost","lstm","gru","transformer"),
                      lookback=5,epochs=1,reps=9,block=2,device="cuda")
        self.assertEqual(a["device_resolved"],"cuda")
        self.assertIsNotNone(a["accelerator"])
        for name in ("xgboost","lstm","gru","transformer"):
            self.assertEqual(a["training_devices"][name],"cuda")
            self.assertAlmostEqual(sum(a["models"][name]["forecasts"][0]["probabilities"]),6)

    def test_validation(self):
        with self.assertRaises(ValueError): evaluate_ml(ROWS,30,31,("bayes",),lookback=5,block=2)
        with self.assertRaises(ValueError): evaluate_ml(ROWS,20,31,lookback=5,block=2)
