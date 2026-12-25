# Datei-Version: 1.02 (2026-12-25) - test_main_page.py
# ----------------------------------------------------------------------------------------------
# Name:           test_main_page.py
# Path:           test_main_page.py
# Version:        1.02
# Last Update:    2026-12-25
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2026-12-25  Version 6.70: Bereiche Verbindung und Hochladen, Knopf und Statuszeile vor dem ersten refresh_status. Zeilen mit '# v1.02'
#   1.01  2026-12-25  Version 6.69: jeder Bereich wird geprueft, Tabelle fuer die Suche schon beim Aufbau, Suche und Druckseite. Zeilen mit '# v1.01'
#   1.00  2026-12-25  Neu (Version 6.68, Issue 234): MainPage und die Bereiche der Hauptseite (_web/main/)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_main_page.py

Prueft die aus build_page() herausgeloesten Bereiche der Hauptseite:
  * jedes self.page.<Name> in _web/main/ gibt es in MainPage, jedes self.page.<Bereich>.<Funktion> in der Klasse des Bereichs
  * kein Bereich braucht webmobaledlib.py
  * die Tabelle ist eingetragen, bevor build_page() das erste Blatt zeigt (sonst fehlen die Markierungen der Suche)
  * Suche und Druckseite mit nachgebildeter Hauptseite
  * das Programm (eigener Prozess, ohne LichtMaschine) wird zweimal geoeffnet: jedes Browserfenster bekommt eigene Objekte, alle Elemente und Funktionen sind eingetragen
Nicht geprueft: Bedienung im Browser."""
import ast
import json
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.request
from unittest import mock  # v1.01

ROOT = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.join(ROOT, "_web", "main")
sys.path.insert(0, ROOT)
AREAS = ("saving", "quit", "update", "printing", "search", "connection", "upload")  # v1.01: Bereiche, je Datei in _web/main/ einer
MARK = "MAIN_PAGE_RESULT "
SHARED = ("ctrl", "wb", "version", "here", "log_info", "loop", "generator")   # v1.01: fuer das ganze Programm gemeinsam, alles andere je Browserfenster


def serve(port):
    """Eigener Prozess: Programm starten, die Seite zweimal holen, Ergebnis ausgeben"""
    import runpy
    from _web.main import main_page
    pages, original = [], main_page.MainPage.__init__

    def init(self, *args):
        original(self, *args)
        pages.append(self)
    main_page.MainPage.__init__ = init

    def client():
        result = {}
        try:
            for _ in range(90):
                try:
                    socket.create_connection(("127.0.0.1", port), 1).close()
                    break
                except OSError:
                    time.sleep(1)
            for _ in range(2):
                urllib.request.urlopen("http://127.0.0.1:%d/" % port, timeout=60).read()
            result = {"count": len(pages),
                      "missing": sorted({k for p in pages for k, v in vars(p).items() if v is None}),
                      "same": sorted(k for k in vars(pages[0]) if vars(pages[0])[k] is vars(pages[1])[k]),
                      "linked": all(getattr(p, name).page is p for p in pages for name in AREAS)}  # v1.01
        except Exception as ex:  # noqa: BLE001
            result["error"] = repr(ex)
        print(MARK + json.dumps(result), flush=True)
        os._exit(0)
    threading.Thread(target=client, daemon=True).start()
    os.chdir(ROOT)
    sys.argv = ["webmobaledlib.py", "--host", "127.0.0.1", "--port", str(port), "--no-browser"]
    runpy.run_path(os.path.join(ROOT, "webmobaledlib.py"), run_name="__main__")


class SourceTests(unittest.TestCase):
    def setUp(self):
        self.trees = {}
        for name in sorted(os.listdir(FOLDER)):
            if name.endswith(".py"):
                with open(os.path.join(FOLDER, name), encoding="utf-8") as fh:
                    self.trees[name] = ast.parse(fh.read())

    def members(self, name):
        """Methoden und self-Attribute der Klasse in der Datei name"""
        cls = next(n for n in self.trees[name].body if isinstance(n, ast.ClassDef))
        found = {n.name for n in cls.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        return found | {n.attr for n in ast.walk(cls) if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store) and isinstance(n.value, ast.Name) and n.value.id == "self"}

    def test_used_names_exist(self):
        page = self.members("main_page.py")
        for name, tree in self.trees.items():
            for node in ast.walk(tree):
                if not isinstance(node, ast.Attribute):
                    continue
                text = ast.unparse(node).split(".")
                if text[:2] == ["self", "page"] and len(text) == 3:
                    self.assertIn(text[2], page, name)
                elif text[:2] == ["self", "page"] and len(text) == 4 and text[2] + ".py" in self.trees:
                    self.assertIn(text[3], self.members(text[2] + ".py"), name)
                elif text[0] == "self" and len(text) == 2 and name not in ("__init__.py", "main_page.py"):
                    self.assertIn(text[1], self.members(name), name)

    def test_every_area_is_listed(self):  # v1.01
        self.assertEqual(sorted(n + ".py" for n in AREAS), sorted(set(self.trees) - {"__init__.py", "main_page.py"}))

    def test_grid_is_known_before_the_first_sheet(self):  # v1.01
        """show() markiert schon beim Aufbau die Treffer der Suche; ein Fehler dort wuerde nur im Protokoll stehen"""
        with open(os.path.join(ROOT, "webmobaledlib.py"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertEqual(text.count("    main_page.grid = grid "), 1)
        self.assertLess(text.index("    main_page.grid = grid "), text.index('    find_hooks["marks"] = '))

    def test_header_is_known_before_the_first_status(self):  # v1.02
        """refresh_status laeuft schon waehrend des Aufbaus der Seite"""
        with open(os.path.join(ROOT, "webmobaledlib.py"), encoding="utf-8") as fh:
            text = fh.read()
        for name in ("conn_label", "status_label", "connect_btn", "connect_arrow"):
            self.assertLess(text.index("    main_page.%s = %s" % (name, name)), text.index("main_page.connection.refresh_status"), name)

    def test_no_part_needs_the_main_file(self):
        for name, tree in self.trees.items():
            for node in ast.walk(tree):
                modules = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module] if isinstance(node, ast.ImportFrom) else []
                self.assertNotIn("webmobaledlib", modules, name)


class AreaTests(unittest.TestCase):  # v1.01
    """Suche und Drucken mit einer nachgebildeten Hauptseite"""
    def setUp(self):
        self.page = mock.MagicMock()

    def test_search_steps_and_ends(self):
        from _web.main import search
        with mock.patch.object(search, "ui") as ui:
            area = search.Search(self.page)
            sheet = mock.Mock(Name="DCC")
            sheet.Name = "DCC"
            self.page.state = {"ws": sheet, "sheets": {"DCC": sheet}}
            self.page.find_input.value = "RGB"
            area.find_state["matches"] = [("DCC", 2, 11), ("DCC", 5, 6)]
            area.find_step(1)
            area.find_step(1)
            self.assertEqual(area.find_state["idx"], 1)
            self.page.focus_cell.assert_called_with(sheet.tksheet, 5, 6)
            self.page.find_count.set_text.assert_called_with("2 / 2")
            ui.run_javascript.assert_called_with('window.mllFind = {"2:c11": 1, "5:c6": 2};')
            area.find_step(0)
            self.assertEqual(area.find_state, {"matches": [], "idx": None})
            ui.run_javascript.assert_called_with("window.mllFind = {};")

    def test_print_page(self):
        from _web.main import printing
        area = printing.Printing(self.page)
        area.print_grid = lambda ws: ([(1, "Aktiv", True), (6, "<Typ>", True)], [{"_r": 3, "c1": "x", "c6": "a&b"}, {"_r": 4, "c1": "", "c6": "zwei"}])
        self.page.enable_column.return_value = 1
        sheet = mock.Mock()
        sheet.Name = "DCC"
        html = area.print_html(sheet, [6], False, True, {4})
        self.assertIn("&lt;Typ&gt;", html)
        self.assertIn("a&amp;b", html)
        self.assertNotIn("zwei", html)


class TwoWindowsTest(unittest.TestCase):
    def test_every_window_has_its_own_objects(self):
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        with tempfile.TemporaryDirectory(prefix="mll_main_page_", ignore_cleanup_errors=True) as data:
            res = subprocess.run([sys.executable, os.path.abspath(__file__), "--serve", str(port)], capture_output=True, timeout=110,
                                 env={**os.environ, "MLL_DATA_DIR": data, "PYTHONIOENCODING": "utf-8"})
        out = res.stdout.decode("utf-8", "replace")
        lines = [x for x in out.splitlines() if x.startswith(MARK)]
        self.assertEqual(len(lines), 1, out[-2000:] + res.stderr.decode("utf-8", "replace")[-2000:])
        result = json.loads(lines[0][len(MARK):])
        self.assertNotIn("error", result)
        self.assertEqual((result["count"], result["linked"], result["missing"]), (2, True, []))
        self.assertEqual(result["same"], sorted(SHARED))


if __name__ == "__main__":
    if sys.argv[1:2] == ["--serve"]:
        serve(int(sys.argv[2]))
    unittest.main(verbosity=2)
