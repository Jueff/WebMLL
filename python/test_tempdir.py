"""Tests für headless_tempdir: gemeinsamer, aufgeräumter Temp-Ordner (mll_dl_, mll_up_, mll_pcf_)."""
import os
import shutil
import sys
import tempfile
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from headless import headless_tempdir as T


class TempDirTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="mll_tdtest_")
        T._run_dir = None
        T._cleaned = False

    def tearDown(self):
        T.remove_run_dir()
        shutil.rmtree(self.root, ignore_errors=True)

    def _alt(self, name, stunden):
        path = os.path.join(self.root, name)
        os.makedirs(path)
        t = time.time() - stunden * 3600
        os.utime(path, (t, t))
        return path

    def test_new_folder_liegt_im_laufordner(self):
        a = T.new_folder("mll_dl_", self.root)
        b = T.new_folder("mll_up_", self.root)
        self.assertTrue(os.path.isdir(a) and os.path.isdir(b))
        self.assertEqual(os.path.dirname(a), T.run_dir(self.root))
        self.assertTrue(os.path.basename(a).startswith("mll_dl_"))
        self.assertTrue(os.path.basename(T.run_dir(self.root)).startswith(T.RUN_PREFIX))
        self.assertEqual(os.listdir(self.root), [os.path.basename(T.run_dir(self.root))])

    def test_remove_run_dir(self):
        a = T.new_folder("mll_dl_", self.root)
        T.remove_run_dir()
        self.assertFalse(os.path.exists(a))
        self.assertEqual(os.listdir(self.root), [])

    def test_alte_ordner_werden_beim_ersten_aufruf_geloescht(self):
        alt = [self._alt(n, 48) for n in ("mll_pcf_ab12", "mll_pcf_zip_cd34", "mll_dl_x", "mll_up_y", "mll_run_old")]
        neu = self._alt("mll_pcf_neu", 1)
        fremd = self._alt("mll_test_alt", 48)                  # Ordner der Tests: nie anfassen
        T.new_folder("mll_dl_", self.root)
        for p in alt:
            self.assertFalse(os.path.exists(p), p)
        self.assertTrue(os.path.exists(neu))
        self.assertTrue(os.path.exists(fremd))

    def test_cleanup_old_zaehlt(self):
        self._alt("mll_pcf_1", 30)
        self._alt("mll_pcf_2", 30)
        self._alt("mll_pcf_3", 2)
        self.assertEqual(T.cleanup_old(self.root), 2)

    def test_laufordner_wird_neu_angelegt_wenn_weg(self):
        a = T.run_dir(self.root)
        shutil.rmtree(a)
        b = T.new_folder("mll_dl_", self.root)
        self.assertTrue(os.path.isdir(b))


if __name__ == "__main__":
    unittest.main()
