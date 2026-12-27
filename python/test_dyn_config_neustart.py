# Datei-Version: 1.00 (2026-12-27) - test_dyn_config_neustart.py
# ----------------------------------------------------------------------------------------------
# Name:           test_dyn_config_neustart.py
# Path:           test_dyn_config_neustart.py
# Version:        1.00
# Last Update:    2026-12-27
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-27  Neu: Nach dem Flashen: ~MLLERR beim ESP32 im Anlauf (M42_Dyn_Config 1.23), picotool-Abbruch nach dem Neustart des Pico (M08_ARDUINO 1.74)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_dyn_config_neustart.py

Echte Funktionen aus proggen/M42_Dyn_Config.py und proggen/M08_ARDUINO.py, Ersatz nur für die serielle Verbindung.
Nicht geprüft: echtes Gerät, PlatformIO-Lauf, Oberfläche."""
import ast
import os
import re
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

import headless.headless_dyn_config as DC  # noqa: E402
import proggen.M42_Dyn_Config as M42  # noqa: E402

SIG = "0123456789abcdef"
ERR = DC.DynConfigError("Fehler vom Geraet: MLLCFG")


class FakeLink:
    """Antworten der Reihe nach: eine Ausnahme wird ausgelöst, sonst zurückgegeben."""
    def __init__(self, answers):
        self.answers = list(answers)
        self.sent = 0

    def clear(self):
        pass

    def send(self, line):
        self.sent += 1

    def read(self, kind, timeout):
        answer = self.answers.pop(0) if self.answers else None
        if isinstance(answer, Exception):
            raise answer
        return answer

    def close(self):
        pass


class NachDemFlashenTests(unittest.TestCase):
    def run_flash(self, answers):
        link = FakeLink(answers)
        M42._state.update(blob=b"x" * 100, sig=SIG, pico=False, output=False)
        with mock.patch.object(DC, "Link", lambda *a, **k: link), \
                mock.patch.object(DC, "wait_for_port", lambda *a, **k: "COM3"), \
                mock.patch.object(DC, "parse_info", lambda msg: {"sig": SIG}), \
                mock.patch.object(DC, "query_info", lambda *a, **k: {"sig": SIG}), \
                mock.patch.object(M42, "_send_config") as send_config, \
                mock.patch.object(M42, "_out"), mock.patch.object(M42, "_status"), \
                mock.patch.object(M42.time, "sleep"):
            ok = M42.After_Full_Flash("COM3")
        return ok, link.sent, send_config.called

    def test_antwort_sofort(self):
        self.assertEqual(self.run_flash(["INFO"]), (True, 1, True))

    def test_fehler_im_anlauf_wird_wiederholt(self):
        self.assertEqual(self.run_flash([None, ERR, "INFO"]), (True, 3, True))

    def test_dauernder_fehler_bricht_nach_fuenf_anfragen_ab(self):
        self.assertEqual(self.run_flash([ERR] * 5), (False, 5, False))

    def test_not_supported_bricht_sofort_ab(self):
        err = DC.DynConfigNotSupported("Fehler vom Geraet: MLLCFG not supported")
        self.assertEqual(self.run_flash([err]), (False, 1, False))


def pico_upload_completed():
    with open(os.path.join(ROOT, "proggen", "M08_ARDUINO.py"), encoding="utf-8") as f:
        tree = ast.parse(f.read())
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "Pico_Upload_Completed")
    space = {"re": re}
    exec(compile(ast.Module([node], []), "M08", "exec"), space)
    return space["Pico_Upload_Completed"]


# Zeilen aus dem Protokoll vom 2026-12-27 11:32:10
CRASH = ["Verifying Flash:    [==============================]  100%",
         "terminate called after throwing an instance of 'picoboot::connection_error'",
         "  OK",
         "The device was rebooted to start the application.",
         "  what():  std::exception",
         "*** [upload] Error 3"]


class PicoAbbruchTests(unittest.TestCase):
    def setUp(self):
        self.done = pico_upload_completed()

    def test_abbruch_nach_neustart_gilt_als_gelungen(self):
        self.assertTrue(self.done(CRASH))

    def test_abbruch_ohne_neustart_bleibt_fehler(self):
        self.assertFalse(self.done([l for l in CRASH if "rebooted" not in l]))

    def test_abbruch_waehrend_der_pruefung_bleibt_fehler(self):
        self.assertFalse(self.done([l.replace("100%", "94%") for l in CRASH]))

    def test_anderer_fehler_bleibt_fehler(self):
        self.assertFalse(self.done(["No accessible RP2040 devices in BOOTSEL mode were found.", "*** [upload] Error 1"]))


if __name__ == "__main__":
    unittest.main()
