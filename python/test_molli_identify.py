# Datei-Version: 1.01 (2026-12-31) - test_molli_identify.py
# ----------------------------------------------------------------------------------------------
# Name:           test_molli_identify.py
# Path:           test_molli_identify.py
# Version:        1.01
# Last Update:    2026-12-31
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-31  Pins der LED Busse ohne Konfigurationsdatei (M06 1.53)
#   1.00  2026-12-31  Auch: Startseite speichert die LichtMaschine im Blatt (startup 1.03). Neu: Identifikation über die RGB-LEDs von Pico Zero (LED-Kanal 6) und MoLLi (LED-Bus 0 und LED-Kanal 6) (M06 1.52, web_startpage 1.26)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_molli_identify.py
Die Funktionen werden mit ast aus proggen/M06_Write_Header.py geholt und mit Ersatzobjekten ausgeführt.
Nicht geprüft: Firmware auf echter Hardware."""
import ast
import asyncio
import os
import sys
import types
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from _web import web_startpage as SP


def load(namespace, *names):
    with open(os.path.join(HERE, "proggen", "M06_Write_Header.py"), encoding="utf-8") as fh:
        tree = ast.parse(fh.read())
    nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    exec(compile(ast.Module(body=nodes, type_ignores=[]), "M06", "exec"), namespace)


class Arr(list):
    """Feld wie in M06: lesen mit (), schreiben mit []"""
    def __call__(self, i):
        return self[i]


def generator(leds, device, board="PICO"):
    start = Arr([0] * 10)
    for i in range(1, 10):
        start[i] = start[i - 1] + leds[i - 1]
    ns = {
        "M02": types.SimpleNamespace(HT_ESP32="ESP32", HT_PICO="PICO", LED_CHANNELS=10),
        "M02a": types.SimpleNamespace(Get_BoardTyp=lambda: board),
        "M06SW": types.SimpleNamespace(LED_PINNr_List="0 1 2 3 4 5 16", DMX_LedChan=-1),
        "M09": types.SimpleNamespace(Virtual_Channel_T="V"),
        "M30": types.SimpleNamespace(AddSpaceToLen=lambda s, n: s.ljust(n)),
        "P01": types.SimpleNamespace(ActiveSheet=types.SimpleNamespace(esp32_options={"device": device})),
        "Split": lambda s, sep: Arr(s.split(sep)), "UBound": lambda a: len(a) - 1, "Replace": lambda s, a, b: s.replace(a, b),
        "vbForRange": lambda a, b, step=1: range(a, b + step, step), "vbCrLf": "\r\n",
        "LEDs_per_Channel": Arr(leds), "Start_LED_Channel": start, "Max_Channels": 0, "LEDs_per_ChannelList": "",
        "ConfigTxt": "", "Status_LED_Extra": 0, "Status_LED_Offset": -1, "Ident_LED_Offsets": [], "Ident_LED_Added": [], "Ident_LED_Skip": False,
        "STATUS_LED_CHANNEL": 7, "STATUS_LED_MACRO": "ConstRGB(#LED, #InCh, 0, 0, 0, 0, 0, 0)",
    }
    load(ns, "Get_Ident_LEDs", "Ensure_LED_Channel", "Add_Status_LED_Macro", "Write_Identify_Defines", "Write_No_Mainboard_LEDs")
    return ns


def defines(ns, dyn):
    out = []
    ns["VBFiles"] = types.SimpleNamespace(writeText=lambda fp, text, end="": out.append(text))
    ns["WebMLL_Version"] = lambda: "7.28"
    ns["M06SW"].Get_LED_Controller_List = lambda: [(0, "0", 0, 20)]
    ns["Write_Identify_Defines"](None, dyn)
    return [line.split("//")[0].rstrip() for line in out]


class PicoIdentify(unittest.TestCase):
    def test_device_data(self):
        self.assertEqual(SP.ident_leds("MoLLi", HERE), ([0, 6], False))
        self.assertEqual(SP.ident_leds("PicoZero", HERE), ([6], True))
        self.assertEqual(SP.ident_leds(None, HERE), ([6], True))    # Vorgabe der Plattform
        self.assertEqual(SP.ident_leds("Pro", HERE), ([6], True))   # kein Pico Eintrag

    def test_molli_adds_channel_6(self):
        ns = generator([20] + [0] * 9, "MoLLi")
        ns["Add_Status_LED_Macro"]()
        self.assertEqual(ns["Ident_LED_Offsets"], [0, 20])
        self.assertEqual(ns["Status_LED_Extra"], 1)
        self.assertEqual(ns["LEDs_per_ChannelList"], "20,0,0,0,0,0,1")
        self.assertIn("ConstRGB(20, SI_1", ns["ConfigTxt"])
        self.assertIn("#define MLL_IDENT_LED_CHANNELS 0, 6", defines(ns, True))
        self.assertIn("#define MLL_IDENT_LED_OFFSETS 0, 20", defines(ns, False))
        self.assertIn("#define MLL_IDENT_NO_MAINBOARD_LEDS", defines(ns, True))
        self.assertIn("#define MLL_IDENT_NO_MAINBOARD_LEDS", defines(ns, False))

    def test_user_leds_on_channel_6_stay(self):
        ns = generator([20, 0, 0, 0, 0, 0, 5, 0, 0, 0], "MoLLi")
        ns["Add_Status_LED_Macro"]()
        self.assertEqual((ns["Ident_LED_Offsets"], ns["Status_LED_Extra"], ns["ConfigTxt"]), ([0, 20], 0, ""))

    def test_pico_zero_adds_channel_6_and_keeps_mainboard_leds(self):
        ns = generator([20] + [0] * 9, "PicoZero")
        ns["Add_Status_LED_Macro"]()
        self.assertEqual((ns["Ident_LED_Offsets"], ns["Status_LED_Extra"]), ([20], 1))
        self.assertIn("#define MLL_IDENT_LED_CHANNELS 6", defines(ns, True))
        self.assertIn("#define MLL_LED_BUS_PINS 0", defines(ns, False))    # Pins der LED Busse blinken nicht
        self.assertFalse(any("NO_MAINBOARD" in line for line in defines(ns, True) + defines(ns, False)))

    def test_esp32_keeps_channel_7(self):
        ns = generator([20] + [0] * 9, "MoLLi", board="ESP32")
        ns["M06SW"].LED_PINNr_List = "27 32 16 14 18 19 23 0 17 5"
        ns["Add_Status_LED_Macro"]()
        self.assertEqual((ns["Status_LED_Offset"], ns["Status_LED_Extra"], ns["Ident_LED_Offsets"]), (20, 1, []))


class StartPageStoresDevice(unittest.TestCase):
    def test_start_with_choice_stores_machine_in_sheet(self):
        from _web.main import startup
        sheet = mock.MagicMock(Name="DCC", Visible=True, esp32_options={"x": 1})
        page = mock.MagicMock(here=HERE)
        page.wb.sheets = [sheet]
        page.commands.run_command.return_value = mock.AsyncMock()
        obj = next(c for c in vars(startup).values() if isinstance(c, type) and hasattr(c, "start_with_choice"))
        obj = obj.__new__(obj)
        obj.page = page
        with mock.patch.object(SP, "plan_sheets", return_value=([], ["DCC"], "DCC")), mock.patch.object(SP, "program_file", return_value=""):
            asyncio.run(obj.start_with_choice("DCC", "MoLLi"))
        self.assertEqual(sheet.esp32_options, {"x": 1, "device": "MoLLi"})


if __name__ == "__main__":
    unittest.main()
