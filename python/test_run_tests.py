# Datei-Version: 1.01 (2026-12-30) - test_run_tests.py
# ----------------------------------------------------------------------------------------------
# Name:           test_run_tests.py
# Path:           test_run_tests.py
# Version:        1.01
# Last Update:    2026-12-30
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-30  Firmware-Build nur mit --firmware oder beim Namen. Zeilen mit '# v1.01'
#   1.00  2026-12-29  Neu: run_tests.py mit gleichzeitigen Dateien (Wiederholung, eigener Datenordner, Zeitgrenze)
# ----------------------------------------------------------------------------------------------
"""run_tests.py startet echte kleine Testdateien aus einem temporären Ordner."""
import contextlib
import io
import os
import tempfile
import time
import unittest
from unittest import mock

import run_tests

KOPF = "import os, subprocess, sys, time, unittest\nclass T(unittest.TestCase):\n    def test_x(self):\n"


class RunTestsTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(temp.cleanup)
        self.ordner = temp.name
        for patch in (mock.patch.object(run_tests, "HERE", self.ordner), mock.patch.object(run_tests, "TIMES_FILE", os.path.join(self.ordner, "zeiten.json")),
                      mock.patch.object(run_tests, "package_differences", return_value=[]), mock.patch.dict(os.environ)):
            patch.start()
            self.addCleanup(patch.stop)
        os.environ.pop("MLL_DATA_DIR", None)

    def datei(self, name, *zeilen):
        with open(os.path.join(self.ordner, name + ".py"), "w", encoding="utf-8") as handle:
            handle.write(KOPF + "".join("        %s\n" % zeile for zeile in zeilen))

    def lesen(self, name):
        with open(os.path.join(self.ordner, name), encoding="utf-8") as handle:
            return handle.read()

    def lauf(self, *argumente):
        ausgabe = io.StringIO()
        with contextlib.redirect_stdout(ausgabe):
            code = run_tests.main(list(argumente))
        return code, ausgabe.getvalue()

    def test_wiederholung(self):
        """Wer erst im zweiten Lauf besteht, zählt als bestanden und wird genannt; wer zweimal scheitert, ist fehlgeschlagen"""
        self.datei("test_gut", "pass")
        self.datei("test_wackelig", "neu = not os.path.exists('marke')", "open('marke', 'w').close()", "self.assertFalse(neu)")
        code, text = self.lauf("--jobs", "2")
        self.assertEqual(code, 0, text)
        self.assertIn("Erst im 2. Lauf bestanden: test_wackelig", text)
        self.datei("test_kaputt", "self.fail('absichtlich')")
        code, text = self.lauf("--jobs", "2")
        self.assertEqual(code, 1, text)
        self.assertIn("Fehlgeschlagen: test_kaputt", text)
        self.assertNotIn("Erst im 2. Lauf", text)

    def test_eigener_datenordner(self):
        for name in ("a", "b"):
            self.datei("test_" + name, "open('%s.txt', 'w', encoding='utf-8').write(os.environ['MLL_DATA_DIR'])" % name)
        code, text = self.lauf("--jobs", "2")
        self.assertEqual(code, 0, text)
        ordner = [self.lesen("a.txt"), self.lesen("b.txt")]
        self.assertNotEqual(*ordner)
        self.assertEqual([os.path.exists(o) for o in ordner], [False, False])

    def test_zeitgrenze_beendet_kindprozesse(self):
        kind = "import time\nwhile True:\n    open('puls', 'a').write('x')\n    time.sleep(0.05)\n"
        self.datei("test_haengt", "subprocess.run([sys.executable, '-c', %r])" % kind)
        self.assertEqual(run_tests.run_one("test_haengt", 5)[0], "ZEIT")
        puls = os.path.join(self.ordner, "puls")
        vorher = os.path.getsize(puls)
        time.sleep(0.5)
        self.assertEqual(os.path.getsize(puls), vorher, "der Kindprozess läuft noch")

    def test_firmware_build_nur_auf_wunsch(self):  # v1.01
        self.datei("test_firmware_build", "open('gebaut', 'w').close()")  # v1.01
        self.datei("test_firmware_seite", "pass")  # v1.01
        marke = os.path.join(self.ordner, "gebaut")  # v1.01
        for argumente in ((), ("firmware",)):  # v1.01
            code, text = self.lauf(*argumente)  # v1.01
            self.assertEqual(code, 0, text)  # v1.01
            self.assertIn("Ausgelassen: test_firmware_build", text)  # v1.01
            self.assertFalse(os.path.exists(marke))  # v1.01
        for argumente in (("--firmware",), ("firmware_build",)):  # v1.01
            code, text = self.lauf(*argumente)  # v1.01
            self.assertEqual(code, 0, text)  # v1.01
            self.assertTrue(os.path.exists(marke), text)  # v1.01
            os.remove(marke)  # v1.01


if __name__ == "__main__":
    unittest.main()
