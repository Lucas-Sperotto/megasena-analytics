import json
import math
import random
import tempfile
import unittest
from datetime import date,timedelta
from pathlib import Path
from unittest.mock import patch
from megasena.data import connect,store,normalize,sync
from megasena.acceptance import audit_db
from megasena.pipeline import config,pipeline,compare_runs
from megasena.hpc import expected_histogram

def fixture(path,n=45):
    rng=random.Random(2026)
    db=connect(path)
    try:
        for i in range(1,n+1):
            store(db,{"numero":i,"dataApuracao":(date(2000,1,1)+timedelta(days=i)).strftime("%d/%m/%Y"),
                      "listaDezenas":rng.sample(range(1,61),6)},source="synthetic-test")
    finally: db.close()

class AcceptanceTests(unittest.TestCase):
    def test_independent_math(self):
        h=expected_histogram()
        self.assertEqual(h,[25827165,18975060,4743765,496080,21465,324,1])
        self.assertEqual(sum(h),50063860)
        self.assertEqual(sum(k*v for k,v in enumerate(h))/sum(h),.6)
    def test_strict_data(self):
        obj={"numero":"1","dataApuracao":"01/01/2020","listaDezenas":["01","02","03","04","05","06"]}
        self.assertEqual(normalize(obj)[2],(1,2,3,4,5,6))
        for invalid in (True,1.9,1.0,"1.9","-1"):
            with self.assertRaises(ValueError): normalize(dict(obj,numero=invalid))
            with self.assertRaises(ValueError): normalize(dict(obj,listaDezenas=[invalid,2,3,4,5,6]))
    def test_db_integrity(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"test.sqlite"; fixture(p,3)
            self.assertEqual(audit_db(p)["revisions"],3)
            db=connect(p)
            with patch("megasena.data.fetch",return_value={"numero":1,"dataApuracao":"01/01/2020","listaDezenas":[1,2,3,4,5,6]}):
                with self.assertRaises(ValueError): sync(db)
            with db: db.execute("UPDATE revisions SET sha256='tampered' WHERE contest=1")
            db.close()
            with self.assertRaises(ValueError): audit_db(p)
    def test_full_synthetic_pipeline(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); p=root/"fixture.sqlite"; fixture(p)
            settings=config()
            settings.update(audit_reps=3,bootstrap_reps=3,test_contests=3,games=2,candidates=12,iterations=2,trials=100,timeout_seconds=120)
            a=pipeline(p,"acceptance-a",settings,root/"runs",root/"reports")
            self.assertEqual(a["state"],"complete")
            self.assertEqual(set(a["stages"]),set(settings["stages"]))
            self.assertTrue(all(v["state"]=="complete" for v in a["stages"].values()))
            b=pipeline(p,"acceptance-b",settings,root/"runs",root/"reports")
            self.assertTrue(all(v["same_output_sha256"] for v in compare_runs(root/"runs","acceptance-a","acceptance-b")["stages"].values()))
            self.assertEqual(audit_db(p)["dataset_sha256"],b["dataset_sha256"])
