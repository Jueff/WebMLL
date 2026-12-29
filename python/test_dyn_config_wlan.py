# Datei-Version: 1.14 (2026-12-29) - test_dyn_config_wlan.py
# Name: test_dyn_config_wlan.py
# Path: test_dyn_config_wlan.py
# Version: 1.14
# Last Update: 2026-12-29
# Author: Harold Linke
# Licence: LGPL V2.1
# History of Change:
#   1.14  2026-12-29  Issue 490: Der Build liefert auch den Bootloader.
#   1.13  2026-12-28  Gemeinsames schnelles Update aus M08 (Issue 65, Schritt 4). Zeilen mit '# v1.13'
#   1.12  2026-12-28  ESP32-Setup steht in proggen/M43_ESP32_OTA.py (Issue 65, Schritt 3). Zeilen mit '# v1.12'
#   1.11  2026-12-24  Version 6.64 (Issue 241): auskommentierte alte Zeilen (vor 6.20 entfallen) entfernt
#   1.10 2026-12-19 Issue 239: RetryTests um _not_supported ergaenzt (M42 1.20); 'MLLCFG not supported' wird nicht wiederholt, vor dem Flashen Rueckfall, nach dem Flashen nur Meldung; Leser erkennt die Antwort (DynConfigNotSupported). Zeilen mit '# v1.10'
#   1.09 2026-12-18 UploadFlowTests: Testumgebung um Build_Watch und Broken_ESP32_Framework_Hint ergaenzt (M08 1.54). Zeilen mit '# v1.09'
#   1.08 2026-12-17 UploadFlowTests: Testumgebung um Already_Current und Show_Already_Current ergaenzt (M08 1.53); neuer Test: schon aktuell zeigt den Hinweis. Zeilen mit '# v1.08'
#   1.07 2026-12-14 RetryTests: Testumgebung um ConfigSendError und _send_failed ergaenzt (M42 1.16); UploadFlowTests: Send_Failed (kein Build bei passender Firmware).
#   1.06 2026-11-26 Testumgebung von Compile_and_Upload_ESP32_Setup um Ensure_Git und subprocess ergaenzt (seit M08_ARDUINO 1.33 gebraucht); vorher 3 Fehler in UploadFlowTests.
#   1.05 2026-11-22 Drei WLAN-Versuche, Erfolg im dritten Versuch, Abbruch nach drei Fehlern.
#   1.04 2026-11-22 Verzoegerten Firmware-Neustart absichern; insgesamt 14 Tests.
#   1.03 2026-11-22 Abschlusspruefung bei verlorener END-Antwort.
#   1.02 2026-11-22 PlatformIO-Werkzeugsuche ohne IDE und isolierte Uploadtests.
#   1.01 2026-11-22 Header-Parameteruebergabe bis zur inneren Generatorfunktion pruefen.
#   1.00 2026-11-22 TCP-Protokoll mit echtem lokalen Socket, HMAC und fragmentierten Antworten.
from pathlib import Path
import hashlib
import hmac
import socket
import threading
import unittest
from unittest.mock import patch
from headless import headless_dyn_config as DC
from _web.web_serial import TcpPort
from test_dyn_config import FakeDevice, SIG


class WlanTests(unittest.TestCase):
    def session(self, password="secret", corrupt=False, disconnect=False):
        server = socket.socket()
        server.bind(("127.0.0.1", 0))
        server.listen()
        port = server.getsockname()[1]
        device = FakeDevice(SIG)
        errors = []
        def run():
            try:
                with server.accept()[0] as conn:
                    conn.settimeout(3)
                    nonce = b"0123456789abcdef0123456789abcdef"
                    conn.sendall(nonce[:12])
                    conn.sendall(nonce[12:] + b"\n")
                    f = conn.makefile("rb")
                    digest = f.readline().strip()
                    expected = hmac.digest(b"secret", nonce, "sha256").hex().encode()
                    if digest != expected:
                        conn.sendall(b"DENIED\n")
                        return
                    conn.sendall(b"OK\n")
                    if disconnect:
                        return
                    device.out = b""
                    while True:
                        line = f.readline()
                        if not line:
                            break
                        device.write(line)
                        answer, device.out = device.out, b""
                        if corrupt and b" ACK " in answer:
                            answer = b"~MLLCFG ACK 99999\n"
                        conn.sendall(answer[:5])
                        conn.sendall(answer[5:])
            except (ConnectionError, OSError):
                pass
            except BaseException as e:
                errors.append(e)
            finally:
                server.close()
        thread = threading.Thread(target=run, daemon=True)
        thread.start()
        factory = lambda host, ignored, timeout: TcpPort(host, port, timeout)
        return thread, device, errors, patch("_web.web_serial.TcpPort", side_effect=factory)

    def test_roundtrip(self):
        thread, dev, errors, patched = self.session()
        blob = DC.pack_blob(bytes(range(256)) * 3, b"", b"", b"", b"", 0, SIG)
        with patched:
            link = DC.TcpLink("127.0.0.1", "secret")
            try:
                self.assertEqual(DC.query_info(link)["sig"], SIG)
                progress = []
                DC.send_blob(link, blob, lambda a, b: progress.append((a, b)))
                self.assertEqual(dev.file, blob)
                self.assertEqual(progress[-1], (len(blob), len(blob)))
                self.assertEqual(DC.query_info(link)["valid"], "1")
            finally:
                link.close()
        thread.join(4)
        self.assertFalse(thread.is_alive())
        self.assertEqual(errors, [])

    def test_bad_password(self):
        thread, dev, errors, patched = self.session()
        with patched, self.assertRaises(DC.DynConfigError):
            DC.TcpLink("127.0.0.1", "wrong")
        thread.join(4)
        self.assertIsNone(dev.file)

    def test_bad_ack(self):
        thread, dev, errors, patched = self.session(corrupt=True)
        with patched:
            link = DC.TcpLink("127.0.0.1", "secret")
            try:
                blob = DC.pack_blob(b"123", b"", b"", b"", b"", 0, SIG)
                with self.assertRaisesRegex(DC.DynConfigError, "Bestaetigung"):
                    DC.send_blob(link, blob)
            finally:
                link.close()
        thread.join(4)
        self.assertIsNone(dev.file)

    def test_disconnect(self):
        thread, dev, errors, patched = self.session(disconnect=True)
        with patched:
            link = DC.TcpLink("127.0.0.1", "secret")
            try:
                with self.assertRaises(DC.DynConfigError):
                    DC.query_info(link, 1)
            finally:
                link.close()
        thread.join(4)


class RetryTests(unittest.TestCase):
    def run_attempts(self, outcomes, after_flash=False):
        import ast
        from unittest.mock import MagicMock
        source = Path(__file__).with_name("proggen") / "M42_Dyn_Config.py"
        tree = ast.parse(source.read_text(encoding="utf-8"))  # v1.10
        node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_wlan_attempts")
        helper = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_not_supported")  # v1.10
        operation = MagicMock(side_effect=outcomes)
        fallback = MagicMock(return_value=False)
        clock = MagicMock()
        env = dict(DC=DC, _out=MagicMock(), _t=lambda text, **kw: text.format(**kw), time=clock, _fallback=fallback, ConfigSendError=type("ConfigSendError", (DC.DynConfigError,), {}), _send_failed=MagicMock(return_value=False))  # v1.07: M42 1.16
        env.update(log=MagicMock(), NOT_SUPPORTED_MSG="nicht unterstuetzt")  # v1.10: M42 1.20
        exec(compile(ast.Module(body=[helper, node], type_ignores=[]), str(source), "exec"), env)  # v1.10
        self.env = env  # v1.10
        result = env["_wlan_attempts"](operation, after_flash=after_flash)
        return result, operation, fallback, clock

    def test_third_attempt_succeeds(self):
        result, op, fallback, clock = self.run_attempts([DC.DynConfigError("DATA"), OSError("TCP"), True])
        self.assertTrue(result)
        self.assertEqual(op.call_count, 3)
        fallback.assert_not_called()
        self.assertEqual(clock.sleep.call_count, 2)

    def test_three_failures_fallback_once(self):
        result, op, fallback, clock = self.run_attempts([OSError("TCP")] * 3)
        self.assertFalse(result)
        self.assertEqual(op.call_count, 3)
        fallback.assert_called_once()

    def test_mismatch_not_retried(self):
        result, op, fallback, clock = self.run_attempts([False])
        self.assertFalse(result)
        op.assert_called_once()
        clock.sleep.assert_not_called()

    def test_not_supported_not_retried(self):  # v1.10: Issue 239
        result, op, fallback, clock = self.run_attempts([DC.DynConfigNotSupported("Fehler vom Geraet: MLLCFG not supported"), True])
        self.assertFalse(result)
        op.assert_called_once()
        clock.sleep.assert_not_called()
        fallback.assert_called_once_with("nicht unterstuetzt")

    def test_not_supported_after_flash_no_fallback(self):  # v1.10: Issue 239
        result, op, fallback, clock = self.run_attempts([DC.DynConfigNotSupported("MLLCFG not supported")], after_flash=True)
        self.assertFalse(result)
        op.assert_called_once()
        fallback.assert_not_called()

    def test_reader_detects_not_supported(self):  # v1.10: Issue 239
        from unittest.mock import MagicMock
        link = DC.Link.__new__(DC.Link)
        link.buf = b"~MLLERR MLLCFG not supported\r\n"
        link.log = MagicMock()
        with self.assertRaises(DC.DynConfigNotSupported):
            link.read("INFO", 0.1)
        link.buf = b"~MLLERR Signatur falsch\n"
        with self.assertRaises(DC.DynConfigError) as ctx:
            link.read("INFO", 0.1)
        self.assertNotIsInstance(ctx.exception, DC.DynConfigNotSupported)

    def test_after_flash_failure_does_not_flash_again(self):
        result, op, fallback, clock = self.run_attempts([OSError("TCP")] * 3, after_flash=True)
        self.assertFalse(result)
        self.assertEqual(op.call_count, 3)
        fallback.assert_not_called()


class FirmwareRestartTests(unittest.TestCase):
    def test_restart_is_deferred_to_main_loop(self):
        root = Path(__file__).parent / "LEDs_AutoProg"
        firmware = (root / "MLLDynConfig.h").read_text(encoding="utf-8")
        restart = firmware.split("static void MllRestart(Stream &port)", 1)[1].split("//-------------------------------------------", 1)[0]
        active = "\n".join(line for line in restart.splitlines() if not line.lstrip().startswith("//"))
        self.assertNotIn("ESP.restart()", active)
        self.assertIn("mllCfgRestartPending = true", active)
        ino = (root / "LEDs_AutoProg.ino").read_text(encoding="utf-8")
        main_loop = ino.split("void loop(){", 1)[1]
        self.assertIn("MllCfgPollRestart();", main_loop[:180])


class CommitVerificationTests(unittest.TestCase):
    def run_check(self, valid=True, partial=False):
        import ast
        from unittest.mock import MagicMock
        source = Path(__file__).with_name("proggen") / "M42_Dyn_Config.py"
        node = next(n for n in ast.parse(source.read_text(encoding="utf-8")).body if isinstance(n, ast.FunctionDef) and n.name == "_send_config")
        backend = MagicMock()
        backend.DynConfigError = DC.DynConfigError
        blob = b"configuration"
        def send(link, data, progress):
            progress(len(data) - int(partial), len(data))
            raise DC.DynConfigError("Keine Antwort auf END")
        backend.send_blob.side_effect = send
        backend.blob_crc.return_value = 123
        backend.query_info.return_value = dict(sig=SIG, valid="1", cfg="0000007b" if valid else "00000000")
        clock = MagicMock()
        clock.monotonic.side_effect = [0, 0, 26]
        env = dict(DC=backend, time=clock, _progress=lambda: MagicMock(), _state={"sig": SIG}, log=MagicMock())
        exec(compile(ast.Module(body=[node], type_ignores=[]), str(source), "exec"), env)
        link = MagicMock()
        if valid and not partial:
            env["_send_config"](link, blob, "host", "password")
            backend.TcpLink.return_value.close.assert_called_once()
        else:
            with self.assertRaises(DC.DynConfigError):
                env["_send_config"](link, blob, "host", "password")
        if partial:
            backend.TcpLink.assert_not_called()

    def test_lost_end_verified(self):
        self.run_check()

    def test_wrong_crc_still_fails(self):
        self.run_check(valid=False)

    def test_partial_transfer_still_fails(self):
        self.run_check(partial=True)


class ToolDiscoveryTests(unittest.TestCase):
    def test_platformio_never_searches_arduino_ide(self):
        import ast
        from unittest.mock import MagicMock
        source = Path(__file__).with_name("proggen") / "M42_Dyn_Config.py"
        node = next(n for n in ast.parse(source.read_text(encoding="utf-8")).body if isinstance(n, ast.FunctionDef) and n.name == "_tools")
        backend = MagicMock()
        backend.find_avr_tools.return_value = {"bin": "pio-tools"}
        platform = MagicMock()
        platform.Is_PlatformIO.return_value = True
        env = {"_state": {"tools_checked": False}, "DC": backend, "M28": platform, "log": MagicMock()}
        exec(compile(ast.Module(body=[node], type_ignores=[]), str(source), "exec"), env)
        with patch("proggen.M08_ARDUINO.Find_ArduinoExe", side_effect=AssertionError("IDE must not be searched")) as ide:
            self.assertEqual(env["_tools"](), {"bin": "pio-tools"})
            ide.assert_not_called()
        backend.find_avr_tools.assert_called_once_with([], [])


class HeaderForwardingTests(unittest.TestCase):
    def test_public_header_function_forwards_dynamic_options(self):
        import ast
        from unittest.mock import MagicMock
        source = Path(__file__).with_name("proggen") / "M06_Write_Header.py"
        tree = ast.parse(source.read_text(encoding="utf-8"))
        outer = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "Create_HeaderFile")
        inner = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "Write_Header_File_and_Upload_to_Arduino")
        call = next(n for n in ast.walk(outer) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == inner.name)
        target = MagicMock()
        env = {inner.name: target, "CreateFilesOnly": False, "LEDs_per_Channel": 3, "HeaderOnly": True,
               "DynamicConfig": True, "DynFirmwareKey": "firmware-key"}
        eval(compile(ast.Expression(call), str(source), "eval"), env)
        target.assert_called_once_with(False, LEDsInUse=3, HeaderOnly=True, DynamicConfig=True, DynFirmwareKey="firmware-key")
        args = ast.arguments(posonlyargs=[], args=inner.args.args, vararg=None, kwonlyargs=inner.args.kwonlyargs,
                             kw_defaults=inner.args.kw_defaults, kwarg=None, defaults=inner.args.defaults)
        probe = ast.FunctionDef(name="probe", args=args, body=[ast.Return(value=ast.Tuple(elts=[ast.Name(id="DynamicConfig", ctx=ast.Load()), ast.Name(id="DynFirmwareKey", ctx=ast.Load())], ctx=ast.Load()))], decorator_list=[])
        module = ast.fix_missing_locations(ast.Module(body=[probe], type_ignores=[]))
        exec(compile(module, str(source), "exec"), env)
        self.assertEqual(env["probe"](DynamicConfig=True, DynFirmwareKey="firmware-key"), (True, "firmware-key"))


class UploadFlowTests(unittest.TestCase):
    # def run_upload(self, matched=True, flash_result=0, config_result=True, send_failed=""):  # v1.07  # v1.08 (entfallen)
    def run_upload(self, matched=True, flash_result=0, config_result=True, send_failed="", already_current=False):  # v1.07  # v1.08
        from types import SimpleNamespace
        from unittest.mock import MagicMock
        import proggen.M43_ESP32_OTA as M43  # v1.12
        events = []
        dyn = MagicMock()
        dyn.Active.return_value = True
        dyn.Send_Failed.return_value = send_failed  # v1.07
        dyn.Already_Current.return_value = already_current  # v1.08
        dyn.Try_Config_Only.side_effect = lambda *a, **k: events.append("config-only") or matched
        dyn.After_Full_Flash.side_effect = lambda *a, **k: events.append("after-flash") or config_result
        backend = MagicMock()
        backend.build_platformio_project.side_effect = lambda *a, **k: events.append("build") or (b"image", b"partition", b"")
        backend.upload.side_effect = lambda *a, **k: events.append("ota") or (flash_result, "output")
        header = MagicMock()
        header.Create_HeaderFile.return_value = True
        ctrl = MagicMock()
        ctrl.execute_upload = True
        import proggen.M08_ARDUINO as M08  # v1.13: die gemeinsamen Funktionen laufen wirklich
        env = dict({name: getattr(M08, name) for name in ("Run_Fast_Update", "Send_Config_After_Flash")}, Show_Upload_Done=MagicMock(), Show_Upload_Failed=MagicMock(),  # v1.13
                   Last_Upload={}, GetWorkbookPath=lambda: ".", Find_PIO=lambda: "pio", Write_PIO_Project=MagicMock(), Ensure_Git=lambda *a, **k: True,  # v1.12
                   Show_Already_Current=MagicMock(), Build_Watch=lambda report: SimpleNamespace(broken=False, lines=lambda: []), Broken_ESP32_Framework_Hint=lambda: "hint")  # v1.12
        self.boxes = []  # v1.13
        with patch.multiple(M08, M42=dyn, Show_Already_Current=env["Show_Already_Current"], Stop_Compile_Time_Display=MagicMock(), PG=MagicMock(), M09=SimpleNamespace(Get_Language_Str=lambda text: text),  # v1.13
                            P01=SimpleNamespace(MsgBox=lambda text, *a: self.boxes.append(text))), \
                patch.multiple(M43, M42=dyn, M06=header, M07=MagicMock(), M08=SimpleNamespace(**env), M28=MagicMock(), _other_board=lambda: False, _build_option=lambda: "esp32", M02a=MagicMock(),  # v1.12
                            wlan_state=lambda *a: "ok", ensure_target=lambda *a, **k: events.append("check")), \
                patch("headless.headless_esp32_ota.build_platformio_project", backend.build_platformio_project), patch("headless.headless_esp32_ota.upload", backend.upload):  # v1.12
            M43.Compile_and_Upload_ESP32_Setup(ctrl, "esp32", "", host="192.0.2.1", upload_password="old", password="new", hostname="mobaledlib", ota=True, firewall_hint="hint")  # v1.12
        return events, env, dyn, header

    def test_matching_skips_build(self):
        events, env, dyn, header = self.run_upload()
        self.assertEqual(events, ["config-only"])
        self.assertTrue(env["Last_Upload"]["ok"])
        self.assertEqual(dyn.Try_Config_Only.call_args.kwargs["password"], "old")
        self.assertTrue(header.Create_HeaderFile.call_args.kwargs["DynamicConfig"])

    def test_already_current_shows_hint(self):  # v1.08: Konfiguration schon aktuell: Hinweis 'Schon übertragen'
        events, env, dyn, header = self.run_upload(already_current=True)  # v1.08
        self.assertEqual(events, ["config-only"])  # v1.08
        env["Show_Already_Current"].assert_called_once_with()  # v1.08
        events, env, dyn, header = self.run_upload()  # v1.08: uebertragen: kein Hinweis
        env["Show_Already_Current"].assert_not_called()  # v1.08

    def test_send_failed_skips_build(self):  # v1.07: Firmware passt, Uebertragung scheitert: kein Build, Upload gilt als fehlgeschlagen
        events, env, dyn, header = self.run_upload(matched=False, send_failed="Fehler")
        self.assertEqual(events, ["config-only"])
        self.assertFalse(env["Last_Upload"]["ok"])
        self.assertEqual(self.boxes, ["Fehler"])  # v1.13: Meldung wie beim Hochladen ohne WLAN

    def test_fallback_and_new_password(self):
        events, env, dyn, header = self.run_upload(matched=False)
        self.assertEqual(events, ["config-only", "check", "build", "ota", "after-flash"])
        self.assertEqual(dyn.After_Full_Flash.call_args.kwargs["password"], "new")
        self.assertTrue(env["Last_Upload"]["ok"])

    def test_failed_ota_skips_config(self):
        events, env, dyn, header = self.run_upload(matched=False, flash_result=1)
        self.assertNotIn("after-flash", events)
        self.assertFalse(env["Last_Upload"]["ok"])

    def test_failed_config_not_success(self):
        events, env, dyn, header = self.run_upload(matched=False, config_result=False)
        self.assertFalse(env["Last_Upload"]["ok"])

if __name__ == "__main__":
    unittest.main()
