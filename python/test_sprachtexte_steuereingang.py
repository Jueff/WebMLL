# Datei-Version: 1.00 (2026-12-28) - test_sprachtexte_steuereingang.py
# ----------------------------------------------------------------------------------------------
# Name:           test_sprachtexte_steuereingang.py
# Path:           test_sprachtexte_steuereingang.py
# Version:        1.00
# Last Update:    2026-12-28
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-28  Neu: Die Hilfetexte zum Steuereingang (DCC, Selectrix) stehen in der Tabelle Languages
# ----------------------------------------------------------------------------------------------
"""Die Hilfetexte zum Steuereingang aus select_typ_dcc.py und select_typ_sx.py werden in der Tabelle Languages gefunden. Sonst haengt das Programm sie beim
deutschen Start noch einmal an das Blatt an."""
import ast
import os
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ["MLL_HEADLESS"] = "1"
from headless import headless_tempdir
os.environ["MLL_DATA_DIR"] = headless_tempdir.new_folder("mll_test_")


def help_text(form):
    with open(os.path.join(ROOT, "_web", "forms", form), encoding="utf-8") as fh:
        tree = ast.parse(fh.read())
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "Get_Language_Str" and node.args and isinstance(node.args[0], ast.Constant):
            if node.args[0].value.startswith("Ein Steuereingang"):
                return node.args[0].value
    raise AssertionError("Hilfetext nicht gefunden in " + form)


class HelpTextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import userdata
        from headless.headless_app_controller import HeadlessAppController
        ctrl = HeadlessAppController(mainfile_dir=ROOT, command_line_args={"loaddatafile": "True", "logfilename": userdata.log_file()})
        ctrl.create_excel_application()
        from headless.headless_proggen import HeadlessProgGeneratorPage
        cls.wb = HeadlessProgGeneratorPage(ctrl).workbook

    def test_help_texts_are_in_the_languages_sheet(self):
        import proggen.M09_Language as M09
        sheet = self.wb.Sheets("Languages").tksheet
        for form in ("select_typ_dcc.py", "select_typ_sx.py"):
            rows = len(sheet.data)
            M09.Get_Language_Str(help_text(form))
            self.assertEqual(len(sheet.data), rows, form + ": Text fehlt in der Tabelle und wurde angehaengt")


if __name__ == "__main__":
    unittest.main(verbosity=2)
