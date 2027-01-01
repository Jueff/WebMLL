# Datei-Version: 1.00 (2027-01-01) - test_simulator_avr_werkzeuge.py
# ----------------------------------------------------------------------------------------------
# Name:           test_simulator_avr_werkzeuge.py
# Path:           test_simulator_avr_werkzeuge.py
# Version:        1.00
# Last Update:    2027-01-01
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2027-01-01  Neu: Suche der AVR-Werkzeuge fuer den Simulator (M39_Simulator 1.22)
# ----------------------------------------------------------------------------------------------
"""Der Simulator sucht bei PlatformIO nicht die Arduino IDE. Aufruf: python test_simulator_avr_werkzeuge.py"""
import unittest
from unittest import mock

import proggen.M39_Simulator as M39
from headless import headless_dyn_config as DC

TOOLS = {"bin": "bin", "plat": "plat"}


class AvrToolsTests(unittest.TestCase):
    def run_tools(self, pio, found, installed=True):
        with mock.patch.object(M39.M28, "Is_PlatformIO", return_value=pio), \
                mock.patch.object(M39.M08, "Find_ArduinoExe", return_value="") as ide, \
                mock.patch.object(M39.M08, "Find_PIO", return_value="pio"), \
                mock.patch.object(M39.M09, "Get_Language_Str", side_effect=str), \
                mock.patch.object(M39.P01, "MsgBox") as box, mock.patch.object(M39, "_Log"), \
                mock.patch.object(DC, "find_avr_tools", side_effect=found), \
                mock.patch.object(DC, "install_avr_tools", return_value=installed) as install:
            result = M39._avr_tools()
        return result, ide, install, box

    def test_platformio_ohne_ide_suche(self):
        result, ide, install, box = self.run_tools(True, [TOOLS])
        self.assertEqual(result, TOOLS)
        ide.assert_not_called()
        install.assert_not_called()
        box.assert_not_called()

    def test_platformio_installiert_fehlende_werkzeuge(self):
        result, ide, install, box = self.run_tools(True, [None, TOOLS])
        self.assertEqual(result, TOOLS)
        install.assert_called_once_with("pio")
        box.assert_not_called()

    def test_installation_scheitert(self):
        result, _, _, box = self.run_tools(True, [None], installed=False)
        self.assertIsNone(result)
        box.assert_called_once()
        self.assertIn("toolchain-atmelavr", box.call_args[0][0])
        self.assertNotIn("None", box.call_args[0][0])

    def test_arduino_ide_wird_ohne_platformio_gesucht(self):
        result, ide, install, _ = self.run_tools(False, [TOOLS])
        self.assertEqual(result, TOOLS)
        ide.assert_called_once()
        install.assert_not_called()


if __name__ == "__main__":
    unittest.main()
