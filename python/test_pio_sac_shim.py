# Datei-Version: 1.00 (2026-12-12) - test_pio_sac_shim.py
# ----------------------------------------------------------------------------------------------
# Name:           test_pio_sac_shim.py
# Path:           test_pio_sac_shim.py
# Version:        1.00
# Last Update:    2026-12-12
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-12  Neu: Smart App Control (Windows 11) blockt pio.exe; M08_ARDUINO.PIO_SAC_Shim legt penv/mll_bin/pio.cmd an ("python.exe -m platformio"),
#                     PIO_Add_To_Path setzt den Ordner unter Windows nach vorn; headless_esp32_ota findet python.exe auch ueber pio.cmd
# ----------------------------------------------------------------------------------------------
"""Tests fuer den Umweg um pio.exe (Smart App Control, Windows 11). Laeuft auf jedem System: os.name wird im Namensraum ersetzt."""
import ast
import logging
import os
import sys
import tempfile
import textwrap
import types
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)


def _functions(names, os_name):
    with open(os.path.join(ROOT, "proggen", "M08_ARDUINO.py"), encoding="utf-8") as fh:
        src = fh.read()
    fake_os = types.SimpleNamespace(name=os_name, path=os.path, makedirs=os.makedirs, environ={"PATH": ""}, pathsep=";" if os_name == "nt" else ":")
    ns = {"os": fake_os, "logging": logging, "GetShortPath": lambda p: p}
    for name in names:
        node = [n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == name][0]
        exec(compile(textwrap.dedent(ast.get_source_segment(src, node)), name, "exec"), ns)
    return ns, fake_os


def _penv(tmp, with_platformio=True):
    scripts = os.path.join(tmp, "penv", "Scripts")
    os.makedirs(scripts)
    for name in ("pio.exe", "python.exe"):
        open(os.path.join(scripts, name), "w").close()
    if with_platformio:
        os.makedirs(os.path.join(tmp, "penv", "Lib", "site-packages", "platformio"))
    return os.path.join(scripts, "pio.exe")


class ShimTests(unittest.TestCase):
    def test_windows_creates_cmd(self):
        ns, _ = _functions(["PIO_SAC_Shim"], "nt")
        with tempfile.TemporaryDirectory() as tmp:
            pio = _penv(tmp)
            shim = ns["PIO_SAC_Shim"](pio)
            self.assertEqual(shim, os.path.join(tmp, "penv", "mll_bin", "pio.cmd"))
            with open(shim, encoding="ascii", newline="") as fh:
                text = fh.read()
            self.assertIn('python.exe" -m platformio %*\r\n', text)
            self.assertEqual(ns["PIO_SAC_Shim"](pio), shim)                          # zweiter Aufruf: unveraendert

    def test_without_platformio_package_stays_exe(self):
        ns, _ = _functions(["PIO_SAC_Shim"], "nt")
        with tempfile.TemporaryDirectory() as tmp:
            pio = _penv(tmp, with_platformio=False)
            self.assertEqual(ns["PIO_SAC_Shim"](pio), pio)

    def test_other_systems_unchanged(self):
        ns, _ = _functions(["PIO_SAC_Shim"], "posix")
        self.assertEqual(ns["PIO_SAC_Shim"]("/home/x/.platformio/penv/bin/pio"), "/home/x/.platformio/penv/bin/pio")

    def test_path_windows_in_front(self):
        ns, fake_os = _functions(["PIO_Add_To_Path"], "nt")
        fake_os.environ["PATH"] = "C:/a;C:/shim;C:/b"
        ns["PIO_Add_To_Path"]("C:/shim/pio.cmd")
        self.assertEqual(fake_os.environ["PATH"], "C:/shim;C:/a;C:/b")

    def test_path_linux_appended_once(self):
        ns, fake_os = _functions(["PIO_Add_To_Path"], "posix")
        fake_os.environ["PATH"] = "/usr/bin"
        ns["PIO_Add_To_Path"]("/opt/pio/bin/pio")
        ns["PIO_Add_To_Path"]("/opt/pio/bin/pio")
        self.assertEqual(fake_os.environ["PATH"], "/usr/bin:/opt/pio/bin")


class EsptoolPythonTests(unittest.TestCase):
    def test_python_found_via_shim(self):
        import headless.headless_esp32_ota as ota
        from pathlib import Path
        from unittest import mock
        with tempfile.TemporaryDirectory() as tmp:
            pkgs = Path(tmp) / "packages"
            (pkgs / "tool-esptoolpy").mkdir(parents=True)
            (pkgs / "tool-esptoolpy" / "esptool.py").write_text("")
            scripts = Path(tmp) / "penv" / "Scripts"
            scripts.mkdir(parents=True)
            (scripts / "python.exe").write_text("")
            (Path(tmp) / "penv" / "mll_bin").mkdir()
            with mock.patch.object(ota, "platformio_packages", return_value=pkgs):
                _core, cmd = ota._esptool_tools(pio=str(Path(tmp) / "penv" / "mll_bin" / "pio.cmd"))
            self.assertEqual(cmd[0], str(scripts / "python.exe"))


if __name__ == "__main__":
    unittest.main()
