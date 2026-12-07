import json
import tempfile
import threading
import unittest
from pathlib import Path
from megasena.data import connect,store
from megasena.ops import backup,verify_backup,restore,preflight,health,prepare_services
from megasena.web import make_server

class OpsTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        self.root=Path(t.name); self.db=self.root/"draws.sqlite"
        db=connect(self.db)
        store(db,{"numero":1,"dataApuracao":"01/01/2020","listaDezenas":[1,2,3,4,5,6]})
        db.close()
    def test_backup_restore(self):
        bundle=self.root/"backup"; m=backup(self.db,bundle)
        self.assertEqual(verify_backup(bundle),m)
        target=self.root/"restored.sqlite"
        self.assertEqual(restore(bundle,target)["audit"],m["audit"])
        with self.assertRaises(FileExistsError): restore(bundle,self.db)
        with self.assertRaises(FileExistsError): backup(self.db,bundle)
        with self.assertRaises(FileExistsError): restore(bundle,target)
    def test_corruption(self):
        bundle=self.root/"backup"; backup(self.db,bundle)
        with (bundle/"draws.sqlite").open("ab") as f: f.write(b"tamper")
        with self.assertRaises(ValueError): verify_backup(bundle)
        with self.assertRaises(ValueError): restore(bundle,self.root/"restored.sqlite")
    def test_health(self):
        server=make_server(self.db,0,self.root/"reports")
        thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
        try:
            port=server.server_port
            self.assertTrue(health(self.db,port)["healthy"])
            self.assertFalse(preflight(self.db,port)["port_available"])
            self.assertFalse(health(self.root/"absent.sqlite",port)["healthy"])
        finally:
            server.shutdown(); server.server_close(); thread.join()
    def test_units(self):
        out=self.root/"units"; r=prepare_services(out,8767)
        self.assertFalse(r["activated"])
        self.assertIn("--port 8767",(out/"megasena-dashboard.service").read_text())
        self.assertIn("CPUQuota=100%",(out/"megasena-daily.service").read_text())
        with self.assertRaises(FileExistsError): prepare_services(out)
