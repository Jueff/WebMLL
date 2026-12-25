# Datei-Version: 1.06 (2026-12-25) - test_symbol_doppelklick.py
# ----------------------------------------------------------------------------------------------
# Name:           test_symbol_doppelklick.py
# Path:           test_symbol_doppelklick.py
# Version:        1.06
# Last Update:    2026-12-25
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.06  2026-12-25  Version 6.74 (Issue 234): on_cell_clicked und update_dbl kommen aus _web/main/ (selection.py, table.py). Zeilen mit '# v1.06'
#   1.05  2026-12-25  Version 6.73 (Issue 234): on_dblmacro und quick_edit_macro kommen aus _web/main/editing.py. Zeilen mit '# v1.05'
#   1.04  2026-12-25  Version 6.71 (Issue 234): graph_follow kommt aus main_page.graphics. Zeilen mit '# v1.04'
#   1.03  2026-12-24  Version 6.67 (Issue 234): JS_DBLCLICK steht jetzt in _web/mll_js/dblclick.js (web_js)
#   1.02  2026-12-24  Version 6.65 (Issue 241, Schritt C): an _web/forms/ angepasst
#   1.01  2026-12-20  Doppelklick nur noch in der Tabelle des Programm Generators und nur im Reiter pg (webmobaledlib 6.47, Pull Request 247): Ersatz tabs im Namensraum, Ersatzzelle kennt .mll-proggen-grid. Zeilen mit '# v1.01'
#   1.00  2026-11-30  Neu: Doppelklick auf das Makro-Symbol der Tabelle oeffnet gleich den Dialog des Makros (webmobaledlib 5.73, web_macro_tree 1.15)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_symbol_doppelklick.py   (ohne Browser; mit dem Python der Anwendung, dort liegt nicegui)

Prueft:
  * web_macro_tree.macro_result_for_text: dieselbe Suche wie die Makroauswahl (Text bis zur Klammer, Rueckfall ueber den Namen, nur Makros im Baum)
  * on_cell_clicked aus _web/main/selection.py, on_dblmacro / quick_edit_macro aus _web/main/editing.py (Ersatzobjekte): Einfachklick wartet und oeffnet
    die Makroauswahl; ein Doppelklick bricht das ab und oeffnet den Dialog des Makros mit force_result; unbekanntes Makro: Hinweis; leere Zelle: Makroauswahl
  * JS_DBLCLICK (mit node, falls vorhanden): Doppelklick auf das Symbol meldet quick, Umschalt auf Name bleibt 'Bearbeiten'
  * Der neue Hinweistext ist in allen sechs Sprachen uebersetzt (echter Uebersetzer web_i18n)"""
import asyncio
import json
import os
import shutil
import subprocess
import sys
import time
import types
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import ExcelAPI  # noqa: E402  # v1.05
import proggen  # noqa: E402  # v1.05
from _web import web_js  # noqa: E402  # v1.03
from _web.main import editing, selection, table  # noqa: E402  # v1.05  # v1.06


# ------------------------------------------------------------------ web_macro_tree.macro_result_for_text
class MacroResultTests(unittest.TestCase):
    def setUp(self):
        from _web.forms import macro_tree as wmt
        self.wmt = wmt
        items = [{"row": 10, "name_cell": "Const", "group": "A"}, {"row": 20, "name_cell": "ServoAnim", "group": "B"},
                 {"row": 30, "name_cell": "Hidden", "group": "*Hidden"}]
        info = {10: {"name_cell": "Const"}, 20: {"name_cell": "ServoAnim"}, 30: {"name_cell": "Hidden"}}
        self.find = {"Const(": 10, "House(": 0}
        self.m09 = types.SimpleNamespace(Find_Macro_in_Lib_Macros_Sheet=lambda s: self.find.get(s, 0))
        self.patches = [mock.patch.object(wmt, "collect_macro_rows", lambda: (items, info)),
                        mock.patch.object(wmt, "leaf_rows_of", lambda it: {10, 20}),
                        mock.patch.dict(sys.modules, {"proggen.M09_Select_Macro": self.m09}), mock.patch.object(proggen, "M09_Select_Macro", self.m09, create=True)]  # v1.06
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in reversed(self.patches):  # v1.06
            p.stop()

    def test_empty_text(self):
        self.assertEqual(self.wmt.macro_result_for_text(""), "")
        self.assertEqual(self.wmt.macro_result_for_text(None), "")
        self.assertEqual(self.wmt.macro_result_for_text("   "), "")

    def test_found_by_find_name(self):
        self.assertEqual(self.wmt.macro_result_for_text("Const(C_ALL, 1, 2, 3)"), "Const,10")

    def test_text_is_cut_at_the_bracket(self):
        self.find["Const("] = 10
        self.assertEqual(self.wmt.macro_result_for_text("  Const(C_ALL,\n 255)  "), "Const,10")

    def test_fallback_by_name(self):
        self.assertEqual(self.wmt.macro_result_for_text("// #ServoAnim(0,2,1)"), "ServoAnim,20")

    def test_unknown_macro(self):
        self.assertEqual(self.wmt.macro_result_for_text("Gibtsnicht(1)"), "")

    def test_hidden_group_is_unknown(self):
        self.assertEqual(self.wmt.macro_result_for_text("Hidden(1)"), "")

    def test_house_t_is_house(self):
        seen = []
        self.m09.Find_Macro_in_Lib_Macros_Sheet = lambda s: seen.append(s) or 10
        self.assertEqual(self.wmt.macro_result_for_text("HouseT(1,2)"), "Const,10")
        self.assertEqual(seen, ["House("])


# ------------------------------------------------------------------ Server: Klick, Doppelklick, Schnellbearbeitung
class Event:
    def __init__(self, args):
        self.args = args


class Env:
    """Ersatzobjekte fuer die Bereiche Auswahl und Bearbeiten der Hauptseite"""  # v1.06
    ICON = 2
    CONFIG = 4

    def __init__(self, cell_text="Const(C_ALL, 1)", found="Const,10", delay=0.05):
        self.opened, self.forced, self.cleared, self.notified = [], [], [], []
        self.cell_text, self.found = cell_text, found
        self.state = {"busy": False, "ws": self.make_ws()}
        wmt = types.SimpleNamespace(force_result=self.forced.append, clear_forced=lambda: self.cleared.append(True),
                                    macro_result_for_text=lambda text: self.found)
        self.ui = types.SimpleNamespace(notify=lambda text, **kw: self.notified.append((text, kw)))
        ws = self.state["ws"]

        async def open_macro_dialog(ws_):
            self.opened.append(list(self.forced))

        async def fire_selection_event(ws_):
            await asyncio.sleep(0)

        async def run_in_worker(fn):
            return fn()

        m25 = types.SimpleNamespace(MacIcon_Col=self.ICON + 1, Config__Col=self.CONFIG + 1, Inp_Typ_Col=9, LanName_Col=3,
                                    Make_sure_that_Col_Variables_match=lambda ws_: None)
        self.ns = {"state": self.state, "asyncio": asyncio, "time": time, "ICON_CLICK_DELAY": delay, "open_macro_dialog": open_macro_dialog,
                   "fire_selection_event": fire_selection_event, "run_in_worker": run_in_worker, "ui": self.ui, "tr": lambda t, **kw: t,
                   "logger": mock.MagicMock(), "M25": m25, "M02": types.SimpleNamespace(FirstDat_Row=3),
                   "M28": types.SimpleNamespace(Is_Data_Sheet=lambda ws_: True), "M20": mock.MagicMock(), "X02": mock.MagicMock(),
                   "web_layout": mock.MagicMock(), "ctrl": mock.MagicMock(), "event_col_id": lambda a: a["colId"],
                   "SCROLL_DEBUG": False, "main_page": types.SimpleNamespace(graphics=types.SimpleNamespace(graph_follow=lambda r: None)), "is_libraries_sheet": lambda ws_: False,  # v1.04
                   "library_select_column": lambda: -1, "M37": mock.MagicMock(), "enable_column": lambda ws_: 0,
                   "icon_column": lambda ws_: self.ICON,
                   "tabs": types.SimpleNamespace(value="pg")}  # v1.01: webmobaledlib 6.47
        self.wmt = wmt
        # "from _web.forms import macro_tree" in quick_edit_macro: Ersatzmodul
        self.mod = mock.patch.dict(sys.modules, {"_web.forms.macro_tree": wmt})
        self.mod.start()
        import _web.forms
        self._old_attr = getattr(_web.forms, "macro_tree", None)
        _web.forms.macro_tree = wmt
        page = types.SimpleNamespace(state=self.state, ctrl=self.ns["ctrl"], tabs=self.ns["tabs"], table=mock.Mock(), run_in_worker=run_in_worker, scroll_debug=False, graphics=mock.Mock(),  # v1.05  # v1.06
                                     columns=types.SimpleNamespace(is_libraries_sheet=lambda ws_: False, library_select_column=lambda: -1, enable_column=lambda ws_: 0, icon_column=lambda ws_: self.ICON),  # v1.06
                                     selection=types.SimpleNamespace(fire_selection_event=fire_selection_event, open_macro_dialog=lambda ws_: self.ns["open_macro_dialog"](ws_)))  # v1.05  # v1.06
        self.patches = [mock.patch.object(editing, name, self.ns[name]) for name in ("ui", "tr", "logger", "web_layout")]  # v1.05
        for name, module in (("M25_Columns", "M25"), ("M02_Public", "M02"), ("M28_Diverse", "M28"), ("M20_PageEvents_a_Functions", "M20"), ("M37_Inst_Libraries", "M37")):  # v1.05  # v1.06
            self.patches += [mock.patch.dict(sys.modules, {"proggen." + name: self.ns[module]}), mock.patch.object(proggen, name, self.ns[module], create=True)]  # v1.05
        self.patches += [mock.patch.dict(sys.modules, {"ExcelAPI.XLA_Application": self.ns["X02"]}), mock.patch.object(ExcelAPI, "XLA_Application", self.ns["X02"], create=True)]  # v1.05
        self.patches += [mock.patch.object(selection, name, self.ns[name]) for name in ("ui", "tr", "logger", "ICON_CLICK_DELAY", "event_col_id")]  # v1.06
        for patcher in self.patches:  # v1.05
            patcher.start()  # v1.05
        area = editing.Editing(page)  # v1.05
        self.quick = area.quick_edit_macro  # v1.05
        self.on_dbl = area.on_dblmacro  # v1.05
        clicks = selection.Selection(page)  # v1.06
        clicks.fire_selection_event, clicks.open_macro_dialog = page.selection.fire_selection_event, page.selection.open_macro_dialog  # v1.06
        self.on_click = clicks.on_cell_clicked  # v1.06

    def close(self):
        for patcher in reversed(self.patches):  # v1.05
            patcher.stop()  # v1.05
        import _web.forms
        if self._old_attr is not None:
            _web.forms.macro_tree = self._old_attr
        else:  # v1.05
            del _web.forms.macro_tree  # v1.05
        self.mod.stop()

    def make_ws(self):
        env = self
        data = {(5, self.CONFIG): self.cell_text}
        sheet = types.SimpleNamespace(set_selection=lambda **kw: None, get_cell_data=lambda r, c: env.cell_text)
        return types.SimpleNamespace(tksheet=sheet, Activate=lambda: None, Name="Daten")

    @staticmethod
    def click(row, col):
        return Event({"data": {"_r": row}, "colId": f"c{col}"})


def run(coro_list):
    async def runner():
        await asyncio.gather(*coro_list)
    asyncio.run(runner())


class QuickEditTests(unittest.TestCase):
    def tearDown(self):
        self.env.close()

    def test_known_macro_opens_dialog_without_selection(self):
        self.env = Env()
        run([self.env.quick(self.env.state["ws"], 5, self.env.ICON)])
        self.assertEqual(self.env.opened, [["Const,10"]])           # force_result war beim Oeffnen gesetzt
        self.assertEqual(self.env.cleared, [True])
        self.assertEqual(self.env.notified, [])

    def test_unknown_macro_opens_selection_with_hint(self):
        self.env = Env(found="")
        run([self.env.quick(self.env.state["ws"], 5, self.env.ICON)])
        self.assertEqual(self.env.opened, [[]])                     # nichts erzwungen: normale Makroauswahl
        self.assertEqual(len(self.env.notified), 1)
        self.assertEqual(self.env.notified[0][1].get("type"), "warning")
        self.assertEqual(self.env.cleared, [True])

    def test_empty_cell_opens_selection_without_hint(self):
        self.env = Env(cell_text="", found="")
        run([self.env.quick(self.env.state["ws"], 5, self.env.ICON)])
        self.assertEqual(self.env.opened, [[]])
        self.assertEqual(self.env.notified, [])

    def test_force_is_cleared_when_dialog_fails(self):
        self.env = Env()

        async def boom(ws_):
            raise RuntimeError("x")
        self.env.ns["open_macro_dialog"] = boom
        with self.assertRaises(RuntimeError):
            run([self.env.quick(self.env.state["ws"], 5, self.env.ICON)])
        self.assertEqual(self.env.cleared, [True])


class ClickTests(unittest.TestCase):
    def setUp(self):
        self.env = Env(delay=0.05)

    def tearDown(self):
        self.env.close()

    def test_single_click_on_icon_opens_selection_after_delay(self):
        t0 = time.monotonic()
        run([self.env.on_click(self.env.click(5, self.env.ICON))])
        self.assertEqual(self.env.opened, [[]])
        self.assertGreaterEqual(time.monotonic() - t0, 0.05)

    def test_single_click_on_other_column_opens_nothing(self):
        run([self.env.on_click(self.env.click(5, 7))])
        self.assertEqual(self.env.opened, [])

    def test_header_row_click_opens_nothing(self):
        run([self.env.on_click(self.env.click(0, self.env.ICON))])               # Zeile 1 (r + 1 < FirstDat_Row)
        self.assertEqual(self.env.opened, [])

    def test_double_click_edits_macro_and_cancels_selection(self):
        async def scenario():
            c1 = asyncio.ensure_future(self.env.on_click(self.env.click(5, self.env.ICON)))
            await asyncio.sleep(0.01)
            c2 = asyncio.ensure_future(self.env.on_click(self.env.click(5, self.env.ICON)))
            await asyncio.sleep(0.01)
            d = asyncio.ensure_future(self.env.on_dbl(Event({"r": 5, "col": f"c{self.env.ICON}", "quick": True})))
            await asyncio.gather(c1, c2, d)
        asyncio.run(scenario())
        self.assertEqual(self.env.opened, [["Const,10"]])           # nur der Dialog des Makros, keine Makroauswahl

    def test_double_click_arriving_before_second_click_handler_finishes(self):
        """Der Doppelklick kommt, bevor der Handler des zweiten Klicks seine Marke gesetzt hat: der Einfachklick darf trotzdem nichts oeffnen"""
        async def scenario():
            c1 = asyncio.ensure_future(self.env.on_click(self.env.click(5, self.env.ICON)))
            c2 = asyncio.ensure_future(self.env.on_click(self.env.click(5, self.env.ICON)))
            d = asyncio.ensure_future(self.env.on_dbl(Event({"r": 5, "col": f"c{self.env.ICON}", "quick": True})))
            await asyncio.gather(c1, c2, d)
        asyncio.run(scenario())
        self.assertEqual(self.env.opened, [["Const,10"]])

    def test_click_elsewhere_cancels_waiting_click(self):
        async def scenario():
            c1 = asyncio.ensure_future(self.env.on_click(self.env.click(5, self.env.ICON)))
            await asyncio.sleep(0.01)
            c2 = asyncio.ensure_future(self.env.on_click(self.env.click(6, 7)))
            await asyncio.gather(c1, c2)
        asyncio.run(scenario())
        self.assertEqual(self.env.opened, [])

    def test_two_slow_clicks_open_selection_twice(self):
        async def scenario():
            await self.env.on_click(self.env.click(5, self.env.ICON))
            await self.env.on_click(self.env.click(5, self.env.ICON))
        asyncio.run(scenario())
        self.assertEqual(len(self.env.opened), 2)

    def test_dblclick_on_name_column_is_not_quick(self):
        run([self.env.on_dbl(Event({"r": 5, "col": f"c{self.env.CONFIG}"}))])        # ohne quick: wie bisher (Schalter aus -> nichts)
        self.assertEqual(self.env.forced, [])

    def test_busy_dblclick_waits_then_runs(self):
        async def scenario():
            self.env.state["busy"] = True

            async def free():
                await asyncio.sleep(0.15)
                self.env.state["busy"] = False
            await asyncio.gather(free(), self.env.on_dbl(Event({"r": 5, "col": f"c{self.env.ICON}", "quick": True})))
        asyncio.run(scenario())
        self.assertEqual(self.env.opened, [["Const,10"]])


# ------------------------------------------------------------------ JavaScript
NODE = shutil.which("node")

JS_HARNESS = r"""
const src = process.env.JS_SRC, cfg = JSON.parse(process.env.JS_CFG);
let handler = null, emitted = [];
global.window = {};
global.document = {addEventListener: (type, fn, capture) => { if (type === 'dblclick') handler = fn; }};
global.emitEvent = (name, data) => emitted.push([name, data]);
eval(src);
window.mllDbl = cfg.mll;
function cell(col, row, editing) {
  const rowEl = {getAttribute: () => String(row)};
// const c = {classList: {contains: n => n === 'ag-cell-inline-editing' && !!editing}, getAttribute: () => col, closest: s => s === '.ag-row' ? rowEl : null};  // v1.01 (entfallen)
  const c = {classList: {contains: n => n === 'ag-cell-inline-editing' && !!editing}, getAttribute: () => col, closest: s => s === '.ag-row' ? rowEl : (s === '.mll-proggen-grid' ? {} : null)};  // v1.01
  return c;
}
const out = [];
for (const t of cfg.cases) {
  emitted = [];
  let stopped = false;
  const c = cell(t.col, t.row, t.editing);
  handler({shiftKey: !!t.shift, target: {closest: () => c}, stopPropagation: () => stopped = true, stopImmediatePropagation: () => {}, preventDefault: () => {}});
  out.push({emitted, stopped});
}
console.log(JSON.stringify(out));
"""


@unittest.skipUnless(NODE, "node nicht gefunden")
class JavaScriptTests(unittest.TestCase):
    def run_cases(self, mll, cases):
        script = web_js.JS_DBLCLICK.split("<script>")[1].split("</script>")[0]  # v1.03
        env = dict(os.environ, JS_SRC=script, JS_CFG=json.dumps({"mll": mll, "cases": cases}))
        res = subprocess.run([NODE, "-e", JS_HARNESS], capture_output=True, text=True, timeout=30, env=env, encoding="utf-8")
        self.assertEqual(res.returncode, 0, res.stderr)
        return json.loads(res.stdout)

    MLL = {"on": True, "cols": ["c3", "c4"], "typeCol": "c5", "iconCol": "c2", "first": 2}

    def test_icon_double_click_is_quick(self):
        out = self.run_cases(self.MLL, [{"col": "c2", "row": 5}, {"col": "c2", "row": 5, "shift": True}])
        for o in out:
            self.assertEqual(o["emitted"], [["mll_dblmacro", {"r": 5, "col": "c2", "quick": True}]])
            self.assertTrue(o["stopped"])

    def test_icon_double_click_works_with_the_switch_off(self):
        out = self.run_cases(dict(self.MLL, on=False), [{"col": "c2", "row": 5}])
        self.assertEqual(out[0]["emitted"], [["mll_dblmacro", {"r": 5, "col": "c2", "quick": True}]])

    def test_header_rows_are_ignored(self):
        out = self.run_cases(self.MLL, [{"col": "c2", "row": 0}, {"col": "c2", "row": 1}])
        self.assertEqual([o["emitted"] for o in out], [[], []])

    def test_name_column_unchanged(self):
        out = self.run_cases(self.MLL, [{"col": "c4", "row": 5}, {"col": "c4", "row": 5, "shift": True}, {"col": "c5", "row": 5}, {"col": "c9", "row": 5}])
        self.assertEqual(out[0]["emitted"], [["mll_dblmacro", {"r": 5, "col": "c4", "quick": False}]])
        self.assertEqual(out[1]["emitted"], [])                  # Umschalt: AG Grid bearbeitet den Text
        self.assertFalse(out[1]["stopped"])
        self.assertEqual(out[2]["emitted"], [["mll_dblmacro", {"r": 5, "col": "c5", "quick": False}]])
        self.assertEqual(out[3]["emitted"], [])

    def test_name_column_switch_off(self):
        out = self.run_cases(dict(self.MLL, on=False), [{"col": "c4", "row": 5}])
        self.assertEqual(out[0]["emitted"], [])


# ------------------------------------------------------------------ Uebersetzung und Aufruf
class WiringTests(unittest.TestCase):
    def test_update_dbl_sends_icon_column(self):
        with open(table.__file__, encoding="utf-8") as fh:  # v1.06
            self.assertIn('"iconCol": icon_col', fh.read())  # v1.06
        self.assertIn("iconCol: null", web_js.JS_DBLCLICK)  # v1.03

    def test_hint_text_translated_in_all_languages(self):
        from _web import web_i18n
        text = "Das Makro in dieser Zeile ist nicht bekannt. Die Makroauswahl wird geöffnet."
        with open(editing.__file__, encoding="utf-8") as fh:  # v1.05
            self.assertIn(text, fh.read())  # v1.05
        seen = set()
        for n in range(1, 7):
            with web_i18n.use_language(n):
                out = web_i18n.tr(text)
            self.assertTrue(out)
            seen.add(out)
        with web_i18n.use_language(0):
            self.assertEqual(web_i18n.tr(text), text)           # Deutsch unveraendert
        self.assertEqual(len(seen), 6)                          # sechs verschiedene Fassungen, keine Rueckfaelle auf Deutsch
        self.assertNotIn(text, seen)


if __name__ == "__main__":
    unittest.main(verbosity=2)
