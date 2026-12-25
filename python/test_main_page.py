# Datei-Version: 1.04 (2026-12-25) - test_main_page.py
# ----------------------------------------------------------------------------------------------
# Name:           test_main_page.py
# Path:           test_main_page.py
# Version:        1.04
# Last Update:    2026-12-25
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.04  2026-12-25  Version 6.73: Bereiche Bearbeiten und Testtasten (Rueckgaengig, Kopieren, Ausfuellen, Leertaste, Mini-Farbtest). Zeilen mit '# v1.04'
#   1.03  2026-12-25  Version 6.71: Bereiche Blattreiter und Grafik, dazu ihre Funktionen vor dem ersten Gebrauch. Zeilen mit '# v1.03'
#   1.02  2026-12-25  Version 6.70: Bereiche Verbindung und Hochladen, Knopf und Statuszeile vor dem ersten refresh_status. Zeilen mit '# v1.02'
#   1.01  2026-12-25  Version 6.69: jeder Bereich wird geprueft, Tabelle fuer die Suche schon beim Aufbau, Suche und Druckseite. Zeilen mit '# v1.01'
#   1.00  2026-12-25  Neu (Version 6.68, Issue 234): MainPage und die Bereiche der Hauptseite (_web/main/)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_main_page.py

Prueft die aus build_page() herausgeloesten Bereiche der Hauptseite:
  * jedes self.page.<Name> in _web/main/ gibt es in MainPage, jedes self.page.<Bereich>.<Funktion> in der Klasse des Bereichs
  * kein Bereich braucht webmobaledlib.py
  * die Tabelle ist eingetragen, bevor build_page() das erste Blatt zeigt (sonst fehlen die Markierungen der Suche)
  * Suche, Druckseite, Blattreiter, Grafik, Bearbeiten und Testtasten mit nachgebildeter Hauptseite
  * das Programm (eigener Prozess, ohne LichtMaschine) wird zweimal geoeffnet: jedes Browserfenster bekommt eigene Objekte, alle Elemente und Funktionen sind eingetragen
Nicht geprueft: Bedienung im Browser."""
import ast
import asyncio  # v1.03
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
AREAS = ("saving", "quit", "update", "printing", "search", "connection", "upload", "sheet_tabs", "graphics", "editing", "dcc_buttons")  # v1.01: Bereiche, je Datei in _web/main/ einer
MARK = "MAIN_PAGE_RESULT "
SHARED = ("ctrl", "wb", "version", "here", "log_info", "loop", "generator", "collect_icons", "graph_test_buttons", "icon_large_url",
          "collect_test_buttons", "shapes_debug", "shapes_report", "sync_shapes", "timing_debug")   # v1.04  # v1.01  # v1.03: fuer das ganze Programm gemeinsam, alles andere je Browserfenster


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

    def test_sheet_tabs_have_what_they_need_during_the_build(self):  # v1.03
        """Die Blattreiter fuellen sich schon beim Aufbau; ab page_ready wechseln sie mit activate() das Blatt. Das Kontextmenue braucht den Traeger der Tabelle"""  # v1.04
        with open(os.path.join(ROOT, "webmobaledlib.py"), encoding="utf-8") as fh:
            text = fh.read()
        for early, late in (("main_page.load_sheet_dict = ", "main_page.sheet_tabs.build()"), ("main_page.grid_wrap = ", "main_page.editing.build()"), ("main_page.activate = ", 'main_page.sheet_tabs.tabs_guard["page_ready"] = ')):
            self.assertEqual(text.count(early), 1, early)
            self.assertLess(text.index(early), text.index(late), early)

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


class SheetTabsTests(unittest.TestCase):  # v1.03
    """Blattreiter mit drei nachgebildeten Blaettern: DCC gehoert zum Programm, Anlage und Hafen sind Kopien"""
    def setUp(self):
        from _web.main import graphics, sheet_tabs
        self.page = mock.MagicMock()
        self.page.ctrl.getConfigData.return_value = "0"
        self.sheets = {}
        for name in ("DCC", "Anlage", "Hafen"):
            sheet = mock.Mock(Visible=True, user_hidden=False, tab_color="")
            sheet.Name = name
            self.sheets[name] = sheet
        self.page.wb.sheets = list(self.sheets.values())
        self.page.wb.sheetdict = {"DCC": None}
        self.page.state = {"ws": self.sheets["DCC"], "sheets": self.sheets}
        self.page.graphics = graphics.Graphics(self.page)
        self.area = sheet_tabs.SheetTabs(self.page)
        self.area.tab_bar = mock.MagicMock()
        for target, name in ((sheet_tabs, "ui"), (sheet_tabs.WT, "build_tab")):
            patcher = mock.patch.object(target, name)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.WT = sheet_tabs.WT

    def test_hide_the_active_sheet(self):
        self.area.tab_hide("DCC")
        self.assertTrue(self.sheets["DCC"].user_hidden)
        self.page.activate.assert_called_once_with(self.sheets["Anlage"])
        self.assertEqual(self.area.hidden_sheet_names(), ["DCC"])
        self.sheets["Hafen"].user_hidden = True
        self.assertFalse(self.area.tab_can_hide("Anlage"))

    def test_hidden_start_sheet_during_and_after_the_build(self):
        self.sheets["DCC"].user_hidden = True
        self.area.rebuild_sheet_tabs()
        self.page.activate.assert_not_called()
        self.assertIs(self.page.state["ws"], self.sheets["Anlage"])
        self.assertEqual(self.area.tab_names, ["Anlage", "Hafen"])
        self.page.state["ws"] = self.sheets["DCC"]
        self.area.tabs_guard["page_ready"] = True
        self.area.rebuild_sheet_tabs()
        self.page.activate.assert_called_once_with(self.sheets["Anlage"])

    def test_rename_takes_the_graphics_along(self):
        self.page.graphics.graph_state.update(view={"Anlage": "Grafik"}, pos={"Anlage": {1: (2, 3)}})
        with mock.patch.object(self.WT, "ask_name", mock.AsyncMock(return_value="Bahnhof")):
            asyncio.run(self.area.tab_rename("DCC"))
            self.sheets["DCC"].rename_sheet.assert_not_called()
            asyncio.run(self.area.tab_rename("Anlage"))
        self.sheets["Anlage"].rename_sheet.assert_called_once_with("Bahnhof")
        self.assertEqual((self.page.graphics.graph_state["view"], self.page.graphics.graph_state["pos"]), ({"Bahnhof": "Grafik"}, {"Bahnhof": {1: (2, 3)}}))


class GraphicsTests(unittest.TestCase):  # v1.03
    def setUp(self):
        from _web.main import graphics
        self.page = mock.MagicMock()
        self.sheet = mock.Mock(view_layout=None, view_layout_ver=0)
        self.sheet.Name = "DCC"
        self.page.state = {"ws": self.sheet, "busy": False}
        self.area = graphics.Graphics(self.page)
        self.area.graph_panel = mock.MagicMock()
        import proggen.M28_Diverse as M28
        for patcher in (mock.patch.object(graphics, "ui"), mock.patch.object(M28, "Is_Data_Sheet", return_value=True)):
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_view_shows_table_and_graphics(self):
        self.area.refresh_graph = mock.Mock()
        for view, table, graph in (("Tabelle", True, False), ("Grafik", False, True), ("Beides", True, True)):
            self.area.set_view(view)
            self.assertEqual(self.area.graph_view_for(self.sheet), view)
            self.page.grid_wrap.set_visibility.assert_called_with(table)
            self.area.graph_panel.set_visible.assert_called_with(graph, both=table and graph)
            self.page.view_toggle.set_value.assert_called_with(view)
        self.assertFalse(self.area.graph_state["guard"])

    def test_undo_in_the_plant_view(self):
        self.area.refresh_graph = mock.Mock()
        self.area.graph_state["pos"] = {"DCC": {7: (10, 20)}}
        self.area.lundo_push(self.sheet, "Verschieben")
        self.area.graph_state["pos"]["DCC"][7] = (300, 400)
        self.assertEqual(self.area.lundo_label(self.sheet), "Verschieben")
        asyncio.run(self.area.layout_undo(self.sheet))
        self.assertEqual(self.area.graph_state["pos"]["DCC"], {7: (10, 20)})
        self.assertIsNone(self.area.lundo_label(self.sheet))
        self.area.refresh_graph.assert_called_once_with(self.sheet, True)


class EditingTests(unittest.TestCase):  # v1.04
    """Bearbeiten mit einem nachgebildeten Blatt (kein Datenblatt: vier Zeilen, drei Spalten)"""
    def setUp(self):
        from _web.main import editing
        from proggen import M28_Diverse as M28
        import ExcelAPI.XLA_Application as X02
        self.data = [["V01", "a", ""], ["", "b", ""], ["", "c", ""], ["x", "d", ""]]
        self.sheet = mock.Mock(tksheet=mock.Mock(spec=["data", "get_total_columns", "set_selection"], data=self.data))
        self.sheet.Name = "Notizen"
        self.sheet.tksheet.get_total_columns.return_value = 3
        self.page = mock.MagicMock()
        self.page.state = {"ws": self.sheet, "busy": False}
        self.page.last_column.return_value = 3
        self.page.ctrl.getConfigData.return_value = "0"
        self.selected = []

        async def selected_rows():
            return [{"_r": r} for r in self.selected]

        async def run_in_worker(func):
            return func()
        self.page.grid.get_selected_rows = selected_rows
        self.page.run_in_worker = run_in_worker
        data = self.data

        class Cell:
            def __init__(self, row, col, ws):
                self.__dict__["pos"] = (row - 1, col - 1)

            def __setattr__(self, name, value):
                data[self.pos[0]][self.pos[1]] = value
        for patcher in (mock.patch.object(editing, "ui"), mock.patch.object(M28, "Is_Data_Sheet", return_value=False), mock.patch.object(X02, "CRange", Cell),
                        mock.patch.object(X02, "Application", mock.Mock(EnableEvents=True))):
            patcher.start()
            self.addCleanup(patcher.stop)
        self.editing = editing
        self.area = editing.Editing(self.page)

    def at(self, row, col):
        self.area.ctx_state.update(r=row, col=col)

    def column(self, col):
        return [row[col] for row in self.data]

    def test_fill_series_undo_and_redo(self):
        self.selected = [0, 1, 2]
        self.at(0, "c0")
        asyncio.run(self.area.op_fill_series())
        self.assertEqual(self.column(0), ["V01", "V02", "V03", "x"])
        self.assertIn("2", self.area.undo_menu_label(False))
        asyncio.run(self.area.op_undo())
        self.assertEqual(self.column(0), ["V01", "", "", "x"])
        asyncio.run(self.area.op_redo())
        self.assertEqual(self.column(0), ["V01", "V02", "V03", "x"])
        self.assertEqual(len(self.area.undo_stack(self.sheet)["undo"]), 1)

    def test_undo_after_other_row_count_is_refused(self):
        self.at(3, "c0")
        asyncio.run(self.area.op_clear())
        self.data.append(["", "", ""])
        asyncio.run(self.area.op_undo())
        self.assertEqual(self.data[3][0], "")
        self.assertEqual(self.area.undo_stack(self.sheet)["undo"], [])

    def test_paste_repeats_the_block_in_the_marked_rows(self):
        self.selected = [0, 1, 2, 3]
        self.at(0, "c1")
        asyncio.run(self.area.op_paste(mock.Mock(args={"text": "1\r\n2\r\n"})))
        self.assertEqual(self.column(1), ["1", "2", "1", "2"])

    def test_cut_clears_only_the_cell(self):
        self.at(1, "c1")
        asyncio.run(self.area.op_cut(mock.Mock(args={"text": "b", "meta": None})))
        self.assertEqual(self.data[1], ["", "", ""])
        self.assertEqual(self.column(1), ["a", "", "c", "d"])

    def test_busy_page_writes_nothing(self):
        self.page.state["busy"] = True
        self.assertFalse(asyncio.run(self.area.write_cells([((0, 0), "neu")])))
        self.assertEqual(self.data[0][0], "V01")

    def test_constrgb_numbers(self):
        text = "ConstRGB(#LED, #InCh, 0, 0, 0, 127, 1, 2)"
        parts = self.area.constrgb_parts(text)
        self.assertEqual(parts[3], [0, 0, 0, 127, 1, 2])
        self.assertEqual(self.area.constrgb_text(parts, [1, 2, 3, 4, 5, 6]), "ConstRGB(#LED, #InCh, 1, 2, 3, 4, 5, 6)")
        self.assertIsNone(self.area.constrgb_parts("ConstRGB(#LED, #InCh, 0, 0, 0, 256, 1, 2)"))
        self.assertIsNone(self.area.constrgb_parts("Const(#LED, C1, #InCh, 0, 127)"))


class DccButtonsTests(unittest.TestCase):  # v1.04
    def test_down_presses_and_up_releases(self):
        from _web.main import dcc_buttons
        sheet, shape = mock.Mock(), mock.Mock()
        shape.Name = "S0023 R 01"
        page = mock.MagicMock(timing_debug=False, state={"ws": sheet, "busy": False}, collect_test_buttons=lambda ws: {(4, 6): [shape]})

        async def run_in_worker(func):
            return func()
        page.run_in_worker = run_in_worker
        with mock.patch.object(dcc_buttons, "ui"):
            area = dcc_buttons.DccButtons(page)
            area.tb_press, area.tb_release = mock.Mock(), mock.Mock()
            for args in ({"phase": "up"}, {"phase": "down", "row": 5, "k": 0}, {"phase": "down", "row": 4, "k": 1}):
                asyncio.run(area.on_testbutton(mock.Mock(args=args)))
            area.tb_press.assert_not_called()
            area.tb_release.assert_not_called()
            asyncio.run(area.on_testbutton(mock.Mock(args={"phase": "down", "row": 4, "k": 0})))
            area.tb_press.assert_called_once_with(sheet, shape)
            page.graphics.refresh_graph.assert_called_once_with(sheet, True)
            asyncio.run(area.on_testbutton(mock.Mock(args={"phase": "up"})))
            area.tb_release.assert_called_once_with("S0023 R 01")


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
