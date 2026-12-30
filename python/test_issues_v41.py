# Datei-Version: 1.00 (2026-12-30) - test_issues_v41.py
# ----------------------------------------------------------------------------------------------
# Name:           test_issues_v41.py
# Path:           test_issues_v41.py
# Version:        1.00
# Last Update:    2026-12-30
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-30  Neu: Punkte aus dem Code-Review vom 29.12. für V4.1.0 (Issues 498, 530, 531, 532, 534, 537, 538)
# ----------------------------------------------------------------------------------------------
"""Korrekturen aus dem Code-Review, die für V4.1.0 ausgewählt sind"""
import asyncio
import copy
import os
import tempfile
import types
import unittest
from unittest import mock

os.environ["MLL_DATA_DIR"] = tempfile.mkdtemp(prefix="mll_issues_v41_")

from ExcelAPI.headless_sheet import HeadlessSheet
from _web.main import saving
from mlpyproggen.configfile import ConfigFile


class MoveRows(unittest.TestCase):
    """Issue 532: alles, was zu einer Zeile gehört, wandert beim Verschieben mit"""

    def sheet(self):
        s = HeadlessSheet(data=[["a"], ["b"], ["c"], ["d"]])
        s.set_manual_color(0, 0, "#ff0000")
        s.highlight(0, bg="blue")
        s.row_height(0, 40)
        s.hide_rows(1)
        return s

    def test_down_and_back(self):
        s = self.sheet()
        s.move_rows(3, [0])
        self.assertEqual([r[0] for r in s.data], ["b", "c", "d", "a"])
        self.assertEqual((set(s._cell_hl), set(s._row_hl), s._manual_cells), ({(3, 0)}, {3}, {(3, 0)}))
        self.assertEqual(s.data_row_heights(), {3: 40})
        self.assertEqual(s.displayed_rows, [1, 2, 3])       # "b" bleibt ausgeblendet
        s.move_rows(0, [3])
        self.assertEqual([r[0] for r in s.data], ["a", "b", "c", "d"])
        self.assertEqual((set(s._cell_hl), s.displayed_rows), ({(0, 0)}, [0, 2, 3]))

    def test_colour_follows_its_row(self):
        for target in range(4):
            for rows in ([0], [1], [2], [0, 1], [1, 2], [2, 3]):
                if target in rows:
                    continue
                s = HeadlessSheet(data=[["a"], ["b"], ["c"], ["d"]])
                for r, name in enumerate("abcd"):
                    s.set_manual_color(r, 0, name)
                s.move_rows(target, rows)
                self.assertEqual([s._cell_hl[(r, 0)].bg for r in range(4)], [r[0] for r in s.data], (target, rows))


class Settings(unittest.TestCase):
    """Issue 532 (3.9): Fehler beim Schreiben der Einstellungen"""

    def config(self):
        c = ConfigFile.__new__(ConfigFile)
        c.filepath, c.data = os.path.join(os.environ["MLL_DATA_DIR"], "gibt", "es", "nicht.json"), {"a": 1}
        return c

    def test_strict_raises(self):
        self.config().save()
        with self.assertRaises(OSError):
            self.config().save(strict=True)

    def test_quit_reports_and_still_saves_the_tables(self):
        import ExcelAPI.XLA_Application as P01
        from headless.headless_app_controller import HeadlessAppController as C
        book = mock.Mock(workbookfilename="x.json")
        ctrl = mock.Mock(ConfigData=self.config(), ParamData=mock.Mock(data={"a": 1}))
        ctrl.is_connection_open.return_value = False
        ctrl.SaveConfigData = lambda strict=False: C.SaveConfigData(ctrl, strict)
        ctrl.SaveParamData = lambda strict=False: C.SaveParamData(ctrl, strict)
        with mock.patch.object(P01, "Workbooks", [book]), self.assertRaises(OSError):
            C.shutdown_program(ctrl, save=True)
        book.Save.assert_called_once_with(filename="x.json")
        ctrl.ParamData.save.assert_called_once_with(True)


class RestorePatterns(unittest.TestCase):
    """Issue 532 (3.10): „Wiederherstellen“ darf den gespeicherten Stand der Muster nicht endgültig ersetzen"""

    def setUp(self):
        self.dir = tempfile.mkdtemp(dir=os.environ["MLL_DATA_DIR"])
        ctrl = types.SimpleNamespace(data_dir=self.dir, tempworkbookFilname="T")
        self.area = saving.Saving(types.SimpleNamespace(ctrl=ctrl))
        self.area.other_workbooks = lambda: []
        self.main = self.area.workbook_file("PatternWorkbook")
        self.base = os.path.splitext(self.main)[0]
        self.write(self.main, "gespeichert")
        self.write(self.base + ".autosave.json", "gesichert")
        self.area.restore_others(".autosave.json")

    def write(self, path, text):
        with open(path, "w", encoding="utf8") as fh:
            fh.write(text)

    def read(self, path):
        with open(path, encoding="utf8") as fh:
            return fh.read()

    def test_quit_without_saving_brings_the_saved_state_back(self):
        self.assertEqual(self.read(self.main), "gesichert")
        self.area.back_before_restore()
        self.assertEqual(self.read(self.main), "gespeichert")
        self.assertEqual(self.read(self.base + ".discarded.json"), "gesichert")
        self.assertEqual(len(os.listdir(self.dir)), 2)

    def test_saving_ends_it(self):
        self.area.forget_before_restore()
        self.assertEqual(os.listdir(self.dir), [os.path.basename(self.main)])

    def test_second_restore_keeps_the_saved_state(self):
        self.write(self.base + ".autosave.json", "neuer")
        self.area.restore_others(".autosave.json")
        self.assertEqual(self.read(self.main), "neuer")
        self.area.back_before_restore()
        self.assertEqual(self.read(self.main), "gespeichert")


class UndoKeepsLaterChanges(unittest.TestCase):
    """Issue 532 (3.8): Zeilenbefehl, danach eine Änderung ohne eigenen Schritt (Makro-Dialog), dann Strg+Z"""

    def setUp(self):
        from _web.main import editing
        self.sheet = types.SimpleNamespace(Name="DCC", tksheet=types.SimpleNamespace(data=[["a", "", 1], ["b", "", 2]]))
        self.sheet.getData = lambda: {"TKSHEET_data": self.sheet.tksheet.data}
        self.page = mock.MagicMock()
        self.page.state = {"ws": self.sheet, "busy": False}
        self.page.columns.readonly_columns.return_value = {1, 2}
        self.page.columns.enable_column.return_value = 1

        async def run_in_worker(func):
            return func()
        self.page.run_in_worker = run_in_worker
        self.area = editing.Editing(self.page)
        self.area.first_data_row0 = lambda: 0
        self.area.refresh_icons_after_paste = mock.AsyncMock()
        self.area.sheet_restore = lambda ws, snap: setattr(ws.tksheet, "data", copy.deepcopy(snap["TKSHEET_data"]))
        self.stuck = False

        async def write_cells(items, **_kw):
            for (r, c), v in items:
                if not self.stuck:
                    self.sheet.tksheet.data[r][c] = v
            return True
        self.area.write_cells = write_cells
        patcher = mock.patch.object(editing, "ui")
        self.ui = patcher.start()
        self.addCleanup(patcher.stop)
        before = self.area.sheet_snapshot(self.sheet)
        self.sheet.tksheet.data.insert(1, ["neu", "", 5])
        self.area.sheet_record(self.sheet, before, "Zeile eingefügt")

    def step(self, redo=False):
        asyncio.run(self.area.op_undo_redo(redo))
        return [row[:2] for row in self.sheet.tksheet.data]

    def test_change_is_its_own_step(self):
        self.sheet.tksheet.data[0][0] = "Makro"
        self.sheet.tksheet.data[2][1] = "x"                 # Haken Aktiv
        self.sheet.tksheet.data[2][2] = 99                  # berechnet: zählt nicht
        self.assertEqual(self.step(), [["a", ""], ["neu", ""], ["b", ""]])
        self.assertEqual(self.step(), [["a", ""], ["b", ""]])
        self.assertEqual(self.step(True), [["a", ""], ["neu", ""], ["b", ""]])
        self.assertEqual(self.step(True), [["Makro", ""], ["neu", ""], ["b", "x"]])

    def test_without_later_change(self):
        self.assertEqual(self.step(), [["a", ""], ["b", ""]])

    def test_change_after_undo_ends_redo(self):
        self.step()
        self.sheet.tksheet.data[0][0] = "Makro"
        self.assertEqual(self.step(True), [["Makro", ""], ["b", ""]])
        self.assertEqual(self.area.undo_stack(self.sheet)["redo"], [])

    def test_what_cannot_be_taken_back_does_not_block(self):
        self.sheet.tksheet.data[0][0] = "Makro"
        self.stuck = True
        self.step()
        self.assertEqual(self.step(), [["a", ""], ["b", ""]])


class Hotkeys(unittest.TestCase):
    """Issue 537 (8.3): Strg+Z ändert die Tabelle nur, wenn sie zu sehen ist"""

    def test_undo_only_in_the_program_generator(self):
        page = mock.MagicMock()
        page.editing.op_undo_redo = mock.AsyncMock()
        area = saving.Saving(page)
        for tab, op, calls in (("farb", "undo", 0), ("patt", "redo", 0), ("pg", "undo", 1), ("pg", "redo", 2)):
            page.tabs.value = tab
            asyncio.run(area.on_hotkey(types.SimpleNamespace(args={"op": op})))
            self.assertEqual(page.editing.op_undo_redo.call_count, calls, (tab, op))


if __name__ == "__main__":
    unittest.main()
