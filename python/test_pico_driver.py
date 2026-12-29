# Datei-Version: 1.05 (2026-12-29) - test_pico_driver.py
# ----------------------------------------------------------------------------------------------
# Name:           test_pico_driver.py
# Path:           test_pico_driver.py
# Version:        1.05
# Last Update:    2026-12-29
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.05  2026-12-29  Fehlendes Recht auf den Anschluss: Text aus headless_ports.rights_text (Issue 330)
#   1.04  2026-12-28  Der Fehlerzweig in M08 ruft Report_Failure auf (Issue 65, Schritt 4)
#   1.03  2026-12-25  Treiberprüfung beim Schreiben der platformio.ini nur für einen Pico (M08_ARDUINO 1.65). Zeilen mit '# v1.03'
#   1.02  2026-12-15  Test: fehlendes Modul (ImportError) wird als Programmteil-Fehler gemeldet (headless_pico 1.06). Zeile mit '# v1.02'
#   1.00  2026-11-30  Neu: Pico unter Windows ohne USB-Treiber (WinUSB): Pruefung des Treibers (headless_pico 1.04), Entscheidung picotool oder mbed, platformio.ini mit
#                     upload_protocol = mbed, Befehl mit Bootmodus vor dem Hochladen, Protokollzeile (M08_ARDUINO 1.44)
#   1.01  2026-12-12  __Create_PIO_Build_cmd ruft PIO_Add_To_Path auf (M08_ARDUINO 1.47, Smart App Control): Funktion mit in den Namensraum. Zeile mit '# v1.01'
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_pico_driver.py

Benutzt die echten Funktionen von headless_pico.py (Ersatz fuer PowerShell, Laufwerke und Anschluesse) und holt die neuen Funktionen mit ast aus M08_ARDUINO.py.
Nichts spricht einen echten Pico an: Laufwerke, Anschluesse und der Weckruf mit 1200 Baud sind ersetzt.
Nicht geprueft: ein echter Pico ohne Treiber, das Hochladen mit upload_protocol = mbed in PlatformIO, die Meldungen im Browser."""
import ast
import logging
import os
import subprocess
import sys
import textwrap
import types
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

import headless.headless_pico as HP  # noqa: E402

# M08_FUNCS = ("Pico_Driver_State", "Pico_Use_Mbed", "Pico_Variant_Text", "Pico_Failed_Unable_To_Connect", "Pico_Boot_Command", "__Create_PIO_Build_cmd")  # v1.01 (entfallen)
M08_FUNCS = ("Pico_Driver_State", "Pico_Use_Mbed", "Pico_Variant_Text", "Pico_Failed_Unable_To_Connect", "Pico_Boot_Command", "__Create_PIO_Build_cmd", "PIO_Add_To_Path")  # v1.01


def m08_source():
    with open(os.path.join(ROOT, "proggen", "M08_ARDUINO.py"), encoding="utf-8") as fh:
        return fh.read()


def function_source(source, name):
    found = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == name]
    assert len(found) == 1, "%d Funktionen %s" % (len(found), name)
    return textwrap.dedent(ast.get_source_segment(source, found[0]))


def make_namespace(platform_name="win32"):
    """Namensraum mit den Funktionen von M08_ARDUINO und Ersatzobjekten"""
    ns = {"sys": types.SimpleNamespace(platform=platform_name, executable="C:/Py/python.exe"), "os": os, "logging": logging, "upload_logger": logging.getLogger("t"),
          "GetShortPath": lambda path: path, "Find_PIO": lambda: "C:/pio/Scripts/pio.exe", "Environ": lambda name: os.environ.get(name, ""),
          "M02": types.SimpleNamespace(Env_USERPROFILE="USERPROFILE"), "P01": types.SimpleNamespace(MsgBox=lambda *a: 1), "vbCritical": 16,
          "_PICO_DRIVER": {"state": None, "force_mbed": False}, "PICO_UNABLE_MARKERS": ("unable to connect", "unable to find pico"),
          "__file__": os.path.join(ROOT, "proggen", "M08_ARDUINO.py")}
    ns["__Create_PIO_Build"] = lambda *a, **k: True
    ns["__PIO_Missing_Message"] = lambda: "pio fehlt"
    src = m08_source()
    for name in M08_FUNCS:
        exec(compile(function_source(src, name), name, "exec"), ns)
    return ns


class FakeRun:
    def __init__(self, stdout="", fail=False):
        self.stdout, self.fail, self.calls = stdout, fail, 0

    def __call__(self, *args, **kwargs):
        self.calls += 1
        if self.fail:
            raise OSError("powershell fehlt")
        return types.SimpleNamespace(stdout=self.stdout, returncode=0)


WINUSB = "USB\\VID_2E8A&PID_0003&MI_01\\9&1234&0&0001|WinUSB\r\nUSB\\VID_2E8A&PID_0003\\E0C9125B0D9B|usbccgp\r\n"
NO_DRIVER = "USB\\VID_2E8A&PID_0003&MI_01\\9&1234&0&0001|\r\nUSB\\VID_2E8A&PID_0003\\E0C9125B0D9B|usbccgp\r\n"
OTHER_DRIVER = "USB\\VID_2E8A&PID_0003&MI_01\\9&1234&0&0001|libusb0\r\n"
NO_PICO = "USB\\VID_10C4&PID_EA60\\0001|silabser\r\nUSB\\VID_2E8A&PID_000A&MI_00\\9&1&0&0000|usbser\r\n"


class DriverStateTests(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(HP.parse_driver_state(WINUSB), "ok")
        self.assertEqual(HP.parse_driver_state(WINUSB.lower()), "ok")
        self.assertEqual(HP.parse_driver_state(NO_DRIVER), "missing")
        self.assertEqual(HP.parse_driver_state(OTHER_DRIVER), "missing")
        self.assertEqual(HP.parse_driver_state(NO_PICO), "unknown")
        self.assertEqual(HP.parse_driver_state(""), "unknown")
        self.assertEqual(HP.parse_driver_state(None), "unknown")

    def test_ps_command_matches_pico_boot_interface(self):
        """Der Befehl fragt nur Interface 1 (MI_01) des Pico im Bootmodus ab; der Rueckwaertsstrich ist fuer .NET doppelt (\\\\)"""
        self.assertIn("VID_2E8A&PID_(0003|000F)&MI_01", HP.PS_DRIVER)
        self.assertIn("^USB\\\\VID_2E8A", HP.PS_DRIVER)
        import re
        self.assertTrue(re.match(r"^USB\\VID_2E8A&PID_(0003|000F)&MI_01", "USB\\VID_2E8A&PID_0003&MI_01\\9&1234"))

    def test_state_on_windows(self):
        for out, expected in ((WINUSB, "ok"), (NO_DRIVER, "missing"), (OTHER_DRIVER, "missing"), (NO_PICO, "unknown")):
            run = FakeRun(out)
            with mock.patch.dict(HP.HOOKS, {"system": lambda: "Windows", "run": run}):
                self.assertEqual(HP.usb_driver_state(), expected)
            self.assertEqual(run.calls, 1)

    def test_state_without_powershell_is_unknown(self):
        with mock.patch.dict(HP.HOOKS, {"system": lambda: "Windows", "run": FakeRun(fail=True)}):
            self.assertEqual(HP.usb_driver_state(), "unknown")

    def test_other_systems_do_not_ask(self):
        for system in ("Linux", "Darwin"):
            run = FakeRun(NO_DRIVER)
            with mock.patch.dict(HP.HOOKS, {"system": lambda s=system: s, "run": run}):
                self.assertEqual(HP.usb_driver_state(), "ok")
            self.assertEqual(run.calls, 0)

    @unittest.skipUnless(sys.platform.startswith("win"), "PowerShell nur unter Windows")
    def test_real_powershell_runs(self):
        """Der echte Befehl laeuft und liefert eines der drei Ergebnisse (hier wird der Zustand des Rechners nicht bewertet)"""
        self.assertIn(HP.usb_driver_state(), ("ok", "missing", "unknown"))


class DecisionTests(unittest.TestCase):
    def use_mbed(self, ns, out):
        with mock.patch.dict(HP.HOOKS, {"system": lambda: "Windows", "run": FakeRun(out)}):
            return ns["Pico_Use_Mbed"]()

    def test_driver_ok_keeps_picotool(self):
        self.assertFalse(self.use_mbed(make_namespace(), WINUSB))

    def test_driver_missing_or_unknown_uses_mbed(self):
        for out in (NO_DRIVER, OTHER_DRIVER, NO_PICO):
            self.assertTrue(self.use_mbed(make_namespace(), out))

    def test_check_runs_once_per_program_run(self):
        ns = make_namespace()
        run = FakeRun(NO_DRIVER)
        with mock.patch.dict(HP.HOOKS, {"system": lambda: "Windows", "run": run}):
            for _ in range(4):
                ns["Pico_Use_Mbed"]()
        self.assertEqual(run.calls, 1)

    def test_not_windows_never_uses_mbed(self):
        for platform_name in ("linux", "darwin"):
            ns = make_namespace(platform_name)
            run = FakeRun(NO_DRIVER)
            with mock.patch.dict(HP.HOOKS, {"system": lambda: "Windows", "run": run}):
                self.assertFalse(ns["Pico_Use_Mbed"]())
            self.assertEqual(run.calls, 0)

    def test_failed_picotool_forces_mbed(self):
        ns = make_namespace()
        self.assertFalse(self.use_mbed(ns, WINUSB))
        ns["_PICO_DRIVER"]["force_mbed"] = True
        self.assertTrue(ns["Pico_Use_Mbed"]())

    def test_unable_to_connect_detected(self):
        f = make_namespace()["Pico_Failed_Unable_To_Connect"]
        self.assertTrue(f(["RP2040 device appears to be in BOOTSEL mode, but picotool was unable to connect."]))
        self.assertTrue(f([("Error: PICOTOOL WAS UNABLE TO CONNECT", ["err"])]))
        self.assertFalse(f(["Wrote 100 bytes"]))
        self.assertFalse(f([]))
        self.assertFalse(f(None))

    def test_user_gets_no_dialog_from_the_pico_functions(self):
        """Der Anwender merkt nichts: die Funktionen des Pico-Treibers haben keine Meldung und keinen Dialog"""
        src = m08_source()
        for name in ("Pico_Driver_State", "Pico_Use_Mbed", "Pico_Variant_Text", "Pico_Boot_Command"):
            body = function_source(src, name)
            self.assertNotIn("MsgBox", body, name)
            self.assertNotIn("web_dialogs", body, name)
        failed = src[src.index("picotool findet den Pico nicht (Treiber WinUSB)"):]
        failed = failed[:failed.index("Report_Failure(_lines")]
        self.assertNotIn("MsgBox", failed)


class VariantTextTests(unittest.TestCase):
    """Das Protokoll und das Fenster nennen die Variante des Hochladens"""

    def test_picotool_with_driver(self):
        ns = make_namespace()
        ns["_PICO_DRIVER"]["state"] = "ok"
        text = ns["Pico_Variant_Text"](False)
        self.assertIn("picotool", text)
        self.assertIn("WinUSB vorhanden", text)

    def test_picotool_on_other_systems(self):
        text = make_namespace("linux")["Pico_Variant_Text"](False)
        self.assertIn("picotool", text)
        self.assertNotIn("WinUSB", text)

    def test_mbed_reasons(self):
        for state, part in (("missing", "WinUSB fehlt"), ("unknown", "nicht feststellbar")):
            ns = make_namespace()
            ns["_PICO_DRIVER"]["state"] = state
            text = ns["Pico_Variant_Text"](True)
            self.assertIn("mbed", text)
            self.assertIn("RPI-RP2", text)
            self.assertIn(part, text)
        ns = make_namespace()
        ns["_PICO_DRIVER"].update(state="ok", force_mbed=True)
        self.assertIn("gescheitert", ns["Pico_Variant_Text"](True))

    def test_text_is_safe_in_echo(self):
        """Die Zeile steht in 'echo ... && ...': nur ASCII, keine Zeichen, die die Shell auswertet"""
        for mbed in (False, True):
            for state in ("ok", "missing", "unknown"):
                ns = make_namespace()
                ns["_PICO_DRIVER"]["state"] = state
                text = ns["Pico_Variant_Text"](mbed)
                self.assertTrue(text.isascii())
                self.assertFalse(set("&|<>()^%\"'`$;") & set(text), text)

    def test_text_is_logged(self):
        ns = make_namespace()
        ns["_PICO_DRIVER"]["state"] = "missing"
        with self.assertLogs("t", level="INFO") as logs:
            ns["Pico_Variant_Text"](True)
        self.assertIn("mbed", logs.output[0])


class CommandTests(unittest.TestCase):
    def build(self, mbed, port="COM5"):
        ns = make_namespace()
        return ns["__Create_PIO_Build_cmd"]("pico", "res", port, "C:/proj/src/", Mbed=mbed)

    def test_picotool_command_is_unchanged(self):
        self.assertEqual(self.build(False), "cd .. && pio run -t upload -e pico --upload-port COM5")

    def test_mbed_command_builds_boots_then_uploads(self):
        cmd = self.build(True)
        parts = cmd.split(" && ")
        self.assertEqual(parts[0], "cd ..")
        self.assertEqual(parts[1], "pio run -e pico")
        self.assertIn("headless_pico.py", parts[2])
        self.assertTrue(parts[2].endswith('" boot --port COM5'))
        self.assertTrue(parts[2].startswith('"C:/Py/python.exe" "'))
        self.assertEqual(parts[3], "pio run -t upload -e pico")
        self.assertNotIn("--upload-port", cmd, "bei mbed sucht PlatformIO das Laufwerk selbst")
        self.assertEqual(len(parts), 4)

    def test_boot_command_without_port(self):
        self.assertTrue(make_namespace()["Pico_Boot_Command"]("  ").endswith('" boot'))

    def test_other_boards_never_get_mbed(self):
        ns = make_namespace()
        self.assertEqual(ns["__Create_PIO_Build_cmd"]("esp32", "res", "COM3", "C:/proj/src/"), "cd .. && pio run -t upload -e esp32 --upload-port COM3")

    def test_m08_uses_mbed_only_for_pico_and_echoes_the_variant(self):
        src = m08_source()
        self.assertIn("Mbed = (__Environment == 'pico' and Pico_Use_Mbed())", src)
        self.assertIn("cmd = 'echo ' + Pico_Variant_Text(Mbed) + ' && ' + cmd", src)

    def test_ini_gets_upload_protocol_in_the_pico_section(self):
        src = m08_source()
        start = src.index('VBFiles.writeText(fp2, "[env:pico]"')
        end = src.index("[env:nano_new]", start)
        section = src[start:end]
        self.assertIn("upload_protocol = mbed", section)
        # self.assertIn("if Pico_Use_Mbed():", section)  # v1.03 (entfallen)
        self.assertIn("if Environment == 'pico' and Pico_Use_Mbed():", section)  # v1.03
        self.assertLess(section.index("board_build.core = earlephilhower"), section.index("upload_protocol = mbed"))


class BootModeTests(unittest.TestCase):
    """headless_pico.enter_boot_mode und der Aufruf von der Befehlszeile (nichts spricht einen echten Pico an)"""

    def hooks(self, drives_answers, ports=("COM7",), touch=None):
        answers = iter(drives_answers)
        touched = []
        patches = [mock.patch.object(HP, "find_boot_drives", side_effect=lambda *a, **k: next(answers)),
                   mock.patch.object(HP, "find_pico_serial_ports", return_value=list(ports)),
                   mock.patch.object(HP, "_touch_1200", side_effect=touch or touched.append),
                   mock.patch.dict(HP.HOOKS, {"sleep": lambda s: None})]
        return patches, touched

    def run_with(self, patches, func):
        for p in patches:
            p.start()
        try:
            return func()
        finally:
            for p in patches:
                p.stop()

    def test_already_in_boot_mode_does_not_touch_the_port(self):
        patches, touched = self.hooks([["E:/"]])
        lines = []
        self.assertEqual(self.run_with(patches, lambda: HP.enter_boot_mode("COM7", log=lines.append)), "E:/")
        self.assertEqual(touched, [])
        self.assertTrue(any("schon im Bootmodus" in l for l in lines))

    def test_running_pico_is_put_into_boot_mode(self):
        patches, touched = self.hooks([[], [], ["E:/"]])
        lines = []
        self.assertEqual(self.run_with(patches, lambda: HP.enter_boot_mode("COM22", log=lines.append)), "E:/")
        self.assertEqual(touched, ["COM22"])
        self.assertTrue(any("in den Bootmodus versetzt: COM22" in l for l in lines))

    def test_uses_the_first_pico_port_without_a_port(self):
        patches, touched = self.hooks([[], ["E:/"]], ports=("COM7", "COM22"))
        self.run_with(patches, lambda: HP.enter_boot_mode())
        self.assertEqual(touched, ["COM7"])

    def test_no_pico(self):
        patches, touched = self.hooks([[]], ports=())
        with self.assertRaises(RuntimeError) as ctx:
            self.run_with(patches, lambda: HP.enter_boot_mode())
        self.assertIn("kein Raspberry Pi Pico gefunden", str(ctx.exception))

    def test_port_error_after_restart_is_not_an_error(self):
        """Windows: Der Pico startet beim Oeffnen neu und das Geraet verschwindet mitten in der Einstellung"""
        def touch(port):
            raise OSError("Ein nicht vorhandenes Geraet wurde angegeben")
        patches, _ = self.hooks([[], ["E:/"]], touch=touch)
        self.assertEqual(self.run_with(patches, lambda: HP.enter_boot_mode("COM7")), "E:/")

    def test_permission_error_stops(self):
        def touch(port):
            raise PermissionError(13, "Zugriff verweigert")
        patches, _ = self.hooks([[]], touch=touch)
        with self.assertRaises(RuntimeError) as ctx:
            self.run_with(patches, lambda: HP.enter_boot_mode("COM7"))
        self.assertRegex(str(ctx.exception), "ließ sich nicht öffnen|Keine Berechtigung")  # Issue 330: unter Linux fehlt das Recht, unter Windows ist der Anschluss belegt

    def test_missing_module_is_reported_not_as_restart(self):  # v1.02
        """Fehlt serial_transport.py neben headless_pico.py, ist das ein Installationsfehler und kein Weckruf"""  # v1.02
        def touch(port):
            raise ModuleNotFoundError("No module named 'serial_transport'", name="serial_transport")
        patches, _ = self.hooks([[], ["E:/"]], touch=touch)
        with self.assertRaises(RuntimeError) as ctx:
            self.run_with(patches, lambda: HP.enter_boot_mode("COM7"))
        self.assertIn("Ein Programmteil fehlt", str(ctx.exception))
        self.assertIn("serial_transport", str(ctx.exception))

    def test_no_drive_after_waiting(self):
        patches, _ = self.hooks([[]] + [[]] * 60)
        with self.assertRaises(RuntimeError) as ctx:
            self.run_with(patches, lambda: HP.enter_boot_mode("COM7", wait_s=2))
        self.assertIn("meldet sich nicht im Bootmodus", str(ctx.exception))

    def test_command_line_exit_codes(self):
        patches, _ = self.hooks([["E:/"]])
        self.assertEqual(self.run_with(patches, lambda: HP.main(["boot", "--port", "COM7"])), 0)
        patches, _ = self.hooks([[]], ports=())
        self.assertEqual(self.run_with(patches, lambda: HP.main(["boot"])), 1)

    def test_script_starts_from_command_line(self):
        """So wird es vom Befehl des Hochladens gestartet (python <Pfad>/headless_pico.py boot ...): ohne Paket-Importe lauffaehig. Nur --help: es wird kein Pico angesprochen."""
        res = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "headless", "headless_pico.py"), "--help"], capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(res.returncode, 0)
        self.assertIn("boot", res.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
