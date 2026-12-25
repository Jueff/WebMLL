# Datei-Version: 1.02 (2026-12-21) - test_dyn_config_nofallback.py
# ----------------------------------------------------------------------------------------------
# Name:           test_dyn_config_nofallback.py
# Path:           test_dyn_config_nofallback.py
# Version:        1.02
# Last Update:    2026-12-21
# Author:         Jürgen Winkler, Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2026-12-21  Umgebung um _LAST_SENT ergaenzt (M42 1.21, Zeitstempel der Startmeldung). Zeilen mit '# v1.02'
#   1.01  2026-12-19  Issue 239: Umgebung um _not_supported, NOT_SUPPORTED_MSG und DynConfigNotSupported ergaenzt (M42 1.20); neue Tests: 'MLLCFG not supported' ueber WLAN nur ein Versuch, USB gleiche Meldung. Zeilen mit '# v1.01'
#   1.00  2026-12-14  Neu: passt die Firmware im Geraet und scheitert nur die Uebertragung der Konfiguration, gibt es kein ganzes Programm (M42 1.16); sonst bleibt der Rueckfall
import ast
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "headless"))
import headless_dyn_config as DC  # noqa: E402

SIG = "0123456789abcdef"
# NAMES = {"ConfigSendError", "Send_Failed", "_send_failed", "_fallback", "_wlan_attempts", "_try_config_once"}  # v1.01 (entfallen)
NAMES = {"ConfigSendError", "Send_Failed", "_send_failed", "_fallback", "_wlan_attempts", "_try_config_once", "_not_supported"}  # v1.01


def load_m42(info, send_error=None, open_error=None, info_error=None):  # v1.01
    """Die echten Funktionen aus M42_Dyn_Config.py mit nachgebildeter Umgebung (Anschluss, Geraet)."""
    source = Path(__file__).with_name("proggen") / "M42_Dyn_Config.py"
    body = [n for n in ast.parse(source.read_text(encoding="utf-8")).body
            if (isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in NAMES)]
    backend = MagicMock()
    backend.DynConfigError = DC.DynConfigError
    backend.DynConfigNotSupported = DC.DynConfigNotSupported  # v1.01
    if info_error is not None:  # v1.01
        backend.query_info.side_effect = info_error  # v1.01
    backend.blob_crc.return_value = 1
    backend.query_info.return_value = info
    if send_error is not None:
        backend.send_blob.side_effect = send_error
    if open_error is not None:
        backend.Link.side_effect = open_error
    state = {"blob": b"blob", "sig": SIG, "pico": False, "lines": [], "fallback": False, "send_failed": ""}
    env = dict(DC=backend, _state=state, log=MagicMock(), _status=MagicMock(), time=MagicMock(), _restore_title=MagicMock(),
               _t=lambda text, **kw: text.format(**kw), _progress=lambda: MagicMock(), _out=MagicMock())
    env["NOT_SUPPORTED_MSG"] = "Firmware ohne schnelle Konfiguration"  # v1.01
    env["_LAST_SENT"] = {}  # v1.02
    env["_send_config"] = lambda link, blob, host="", password="": backend.send_blob(link, blob)
    exec(compile(ast.Module(body=body, type_ignores=[]), str(source), "exec"), env)
    return env, backend


class NoFallbackTests(unittest.TestCase):
    def test_wlan_not_supported_ein_versuch(self):  # v1.01: Issue 239
        env, backend = load_m42(None, info_error=DC.DynConfigNotSupported("Fehler vom Geraet: MLLCFG not supported"))
        self.assertFalse(env["_wlan_attempts"](lambda: env["_try_config_once"]("mobaledlib.local", host="mobaledlib.local", password="x")))
        self.assertEqual(backend.query_info.call_count, 1)
        self.assertTrue(env["_state"]["fallback"])
        env["time"].sleep.assert_not_called()
        env["_out"].assert_any_call("Firmware ohne schnelle Konfiguration")

    def test_usb_not_supported_gleiche_meldung(self):  # v1.01: Issue 239
        env, backend = load_m42(None, info_error=DC.DynConfigNotSupported("Fehler vom Geraet: MLLCFG not supported"))
        self.assertFalse(env["_try_config_once"]("COM9"))
        self.assertTrue(env["_state"]["fallback"])
        self.assertEqual(env["_state"]["send_failed"], "")
        env["_out"].assert_any_call("Firmware ohne schnelle Konfiguration")

    def test_usb_firmware_passt_uebertragung_scheitert(self):
        env, _ = load_m42(dict(sig=SIG, valid="0"), send_error=DC.DynConfigNoAnswer("Keine Antwort auf DATA 96"))
        self.assertFalse(env["_try_config_once"]("COM9"))
        self.assertFalse(env["_state"]["fallback"])
        text = env["Send_Failed"]()
        self.assertIn("Keine Antwort auf DATA 96", text)
        self.assertIn("unverändert", text)
        self.assertEqual(env["Send_Failed"](), "")

    def test_usb_ohne_antwort_auf_info_bleibt_rueckfall(self):
        env, _ = load_m42(None)
        self.assertFalse(env["_try_config_once"]("COM9"))
        self.assertTrue(env["_state"]["fallback"])
        self.assertEqual(env["Send_Failed"](), "")

    def test_usb_falsche_signatur_bleibt_rueckfall(self):
        env, _ = load_m42(dict(sig="ffffffffffffffff", valid="0"))
        self.assertFalse(env["_try_config_once"]("COM9"))
        self.assertTrue(env["_state"]["fallback"])
        self.assertEqual(env["Send_Failed"](), "")

    def test_usb_anschluss_nicht_zu_oeffnen_bleibt_rueckfall(self):
        env, _ = load_m42(None, open_error=OSError("busy"))
        self.assertFalse(env["_try_config_once"]("COM9"))
        self.assertTrue(env["_state"]["fallback"])

    def test_wlan_kein_rueckfall_nach_drei_versuchen(self):
        env, _ = load_m42(dict(sig=SIG, valid="0"), send_error=DC.DynConfigNoAnswer("Keine Antwort auf DATA 0"))
        env["DC"].TcpLink.return_value = MagicMock()
        result = env["_wlan_attempts"](lambda: env["_try_config_once"]("h", host="h", password="p"))
        self.assertFalse(result)
        self.assertFalse(env["_state"]["fallback"])
        self.assertIn("Keine Antwort auf DATA 0", env["Send_Failed"]())

    def test_wlan_signatur_falsch_bleibt_rueckfall(self):
        env, _ = load_m42(dict(sig="ffffffffffffffff", valid="0"))
        result = env["_wlan_attempts"](lambda: env["_try_config_once"]("h", host="h", password="p"))
        self.assertFalse(result)
        self.assertTrue(env["_state"]["fallback"])

    def test_wlan_ohne_antwort_auf_info_bleibt_rueckfall(self):
        env, _ = load_m42(None)
        result = env["_wlan_attempts"](lambda: env["_try_config_once"]("h", host="h", password="p"))
        self.assertFalse(result)
        self.assertTrue(env["_state"]["fallback"])
        self.assertEqual(env["Send_Failed"](), "")


if __name__ == "__main__":
    unittest.main()
