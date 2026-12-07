import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from megasena.data import connect,store
from megasena.pipeline import config,pipeline,compare_runs,digest,lock,validate_id,write_json,run_stage

class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.base=Path(self.temp.name); self.db=self.base/"live.sqlite"
        self.root=self.base/"runs"; self.reports=self.base/"reports"
        db=connect(self.db)
        store(db,{"numero":1,"dataApuracao":"01/01/2020","listaDezenas":[1,2,3,4,5,6]})
        store(db,{"numero":2,"dataApuracao":"02/01/2020","listaDezenas":[2,3,4,5,6,7]})
        db.close()
        p=self.base/"config.json"; p.write_text(json.dumps({"stages":["statistics","simulation"],"audit_reps":3,"trials":100}))
        self.cfg=config(p)
    def invoke(self,id,resume=False):
        return pipeline(self.db,id,None if resume else self.cfg,self.root,self.reports,resume)
    def test_real_pipeline_resume(self):
        m=self.invoke("first"); self.assertEqual(m["state"],"complete")
        self.assertTrue((self.reports/"first-statistics.json").is_file())
        self.assertEqual(m["snapshot_sha256"],digest(self.root/"first"/"snapshot.sqlite"))
        n=self.invoke("first",True)
        self.assertEqual(n["stages"]["statistics"]["attempts"],1)
        self.assertEqual(n["stages"]["simulation"]["attempts"],1)
        self.invoke("second")
        c=compare_runs(self.root,"first","second")
        self.assertTrue(c["same_dataset"] and c["same_config"])
        self.assertTrue(c["stages"]["statistics"]["same_output_sha256"])
    def test_failure_resume(self):
        def fake(args,db,out,log,timeout,workers):
            if args[0]=="simulate": raise RuntimeError("synthetic interruption")
            write_json(out,{"ok":True})
        with patch("megasena.pipeline.run_stage",fake):
            with self.assertRaises(RuntimeError): self.invoke("failed")
        m=json.loads((self.root/"failed"/"manifest.json").read_text())
        self.assertEqual(m["state"],"failed")
        n=self.invoke("failed",True)
        self.assertEqual(n["stages"]["statistics"]["attempts"],1)
        self.assertEqual(n["stages"]["simulation"]["attempts"],2)
    def test_corruption_and_lock(self):
        self.invoke("first")
        (self.root/"first"/"statistics.json").write_text("{}")
        n=self.invoke("first",True); self.assertEqual(n["stages"]["statistics"]["attempts"],2)
        with lock(self.root/".pipeline.lock"):
            with self.assertRaises(RuntimeError): self.invoke("other")
        with (self.root/"first"/"snapshot.sqlite").open("ab") as f: f.write(b"tamper")
        with self.assertRaises(ValueError): self.invoke("first",True)
    def test_validation(self):
        with self.assertRaises(ValueError): validate_id("../bad")
        p=self.base/"invalid.json"; p.write_text('{"workers":1000}')
        with self.assertRaises(ValueError): config(p)
        p.write_text('{"stages":["shell"]}')
        with self.assertRaises(ValueError): config(p)
