# Datei-Version: 1.11 (2026-12-31) - test_main_page.py
# ----------------------------------------------------------------------------------------------
# Name:           test_main_page.py
# Path:           test_main_page.py
# Version:        1.11
# Last Update:    2026-12-31
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.11  2026-12-31  Startseite: die Tabellen der Attrappe haben esp32_options, die gewählte LichtMaschine steht im Blatt (startup 1.03). Zeilen mit '# v1.11'
#   1.10  2026-12-31  Bereich app_install
#   1.09  2026-12-28  Version 7.05 (Issues 426 und 428): jeder Vorgang gibt seinen eigenen Bezug für Dialoge frei. Zeilen mit '# v1.09'
#   1.08  2026-12-28  Unter pytest startet der Testserver wieder: er erbt PYTEST_CURRENT_TEST nicht mehr (NiceGUI hielt ihn sonst fuer einen Screen-Test). Zeilen mit '# v1.08'
#   1.07  2026-12-27  Zweites Fenster bei offener Frage „Wiederherstellen“: ein Zeitgeber mehr, der die Frage übernehmen kann. Zeilen mit '# v1.07'
#   1.06  2026-12-25  Version 6.75 (Issue 234): Bereiche Reiter, Einstellungen, Menue und Startablauf (Reiterwechsel, Rueckfrage, Sprachwechsel, Startseite). Zeilen mit '# v1.06'
#   1.05  2026-12-25  Version 6.74 (Issue 234): Bereiche Spalten, Tabelle, Auswahl, Befehle und Werkzeugleiste, dazu run_in_worker in MainPage. Zeilen mit '# v1.05'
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
  * Suche, Druckseite, Blattreiter, Grafik, Bearbeiten, Testtasten, Spalten, Tabelle, Auswahl, Befehle, Reiter, Einstellungen, Menue und Startablauf mit nachgebildeter Hauptseite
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
AREAS = ("app_install", "saving", "quit", "update", "printing", "search", "connection", "upload", "sheet_tabs", "graphics", "editing", "dcc_buttons",
         "columns", "table", "selection", "commands", "toolbar", "tab_pages", "settings", "menu", "startup")  # v1.06  # v1.05  # v1.01: Bereiche, je Datei in _web/main/ einer
MARK = "MAIN_PAGE_RESULT "
SHARED = ("ctrl", "wb", "version", "here", "log_info", "loop", "generator", "collect_icons", "graph_test_buttons", "icon_large_url",
          "collect_test_buttons", "shapes_debug", "shapes_report", "sync_shapes", "timing_debug", "scroll_debug", "grid_update", "row_height_fixed", "test_button_data")   # v1.04  # v1.05  # v1.01  # v1.03: fuer das ganze Programm gemeinsam, alles andere je Browserfenster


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
        self.assertLess(text.index("    main_page.grid = grid "), text.index('    main_page.table.build()'))  # v1.05

    def test_header_is_known_before_the_first_status(self):  # v1.02
        """refresh_status laeuft schon waehrend des Aufbaus der Seite"""
        with open(os.path.join(ROOT, "webmobaledlib.py"), encoding="utf-8") as fh:
            text = fh.read()
        for name in ("conn_label", "status_label", "connect_btn", "connect_arrow"):
            self.assertLess(text.index("    main_page.%s = %s" % (name, name)), text.index("main_page.connection.refresh_status"), name)

    def test_sheet_tabs_have_what_they_need_during_the_build(self):  # v1.03
        """Die Blattreiter fuellen sich schon beim Aufbau; ab page_ready wechseln sie mit activate() das Blatt. Das Kontextmenue braucht den Traeger der Tabelle, die Werkzeugleiste den Umschalter der Ansicht"""  # v1.04  # v1.05
        with open(os.path.join(ROOT, "webmobaledlib.py"), encoding="utf-8") as fh:
            text = fh.read()
        for early, late in (("main_page.grid_wrap = ", "main_page.editing.build()"), ("main_page.loop = ", "main_page.table.build()"), ("main_page.table.find_hooks[", 'main_page.sheet_tabs.tabs_guard["page_ready"] = '),
                            ("main_page.view_toggle = ", "main_page.toolbar.build("), ("main_page.sv_state = ", "main_page.toolbar.build("), ("main_page.commands.build()", "main_page.toolbar.build("),
                            ("main_page.info = ", "    main_page.table.show(state[\"ws\"])  # v6.74\n    mark("), ("main_page.controls_row = ", "    main_page.table.show(state[\"ws\"])  # v6.74\n    mark(")):  # v1.05
            self.assertEqual(text.count(early), 1, early)
            self.assertLess(text.index(early), text.index(late), early)

    def test_menu_and_tabs_have_what_they_need_during_the_build(self):  # v1.06
        """Reiter mit Option, Menue, Karten und Startablauf laufen schon waehrend des Aufbaus der Seite"""
        with open(os.path.join(ROOT, "webmobaledlib.py"), encoding="utf-8") as fh:
            text = fh.read()
        for early, late in (("main_page.tabs = ", "main_page.tab_pages.apply_optional_tabs()"), ("main_page.tab_pages.optional_tabs = ", "main_page.tab_pages.apply_optional_tabs()"),
                            ("main_page.lib_version_label = ", "main_page.update.update_lib_version()"), ("main_page.autosave_label = ", "main_page.menu.build("), ("main_page.tab_pages.pg_container = ", "main_page.tab_pages.build("),
                            ("web_arbeitsbereich.install(", "main_page.menu.build("), ("main_page.menu.build(", "main_page.tab_pages.build("), ("main_page.tab_pages.build(", "main_page.tab_pages.open_start_tab("),
                            ("main_page.generator = ", "main_page.startup.build()"), ("main_page.dark_mode_el = ", "main_page.tab_pages.build(")):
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
            self.page.table.focus_cell.assert_called_with(sheet.tksheet, 5, 6)
            self.page.find_count.set_text.assert_called_with("2 / 2")
            ui.run_javascript.assert_called_with('window.mllFind = {"2:c11": 1, "5:c6": 2};')
            area.find_step(0)
            self.assertEqual(area.find_state, {"matches": [], "idx": None})
            ui.run_javascript.assert_called_with("window.mllFind = {};")

    def test_print_page(self):
        from _web.main import printing
        area = printing.Printing(self.page)
        area.print_grid = lambda ws: ([(1, "Aktiv", True), (6, "<Typ>", True)], [{"_r": 3, "c1": "x", "c6": "a&b"}, {"_r": 4, "c1": "", "c6": "zwei"}])
        self.page.columns.enable_column.return_value = 1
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
        self.page.table.activate.assert_called_once_with(self.sheets["Anlage"])
        self.assertEqual(self.area.hidden_sheet_names(), ["DCC"])
        self.sheets["Hafen"].user_hidden = True
        self.assertFalse(self.area.tab_can_hide("Anlage"))

    def test_hidden_start_sheet_during_and_after_the_build(self):
        self.sheets["DCC"].user_hidden = True
        self.area.rebuild_sheet_tabs()
        self.page.table.activate.assert_not_called()
        self.assertIs(self.page.state["ws"], self.sheets["Anlage"])
        self.assertEqual(self.area.tab_names, ["Anlage", "Hafen"])
        self.page.state["ws"] = self.sheets["DCC"]
        self.area.tabs_guard["page_ready"] = True
        self.area.rebuild_sheet_tabs()
        self.page.table.activate.assert_called_once_with(self.sheets["Anlage"])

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
        self.page.columns.last_column.return_value = 3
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


class TableTests(unittest.TestCase):  # v1.05
    """Spalten, Tabelle und Auswahl mit einem nachgebildeten Blatt (kein Datenblatt)"""
    def setUp(self):
        from _web.main import columns, selection, table
        from proggen import M28_Diverse as M28
        self.data = [["a", ""], ["", "b"], ["", ""]]
        self.sheet = mock.MagicMock(Flag_move=False, _mll_last_entry=None)
        self.sheet.Name = "Notizen"
        self.sheet.tksheet = mock.Mock(data=self.data, version=1, displayed_rows=None)
        self.page = mock.MagicMock(scroll_debug=False)
        self.page.state = {"ws": None, "busy": False}
        self.page.wb.sheets = [self.sheet]
        self.columns = self.page.columns = columns.Columns(self.page)
        self.table = table.Table(self.page)
        self.selection = selection.Selection(self.page)
        self.ui = mock.MagicMock()
        for patcher in (mock.patch.object(table, "ui", self.ui), mock.patch.object(selection, "ui", self.ui), mock.patch.object(M28, "Is_Data_Sheet", return_value=False)):
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_columns_of_a_plain_sheet(self):
        for name in ("icon_column", "enable_column", "typ_column", "tooltip_columns", "last_column"):
            self.assertIsNone(getattr(self.columns, name)(self.sheet), name)
        self.assertEqual(self.columns.readonly_columns(self.sheet), set())
        self.assertEqual(self.columns.last_entry_row(self.sheet), 2)
        self.data[2][0] = "neu"
        self.assertEqual(self.columns.last_entry_row(self.sheet), 2)               # gemerkt, bis sich der Zaehler aendert
        self.sheet.tksheet.version = 2
        self.assertEqual(self.columns.last_entry_row(self.sheet), 3)

    def test_activate_shows_the_sheet_and_adapts_search_and_connection(self):
        calls = []
        self.table.show = lambda ws: calls.append("show")
        self.table._start_sheet_conn = lambda ws: calls.append("conn")
        self.page.sheet_tabs.tab_bar.value, self.page.sheet_tabs.tab_names, self.page.sheet_tabs.tabs_guard = "DCC", ["DCC", "Notizen"], {"on": False}
        self.table.activate(self.sheet)
        self.assertEqual(calls, ["show"])                                          # beim Aufbau der Seite: Suche und Verbindung fehlen noch
        self.table.find_hooks["marks"] = lambda: calls.append("marks")
        self.table.sheet_conn_hook["fn"] = mock.Mock()
        self.table.activate(self.sheet)
        self.assertEqual(calls, ["show", "show", "marks", "conn"])
        self.assertIs(self.page.state["ws"], self.sheet)
        self.page.ctrl.setConfigData.assert_called_with("LastSheet", "Notizen")
        self.page.sheet_tabs.tab_bar.set_value.assert_called_with("Notizen")
        self.assertFalse(self.page.sheet_tabs.tabs_guard["on"])

    def test_refresh_only_while_a_command_changes_the_sheet(self):
        self.table.show = mock.Mock()
        self.page.state["ws"] = self.sheet
        self.table.refresh_while_busy()
        self.table.show.assert_not_called()
        self.page.state["busy"] = True
        self.table.refresh_while_busy()
        self.table.show.assert_called_once_with(self.sheet)

    def test_selection_of_the_macros_is_followed_once(self):
        self.sheet.tksheet.on_select = []
        self.table.hook_selection()
        self.table.hook_selection()
        self.assertEqual(self.sheet.tksheet.on_select, [self.table.on_prog_select])

    def test_click_on_a_row_number_selects_the_row(self):
        self.page.state["ws"] = self.sheet
        asyncio.run(self.selection.on_cell_clicked(mock.Mock(args={"data": {"_r": 1}, "colId": "_rn"})))
        self.sheet.tksheet.set_selection.assert_called_once_with(rows={1}, cells={(1, 0)}, current=(1, 0), type_="row")
        self.page.graphics.graph_follow.assert_called_once_with(1)

    def test_escape_ends_moving_rows(self):
        note = mock.Mock()
        self.page.state.update(ws=self.sheet, move_note=note)
        event = mock.Mock()
        event.action.keydown, event.key.escape = True, True
        self.selection.on_key(event)
        self.ui.notify.assert_not_called()
        self.sheet.Flag_move = True
        self.selection.on_key(event)
        self.assertFalse(self.sheet.Flag_move)
        self.assertIsNone(self.page.state["move_note"])
        self.ui.notify.assert_called_once()


class CommandsTests(unittest.TestCase):  # v1.05
    def setUp(self):
        from _web.main import commands
        import ExcelAPI.XLA_Application as X02
        from proggen import M28_Diverse as M28
        self.sheet = mock.MagicMock()
        self.sheet.Name = "DCC"
        self.sheet.tksheet.data = [[""]] * 9
        self.sheet.tksheet.get_selected_rows.return_value = [4]
        self.sheet.tksheet.get_selected_cells.return_value = [(4, 0)]
        self.sheet.tksheet.displayed_row_to_data.side_effect = lambda row: row
        self.page = mock.MagicMock()
        self.page.state = {"ws": self.sheet, "busy": False}
        self.page.wb.sheets = [self.sheet]
        self.page.ctrl.weblog = None
        self.page.editing.first_data_row0.return_value = 2
        self.page.graphics.offer_extensions = mock.AsyncMock(return_value=False)
        self.page.selection.fire_selection_event = mock.AsyncMock()

        async def run_in_worker(func):
            return func()
        self.page.run_in_worker = run_in_worker
        self.area = commands.Commands(self.page)
        self.area.after_row_command = mock.Mock()
        self.ui = mock.MagicMock()
        for patcher in (mock.patch.object(commands, "ui", self.ui), mock.patch.object(X02, "ActiveSheet", self.sheet, create=True), mock.patch.object(X02, "ActiveCell"),
                        mock.patch.object(M28, "Is_Data_Sheet", return_value=True), mock.patch.object(self.area, "hang_watch_start"), mock.patch.object(self.area, "hang_watch_stop")):
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_row_command_goes_into_the_history_and_marks_the_copy(self):
        self.area.F00_copy = mock.Mock(side_effect=lambda: None)
        self.area.row_command_labels = {self.area.F00_copy: "Zeilen dupliziert"}
        asyncio.run(self.area.run_command(self.area.F00_copy, "Duplizieren")())
        self.assertEqual(self.area.F00_copy.call_count, 1)
        self.area.after_row_command.assert_called_once_with(self.sheet, 5, 1)
        self.page.editing.sheet_record.assert_called_once()
        self.page.graphics.select_row.assert_called_once_with(self.sheet, 5)
        self.page.table.show.assert_called_once_with(self.sheet)

    def test_header_rows_are_protected(self):
        self.sheet.tksheet.get_selected_rows.return_value = [1]
        self.area.F00_delete = mock.Mock()
        asyncio.run(self.area.run_command(self.area.F00_delete, "Loeschen")())
        self.area.F00_delete.assert_not_called()
        self.ui.notify.assert_called_once()

    def test_busy_page_refuses_and_an_error_is_shown(self):
        func = mock.Mock(side_effect=ValueError("kaputt"))
        self.page.state["busy"] = True
        asyncio.run(self.area.run_command(func, "Test")())
        func.assert_not_called()
        self.page.state["busy"] = False
        with self.assertLogs("webmobaledlib", "ERROR"):
            asyncio.run(self.area.run_command(func, "Test")())
        self.assertIn("kaputt", self.ui.notify.call_args[0][0])
        self.page.table.show.assert_called_once_with(self.sheet)


class WorkerTests(unittest.TestCase):  # v1.05
    def test_busy_until_the_last_command_ends(self):
        from _web.main import main_page
        page = main_page.MainPage(mock.Mock(), mock.Mock(), {"busy": False}, "0", ROOT, {})
        page.offer_download = mock.Mock()
        seen = []

        async def io_bound(func):
            await asyncio.sleep(0)
            return func()

        async def both():
            return await asyncio.gather(page.run_in_worker(lambda: seen.append(dict(page.state)) or 1), page.run_in_worker(lambda: seen.append(dict(page.state)) or 2))
        with mock.patch.object(main_page, "run", mock.Mock(io_bound=io_bound)), mock.patch.object(main_page, "context"), mock.patch.object(main_page, "ui") as ui, \
                mock.patch.object(main_page.web_dialogs, "take_downloads", return_value=[(__file__, "a.txt"), (__file__ + ".fehlt", "b.txt")]), \
                mock.patch.object(main_page.web_dialogs, "set_bridge"), mock.patch.object(main_page.web_dialogs, "clear_bridge") as clear:
            self.assertEqual(asyncio.run(both()), [1, 2])
        self.assertEqual(seen[0], {"busy": True, "busy_n": 2})
        self.assertEqual(page.state, {"busy": False, "busy_n": 0})
        # clear.assert_called_once_with()  # v1.09 (entfallen)
        self.assertEqual(clear.call_count, 2)  # v1.09
        page.offer_download.assert_called_once_with(__file__, "a.txt")
        ui.notify.assert_called_once()


class TabPagesTests(unittest.TestCase):  # v1.06
    """Wechsel der Reiter, Reiter mit Option und Reiter der Adresse mit nachgebildeten Karten"""
    def setUp(self):
        from _web.main import menu, settings, tab_pages
        self.page = mock.MagicMock(zugziel_state={"view": None})
        self.page.state = {"ws": "DCC", "busy": False, "colorcheck": mock.Mock()}
        self.page.settings = settings.Settings(self.page)
        self.page.menu = menu.Menu(self.page)
        self.page.connection.sync_connection_to_sheet = mock.AsyncMock()
        self.page.connection._connect_command = mock.AsyncMock()
        self.page.ctrl.is_connection_open.return_value = True
        self.area = self.page.tab_pages = tab_pages.TabPages(self.page)
        for name in vars(self.area):
            if name.endswith("_container"):
                setattr(self.area, name, mock.MagicMock())
        self.ui = mock.MagicMock()
        for target, name, value in ((tab_pages, "ui", self.ui), (tab_pages.web_dialogs, "safe_delete", mock.Mock()), (tab_pages.web_tabs, "tab_enabled", mock.Mock(return_value=True)),
                                    (tab_pages.web_tabs, "is_beginner_mode", mock.Mock(return_value=False))):
            patcher = mock.patch.object(target, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.web_tabs = tab_pages.web_tabs

    def go(self, tab):
        asyncio.run(self.area.on_tab(mock.Mock(value=tab)))

    def test_first_visit_builds_the_page_and_leaving_ends_the_direct_mode(self):
        self.area.build_farb = mock.Mock()
        self.go("farb")
        self.go("mon")
        self.go("farb")
        self.area.build_farb.assert_called_once_with()
        self.page.state["colorcheck"].tab_unselected.assert_called_once_with()
        self.assertEqual(self.page.state["colorcheck"].tab_selected.call_count, 2)
        self.assertEqual(self.area.tab_state, {"cur": "farb"})
        self.area.farb_container.set_visibility.assert_called_with(True)
        self.area.pg_container.set_visibility.assert_called_with(False)
        self.page.connection._connect_command.assert_not_awaited()

    def test_a_failed_connection_is_tried_once(self):
        self.area.build_farb = mock.Mock()
        self.page.ctrl.is_connection_open.return_value = False
        for tab in ("farb", "pg", "farb"):
            self.go(tab)
        self.page.connection._connect_command.assert_awaited_once_with()
        self.assertTrue(self.page.state["auto_connect_failed"])

    def test_leaving_changed_settings_asks(self):
        cfg = mock.Mock()
        self.page.settings.settings_pages["config"] = (cfg, "Titel", "Text")
        for answer, tab, saved in ((None, "config", 0), (False, "pg", 0), (True, "pg", 1)):
            async def dialog(answer=answer):
                return answer
            self.area.tab_state = {"cur": "config"}
            cfg.reset_mock()
            self.ui.dialog.return_value.props.return_value.__enter__.return_value = dialog()
            self.go("pg")
            self.assertEqual((self.area.tab_state["cur"], cfg.save.call_count), (tab, saved))
        self.page.tabs.set_value.assert_called_once_with("config")

    def test_optional_tabs_and_menu_entries(self):
        self.area.optional_tabs = {"z21": mock.Mock(), "patt": mock.Mock()}
        self.page.menu.menu_elems.update(progcfg=mock.Mock(), sim=mock.Mock())
        self.page.tabs.value = "z21"
        self.web_tabs.tab_enabled.side_effect = lambda tab, ctrl: tab == "patt"
        self.area.apply_optional_tabs()
        self.area.optional_tabs["z21"].set_visibility.assert_called_once_with(False)
        self.area.optional_tabs["patt"].set_visibility.assert_called_once_with(True)
        self.page.menu.menu_elems["progcfg"].set_visibility.assert_called_once_with(False)
        self.page.menu.menu_elems["sim"].set_visibility.assert_called_once_with(True)
        self.page.tabs.set_value.assert_called_once_with("pg")

    def test_tab_of_the_address_and_of_a_macro(self):
        self.area.open_start_tab("farb", True)
        self.page.tabs.set_value.assert_called_once_with("farb")
        self.ui.timer.assert_called_once()
        self.web_tabs.tab_enabled.return_value = False
        self.area.open_start_tab("servo2", False)
        self.page.tabs.set_value.assert_called_once()
        self.assertEqual(self.ui.notify.call_args[1], {"type": "warning"})
        self.area.web_show_page("ProgGeneratorPage")
        self.page.loop.call_soon_threadsafe.call_args[0][0]()
        self.page.tabs.set_value.assert_called_with("pg")


class SettingsTests(unittest.TestCase):  # v1.06
    def setUp(self):
        from _web.main import settings
        from proggen import M09_Language as M09
        self.page = mock.MagicMock(lang_active={"value": 1})
        self.page.state = {"ws": "DCC", "all_cols": True}
        self.page.ctrl.getConfigData.return_value = "0"
        self.area = settings.Settings(self.page)
        self.i18n = mock.Mock()
        for target, name, value in ((settings, "ui", mock.MagicMock()), (settings, "web_i18n", self.i18n), (settings, "web_sim_ui", mock.Mock()), (settings, "web_layout", mock.Mock()),
                                    (settings, "font_scales", mock.Mock(return_value={"grid": 1.0})), (settings, "font_css", mock.Mock(return_value="")), (settings, "theme_value", mock.Mock(return_value=True)),
                                    (M09, "Get_ExcelLanguage", mock.Mock(return_value=1)), (M09, "Language_Changed", mock.Mock())):
            patcher = mock.patch.object(target, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.M09 = M09

    def test_saved_settings_take_effect(self):
        self.area.after_settings_save({})
        self.assertFalse(self.page.state["all_cols"])                              # versteckte Tabellen aus: wieder nur die Spalten bis Q
        self.page.toolbar.b_cols.set_visibility.assert_called_once_with(False)
        self.page.tab_pages.apply_optional_tabs.assert_called_once_with()
        self.page.sheet_tabs.rebuild_sheet_tabs.assert_called_once_with()
        self.page.table.show.assert_called_once_with("DCC")
        self.assertIs(self.page.dark_mode_el.value, True)
        self.i18n.reload_all_clients.assert_not_called()

    def test_new_language_reloads_every_window(self):
        self.M09.Get_ExcelLanguage.return_value = 0
        self.area.after_settings_save({})
        self.i18n.reload_all_clients.assert_called_once_with()
        self.assertEqual(self.page.lang_active, {"value": 0})
        self.page.table.show.assert_not_called()

    def test_led_count_and_row_colors(self):
        self.area.on_settings_save({"maxLEDcount": "300"})
        self.area.on_settings_save({"maxLEDcount": "viele"})
        self.page.ctrl.set_maxLEDcnt.assert_called_once_with(300)
        self.area.color_sheets = mock.Mock()
        self.area.after_progcfg_save({})
        self.area.after_progcfg_save_all({})
        self.assertEqual(self.area.color_sheets.call_args_list, [mock.call(False), mock.call(True)])


class StartupTests(unittest.TestCase):  # v1.06
    def setUp(self):
        from _web.main import startup
        self.startup, self.page, self.ui = startup, mock.MagicMock(), mock.MagicMock()
        for patcher in (mock.patch.object(startup, "ui", self.ui), mock.patch.dict(startup._RECOVERY, checked=False), mock.patch.dict(startup._STARTPAGE, done=False, open=False),
                        mock.patch.dict(startup._AUTOCONNECT, done=False)):
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_once_per_program_not_per_window(self):
        for count in (6, 4):                                                       # zweites Fenster: Zwischenspeichern, Meldungen vom Start, Erweiterungen und (Frage noch offen) Übernehmen  # v1.07
            self.ui.timer.reset_mock()
            self.startup.Startup(self.page).build()
            self.assertEqual(self.ui.timer.call_count, count)

    def test_choice_of_the_start_page(self):
        from _web import web_startpage as SP
        from proggen import M02_Public as M02
        sheets = []
        for name in ("DCC", "Selectrix", "CAN"):
            sheet = mock.Mock(Visible=True, user_hidden=False, esp32_options={})  # v1.11
            sheet.Name = name
            sheet.Cells.return_value = name
            sheets.append(sheet)
        self.page.wb.sheets = sheets
        self.page.state = {"ws": sheets[0]}
        done = mock.AsyncMock()
        self.page.commands.run_command = mock.Mock(return_value=done)
        with mock.patch.object(SP, "plan_sheets", return_value=(["DCC", "CAN"], ["Selectrix"], "Selectrix")), mock.patch.object(SP, "program_file", return_value=""):
            asyncio.run(self.startup.Startup(self.page).start_with_choice("Selectrix", "Nano"))
        self.assertEqual([s.user_hidden for s in sheets], [True, False, True])
        sheets[0].Cells.assert_called_with(M02.SH_VARS_ROW, M02.PAGE_ID_COL)
        self.page.table.activate.assert_called_once_with(sheets[1])
        done.assert_awaited_once_with()
        self.assertEqual(sheets[1].esp32_options, {"device": "Nano"})  # v1.11


class TwoWindowsTest(unittest.TestCase):
    def test_every_window_has_its_own_objects(self):
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        with tempfile.TemporaryDirectory(prefix="mll_main_page_", ignore_cleanup_errors=True) as data:
            env = {k: v for k, v in os.environ.items() if k != "PYTEST_CURRENT_TEST"}  # v1.08
            res = subprocess.run([sys.executable, os.path.abspath(__file__), "--serve", str(port)], capture_output=True, timeout=110,
                                 env={**env, "MLL_DATA_DIR": data, "PYTHONIOENCODING": "utf-8"})  # v1.08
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
