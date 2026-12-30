# Datei-Version: 1.00 (2026-12-29) - test_laden_schneller.py
# ----------------------------------------------------------------------------------------------
# Name:           test_laden_schneller.py
# Path:           test_laden_schneller.py
# Version:        1.00
# Last Update:    2026-12-29
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-29  Neu: Anlegen und Durchlaufen eines Bereichs vergleicht keinen mehrzelligen Bereich über __eq__ mit None, die Makrosuche findet die Zeile
# ----------------------------------------------------------------------------------------------
"""Schutz gegen zwei Bremsen beim Laden einer .MLL_pgf: '== None' an einem CRange liest den ganzen Bereich, und die Makrosuche darf je Zeile keine CRange anlegen."""
import os
import tempfile
import unittest
from unittest import mock

os.environ["MLL_HEADLESS"] = "1"
os.environ.setdefault("MLL_DATA_DIR", tempfile.mkdtemp(prefix="mll_test_laden_"))
ROOT = os.path.dirname(os.path.abspath(__file__))


class LadenSchnellerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from headless.headless_app_controller import HeadlessAppController
        from headless.headless_proggen import HeadlessProgGeneratorPage
        import userdata
        ctrl = HeadlessAppController(mainfile_dir=ROOT, command_line_args={"loaddatafile": "True", "logfilename": userdata.log_file()})
        ctrl.create_excel_application()
        cls.wb = HeadlessProgGeneratorPage(ctrl).workbook

    def test_bereich_ohne_vergleich_mit_none(self):
        import ExcelAPI.XLA_Application as P01
        sheet = self.wb.Sheets("Lib_Macros")
        original = P01.CRange.__eq__
        mit_none = []

        def eq(selbst, other):
            if other is None and getattr(selbst, "CountLarge", 1) > 1:  # einzelne Zellen sind billig
                mit_none.append(selbst)
            return original(selbst, other)

        with mock.patch.object(P01.CRange, "__eq__", eq):
            bereich = sheet.Range(sheet.Cells(1, 1), sheet.Cells(20, 3))
            list(bereich.Rows)
            list(bereich)
        self.assertEqual(len(mit_none), 0)

    def test_makrosuche(self):
        import proggen.M02_Public as M02
        import proggen.M09_Select_Macro as M09
        sheet = self.wb.Sheets(M02.LIBMACROS_SH)
        row, name = next((r, str(sheet.Cells(r, M02.SM_FindN_COL))) for r in range(M02.SM_DIALOGDATA_ROW1, M02.SM_DIALOGDATA_ROW1 + 200)
                         if str(sheet.Cells(r, M02.SM_FindN_COL)).endswith("("))
        self.assertEqual(M09.Find_Macro_in_Lib_Macros_Sheet(name), row)
        self.assertEqual(M09.Find_Macro_in_Lib_Macros_Sheet("GibtEsNicht("), 0)


if __name__ == "__main__":
    unittest.main()
