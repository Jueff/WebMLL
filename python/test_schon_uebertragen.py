# Datei-Version: 1.03 (2026-12-28) - test_schon_uebertragen.py
# ----------------------------------------------------------------------------------------------
# Name:           test_schon_uebertragen.py
# Path:           test_schon_uebertragen.py
# Version:        1.03
# Last Update:    2026-12-28
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.03  2026-12-28  Gemeinsames schnelles Update aus M08 (Issue 65, Schritt 4). Zeilen mit '# v1.03'
#   1.02  2026-12-28  ESP32-Setup steht in proggen/M43_ESP32_OTA.py (Issue 65, Schritt 3)
#   1.01  2026-12-24  Version 6.66 (Issue 241, Schritt D): ohne no_tk
#   1.00  2026-12-17  Neu (6.41): Schnelles Update, Konfiguration schon aktuell: M42.Already_Current (einmal lesbar), web_log.hold_open
#                     (Fenster bleibt mindestens 10 s offen, auch bei 'sofort schliessen'), M08.Show_Already_Current (Meldung 10 s), Uebersetzung
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_schon_uebertragen.py

Nicht geprueft: das echte Fenster im Browser und ein Upload mit Hardware."""
import ast
import os
import re
import sys
import textwrap
import types
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
try:
    import serial  # noqa: F401
except ImportError:
    sys.modules["serial"] = mock.MagicMock()

import test_dyn_config as T  # noqa: E402  Ersatzgeraet, Ausgabefenster und Controller
import headless.headless_dyn_config as DC  # noqa: E402

TEXT = "Schon übertragen: Die Konfiguration in der LichtMaschine ist schon aktuell. Es wurde nichts übertragen."


class AlreadyCurrentTests(unittest.TestCase):
    def test_flag_only_when_nothing_transferred(self):
        import proggen.M42_Dyn_Config as M42
        blob = DC.pack_blob(bytes(i % 251 for i in range(3000)), bytes(300), bytes(40), bytes(80), bytes(9), 123, T.SIG)
        page = T.FakePage()
        M42._state.update(blob=blob, sig=T.SIG, pico=False, output=False, already_current=False)
        dev = T.FakeDevice(T.SIG)
        with mock.patch.object(M42.PG, "global_controller", T.FakeController(page), create=True), \
                mock.patch.object(T.serial, "Serial", lambda *a, **k: dev), mock.patch.object(M42.P01, "set_statusmessage", lambda *a, **k: None):
            self.assertTrue(M42.Try_Config_Only("COM9"))
            self.assertFalse(M42.Already_Current(), "erster Lauf hat uebertragen")
            self.assertTrue(M42.Try_Config_Only("COM9"))
            self.assertIn("schon aktuell", page.text())
            self.assertTrue(M42.Already_Current(), "zweiter Lauf: schon aktuell")
            self.assertFalse(M42.Already_Current(), "nur einmal geliefert")
            M42._state["already_current"] = True              # Rest eines frueheren Laufs
            dev.sig = "1111111111111111"
            self.assertFalse(M42.Try_Config_Only("COM9"))
            self.assertFalse(M42.Already_Current(), "Rueckfall: kein Hinweis")


class FakeLoop:
    def __init__(self):
        self.later = []

    def call_soon_threadsafe(self, fn):
        fn()

    def call_later(self, seconds, fn):
        self.later.append(seconds)
        return mock.MagicMock()


class HoldOpenTests(unittest.TestCase):
    def make_log(self):
        from _web import web_log
        log = web_log.WebLog(None)
        log._loop = FakeLoop()
        log._dialog = types.SimpleNamespace(value=True, close=lambda: None)
        log._request_flush = lambda: None
        return log

    def test_without_hold(self):
        log = self.make_log()
        log.close_later(0)
        self.assertEqual(log._loop.later, [0])

    def test_hold_wins_over_sofort(self):
        log = self.make_log()
        log.hold_open(10)
        log.close_later(0)                                     # Einstellung 'sofort'
        self.assertEqual(log._loop.later, [10])
        log.close_later(30)                                    # laengere Einstellung bleibt
        self.assertEqual(log._loop.later[-1], 30)

    def test_new_run_clears_hold(self):
        log = self.make_log()
        log.hold_open(10)
        log._on_loop = lambda fn: None
        log.delete_text_from_textwindow()
        log.close_later(0)
        self.assertEqual(log._loop.later, [0])


class ShowAlreadyCurrentTests(unittest.TestCase):
    def test_hold_and_notify(self):
        with open(os.path.join(ROOT, "proggen", "M08_ARDUINO.py"), encoding="utf-8") as fh:
            src = fh.read()
        found = [n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.FunctionDef) and n.name == "Show_Already_Current"]
        self.assertEqual(len(found), 1)
        calls = []
        weblog = types.SimpleNamespace(hold_open=lambda s: calls.append(("hold", s)))
        dialogs = types.SimpleNamespace(notify=lambda text, type="info", seconds=10: calls.append(("notify", text, type, seconds)))
        web_pkg = types.ModuleType("_web")
        web_pkg.web_dialogs = dialogs
        env = {"ALREADY_CURRENT_SECONDS": 10, "M09": types.SimpleNamespace(Get_Language_Str=lambda t: t),
               "upload_logger": mock.MagicMock(), "PG": types.SimpleNamespace(global_controller=types.SimpleNamespace(weblog=weblog))}
        exec(textwrap.dedent(ast.get_source_segment(src, found[0])), env)
        with mock.patch.dict(sys.modules, {"_web": web_pkg, "_web.web_dialogs": dialogs}):
            env["Show_Already_Current"]()
        self.assertEqual(calls[0], ("hold", 10))
        self.assertEqual(calls[1], ("notify", TEXT, "positive", 10))
        self.assertIn("ALREADY_CURRENT_SECONDS = 10", src)

    def test_both_paths_call_it(self):
        with open(os.path.join(ROOT, "proggen", "M08_ARDUINO.py"), encoding="utf-8") as fh:
            src = fh.read()
        with open(os.path.join(ROOT, "proggen", "M43_ESP32_OTA.py"), encoding="utf-8") as fh:  # v1.02: ESP32-Setup
            src += fh.read()
        self.assertEqual(src.count("if M42.Already_Current():"), 1, "nur in Run_Fast_Update")  # v1.03
        self.assertEqual(len(re.findall(r"= (?:M08\.)?Run_Fast_Update\(", src)), 2, "USB (Setup uebertragen) und ESP32-Setup")  # v1.03


class TranslationTests(unittest.TestCase):
    def test_all_languages(self):
        sys.modules.setdefault("nicegui", mock.MagicMock())
        import _web.web_i18n as I
        for nr in range(1, 7):
            with I.use_language(nr):
                res = I.tr(TEXT)
                self.assertNotEqual(res, TEXT)
                self.assertIn("LichtMaschine", res)


if __name__ == "__main__":
    unittest.main(verbosity=1)
