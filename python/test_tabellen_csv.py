# Datei-Version: 1.00 (2026-12-28) - test_tabellen_csv.py
# ----------------------------------------------------------------------------------------------
# Name:           test_tabellen_csv.py
# Path:           test_tabellen_csv.py
# Version:        1.00
# Last Update:    2026-12-28
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-28  Neu: fünf Tabellen des Programm Generators nur aus CSV (Version 6.91, Issues 400 bis 404)
# ----------------------------------------------------------------------------------------------
"""Languages, Lib_Macros, Par_Description, Platform_Parameters und Libraries kommen aus csv/<Name>.csv und nicht aus Prog_Generator_MobaLedLib.xlsm: Inhalt der Blätter,
Sonderfälle des CSV-Lesers, Vererbung der Plattform-Parameter, Übersetzungen und das Entfernen der Extensions aus den Tabellen."""
import csv
import os
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
from headless import headless_tempdir
os.environ["MLL_DATA_DIR"] = headless_tempdir.new_folder("mll_test_")

TABLES = ("Languages", "Lib_Macros", "Par_Description", "Platform_Parameters", "Libraries")


def read_csv(name):
    with open(os.path.join(ROOT, "csv", name), encoding="utf-8-sig") as fh:
        return [row for row in csv.reader(fh, delimiter=";") if row]


def trimmed(rows):
    result = []
    for row in rows:
        row = list(row)
        while row and row[-1] == "":
            row.pop()
        result.append(row)
    return result


class TableTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import userdata
        import ExcelAPI.XLA_Application as P01
        cls.from_excel = []
        original = P01.CWorkbook.LoadSheetfromExcelWorkbook

        def spy(workbook, worksheet, *args, **kwargs):
            cls.from_excel.append(worksheet.Name)
            return original(workbook, worksheet, *args, **kwargs)

        with mock.patch.object(P01.CWorkbook, "LoadSheetfromExcelWorkbook", spy):
            from headless.headless_app_controller import HeadlessAppController
            ctrl = HeadlessAppController(mainfile_dir=ROOT, command_line_args={"loaddatafile": "True", "logfilename": userdata.log_file()})
            ctrl.create_excel_application()
            from headless.headless_proggen import HeadlessProgGeneratorPage
            cls.wb = HeadlessProgGeneratorPage(ctrl).workbook
        import proggen.M09_Language as M09
        import proggen.M30_Tools as M30
        import proggen.M38_Extensions as M38
        cls.P01, cls.M09, cls.M30, cls.M38 = P01, M09, M30, M38

    def data(self, name):
        return self.wb.Sheets(name).tksheet.data

    def test_tables_are_not_read_from_excel(self):
        self.assertEqual(set(TABLES) & set(self.from_excel), set())

    def test_sheets_equal_csv(self):
        for name in TABLES:
            want = read_csv(name + ".csv") + (read_csv("Lib_Macros_ext.csv") if name == "Lib_Macros" else [])
            got = self.data(name)
            self.assertEqual(len(got), len(want), name)
            if name == "Languages":                                     # beim Start kommen Texte dazu, die in der Tabelle fehlen: nur die Zeilen der Datei
                got = got[:len(want)]
            self.assertEqual(trimmed(got), trimmed(want), name)
            self.assertFalse(got[0][0].startswith("\ufeff"), name)
            self.assertTrue(all(isinstance(cell, str) for row in got for cell in row), name)

    def test_no_leftover_extensions_and_ext_macros(self):
        rows = self.data("Lib_Macros")
        self.assertEqual([r[14] for r in rows if str(r[0]).startswith("EX.")], [])
        names = [r[16] for r in rows]
        for name in ("Pattern", "ServoAnim", "ServoAnim2B", "LEDColorAnim"):
            self.assertIn(name, names)

    def test_remove_extensions_removes_only_extensions(self):
        """Mehrere Extensions hintereinander: alle werden entfernt, die Zeilen darüber und darunter bleiben"""
        M38, M02 = self.M38, self.M38.M02
        for name, column in (("Lib_Macros", M02.SM_Typ___COL), ("Par_Description", self.M38.M10.ParName_COL)):
            sheet = self.wb.Sheets(name)
            before = [list(r) for r in sheet.tksheet.data]
            rows = [list(r) for r in before]
            for i in range(5):
                extra = [""] * len(before[0])
                extra[column - 1] = "EX.Macro.%d" % i
                extra[column] = "x"
                rows.insert(len(rows) - 2, extra)
            try:
                sheet.tksheet.data = rows
                M38.RemoveExistingExtensions()
                self.assertEqual([list(r) for r in sheet.tksheet.data], before, name)
            finally:
                sheet.tksheet.data = before

    def test_platform_values_come_from_csv(self):
        M30 = self.M30
        M30.Clear_Platform_Parameter_Cache()
        self.addCleanup(M30.Clear_Platform_Parameter_Cache)
        self.assertEqual(M30.Get_Platform_String("AM328", "TxCharPauseUs", True, True), "5000")
        M30._Csv_Platform_Load()
        rows = M30._Csv_Platform_Rows
        M30.Clear_Platform_Parameter_Cache()
        M30._Csv_Platform_Load()
        rows["rows"]["TxCharPauseUs"][rows["header"].index("AM328")] = "4711"       # wie eine Änderung in der Datei
        self.assertEqual(M30.Get_Platform_String("AM328", "TxCharPauseUs", True, True), "4711")

    def test_s3_inherits_from_esp32(self):
        M30 = self.M30
        M30.Clear_Platform_Parameter_Cache()
        for name in ("DtrOnOpen", "TxQueueMax", "SerialBaudrate"):
            self.assertNotEqual(M30.Get_Platform_String("ESP32", name, True, True), "", name)
            self.assertEqual(M30.Get_Platform_String("ESP32S3", name, True, True), M30.Get_Platform_String("ESP32", name, True, True), name)

    def test_unknown_platform_and_parameter(self):
        with mock.patch.object(self.P01, "MsgBox") as box:
            self.assertEqual(self.M30.Get_Platform_String("GibtEsNicht", "MaxLed", True, True), "")
            self.assertEqual(self.M30.Get_Platform_String("AM328", "GibtEsNicht", True, True), "")
            box.assert_not_called()
            self.assertEqual(self.M30.Get_Platform_String("GibtEsNicht", "MaxLed"), "")
            self.assertEqual(box.call_count, 1)

    def test_translations(self):
        from _web import web_i18n
        texts = ("OK, wenn die LEDs auf der Hauptplatine des richtigen #1# schnell blinken.", "kein Gerät", "Gerätetyp passt nicht zum Blatt", "' nicht gefunden",
                 "Konfiguration nicht übertragen", "Der Selectrix Channel in Zeile ", "Ungültiger Makroeintrag", "Daten speichern", "Fehler beim umbenennen",
                 "ARDUINO Bibliotheken Update")
        for lang in range(1, 7):
            with mock.patch.object(self.M09, "Get_ExcelLanguage", lambda: lang), mock.patch.object(web_i18n, "current_language", lambda: lang):
                for text in texts:
                    self.assertNotEqual(self.M09.Get_Language_Str(text), text, "%s (Sprache %d)" % (text, lang))

    def test_reader_special_cases(self):
        """BOM, Text§Kommentar, zu kurze und zu lange Zeilen, leere Zeilen, zweite Datei"""
        folder = tempfile.mkdtemp(dir=os.environ["MLL_DATA_DIR"])
        first, second = os.path.join(folder, "a.csv"), os.path.join(folder, "b.csv")
        with open(first, "w", encoding="utf-8-sig", newline="") as fh:
            fh.write("eins;Text§Kommentar\r\n'zwei;;;vier;;\r\n\r\n")
        with open(second, "w", encoding="utf-8", newline="") as fh:
            fh.write("fünf;\"a\r\nb\"\r\n\r\n\r\n")
        sheet = SimpleNamespace(importDict=lambda data: setattr(sheet, "data", data))
        self.P01.CWorksheet.importCSV_int(sheet, first, sep=";", fieldnames=["A", "B", "C"], filename2=second)
        self.assertEqual(sheet.data, [["eins", "Text§Kommentar", "", ""], ["'zwei", "", "", "vier"], ["fünf", "a\nb", "", ""]])


if __name__ == "__main__":
    unittest.main()
