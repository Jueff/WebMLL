# Datei-Version: 1.03 (2026-12-30) - test_dyn_config_zeitstempel.py
# ----------------------------------------------------------------------------------------------
# Name:           test_dyn_config_zeitstempel.py
# Path:           test_dyn_config_zeitstempel.py
# Version:        1.03
# Last Update:    2026-12-30
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.03  2026-12-30  Blätter im Wechsel behalten ihren Zeitstempel, eine nicht beschreibbare Merkdatei hält das Hochladen nicht auf
#   1.02  2026-12-29  Zeitstempel wird festgehalten (headless_dyn_config 1.23 apply_start_stamp): stable_blob_crc und _LAST_SENT entfallen, die Tests pruefen den Zeitstempel selbst
#   1.01  2026-12-24  Version 6.66 (Issue 241, Schritt D): ohne no_tk
#   1.00  2026-12-21  Neu: Schnelles Update uebertraegt eine unveraenderte Konfiguration nicht noch einmal, wenn sich nur Datum und Uhrzeit der Startmeldung unterscheiden
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_dyn_config_zeitstempel.py

Benutzt die echten Funktionen headless_dyn_config.apply_start_stamp und M42_Dyn_Config._try_config_once.
Ersetzt werden nur der Anschluss (Link), die Antwort auf INFO, das Senden und die Ausgabe. Nicht geprueft: echte Hardware."""
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
os.environ.setdefault("MLL_HEADLESS", "1")


import headless.headless_dyn_config as DC  # noqa: E402
import proggen.M42_Dyn_Config as M42  # noqa: E402

SIG = "0123456789abcdef"


def header(minute, extra=b""):
    """Kopfdatei mit der Startmeldung '... 3.6.0 29.12.26 23:<minute>' (wie in M06_Write_Header)"""
    msg = b"LEDs_AutoProg Ver 3: PICO 3.6.0 29.12.26 23:%02d" % minute
    return (b'// File creation: 29.12.26 23:%02d\n' % minute + b'#define START_MSG "' + msg + b'"\n'
            + b'#define MLL_P_START_MSG "' + msg + b'"\n' + extra)


def blob_of(raw_header):
    """Die Konfigurationsdatei enthaelt nur die Zeilen ab MLL_P_START_MSG (nicht den Kommentar 'File creation')"""
    return DC.pack_blob(b"\x01\x02\x03", b"", b"", b"", b"", 1, SIG, raw_header.split(b"\n", 2)[2])


class StampTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.stamp_file = os.path.join(self.dir, "startmeldung.json")

    def test_same_header_at_another_minute_keeps_the_first_stamp(self):
        first = DC.apply_start_stamp(header(20), self.stamp_file)
        later = DC.apply_start_stamp(header(21), self.stamp_file)
        self.assertIn(b"23:20", first)
        self.assertEqual(blob_of(first), blob_of(later))                                    # die Konfiguration ist gleich (der Kommentar 'File creation' steht nicht darin)
        self.assertEqual(DC.blob_crc(blob_of(first)), DC.blob_crc(blob_of(later)))

    def test_stamp_survives_a_restart(self):                                               # neue Aufrufe, gleiche Datei auf der Platte
        DC.apply_start_stamp(header(20), self.stamp_file)
        self.assertIn(b"23:20", DC.apply_start_stamp(header(40), self.stamp_file))

    def test_changed_configuration_gets_the_new_stamp(self):
        DC.apply_start_stamp(header(20), self.stamp_file)
        changed = DC.apply_start_stamp(header(21, extra=b"#define X 1\n"), self.stamp_file)
        self.assertIn(b"23:21", changed)
        self.assertIn(b"23:21", DC.apply_start_stamp(header(22, extra=b"#define X 1\n"), self.stamp_file))  # danach gilt er als gemerkt

    def test_two_sheets_in_turn_keep_their_stamps(self):  # v1.03
        DC.apply_start_stamp(header(20), self.stamp_file)
        DC.apply_start_stamp(header(21, extra=b"#define X 1\n"), self.stamp_file)
        self.assertIn(b"23:20", DC.apply_start_stamp(header(22), self.stamp_file))
        self.assertIn(b"23:21", DC.apply_start_stamp(header(23, extra=b"#define X 1\n"), self.stamp_file))

    def test_only_the_last_headers_are_kept(self):  # v1.03
        for nr in range(DC.STAMPS_KEPT + 1):
            DC.apply_start_stamp(header(20, extra=b"#define X %d\n" % nr), self.stamp_file)
        self.assertIn(b"23:40", DC.apply_start_stamp(header(40, extra=b"#define X 0\n"), self.stamp_file))
        self.assertIn(b"23:20", DC.apply_start_stamp(header(40, extra=b"#define X 5\n"), self.stamp_file))

    def test_broken_or_unwritable_file_does_not_stop(self):  # v1.03
        with open(self.stamp_file, "w") as fh:
            fh.write('["kaputt"]')
        self.assertIn(b"23:20", DC.apply_start_stamp(header(20), self.stamp_file))
        with mock.patch("headless.headless_safe_file.write_json", side_effect=PermissionError("gesperrt")), self.assertLogs(level="WARNING"):
            self.assertIn(b"23:33", DC.apply_start_stamp(header(33, extra=b"#define Y\n"), self.stamp_file))

    def test_header_without_a_stamp_is_unchanged(self):
        raw = b"#define X 1\n"
        self.assertEqual(DC.apply_start_stamp(raw, self.stamp_file), raw)
        self.assertFalse(os.path.exists(self.stamp_file))


class HeaderFileTests(unittest.TestCase):
    """Der Zeitstempel wird beim Speichern jeder Kopfdatei festgehalten (M06 _Stable_Start_Stamp)"""

    def setUp(self):
        import proggen.M06_Write_Header as M06
        self.M06 = M06
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, True)
        self.name = os.path.join(self.root, "Projekt", "LEDs_AutoProg", "LEDs_AutoProg.h")
        os.makedirs(os.path.dirname(self.name))

    def save(self, minute, extra=b""):
        with open(self.name, "wb") as fh:
            fh.write(header(minute, extra))
        self.M06._Stable_Start_Stamp(self.name)
        with open(self.name, "rb") as fh:
            return fh.read()

    def test_unchanged_header_keeps_its_stamp_and_file_creation_time(self):
        first = self.save(20)
        self.assertEqual(first, self.save(21))
        self.assertIn(b"// File creation: 29.12.26 23:20", first)

    def test_changed_header_gets_the_new_stamp(self):
        self.save(20)
        self.assertIn(b"23:21", self.save(21, extra=b"#define X 3\n"))


class Device:
    """Das Geraet: meldet die Pruefsumme der zuletzt empfangenen Konfiguration auf INFO"""

    def __init__(self, blob=None):
        self.blob, self.sent = blob, []

    def info(self, *_a, **_k):
        return {"sig": SIG, "valid": "1" if self.blob else "0", "cfg": "%08x" % DC.blob_crc(self.blob) if self.blob else "00000000"}

    def send(self, link, blob, host="", password=""):
        self.blob = blob
        self.sent.append(blob)


class FastUpdateTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.stamp_file = os.path.join(self.dir, "startmeldung.json")
        self.dev = Device()
        self.out = []
        patches = [mock.patch.object(M42.DC, "Link", lambda *a, **k: mock.Mock()), mock.patch.object(M42.DC, "query_info", self.dev.info),
                   mock.patch.object(M42, "_send_config", self.dev.send), mock.patch.object(M42, "_status", lambda *a, **k: None),
                   mock.patch.object(M42, "_out", lambda text, *a, **k: self.out.append(text))]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        M42._state.update(sig=SIG, pico=True, already_current=False)

    def prepare(self, minute, extra=b""):
        """So entsteht die Konfiguration in Finalize: Kopfdatei mit Zeitstempel, dann die Konfigurationsdatei"""
        return blob_of(DC.apply_start_stamp(header(minute, extra), self.stamp_file))

    def run_fast(self, blob, port="COM7"):
        M42._state["blob"] = blob
        M42._state["already_current"] = False
        self.assertTrue(M42._try_config_once(port))
        return M42._state["already_current"]

    def test_unchanged_configuration_is_not_sent_again_in_another_minute(self):  # der Fall aus dem Protokoll
        self.assertFalse(self.run_fast(self.prepare(20)))                                  # erste Uebertragung
        self.assertEqual(len(self.dev.sent), 1)
        self.assertTrue(self.run_fast(self.prepare(21)))                                   # eine Minute spaeter: schon aktuell
        self.assertTrue(self.run_fast(self.prepare(25)))
        self.assertEqual(len(self.dev.sent), 1)

    def test_changed_configuration_is_sent(self):
        self.run_fast(self.prepare(20))
        self.assertFalse(self.run_fast(self.prepare(21, extra=b"#define X 2\n")))
        self.assertEqual(len(self.dev.sent), 2)

    def test_identical_file_is_current_without_history(self):
        self.dev.blob = self.prepare(20)
        self.assertTrue(self.run_fast(self.prepare(30)))
        self.assertEqual(self.dev.sent, [])


if __name__ == "__main__":
    unittest.main()
