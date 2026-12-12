import csv
import io
import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request,urlopen
from megasena.data import connect,store
from megasena.web import make_server
from megasena.dashboard import report_data,report_type,report_view

class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        root=Path(self.temp.name); self.db=root/"draws.sqlite"; self.reports=root/"reports"; self.reports.mkdir()
        with connect(self.db) as db:
            store(db,{"numero":1,"dataApuracao":"01/01/2020","listaDezenas":[1,2,3,4,5,6]})
            store(db,{"numero":2,"dataApuracao":"02/01/2020","listaDezenas":[2,3,4,5,6,7]})
        db.close()
        self.server=make_server(self.db,0,self.reports)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True); self.thread.start()
        self.url=f"http://127.0.0.1:{self.server.server_port}"
    def tearDown(self):
        self.server.shutdown(); self.server.server_close(); self.thread.join(); self.temp.cleanup()
    def get(self,path):
        with urlopen(self.url+path,timeout=5) as r: return r.read().decode(),r.headers
    def status(self,path,**kwargs):
        try:
            with urlopen(Request(self.url+path,**kwargs),timeout=5) as r: return r.status
        except HTTPError as e: return e.code
    def test_pages(self):
        for path in ("/","/history?number=1","/statistics","/matrix?mode=count","/matrix?mode=phi","/reports"):
            body,headers=self.get(path)
            self.assertIn("Mega-Sena Analytics",body)
            self.assertIn("default-src 'none'",headers["Content-Security-Policy"])
        self.assertIn('data-theme="dark"',self.get("/?theme=dark")[0])
        self.assertEqual(self.get("/healthz")[0],"ok")
    def test_history_and_csv(self):
        body,_=self.get("/history?number=7")
        self.assertIn("2020-01-02",body); self.assertNotIn("2020-01-01",body)
        raw,headers=self.get("/export/draws.csv")
        self.assertEqual(len(list(csv.reader(io.StringIO(raw)))),3)
        self.assertIn("attachment",headers["Content-Disposition"])
    def test_report_download_and_escape(self):
        payload={"expected_roi":-0.9,"note":"<script>alert(1)</script>"}
        (self.reports/"scenario.json").write_text(json.dumps(payload))
        self.assertIn("scenario.json",self.get("/reports")[0])
        body,_=self.get("/report?name=scenario.json")
        self.assertNotIn("<script>",body); self.assertIn("&lt;script&gt;",body)
        raw,headers=self.get("/export/report.json?name=scenario.json")
        self.assertEqual(json.loads(raw),payload); self.assertIn("attachment",headers["Content-Disposition"])
    def test_access_controls(self):
        (self.reports/"bad.json").write_text("invalid")
        (self.reports/"link.json").symlink_to(self.db)
        for route,status in (("/report?name=../draws.sqlite",404),("/report?name=link.json",404),("/report?name=bad.json",400),("/history?number=61",400),("/missing",404)):
            self.assertEqual(self.status(route),status)
        self.assertEqual(self.status("/",headers={"Host":"evil.example"}),403)
        self.assertEqual(self.status("/",method="POST",data=b""),405)
    def test_schema_views(self):
        for payload,label in [
            ({"global_tests":{},"numbers":[],"pairs":[]},"Inferência estatística"),
            ({"strategies":{}},"Backtesting e risco"),
            ({"results":{},"candidate_count":1},"Otimização combinatória"),
            ({"results":{},"baseline":"c"},"HPC"),
            ({"models":{}},"Aprendizado de máquina"),
            ({"scores":[]},"Anomalias")]:
            self.assertEqual(report_type(payload),label)
            self.assertIn("Metadados",report_view(payload))
        with self.assertRaises(ValueError): report_data(b'{"x":NaN}')
    def test_campaign_views(self):
        for section in ("overview","statistics","backtest","ml","optimization","hpc","anomalies","portfolio","reproducibility"):
            body, headers=self.get("/campaigns?section="+section+"&theme=dark")
            self.assertIn("Campanha histórica congelada",body)
            self.assertIn('data-theme="dark"',body)
            self.assertIn("img-src 'self'",headers["Content-Security-Policy"])
            self.assertIn("d963a69dad2c264ba30625b3aa042bb5522d06dfe1e71b8ad3f55dc0a225163a",body)
        body,_=self.get("/campaigns?section=ml&sort=log_loss&model=lstm")
        self.assertIn("Calibração — lstm",body)
        body,_=self.get("/campaigns?section=portfolio")
        self.assertIn("130740",body.replace(" ",""))
        q="/campaign/figure?campaign=2026-12-11-12&name=frequencies.svg"
        body,headers=self.get(q)
        self.assertIn("<svg",body)
        self.assertEqual(headers["Content-Type"],"image/svg+xml")
        raw,headers=self.get("/campaign/data?campaign=2026-12-11-12&name=frequencies.csv")
        self.assertEqual(len(list(csv.reader(io.StringIO(raw)))),61)
        self.assertIn("attachment",headers["Content-Disposition"])
        raw,_=self.get("/campaign/manifest?campaign=2026-12-11-12")
        self.assertEqual(json.loads(raw)["contests"],3097)

    def test_campaign_access_controls(self):
        for path in ("/campaigns?campaign=../",
                     "/campaign/data?campaign=2026-12-11-12&name=../README.md",
                     "/campaign/figure?campaign=2026-12-11-12&name=../evidence-manifest.json",
                     "/campaign/data?campaign=2026-12-11-12&name=rodada-avancada.zip",
                     "/campaign/manifest?campaign=other"):
            self.assertEqual(self.status(path),404)
        self.assertEqual(self.status("/campaigns?section=ml&sort=unknown"),400)
        self.assertEqual(self.status("/campaigns?section=ml&model=unknown"),400)
        self.assertEqual(self.status("/campaigns",headers={"Host":"evil.example"}),403)
        self.assertEqual(self.status("/campaigns",method="POST",data=b""),405)

    def test_missing_db(self):
        self.server.shutdown(); self.server.server_close(); self.thread.join()
        self.server=make_server(self.db.parent/"missing.sqlite",0,self.reports)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True); self.thread.start()
        self.url=f"http://127.0.0.1:{self.server.server_port}"
        self.assertEqual(self.status("/"),503)
        self.assertEqual(self.status("/reports"),200)
        self.assertEqual(self.status("/campaigns"),200)
        self.assertFalse((self.db.parent/"missing.sqlite").exists())
