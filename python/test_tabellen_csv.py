# Datei-Version: 1.03 (2026-12-28) - test_tabellen_csv.py
# ----------------------------------------------------------------------------------------------
# Name:           test_tabellen_csv.py
# Path:           test_tabellen_csv.py
# Version:        1.03
# Last Update:    2026-12-28
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.03  2026-12-28  Die auf dem Rechner installierten Extensions werden nicht geladen (sonst haengt das Ergebnis vom Ordner libraries ab), und ein vorhandenes PlatformIO aendert die Einstellung in Config nicht. In Libraries werden die Zellen, die das Programm beim Start schreibt, nicht verglichen. Languages: beim Start angehaengte Texte werden vor dem Vergleich der Zeilenzahl abgeschnitten. Zeilen mit '# v1.03'
#   1.02  2026-12-28  Lib_Macros und Languages aus je einer Datei, SkipType statt zweiter Datei (Version 6.93). Zeilen mit '# v1.02'
#   1.01  2026-12-28  Alle Tabellen aus CSV, benannte Bereiche, neue Seiten und Import einer alten Excel-Datei (Version 6.92). Zeilen mit '# v1.01'
#   1.00  2026-12-28  Neu: fünf Tabellen des Programm Generators nur aus CSV (Version 6.91, Issues 400 bis 404)
# ----------------------------------------------------------------------------------------------
"""Alle Tabellen des Programm Generators kommen aus csv/<Name>.csv, die Excel-Datei Prog_Generator_MobaLedLib.xlsm gibt es nicht mehr: Inhalt der Blätter,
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

# TABLES = ("Languages", "Lib_Macros", "Par_Description", "Platform_Parameters", "Libraries")  # v1.01 (entfallen)
TABLES = ("Languages", "Lib_Macros", "Par_Description", "Platform_Parameters", "Libraries", "DCC", "Selectrix", "CAN", "LNet", "Examples", "Config", "Named_Ranges")  # v1.01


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

        import proggen.M38_Extensions as M38  # v1.03
        import proggen.M08_ARDUINO as M08  # v1.03
        with mock.patch.object(P01.CWorkbook, "LoadSheetfromExcelWorkbook", spy), mock.patch.object(M38, "__CollectExtensions"), \
                mock.patch.object(M08, "Find_PIO", return_value=False):  # v1.03: weder Extensions noch PlatformIO des Rechners
            from headless.headless_app_controller import HeadlessAppController
            ctrl = HeadlessAppController(mainfile_dir=ROOT, command_line_args={"loaddatafile": "True", "logfilename": userdata.log_file()})
            ctrl.create_excel_application()
            from headless.headless_proggen import HeadlessProgGeneratorPage
            cls.wb = HeadlessProgGeneratorPage(ctrl).workbook
        import proggen.M09_Language as M09
        import proggen.M30_Tools as M30
        cls.P01, cls.M09, cls.M30, cls.M38 = P01, M09, M30, M38

    def data(self, name):
        return self.wb.Sheets(name).tksheet.data

    def test_tables_are_not_read_from_excel(self):
        # self.assertEqual(set(TABLES) & set(self.from_excel), set())  # v1.01 (entfallen)
        self.assertEqual(self.from_excel, [])  # v1.01
        self.assertFalse(os.path.exists(os.path.join(ROOT, "csv", "Prog_Generator_MobaLedLib.xlsm")))  # v1.01
        self.assertEqual({s.Name for s in self.wb.sheets}, set(TABLES))  # v1.01

    def test_named_ranges_match_config(self):  # v1.01
        """Jeder benannte Bereich zeigt auf eine Zeile mit passender Beschriftung (früher waren Config.csv und Named_Ranges.csv verschoben)"""
        rows = read_csv("Config.csv")
        label = {name: rows[int(row) - 1][1] for name, sheet, col, row in read_csv("Named_Ranges.csv") if sheet == "Config"}
        self.assertTrue(all(label.values()), label)
        self.assertIn("Farbtest", label["Color_Test_Mode"])
        self.assertIn("Loslassen", label["GEN_BUTTON_RELEASE_COM"])
        self.assertIn("StartLed", label["LEDNr_Display_Type"])

    def test_header_tooltips(self):  # v1.01
        for name in ("DCC", "Selectrix", "CAN", "LNet"):
            self.assertTrue(any("§" in cell for row in self.data(name)[:2] for cell in row), name)

    def test_sheets_equal_csv(self):
        for name in TABLES:
            # want = read_csv(name + ".csv") + (read_csv("Lib_Macros_ext.csv") if name == "Lib_Macros" else [])  # v1.02 (entfallen)
            want = [r for r in read_csv(name + ".csv") if r[0] != "Web"]  # die Texte der Web-Oberfläche in Languages.csv gehören nicht in das Blatt  # v1.02
            got = self.data(name)
            if name == "Languages":                                     # beim Start kommen Texte dazu, die in der Tabelle fehlen: nur die Zeilen der Datei
                got = got[:len(want)]
            self.assertEqual(len(got), len(want), name)  # v1.03: erst nach dem Abschneiden
            if name == "Config":  # v1.01: Zeile 33 (Bibliothek installiert) schreibt das Programm beim Start in der Sprache der Oberfläche
                got = [list(r) for r in got]  # v1.01
                got[32][2:] = want[32][2:]  # v1.01
            if name == "Libraries":  # v1.03: Arduino-Ordner, Datum der Pruefung und installierte Versionen traegt das Programm beim Start ein
                got = [list(r) for r in got]  # v1.03
                for row, col in [(1, 8), (2, 4)] + [(i, 7) for i in range(2, len(want))]:  # v1.03
                    if row < len(got):  # v1.03
                        got[row][col] = want[row][col] if col < len(want[row]) else ""  # v1.03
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
        """BOM, Text§Kommentar, zu kurze und zu lange Zeilen, leere Zeilen, übersprungene Zeilen (SkipType)"""
        folder = tempfile.mkdtemp(dir=os.environ["MLL_DATA_DIR"])
        # first, second = os.path.join(folder, "a.csv"), os.path.join(folder, "b.csv")  # v1.02 (entfallen)
        # with open(first, "w", encoding="utf-8-sig", newline="") as fh:  # v1.02 (entfallen)
            # fh.write("eins;Text§Kommentar\r\n'zwei;;;vier;;\r\n\r\n")  # v1.02 (entfallen)
        # with open(second, "w", encoding="utf-8", newline="") as fh:  # v1.02 (entfallen)
            # fh.write("fünf;\"a\r\nb\"\r\n\r\n\r\n")  # v1.02 (entfallen)
        # sheet = SimpleNamespace(importDict=lambda data: setattr(sheet, "data", data))  # v1.02 (entfallen)
        # self.P01.CWorksheet.importCSV_int(sheet, first, sep=";", fieldnames=["A", "B", "C"], filename2=second)  # v1.02 (entfallen)
        # self.assertEqual(sheet.data, [["eins", "Text§Kommentar", "", ""], ["'zwei", "", "", "vier"], ["fünf", "a\nb", "", ""]])  # v1.02 (entfallen)
        first = os.path.join(folder, "a.csv")  # v1.02
        with open(first, "w", encoding="utf-8-sig", newline="") as fh:  # v1.02
            fh.write("eins;Text§Kommentar\r\n'zwei;;;vier;;\r\n\r\nWeb;;x\r\nfünf;\"a\r\nb\"\r\n\r\n\r\n")  # v1.02
        sheet = SimpleNamespace(importDict=lambda data: setattr(sheet, "data", data))  # v1.02
        self.P01.CWorksheet.importCSV_int(sheet, first, sep=";", fieldnames=["A", "B", "C"], skip_type="Web")  # v1.02
        self.assertEqual(sheet.data, [["eins", "Text§Kommentar", "", ""], ["'zwei", "", "", "vier"], ["fünf", "a\nb", "", ""]])  # v1.02

    def test_zz_new_sheet_and_import(self):  # v1.01: zuletzt, legt Seiten an
        """Neue Seiten je Typ und Import einer alten Excel-Datei mit einer Kopie der Seite DCC"""
        import openpyxl
        import proggen.M17_Import_old_Data as M17
        import proggen.M18_Save_Load as M18
        for kind in ("DCC", "Selectrix", "CAN", "LNet"):
            self.assertTrue(getattr(M18, "__Copy_and_Clear_Sheet")(kind + "_neu", kind), kind)
            self.assertEqual(self.data(kind + "_neu")[0][1], self.data(kind)[0][1])
        book = openpyxl.Workbook()
        book.remove(book.active)
        for title in ("DCC", "DCC_alt"):
            page = book.create_sheet(title)
            for r, row in enumerate(read_csv("DCC.csv")[:2], 1):
                for c, text in enumerate(row, 1):
                    page.cell(r, c, text.split("§")[0] or None)
            page.cell(3, 8, "aus Excel")
        path = os.path.join(tempfile.mkdtemp(dir=os.environ["MLL_DATA_DIR"]), "alt.xlsm")
        book.save(path)
        result = M17.Import_Data_Sheets_from_Excel_File(path)
        self.assertEqual((result["imported"], result["created"], result["skipped"], result["error"]), (["DCC"], ["DCC_alt"], [], ""))
        for title in ("DCC", "DCC_alt"):
            self.assertEqual(self.data(title)[2][7], "aus Excel")


if __name__ == "__main__":
    unittest.main()
