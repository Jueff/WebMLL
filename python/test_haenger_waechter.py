# Datei-Version: 1.01 (2026-12-21) - test_haenger_waechter.py
# ----------------------------------------------------------------------------------------------
# Name:           test_haenger_waechter.py
# Path:           test_haenger_waechter.py
# Version:        1.01
# Last Update:    2026-12-21
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-15  Neu: Haenger-Waechter (web_logging 1.07) schreibt bei stehender Ereignisschleife die Aufrufe der Threads in die Absturzdatei, einmal je Haenger
#   1.01  2026-12-21  Temp-Ordner über headless_tempdir.new_folder statt tempfile.mkdtemp: die Ordner werden beim Beenden und beim nächsten Start gelöscht (Zeilen mit # v1.01)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_haenger_waechter.py

Prueft pruefe_haenger aus _web/web_logging.py mit der echten Funktion und einer echten Absturzdatei im Testordner (kein Netz, keine Oberflaeche):
  * ohne Herzschlag (Ereignisschleife noch nicht gestartet) passiert nichts,
  * ein frischer Herzschlag loest nichts aus,
  * ein Herzschlag, der laenger als 5 s alt ist, schreibt einmal den Kopf und die Aufrufe der Threads (der Aufruf steht darin),
  * bleibt der Haenger bestehen, wird nicht erneut geschrieben,
  * nach einem frischen Herzschlag wird ein neuer Haenger wieder gemeldet.
"""
import os
import sys
import tempfile
from headless import headless_tempdir  # v1.01
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from _web import web_logging  # noqa: E402


class HaengerWaechterTest(unittest.TestCase):

    def setUp(self):
#        self.tmpdir = tempfile.mkdtemp(prefix="haenger_")  # v1.01 (entfallen)
        self.tmpdir = headless_tempdir.new_folder("haenger_")  # v1.01
        self.crash_path = os.path.join(self.tmpdir, "webmobaledlib-crash.log")
        self.crash_file = open(self.crash_path, "a", encoding="utf-8", buffering=1)
        self.saved = dict(web_logging._state)
        web_logging._state["crash_file"] = self.crash_file
        web_logging._state["heartbeat"] = None
        web_logging._state["stall_reported"] = False

    def tearDown(self):
        web_logging._state.clear()
        web_logging._state.update(self.saved)
        self.crash_file.close()
        for name in os.listdir(self.tmpdir):
            os.remove(os.path.join(self.tmpdir, name))
        os.rmdir(self.tmpdir)

    def _content(self):
        with open(self.crash_path, encoding="utf-8") as f:
            return f.read()

    def test_ohne_herzschlag_nichts(self):
        self.assertFalse(web_logging.pruefe_haenger(1000.0))
        self.assertEqual(self._content(), "")

    def test_frischer_herzschlag_nichts(self):
        web_logging._state["heartbeat"] = 1000.0
        self.assertFalse(web_logging.pruefe_haenger(1004.0))
        self.assertEqual(self._content(), "")

    def test_haenger_schreibt_einmal_die_aufrufe(self):
        web_logging._state["heartbeat"] = 1000.0
        self.assertTrue(web_logging.pruefe_haenger(1006.0))
        text = self._content()
        self.assertIn("Haenger erkannt", text)
        self.assertIn("pruefe_haenger", text)                      # faulthandler: der Aufruf dieser Funktion steht im Stack

    def test_anhaltender_haenger_wird_nicht_wiederholt(self):
        web_logging._state["heartbeat"] = 1000.0
        self.assertTrue(web_logging.pruefe_haenger(1006.0))
        size = os.path.getsize(self.crash_path)
        self.assertFalse(web_logging.pruefe_haenger(1010.0))
        self.assertFalse(web_logging.pruefe_haenger(1020.0))
        self.assertEqual(os.path.getsize(self.crash_path), size)

    def test_neuer_haenger_nach_erholung_wird_gemeldet(self):
        web_logging._state["heartbeat"] = 1000.0
        self.assertTrue(web_logging.pruefe_haenger(1006.0))
        web_logging._state["heartbeat"] = 1030.0                  # Ereignisschleife lebt wieder
        self.assertFalse(web_logging.pruefe_haenger(1031.0))
        web_logging._state["heartbeat"] = 1030.0
        self.assertTrue(web_logging.pruefe_haenger(1040.0))       # neuer Haenger
        self.assertEqual(self._content().count("Haenger erkannt"), 2)

    def test_ohne_offene_absturzdatei_kein_Fehler(self):
        web_logging._state["crash_file"] = None
        web_logging._state["heartbeat"] = 1000.0
        self.assertTrue(web_logging.pruefe_haenger(1006.0))


if __name__ == "__main__":
    unittest.main(verbosity=2)
