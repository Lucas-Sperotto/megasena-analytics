import itertools
import os
import shutil
import unittest
from megasena.hpc import (TOTAL,expected_histogram,simulation_hit,enumeration_hit,
                          python_run,run,benchmark,ROOT)

class HPCTests(unittest.TestCase):
    def test_exact_distribution(self):
        h=expected_histogram()
        self.assertEqual(sum(h),TOTAL)
        self.assertEqual(h[6],1)
        self.assertEqual(h[5],324)
        self.assertEqual(sum(h[4:]),21790)
    def test_unranking_prefix(self):
        for i,g in enumerate(itertools.islice(itertools.combinations(range(60),6),1000)):
            self.assertEqual(enumeration_hit(i),sum(x<6 for x in g))
        self.assertEqual(enumeration_hit(TOTAL-1),0)
    def test_deterministic(self):
        a=python_run("simulate",1000,42)
        b=python_run("simulate",1000,42)
        self.assertEqual(a["hits"],b["hits"])
        self.assertEqual(sum(a["hits"]),1000)
        self.assertTrue(all(0<=simulation_hit(0,i)<=6 for i in range(100)))
    def test_validation(self):
        for args in [("simulate",0,0),("enumerate",TOTAL+1,0),("simulate",1,-1)]:
            with self.assertRaises(ValueError): python_run(*args)
    @unittest.skipUnless((ROOT/"hpc/bin/c").is_file(),"native binaries not compiled")
    def test_native_cpu(self):
        for mode in ("simulate","enumerate"):
            result=benchmark(["python","c","cpp","openmp"],mode,10003,2**64-1,workers=3,repeats=1)
            self.assertTrue(result["histogram_agreement"])
            self.assertEqual(result["results"]["openmp"]["runs"][0]["workers"],3)
    @unittest.skipUnless((ROOT/"hpc/bin/mpi").is_file() and shutil.which("mpirun"),"MPI not available")
    def test_mpi(self):
        for mode in ("simulate","enumerate"):
            ref=python_run(mode,10003,42)["hits"]
            for ranks in (1,2):
                self.assertEqual(run("mpi",mode,10003,42,workers=ranks)["hits"],ref)
    @unittest.skipUnless(os.environ.get("MEGASENA_TEST_CUDA")=="1","requires explicit GPU test")
    def test_cuda(self):
        for mode in ("simulate","enumerate"):
            self.assertEqual(run("cuda",mode,10003,42)["hits"],python_run(mode,10003,42)["hits"])
