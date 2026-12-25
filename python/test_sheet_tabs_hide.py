# Datei-Version: 1.01 (2026-12-25) - test_sheet_tabs_hide.py
# ----------------------------------------------------------------------------------------------
# Name:           test_sheet_tabs_hide.py
# Path:           test_sheet_tabs_hide.py
# Version:        1.01
# Last Update:    2026-12-25
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-25  Befehle des Kontextmenues ueberstehen den Neuaufbau der Reiter (web_sheet_tabs 1.09). Zeilen mit '# v1.01'
#   1.00  2026-12-12  Neu: Tabelle verstecken zaehlt nur regulaere Reiter (Fehlermeldung: Config und Languages tauchten auf), web_sheet_tabs 1.07
# ----------------------------------------------------------------------------------------------
"""Tests fuer can_hide und next_after_hide (web_sheet_tabs 1.07) und das Kontextmenue beim Neuaufbau der Reiter (1.09)."""
import asyncio  # v1.01
import gc  # v1.01
import os
import sys
import unittest
from unittest import mock  # v1.01

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from nicegui import Client, ui  # noqa: E402  # v1.01
from nicegui.page import page  # noqa: E402  # v1.01

from _web import web_sheet_tabs as WT  # noqa: E402


class HideTest(unittest.TestCase):
    def test_last_tab_cannot_be_hidden(self):
        self.assertFalse(WT.can_hide(["DCC"], "DCC"))
        self.assertTrue(WT.can_hide(["DCC", "GS"], "GS"))

    def test_system_sheet_shown_as_active(self):
        # Config steht nur als aktives Blatt da: Verlassen erlaubt, wenn ein regulaerer Reiter da ist
        self.assertTrue(WT.can_hide(["DCC"], "Config"))
        self.assertEqual(WT.next_after_hide(["DCC", "GS"], "Config"), "DCC")

    def test_next_is_right_neighbour_then_left(self):
        shown = ["DCC", "Landmaschinen", "GS", "STW (2)"]
        self.assertEqual(WT.next_after_hide(shown, "Landmaschinen"), "GS")
        self.assertEqual(WT.next_after_hide(shown, "STW (2)"), "GS")
        self.assertEqual(WT.next_after_hide(["DCC", "STW (2)"], "STW (2)"), "DCC")

    def test_never_a_system_sheet(self):
        # Reihenfolge der Arbeitsmappe: Kopien hinter den Systemblaettern; Nachfolger nur aus den regulaeren Reitern
        self.assertEqual(WT.next_after_hide(["DCC", "GS"], "GS"), "DCC")
        self.assertIsNone(WT.next_after_hide(["GS"], "GS"))


class MenuTest(unittest.IsolatedAsyncioTestCase):  # v1.01
    async def test_command_goes_on_after_the_tabs_are_rebuilt(self):
        """Blatt duplizieren: Fenster, Reiter neu aufbauen, Blatt anzeigen. Das Menue ist beim Anzeigen schon geloescht und aufgeraeumt."""
        done = []

        async def duplicate(name):
            await asyncio.sleep(0)
            tabs.clear()
            gc.collect()
            done.append((name, ui.context.client is client))
        clicks, original = {}, ui.menu_item

        def menu_item(text="", on_click=None, **options):
            clicks[text] = on_click
            return original(text, on_click=on_click, **options)
        with Client(page("/test_reiter")) as client:
            tabs = ui.tabs()
            with tabs, mock.patch.object(ui, "menu_item", menu_item):
                menu = WT.build_tab(ui, "DCC", "", True, True, True, True, {"rename": duplicate, "duplicate": duplicate}).default_slot.children[0].default_slot
            with menu:                                       # NiceGUI ruft den Befehl im Platz des Menues auf und haelt nur diesen fest
                await clicks[WT.tr("Duplizieren …")]()
        self.assertEqual(done, [("DCC", True)])


if __name__ == "__main__":
    unittest.main()
