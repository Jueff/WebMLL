# Datei-Version: 1.01 (2026-12-24) - test_ohne_tk_grundlage.py
# ----------------------------------------------------------------------------------------------
# Name:           test_ohne_tk_grundlage.py
# Path:           test_ohne_tk_grundlage.py
# Version:        1.01
# Last Update:    2026-12-24
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-24  Version 6.66 (Issue 241, Schritt D): kein Modul des Programms darf Tk importieren; das Programm startet ohne tkinter
#   1.00  2026-12-24  Neu (Issue 241, Schritt B): Grundmodule ohne tkinter, Meldungen ohne Browser, Methoden der Seiten
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_ohne_tk_grundlage.py

Prueft, dass kein Modul Tk importiert und das Programm ohne tkinter startet, dass Meldungen ohne Browser das Standardergebnis liefern und beim Start
vorgemerkt werden, und dass die Seiten alle Methoden haben, die die uebersetzten Excel-Module ueber dialog_parent aufrufen.
Nicht geprueft: die Dialoge im Browser und das Hochladen auf Hardware."""
import ast
import os
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

SKIP_DIRS = {"__pycache__", ".pio", "libraries", "LEDs_AutoProg", "venv", "venv_web"}
TK_MODULES = {"tkinter", "Tkinter", "tksheet", "tkcolorpicker", "no_tk", "ttkwidgets", "customtkinter"}
# Einzige Ausnahme: das Auswahlfenster fuer g++ (pick_path_dialog) laeuft in einem eigenen Python-Prozess, der Code steht dort als Text
TK_IN_TEXT = {"simulator_linux/compiler_install.py"}


def python_files():
    for folder, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            if name.endswith(".py"):
                yield os.path.relpath(os.path.join(folder, name), ROOT).replace(os.sep, "/")


def tree_of(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as fh:
        return ast.parse(fh.read())


def methods(path, cls):
    return {f.name for c in tree_of(path).body if isinstance(c, ast.ClassDef) and c.name == cls for f in c.body if isinstance(f, ast.FunctionDef)}


class ImportTests(unittest.TestCase):
    def test_no_tk_import_in_any_file(self):
        """Kein Modul des Programms importiert Tk, auch nicht innerhalb einer Funktion oder als Text fuer einen eigenen Prozess"""
        found, in_text, count = [], set(), 0
        for path in python_files():
            count += 1
            for node in ast.walk(tree_of(path)):
                names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""] if isinstance(node, ast.ImportFrom) else []
                found += [f"{path}:{node.lineno} {n}" for n in names if n.split(".")[0] in TK_MODULES]
                if isinstance(node, ast.Constant) and isinstance(node.value, str) and not path.startswith("test_") and re.search(r"^\s*(import|from) tkinter\b", node.value, re.M):
                    in_text.add(path)
        self.assertGreater(count, 300)
        self.assertEqual(found, [])
        self.assertEqual(in_text, TK_IN_TEXT)

    def test_program_starts_without_tk(self):
        """Programm und Programmgenerator starten auch dann, wenn jeder Import von tkinter scheitert"""
        code = ("import sys\nsys.modules['tkinter'] = None\nimport webmobaledlib as w\nw.start_backend()\n"
                "print('Blaetter', len(w.page.workbook.sheets), sorted(m for m in sys.modules if m.split('.')[0] in ('no_tk', 'tkcolorpicker')))")
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            env = dict(os.environ, MLL_DATA_DIR=folder, MLL_HEADLESS="1", PYTHONIOENCODING="utf-8")
            done = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env, capture_output=True, encoding="utf-8", errors="replace", timeout=110)
        self.assertEqual(done.returncode, 0, done.stderr[-3000:])
        line = next(x for x in done.stdout.splitlines() if x.startswith("Blaetter"))
        self.assertGreater(int(line.split()[1]), 5)
        self.assertTrue(line.endswith("[]"), line)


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
