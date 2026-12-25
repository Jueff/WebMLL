# Datei-Version: 1.00 (2026-12-24) - test_ohne_tk_grundlage.py
# ----------------------------------------------------------------------------------------------
# Name:           test_ohne_tk_grundlage.py
# Path:           test_ohne_tk_grundlage.py
# Version:        1.00
# Last Update:    2026-12-24
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-24  Neu (Issue 241, Schritt B): Grundmodule ohne tkinter, Meldungen ohne Browser, Methoden der Seiten
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_ohne_tk_grundlage.py

Prueft, dass die Grundmodule tkinter nicht mehr importieren, dass Meldungen ohne Browser das Standardergebnis liefern und beim Start
vorgemerkt werden, und dass die Seiten alle Methoden haben, die die uebersetzten Excel-Module ueber dialog_parent aufrufen.
Nicht geprueft: die Dialoge im Browser und das Hochladen auf Hardware."""
import ast
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

WITHOUT_TK = ("ExcelAPI/XLA_Application.py", "ExcelAPI/headless_sheet.py", "_web/web_dialogs.py", "_web/web_pattgen.py",
              "headless/headless_page.py", "headless/headless_upload.py", "headless/headless_proggen.py", "headless/headless_pattgen.py",
              "mlpyproggen/Prog_Generator.py", "mlpyproggen/Pattern_Generator.py", "pgcommon/G00_common.py", "pattgen/M65_Special_Modules.py",
              "proggen/F00_mainbuttons.py", "proggen/M06_Write_Header.py", "proggen/M06_Write_MLLConfig.py", "proggen/M06b_Read_MLLConfig.py",
              "proggen/M08_ARDUINO.py")


def tree_of(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as fh:
        return ast.parse(fh.read())


def methods(path, cls):
    return {f.name for c in tree_of(path).body if isinstance(c, ast.ClassDef) and c.name == cls for f in c.body if isinstance(f, ast.FunctionDef)}


class ImportTests(unittest.TestCase):
    def test_no_tkinter(self):
        for path in WITHOUT_TK:
            for node in ast.walk(tree_of(path)):
                names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""] if isinstance(node, ast.ImportFrom) else []
                self.assertFalse([n for n in names if n.split(".")[0] in ("tkinter", "tksheet")], path)
                if isinstance(node, ast.Name):
                    self.assertNotIn(node.id, ("tk", "ttk"), path)


class NoBrowserTests(unittest.TestCase):
    def setUp(self):
        from _web import web_dialogs
        from headless import headless_startup
        self.wd, self.start = web_dialogs, headless_startup
        web_dialogs.clear_bridge()
        headless_startup.take_messages()

    def tearDown(self):
        self.start.end()
        self.start.take_messages()

    def test_default_results(self):
        wd = self.wd
        for msg_type, wanted in ((wd.vbOKOnly, wd.vbOK), (wd.vbOKCancel, wd.vbCancel), (wd.vbYesNo + wd.vbQuestion, wd.vbNo), (wd.vbYesNoCancel, wd.vbCancel)):
            self.assertEqual(wd.web_msgbox("Text", msg_type, "Titel"), wanted)
        self.assertEqual(wd.web_inputbox("Text", "Titel", "Vorgabe"), "")
        self.assertEqual(wd.web_askopenfilename(), "")
        self.assertEqual(wd.web_asksaveasfilename(), "")

    def test_messages_of_the_start_are_kept(self):
        self.wd.web_msgbox("nicht gemerkt", self.wd.vbOKOnly, "T")
        self.start.begin()
        self.wd.web_msgbox("Hinweis", self.wd.vbOKOnly, "T")
        self.wd.web_msgbox("Frage?", self.wd.vbYesNo, "T")
        self.start.end()
        messages = self.start.take_messages()
        self.assertEqual([m[2] for m in messages], ["Hinweis", "Frage?"])
        self.assertEqual([m[0].startswith("ask") for m in messages], [False, True])


class PageMethodTests(unittest.TestCase):
    def test_methods_called_by_the_macros_exist(self):
        have = methods("headless/headless_upload.py", "UploadMethods") | methods("headless/headless_page.py", "GeneratorPageBase")
        used = set()
        for folder in ("proggen", "pattgen", "pgcommon"):
            for name in os.listdir(os.path.join(ROOT, folder)):
                if name.endswith(".py"):
                    with open(os.path.join(ROOT, folder, name), encoding="utf-8", errors="replace") as fh:
                        for line in fh:
                            if not line.lstrip().startswith("#"):
                                used.update(re.findall(r"dialog_parent(?:\(\))?\.(\w+)\(", line))
        self.assertIn("start_ARDUINO_program_cmd", used)
        self.assertEqual(used - have, set())


if __name__ == "__main__":
    unittest.main()
