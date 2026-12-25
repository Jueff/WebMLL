# Datei-Version: 1.03 (2026-12-25) - test_issue187_space.py
# ----------------------------------------------------------------------------------------------
# Name:           test_issue187_space.py
# Path:           test_issue187_space.py
# Version:        1.03
# Last Update:    2026-12-25
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.03  2026-12-25  Version 6.75 (Issue 234): das Menue steht in _web/main/menu.py. Zeile mit '# v1.03'
#   1.02  2026-12-25  Version 6.74 (Issue 234): die Knoepfe baut _web/main/toolbar.py. Zeilen mit '# v1.02'
#   1.01  2026-12-24  Version 6.67 (Issue 234): plan_active_toggle steht jetzt in _web/web_logic.py
#   1.00  2026-12-15  Neu (Issue 187): Leertaste schaltet auch Zeilen um, in denen nur der Haken steht (plan_active_toggle);
#                     Knoepfe der Werkzeugleiste nehmen beim Mausklick keinen Fokus an und rufen nach dem Befehl after auf (web_toolbar 1.04);
#                     Menueleiste ohne Fokus und mit no-refocus
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_issue187_space.py"""
import ast
import asyncio
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from _web import web_logic  # noqa: E402  # v1.01
from _web import web_toolbar as WT  # noqa: E402


plan = web_logic.plan_active_toggle  # v1.01


def run(rows, data):
    """data: {Zeile: (Haken, Inhalt)}"""
    return plan(rows, lambda r: data[r][0], lambda r: bool(data[r][1]), hook="*")


class PlanTests(unittest.TestCase):
    def test_only_hook_rows_are_cleared(self):
        data = {r: ("*", "") for r in range(62, 73)}
        self.assertEqual(run(range(62, 73), data), ("", list(range(62, 73))))

    def test_single_only_hook_row(self):
        self.assertEqual(run([5], {5: ("*", "")}), ("", [5]))

    def test_empty_rows_without_hook_stay(self):
        self.assertEqual(run([1, 2], {1: ("", ""), 2: ("", "")}), ("*", []))

    def test_mixed_first_content_with_hook(self):
        data = {1: ("*", "x"), 2: ("*", ""), 3: ("", ""), 4: ("", "y")}
        self.assertEqual(run([1, 2, 3, 4], data), ("", [1, 2]))

    def test_mixed_first_without_hook_sets(self):
        data = {1: ("", ""), 2: ("", "x"), 3: ("*", ""), 4: ("", "y")}
        self.assertEqual(run([1, 2, 3, 4], data), ("*", [2, 4]))


class FakeButton:
    def __init__(self, ui):
        self.ui = ui
        self.events = []
        self.cls = set()

    def props(self, *_):
        return self

    def classes(self, add=None, remove=None, *a):
        if add:
            self.cls.add(add)
        if remove:
            self.cls.discard(remove)
        return self

    def on(self, name, handler=None, js_handler=None, **kw):
        self.events.append((name, js_handler))
        return self

    def tooltip(self, *_):
        return self

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class FakeLabel:
    def classes(self, *_):
        return self

    def style(self, *_):
        return self


class FakeUI:
    def __init__(self):
        self.on_click = None
        self.btn = None

    def button(self, on_click=None):
        self.on_click = on_click
        self.btn = FakeButton(self)
        return self.btn

    def label(self, *_):
        return FakeLabel()

    def image(self, *_):
        return FakeLabel()


class ToolbarTests(unittest.TestCase):
    def make(self, handler, after=None):
        ui = FakeUI()
        WT.build_tool_button(ui, "x.png", "Setup\nübertragen", "tip", handler, "", "", [], [], isfile=lambda p: False, after=after)
        return ui

    def test_no_focus_on_mousedown(self):
        ui = self.make(lambda: None)
        self.assertIn(("mousedown", WT.NO_FOCUS_JS), ui.btn.events)
        self.assertIn("preventDefault", WT.NO_FOCUS_JS)

    def test_after_called_also_on_error(self):
        calls = []

        def boom():
            raise RuntimeError("x")
        ui = self.make(boom, after=lambda: calls.append(1))
        with self.assertRaises(RuntimeError):
            asyncio.run(ui.on_click())
        self.assertEqual(calls, [1])
        self.assertNotIn(WT.PRESSED, ui.btn.cls)

    def test_after_optional(self):
        ui = self.make(lambda: None)
        asyncio.run(ui.on_click())

    def test_program_generator_passes_refocus(self):
        src = open(os.path.join(ROOT, "_web", "main", "toolbar.py"), encoding="utf-8").read()  # v1.02
        self.assertIn("after=self.refocus_table)", src)  # v1.02
        self.assertIn('window.mllRefocusLater', src)

    def test_menu_bar_no_refocus(self):
        src = open(os.path.join(ROOT, "_web", "main", "menu.py"), encoding="utf-8").read()  # v1.03
        self.assertIn('menu_button.on("mousedown", js_handler=web_toolbar.NO_FOCUS_JS)', src)
        self.assertIn('ui.menu().props("no-refocus").on("hide"', src)
        self.assertIn("auto-close no-refocus", src)


if __name__ == "__main__":
    unittest.main()
