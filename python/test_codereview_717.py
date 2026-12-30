# Datei-Version: 1.00 (2026-12-30) - test_codereview_717.py
# ----------------------------------------------------------------------------------------------
# Name:           test_codereview_717.py
# Path:           test_codereview_717.py
# Version:        1.00
# Last Update:    2026-12-30
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-30  Neu: Korrekturen aus dem Code-Review vom 29.12. (Issues 506 bis 539), Version 7.17
# ----------------------------------------------------------------------------------------------
"""Tests zu Version 7.17. Nicht geprüft: echte Hardware, Browser."""
import io
import json
import os
import shutil
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

from headless import headless_tempdir
os.environ.setdefault("MLL_DATA_DIR", headless_tempdir.new_folder("mll_cr717_"))

import multiplexer_core
from _web import web_settings_transfer as WST, web_update
from _web.timeline_bridge import split_modes
from _web.web_params import ParamPanel
from headless import headless_extensions, headless_graph_layout, headless_pio, headless_zugziel
from ExcelAPI.headless_sheet import HeadlessSheet

ROOT = os.path.dirname(os.path.abspath(__file__))


class SheetTests(unittest.TestCase):
    def test_inserted_rows_stay_visible(self):
        """Issue 506"""
        sheet = HeadlessSheet(data=[[str(r)] for r in range(10)])
        sheet.hide_rows([2, 3])
        sheet.insert_rows(2, idx=5)
        self.assertEqual(len(sheet.data), 12)
        self.assertEqual(set(range(12)) - set(sheet.displayed_rows), {2, 3})


class WorkbookTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import userdata
        from headless.headless_app_controller import HeadlessAppController
        ctrl = HeadlessAppController(mainfile_dir=ROOT, command_line_args={"loaddatafile": "True", "logfilename": userdata.log_file()})
        ctrl.create_excel_application()
        from headless.headless_proggen import HeadlessProgGeneratorPage
        cls.wb = HeadlessProgGeneratorPage(ctrl).workbook

    def setUp(self):
        self.ws = next(s for s in self.wb.sheets if s.Name == "DCC")
        ts = self.ws.tksheet
        width = len(ts.data[0])
        ts.data[:] = ts.data[:3] + [["" if c != 5 else "Zeile" + str(n) for c in range(width)] for n in range(10)]
        ts.display_rows("all", all_displayed=True)
        self.ws.Activate()

    def names(self):
        return [str(r[5]) for r in self.ws.tksheet.data[3:]]

    def test_delete_with_hidden_rows(self):
        """Issue 516: die markierten Zeilen verschwinden, nicht die ausgeblendeten davor"""
        self.ws.tksheet.hide_rows([4, 5])
        with mock.patch.object(self.ws, "getSelectedRow", return_value=7), mock.patch.object(self.ws, "getSelectedRows", return_value=[7, 8]):
            self.ws.deleterows()
        self.assertEqual(self.names(), ["Zeile" + str(n) for n in (0, 1, 2, 3, 6, 7, 8, 9)])

    def test_load_leaves_no_old_rows(self):
        """Issue 517"""
        ts, before = self.ws.tksheet, [list(r) for r in self.ws.tksheet.data]
        self.addCleanup(lambda: setattr(ts, "data", before))
        self.ws.clear_before_load(False)
        self.assertEqual(list(ts.data), [])

    def test_first_channel_of_several_lines(self):
        """Issue 530 (1.10)"""
        from proggen import M20_PageEvents_a_Functions as M20
        with mock.patch.object(M20, "Get_Parameter_from_Leds_Line", side_effect=lambda line, nr: int(line)):
            self.assertEqual(M20.Get_FirstUsedChannel("7\n3\n5"), 3)

    def test_events_after_error(self):
        """Issue 509"""
        from proggen import M20_PageEvents_a_Functions as M20

        def fail(_target):
            M20.P01.Application.EnableEvents = False
            raise RuntimeError("Test")
        M20.P01.Application.EnableEvents = True
        with mock.patch.object(M20, "_Worksheet_SelectionChange", side_effect=fail), self.assertRaises(RuntimeError):
            M20.Global_Worksheet_SelectionChange(None)
        self.assertTrue(M20.P01.Application.EnableEvents)

    def test_arrays(self):
        """Issue 518"""
        from proggen import M30_Tools as M30
        from vb2py.vbfunctions import LBound, UBound
        items = lambda arr: [arr(i) for i in range(LBound(arr), UBound(arr) + 1)]
        self.assertEqual(items(M30.DeleteElementAt(1, M30.Split("A B C D", " "))), ["A", "C", "D"])
        self.assertEqual(items(M30.InsertElementAt(1, M30.Split("A B", " "), "X")), ["A", "X", "B"])
        self.assertEqual([str(x) for x in items(M30.SplitEx("SI_1 AND B1 OR NOT B2", True, False, "OR", "AND", "NOT"))], ["SI_1", "B1", "B2"])
        M30.SplitEx("", True, False, "OR")

    def test_channel_number_without_eval(self):
        """Issue 533 (4.9)"""
        with open(os.path.join(ROOT, "proggen", "M09_Select_Macro.py"), encoding="utf-8") as fh:
            code = [line.split("#")[0] for line in fh if not line.lstrip().startswith("#")]
        self.assertFalse([line for line in code if "eval(" in line])

    def test_port_name(self):
        """Issue 525"""
        from proggen import M08_ARDUINO as M08
        for good in ("COM3", "*COM12", "/dev/ttyUSB0", "/dev/cu.usbserial-0001", "IP:192.168.1.5", "3", ""):
            self.assertTrue(M08.Safe_ComPort(good), good)
        for bad in ("COM3 & calc", "COM3;ls", "$(id)", "a|b", '"x"', "a\nb"):
            self.assertFalse(M08.Safe_ComPort(bad), bad)
        with mock.patch.object(M08.P01, "MsgBox") as box:
            self.assertFalse(M08.Check_ComPort("COM3 & calc"))
            self.assertTrue(M08.Check_ComPort("COM3"))
        self.assertEqual(box.call_count, 1)

    def test_stop_pattern(self):
        """Issue 528: gleiches Muster wie der Kodierer des Timeline Editors, bei 12 Kanälen wie bisher"""
        from proggen import M80_Create_Multiplexer as M80
        self.assertEqual(M80._stop_pattern(12), "XPatternT1(#LED,4,LOC_INCH0+0,12,0,128,0,PM_NORMAL,1 sec,0,0,0)")
        for channels in (1, 2, 3, 5, 6, 9, 24):
            text = multiplexer_core.encode_pattern([[0] * channels], ["1 sec"], bits=2, family="XPattern", maximum=128).code
            own = M80._stop_pattern(channels)
            self.assertEqual(own.split("(")[1].split(",")[1], str(text).split("(")[1].split(",")[1].strip(), channels)
            self.assertEqual(own.split("1 sec")[1], str(text).split("1000 ms")[1].replace(" ", ""), channels)

    def test_single_led_groups(self):
        """Issue 528: eine Gruppe mit 4 einzelnen LEDs endet auf Kanal 3, die nächste beginnt dort"""
        from proggen import M80_Create_Multiplexer as M80
        self.assertEqual(M80._shift_start(7, "4", 0), ("7", "4"))
        self.assertEqual([M80._shift_start(7, "4", s) for s in (3, 4, 8)], [("8", "4"), ("8", "5"), ("9", "6")])
        self.assertEqual(M80._shift_start(7, "6", 4), ("9", "4"))


class TransferTests(unittest.TestCase):
    def setUp(self):
        self.data = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.data, ignore_errors=True)

    def zip(self, files, **manifest):
        out = io.BytesIO()
        with zipfile.ZipFile(out, "w") as z:
            z.writestr(WST.MANIFEST, json.dumps(dict({"format": WST.FORMAT}, **manifest)))
            for name, text in files.items():
                z.writestr(name, text)
        return out.getvalue()

    def staged(self):
        base = Path(self.data, WST.PENDING_DIR)
        return {p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file()} - {WST.MANIFEST}

    def test_prefix_of_the_zip_is_ignored(self):
        """Issue 523"""
        with self.assertRaises(ValueError):
            WST.inspect_zip(self.zip({"userdata.py": "x"}, table_prefix="user"), "MobaLedTest_")

    def test_extensions_only_on_request(self):
        """Issue 524"""
        data = self.zip({"MobaLedTest_param.json": "{}", "extensions.json": json.dumps({"custom": [{"folder": "Neu"}]}), "extensions/A/a.py": "x"})
        self.assertEqual(WST.inspect_zip(data)["extensions"], ["A", "Neu"])
        WST.stage_import(data, self.data, False)
        self.assertEqual(self.staged(), {"MobaLedTest_param.json"})
        WST.stage_import(data, self.data, False, with_extensions=True)
        self.assertEqual(self.staged(), {"MobaLedTest_param.json", "extensions.json", "extensions/A/a.py"})

    def test_update_list_and_folders(self):
        """Issues 523, 524"""
        self.assertTrue(web_update._is_clean("python/webmobaledlib.py"))
        for name in ("../x.py", "python/../../x", "/etc/passwd", "C:/x"):
            self.assertFalse(web_update._is_clean(name), name)
        self.assertTrue(headless_extensions._valid_folder("P_Schedule"))
        for name in ("..", ".", "", "a/b", "..\\x", None, 3):
            self.assertFalse(headless_extensions._valid_folder(name), name)


class DialogTests(unittest.TestCase):
    def test_combo_default(self):
        """Issue 513"""
        for default, wanted in (("B", "B"), ("", "A"), (None, "A")):
            self.assertEqual(ParamPanel._combo_default(default, ["x", "y"], ["A", "B"]), wanted)
        self.assertEqual(ParamPanel._combo_default("y", ["x", "y"], ["A", "B"]), "B")
        self.assertIsNone(ParamPanel._combo_default("y", [], []))

    def test_modes(self):
        """Issue 530"""
        self.assertEqual(split_modes("PM_NORMAL | PF_SLOW+PF_EASEINOUT"), ["PM_NORMAL", "PF_SLOW", "PF_EASEINOUT"])

    def test_import_station_keeps_wlan(self):
        """Issue 521"""
        with mock.patch.object(headless_zugziel, "load_project", side_effect=lambda raw: {"config": {"ssid": "", "password": ""}}):
            new = headless_zugziel.import_project(json.dumps({"config": {"hostname": "neu"}}), {"config": {"ssid": "Bahn", "password": "geheim", "hostname": "alt"}})
        self.assertEqual((new["config"]["ssid"], new["config"]["password"]), ("Bahn", "geheim"))
        self.assertNotIn("hostname", new["config"])

    def test_background_type_from_content(self):
        """Issue 533 (4.10)"""
        import base64
        self.assertEqual(headless_graph_layout.image_bytes({"image": {"data": base64.b64encode(b"<svg onload=x>").decode(), "mime": "image/svg+xml"}}), (None, None))


class LibraryCopyTests(unittest.TestCase):
    def test_changes_in_subfolders(self):
        """Issue 512"""
        project = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, project, ignore_errors=True)
        source, copy = project / "libraries/MobaLedLib/src", project / ".pio/libdeps/esp32/MobaLedLib"
        (source / "sub").mkdir(parents=True)
        (source / "sub/a.h").write_text("1")
        shutil.copytree(source, copy / "src")
        self.assertEqual(headless_pio.refresh_library_copy(project), [])
        (source / "sub/a.h").write_text("2")
        self.assertEqual(len(headless_pio.refresh_library_copy(project)), 1)
        self.assertFalse(copy.exists())


class FirmwareTests(unittest.TestCase):
    def test_counter_timeout_over_16_bit(self):
        """Issue 535: die Zeit zählt mit 16 Bit, der Vergleich braucht die Umwandlung"""
        with open(os.path.join(ROOT, "libraries/MobaLedLib/src/Counter.cpp"), encoding="utf-8", errors="replace") as fh:
            code = [line for line in fh if not line.lstrip().startswith("//") and "t4w - dp->Last_t" in line]
        self.assertTrue(code)
        self.assertEqual([line for line in code if "(uint16_t)(t4w - dp->Last_t)" not in line], [])


if __name__ == "__main__":
    unittest.main()
