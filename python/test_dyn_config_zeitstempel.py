# Datei-Version: 1.01 (2026-12-24) - test_dyn_config_zeitstempel.py
# ----------------------------------------------------------------------------------------------
# Name:           test_dyn_config_zeitstempel.py
# Path:           test_dyn_config_zeitstempel.py
# Version:        1.01
# Last Update:    2026-12-24
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-24  Version 6.66 (Issue 241, Schritt D): ohne no_tk
#   1.00  2026-12-21  Neu: Schnelles Update überträgt eine unveränderte Konfiguration nicht noch einmal, wenn sich nur Datum und Uhrzeit der Startmeldung unterscheiden
#                     (headless_dyn_config 1.14 stable_blob_crc, M42_Dyn_Config 1.21 _LAST_SENT)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_dyn_config_zeitstempel.py

Benutzt die echten Funktionen M42_Dyn_Config._try_config_once und headless_dyn_config.stable_blob_crc / pack_blob. Ersetzt werden nur der Anschluss (Link), die Antwort auf INFO und
das Senden (das Geraet merkt sich die Prüfsumme der zuletzt gesendeten Datei) sowie die Ausgabe. Nicht geprüft: echte Hardware."""
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
os.environ.setdefault("MLL_HEADLESS", "1")


import headless.headless_dyn_config as DC  # noqa: E402
import proggen.M42_Dyn_Config as M42  # noqa: E402

SIG = "0123456789abcdef"


def make_blob(minute, config=b"\x01\x02\x03"):
    """Konfigurationsdatei mit der Startmeldung '... 3.6.0 21.12.26 23:<minute>' als letztem Feld der Parameter"""
    params = b"29\x00LEDs_AutoProg Ver 3: PICO 3.6.0 21.12.26 23:%02d\x00" % minute
    return DC.pack_blob(config, b"", b"", b"", b"", 1, SIG, params)


class Device:
    """Das Geraet: merkt sich die zuletzt gesendete Datei und meldet ihre Prüfsumme auf INFO"""

    def __init__(self, blob=None):
        self.blob, self.sent = blob, []

    def info(self, *_a, **_k):
        return {"sig": SIG, "valid": "1" if self.blob else "0", "cfg": "%08x" % DC.blob_crc(self.blob) if self.blob else "00000000"}

    def send(self, link, blob, host="", password=""):
        self.blob = blob
        self.sent.append(blob)


class StableCrcTests(unittest.TestCase):
    def test_only_the_time_differs(self):
        a, b = make_blob(20), make_blob(21)
        self.assertNotEqual(DC.blob_crc(a), DC.blob_crc(b))
        self.assertEqual(DC.stable_blob_crc(a), DC.stable_blob_crc(b))

    def test_other_content_differs(self):
        self.assertNotEqual(DC.stable_blob_crc(make_blob(20)), DC.stable_blob_crc(make_blob(20, config=b"\x01\x02\x04")))
        other_text = DC.pack_blob(b"\x01\x02\x03", b"", b"", b"", b"", 1, SIG, b"29\x00LEDs_AutoProg Ver 3: PICO 3.6.1 21.12.26 23:20\x00")
        self.assertNotEqual(DC.stable_blob_crc(make_blob(20)), DC.stable_blob_crc(other_text))     # andere Bibliotheksversion in der Startmeldung

    def test_blob_without_a_time_stamp_is_still_comparable(self):
        blob = DC.pack_blob(b"\x01", b"", b"", b"", b"", 1, SIG, b"")
        self.assertEqual(DC.stable_blob_crc(blob), DC.stable_blob_crc(bytes(blob)))


class FastUpdateTests(unittest.TestCase):
    def setUp(self):
        M42._LAST_SENT.clear()
        self.addCleanup(M42._LAST_SENT.clear)
        self.dev = Device()
        self.out = []
        patches = [mock.patch.object(M42.DC, "Link", lambda *a, **k: mock.Mock()), mock.patch.object(M42.DC, "query_info", self.dev.info),
                   mock.patch.object(M42, "_send_config", self.dev.send), mock.patch.object(M42, "_status", lambda *a, **k: None),
                   mock.patch.object(M42, "_out", lambda text, *a, **k: self.out.append(text))]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        M42._state.update(sig=SIG, pico=True, already_current=False)

    def run_fast(self, blob, port="COM7"):
        M42._state["blob"] = blob
        M42._state["already_current"] = False
        self.assertTrue(M42._try_config_once(port))
        return M42._state["already_current"]

    def test_unchanged_configuration_is_not_sent_again_when_only_the_time_changed(self):  # der Fall aus dem Protokoll (zweimal Blattwechsel, Setup uebertragen)
        self.assertFalse(self.run_fast(make_blob(20)))                                     # erste Uebertragung
        self.assertEqual(len(self.dev.sent), 1)
        self.assertTrue(self.run_fast(make_blob(21)))                                      # eine Minute spaeter, sonst nichts geaendert: schon aktuell
        self.assertEqual(len(self.dev.sent), 1)
        self.assertTrue(self.run_fast(make_blob(25)))                                      # und wieder
        self.assertEqual(len(self.dev.sent), 1)

    def test_changed_configuration_is_sent(self):
        self.run_fast(make_blob(20))
        self.assertFalse(self.run_fast(make_blob(21, config=b"\x01\x02\x04")))
        self.assertEqual(len(self.dev.sent), 2)
        self.assertTrue(self.run_fast(make_blob(22, config=b"\x01\x02\x04")))              # danach gilt die neue als zuletzt uebertragen
        self.assertEqual(len(self.dev.sent), 2)

    def test_device_changed_by_someone_else_is_sent_again(self):                           # im Geraet steht nicht, was zuletzt von hier kam
        self.run_fast(make_blob(20))
        self.dev.blob = make_blob(20, config=b"\x09")
        self.assertFalse(self.run_fast(make_blob(21)))
        self.assertEqual(len(self.dev.sent), 2)

    def test_other_port_is_sent(self):
        self.run_fast(make_blob(20), "COM7")
        self.dev.blob = None                                                               # anderes Geraet am anderen Anschluss
        self.assertFalse(self.run_fast(make_blob(21), "COM9"))
        self.assertEqual(len(self.dev.sent), 2)

    def test_identical_file_is_current_without_history(self):                             # wie bisher: gleiche Pruefsumme im Geraet
        blob = make_blob(20)
        self.dev.blob = blob
        self.assertTrue(self.run_fast(blob))
        self.assertEqual(self.dev.sent, [])
        self.assertTrue(self.run_fast(make_blob(30)))                                      # danach reicht auch ein anderer Zeitstempel
        self.assertEqual(self.dev.sent, [])


if __name__ == "__main__":
    unittest.main()
