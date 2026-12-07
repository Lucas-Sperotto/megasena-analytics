import csv
import importlib.util
import tempfile
import unittest
from pathlib import Path
from datetime import datetime
from unittest.mock import patch
from megasena.bulk import parse_rows,import_workbook,export
from megasena.data import connect,store,load
from megasena.inference import adjust,binomial_pvalues,infer

HEADER=["Concurso","Data do Sorteio",*[f"Bola{i}" for i in range(1,7)]]
ROWS=[HEADER,[2,datetime(2020,1,2),2,3,4,5,6,7],[1,"01/01/2020",1,2,3,4,5,6]]

class V2(unittest.TestCase):
    def test_parse(self):
        r=parse_rows(ROWS)
        self.assertEqual([v["numero"] for v in r],[1,2])
        with self.assertRaises(ValueError): parse_rows(ROWS[:2])
        with self.assertRaises(ValueError): parse_rows(ROWS+[ROWS[-1]])
    def test_holm_bh(self):
        p={"a":.01,"b":.04,"c":.03}
        self.assertAlmostEqual(adjust(p)["a"],.03)
        self.assertAlmostEqual(adjust(p)["b"],.06)
        self.assertAlmostEqual(adjust(p,"bh")["c"],.04)
    def test_binomial(self):
        for actual,expected in zip(binomial_pvalues(2,.5),[.5,1.,.5]): self.assertAlmostEqual(actual,expected)
    def test_infer(self):
        d=infer([range(1,7),range(2,8)],9,42)
        self.assertEqual(len(d["numbers"]),60)
        self.assertEqual(len(d["pairs"]),1770)
        self.assertEqual(d,infer([range(1,7),range(2,8)],9,42))
        self.assertTrue(all(x["holm"]>=x["p"] for x in d["pairs"]))
    @unittest.skipUnless(importlib.util.find_spec("openpyxl") and importlib.util.find_spec("defusedxml"),"optional XLSX dependency")
    def test_bulk_transaction_export_revisions(self):
        from openpyxl import Workbook
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder); db=connect(root/"db.sqlite")
            w=Workbook()
            for row in ROWS: w.active.append(row)
            file=root/"source.xlsx"; w.save(file)
            imported=import_workbook(db,file)
            self.assertEqual(imported["imported"],2)
            store(db,{"numero":1,"dataApuracao":"01/01/2020","listaDezenas":[1,2,3,4,5,6],"extra":1})
            import_workbook(db,file)
            self.assertEqual(db.execute("SELECT count(*) FROM revisions").fetchone()[0],3)
            self.assertIn('"extra":1',db.execute("SELECT raw FROM draws WHERE contest=1").fetchone()[0])
            output=root/"output.csv"; export(db,output)
            with output.open() as handle: self.assertEqual(len(list(csv.reader(handle))),3)
            w=Workbook(); w.active.append(HEADER); w.active.append([1,"01/01/2020",1,2,3,4,5,6]); w.active.append([2,"02/01/2020",3,4,5,6,7,8]); w.save(file)
            before=db.execute("SELECT count(*) FROM revisions").fetchone()[0]
            with self.assertRaises(ValueError): import_workbook(db,file)
            self.assertEqual(db.execute("SELECT count(*) FROM revisions").fetchone()[0],before)
            db.close()
