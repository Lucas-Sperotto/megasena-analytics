"""Regression cases from the 2026-12-07 independent audit."""
import importlib.util
import io
import json
import random
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import threading

from megasena.analysis import chunk_seed, simulate
from megasena.bulk import parse_rows, download, export
from megasena.data import connect, fetch, load, store, sync
from megasena.hpc import benchmark
from megasena.inference import metrics
from megasena.web import make_server

def payload(n):
    return {"numero":n,"dataApuracao":f"{n:02d}/01/2020","listaDezenas":[1,2,3,4,5,6]}

class AuditRegressionTests(unittest.TestCase):
    def test_header_aliases(self):
        row=[1,"01/01/2020",1,2,3,4,5,6]
        for date_header in ("Data do Sorteio","Data Sorteio","Data Apuração","Data da Apuração"):
            header=["Concurso",date_header,*[f"Bola{i}" for i in range(1,7)]]
            self.assertEqual(parse_rows([header,row]),[payload(1)])
        with self.assertRaises(ValueError):
            parse_rows([["Concurso","Data do Sorteio","Data Sorteio",*[f"Bola{i}" for i in range(1,7)]], [1,"01/01/2020","01/01/2020",1,2,3,4,5,6]])

    def test_seed_chunks(self):
        a={chunk_seed(42,i) for i in range(50)}
        b={chunk_seed(43,i) for i in range(50)}
        self.assertEqual(len(a),50)
        self.assertFalse(a & b)
        self.assertEqual(simulate(20001,1,42)["hits"],simulate(20001,2,42)["hits"])

    def test_parallel_baseline(self):
        def fake(backend,mode,trials,seed,workers,timeout,bin_dir,launcher):
            p=workers if backend=="openmp" else 1
            t=4 if backend=="c" else 2 if p==1 else 1
            return {"backend":backend,"workers":p,"seconds":t,"hits":[trials,0,0,0,0,0,0]}
        with patch("megasena.hpc.run",side_effect=fake):
            result=benchmark(["c","openmp"],"simulate",100,42,workers=2,repeats=2)
        r=result["results"]["openmp"]
        self.assertEqual(r["speedup_vs_baseline"],4)
        self.assertEqual(r["parallel_speedup"],2)
        self.assertEqual(r["cpu_efficiency"],1)
        self.assertEqual(len(r["single_worker_runs"]),2)

    def test_overlap_pooling(self):
        from megasena.analysis import probability
        draws=[set(range(1,7)),set(range(1,7))]
        expected=[probability(k) for k in range(4)]+[sum(probability(k) for k in range(4,7))]
        reference=sum((int(k==4)-p)**2/p for k,p in enumerate(expected))
        self.assertAlmostEqual(metrics(draws)["overlap_distribution"],reference)

    def test_fetch_and_sync_resume(self):
        with patch("megasena.data.urlopen",side_effect=[OSError("mock failure"),io.BytesIO(json.dumps(payload(3)).encode())]),patch("megasena.data.time.sleep"):
            self.assertEqual(fetch(3),payload(3))
        with tempfile.TemporaryDirectory() as d, closing(connect(Path(d)/"test.sqlite")) as db:
            with patch("megasena.data.fetch",side_effect=[payload(3),payload(1),RuntimeError("interrupted")]),patch("megasena.data.time.sleep"):
                with self.assertRaises(RuntimeError): sync(db)
            self.assertEqual([r[0] for r in load(db,complete=False)],[1,3])
            with patch("megasena.data.fetch",side_effect=[payload(3),payload(2)]),patch("megasena.data.time.sleep"):
                self.assertEqual(sync(db)["remaining"],0)
            self.assertEqual(len(load(db)),3)
            conflict=dict(payload(3),listaDezenas=[2,3,4,5,6,7])
            with patch("megasena.data.fetch",return_value=conflict):
                with self.assertRaises(ValueError): sync(db)
            self.assertEqual(len(load(db)),3)

    def test_bulk_download_mock(self):
        with tempfile.TemporaryDirectory() as d,patch("megasena.bulk.urlopen",return_value=io.BytesIO(b"PKfixture")):
            path=download(d)
            self.assertEqual(path.read_bytes(),b"PKfixture")
        with tempfile.TemporaryDirectory() as d,patch("megasena.bulk.urlopen",return_value=io.BytesIO(b"invalid")):
            with self.assertRaises(ValueError): download(d)

    @unittest.skipUnless(importlib.util.find_spec("pyarrow"),"optional Parquet dependency")
    def test_parquet(self):
        import pyarrow.parquet as pq
        with tempfile.TemporaryDirectory() as d,closing(connect(Path(d)/"test.sqlite")) as db:
            store(db,payload(1))
            p=Path(d)/"draws.parquet"
            self.assertEqual(export(db,p)["exported"],1)
            self.assertEqual(pq.read_table(p).to_pylist()[0]["n6"],6)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            missing=Path(d)/"nonexistent"/"test.sqlite"
            cmd=[sys.executable,"-m","megasena","--db",str(missing),"report"]
            result=subprocess.run(cmd,capture_output=True,text=True)
            self.assertNotEqual(result.returncode,0)
            self.assertNotIn("Traceback",result.stderr)
            self.assertFalse(missing.parent.exists())
            good=subprocess.run([sys.executable,"-m","megasena","simulate","--trials","100"],capture_output=True,text=True,check=True)
            obj=json.loads(good.stdout)
            self.assertIn("software_version",obj["provenance"])
            self.assertIn("python",obj["provenance"])
        from megasena.__main__ import main
        with patch("sys.argv",["megasena","hpc","--mode","enumerate"]),patch("megasena.hpc.benchmark",return_value={}) as b,patch("megasena.__main__.emit"):
            main()
            self.assertNotIn("python",b.call_args.args[0])
            self.assertEqual(b.call_args.args[2],50063860)

    def test_generate_all_strategies_cli(self):
        from math import comb
        from megasena.analysis import STRATEGIES, coverage
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"draws.sqlite"
            with closing(connect(path)) as db:
                for contest in range(1,7):
                    store(db,dict(payload(contest),
                                  listaDezenas=list(range(contest,contest+6))))
            for strategy in STRATEGIES:
                with self.subTest(strategy=strategy):
                    cmd=[sys.executable,"-m","megasena","--db",str(path),
                         "generate","--games","10","--strategy",strategy,"--seed","42"]
                    result=subprocess.run(cmd,capture_output=True,text=True,timeout=30)
                    self.assertEqual(result.returncode,0,result.stderr)
                    obj=json.loads(result.stdout)
                    self.assertEqual(obj["strategy"],strategy)
                    self.assertEqual(obj["last_contest"],6)
                    self.assertEqual(obj["seed"],42)
                    games=obj["games"]
                    self.assertEqual(len(games),10)
                    self.assertEqual(len({tuple(sorted(g)) for g in games}),10)
                    for game in games:
                        self.assertEqual(len(set(game)),6)
                        self.assertTrue(all(1<=n<=60 for n in game))
                    self.assertEqual(obj["coverage"],json.loads(json.dumps(coverage(games))))
                    self.assertAlmostEqual(obj["jackpot_probability"],10/comb(60,6))
                    self.assertIn("provenance",obj)
                    again=subprocess.run(cmd,capture_output=True,text=True,check=True,timeout=30)
                    self.assertEqual(json.loads(again.stdout)["games"],games)

    def test_host_tunnel(self):
        with tempfile.TemporaryDirectory() as d:
            server=make_server(Path(d)/"absent.sqlite",0,d)
            thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
            try:
                url=f"http://127.0.0.1:{server.server_port}/healthz"
                with urlopen(Request(url,headers={"Host":"localhost:9000"}),timeout=5) as r:
                    self.assertEqual(r.status,200)
                with self.assertRaises(HTTPError) as err:
                    urlopen(Request(url,headers={"Host":"attacker.example:9000"}),timeout=5)
                self.assertEqual(err.exception.code,403)
            finally:
                server.shutdown(); server.server_close(); thread.join()
