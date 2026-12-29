# Datei-Version: 1.00 (2026-12-29) - test_bibliotheken_erst_fragen.py
# ----------------------------------------------------------------------------------------------
# Name:           test_bibliotheken_erst_fragen.py
# Path:           test_bibliotheken_erst_fragen.py
# Version:        1.00
# Last Update:    2026-12-29
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-29  Issue 529: Board-Pakete und NmraDcc bleiben erhalten, wenn abgelehnt wird oder die Installation scheitert
# ----------------------------------------------------------------------------------------------
# -*- coding: utf-8 -*-
import os
import sys
import unittest
from types import SimpleNamespace as NS
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

os.environ["MLL_HEADLESS"] = "1"
from headless import headless_tempdir
os.environ["MLL_DATA_DIR"] = headless_tempdir.new_folder("mll_test_data_")
import proggen.M37_Inst_Libraries as M37


def write(folder, name="alt.txt"):
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, name), "w") as f:
        f.write("x")


class Sheet:
    def __init__(self, rows):
        self.rows = rows

    def Cells(self, row, col):
        i = row - M37.First_Dat_Row
        return self.rows[i].get(col, "") if 0 <= i < len(self.rows) else ""


class InstallTests(unittest.TestCase):
    def setUp(self):
        self.root = headless_tempdir.new_folder("mll_test_529_")
        self.board = os.path.join(self.root, "Arduino15", "packages", "ATTinyCore")
        self.lib = os.path.join(self.root, "sketchbook", "libraries", "NmraDcc")
        write(self.board)
        write(self.lib)
        self.answer = M37.vbYes
        self.results = []
        self.seen = []
        self.messages = []
        for patcher in (
            mock.patch.object(M37.P01, "MsgBox", self.msgbox),
            mock.patch.object(M37.PG, "get_dialog_parent", lambda: NS(execute_shell_cmd=self.run_cmd)),
            mock.patch.object(M37.M08, "Find_ArduinoExe", lambda: "arduino"),
            mock.patch.object(M37.M09, "Get_Language_Str", lambda text: text),
            mock.patch.object(M37, "Environ", lambda name: self.root),
            mock.patch.object(M37.M02, "AppLoc_Ardu", "/Arduino15/"),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)

    def msgbox(self, text, *args):
        self.messages.append(text)
        return self.answer

    def run_cmd(self, cmd, title):
        # der Installer findet den alten Ordner nicht mehr vor und legt ihn neu an
        folder = self.board if "--install-boards" in cmd else self.lib
        self.seen.append(os.path.isdir(folder))
        write(folder, "neu.txt")
        result = self.results.pop(0)
        if isinstance(result, Exception):
            raise result
        return result

    def part2(self, libs="", boards="", replace=()):
        return M37.Create_Do_Update_Script_Linux_part2(libs, boards, "", "", replace)

    def files(self, folder):
        return sorted(os.listdir(folder))

    def assert_no_backup(self):
        for sub in ("Arduino15", "sketchbook"):
            self.assertFalse(os.path.exists(os.path.join(self.root, sub, M37.BACKUP_DIR_NAME)))

    def test_part1_deletes_nothing(self):
        sheet = Sheet([
            {M37.Libr_Name_Col: "ATTinyCore:avr", M37.Lib_Board_Col: "B", M37.SelectRow_Col: "x"},
            {M37.Libr_Name_Col: "NmraDcc", M37.Lib_Board_Col: "L", M37.SelectRow_Col: "x", M37.DetectVer_Col: "2.0.7"},
        ])
        book = NS(Sheets=lambda name: sheet)
        with mock.patch.object(M37.PG, "ThisWorkbook", book), \
                mock.patch.object(M37.M02, "Sketchbook_Path", os.path.join(self.root, "sketchbook")), \
                mock.patch.object(M37.M08F, "Create_Packages_Dir_if_not_Available", lambda: None):
            result = M37.Create_Do_Update_Script_Linux_part1(False)
        self.assertEqual(self.files(self.board), ["alt.txt"])
        self.assertEqual(self.files(self.lib), ["alt.txt"])
        self.assertEqual([os.path.normpath(p) for p in result[-1]], [self.lib])

    def test_declined_keeps_everything(self):
        self.answer = M37.vbNo
        self.assertEqual(self.part2(boards="ATTinyCore:avr,", replace=[self.lib]), M37.UPDATE_DECLINED)
        self.assertEqual(self.files(self.board), ["alt.txt"])
        self.assertEqual(self.files(self.lib), ["alt.txt"])

    def test_success_replaces_board_and_removes_backup(self):
        self.results = [M37.M40.Success]
        self.assertEqual(self.part2(boards="ATTinyCore:avr,"), M37.M40.Success)
        self.assertEqual(self.seen, [False])
        self.assertEqual(self.files(self.board), ["neu.txt"])
        self.assert_no_backup()

    def test_failed_board_is_restored(self):
        self.results = [M37.M40.Failure]
        self.assertEqual(self.part2(boards="ATTinyCore:avr,"), M37.M40.Failure)
        self.assertEqual(self.files(self.board), ["alt.txt"])
        self.assert_no_backup()

    def test_one_failed_board_is_not_hidden_by_the_next(self):
        self.results = [M37.M40.Failure, M37.M40.Success]
        self.assertEqual(self.part2(boards="ATTinyCore:avr,ATTinyCore:mega,"), M37.M40.Failure)
        self.assertEqual(self.files(self.board), ["alt.txt"])

    def test_exception_restores(self):
        self.results = [RuntimeError()]
        with self.assertRaises(RuntimeError):
            self.part2(boards="ATTinyCore:avr,")
        self.assertEqual(self.files(self.board), ["alt.txt"])

    def test_library_is_restored_and_boards_stay_untouched(self):
        self.results = [M37.M40.Failure]
        self.assertEqual(self.part2(libs='"NmraDcc",', boards="ATTinyCore:avr,", replace=[self.lib]), M37.M40.Failure)
        self.assertEqual(self.files(self.lib), ["alt.txt"])
        self.assertEqual(self.files(self.board), ["alt.txt"])
        self.assertEqual(self.seen, [False])

    def test_locked_folder_is_reported_and_kept(self):
        with mock.patch.object(M37.os, "rename", side_effect=OSError(13, "gesperrt", self.board)):
            self.assertEqual(self.part2(boards="ATTinyCore:avr,"), M37.M40.Failure)
        self.assertEqual(self.files(self.board), ["alt.txt"])
        self.assertEqual(self.seen, [])
        self.assertIn(self.board, self.messages[-1])


if __name__ == "__main__":
    unittest.main()
