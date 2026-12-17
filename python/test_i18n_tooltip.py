# Datei-Version: 1.00 (2026-12-17) - test_i18n_tooltip.py
# ----------------------------------------------------------------------------------------------
# Name:           test_i18n_tooltip.py
# Path:           test_i18n_tooltip.py
# Version:        1.00
# Last Update:    2026-12-17
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-17  Neu (Version 6.39): Mouseover-Texte werden uebersetzt (Element.tooltip und Select.tooltip nach web_i18n.install), die Namen des Menues
#                     (Werkzeuge) stehen im Auszug und im Katalog, die Standardbeschreibung des Timeline Editors erscheint in der eingestellten Sprache
# ----------------------------------------------------------------------------------------------
"""Pruefungen zu den Uebersetzungen von Version 6.39 (Aufruf: python -m unittest test_i18n_tooltip)"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from _web import web_i18n  # noqa: E402


class TooltipTranslation(unittest.TestCase):
    def setUp(self):
        from nicegui import ui
        self.ui = ui
        web_i18n.uninstall()
        web_i18n.install(ui)

    def tearDown(self):
        web_i18n.uninstall()

    def test_tooltip_methods_are_wrapped(self):
        from nicegui.element import Element
        from nicegui.elements.select import Select
        self.assertTrue(getattr(Element.tooltip, "_mll_translated", False))
        self.assertTrue(getattr(Select.tooltip, "_mll_translated", False))

    def test_wrapper_passes_translated_text(self):
        from nicegui.element import Element
        captured = []

        class Owner:
            def tooltip(self, text):
                captured.append(text)
                return self
        web_i18n._wrap_tooltip(Owner)
        key = "Beginnt langsam, wird in der Mitte schneller und läuft am Ende weich aus."
        with web_i18n.use_language(2):
            Owner().tooltip(key)
        with web_i18n.use_language(0):
            Owner().tooltip(key)
        self.assertEqual(captured, [web_i18n.load_catalog()[key][2], key])
        self.assertTrue(getattr(Element.tooltip, "_mll_translated", False))


class MenuAndCatalog(unittest.TestCase):
    def test_menu_titles_extracted(self):
        keys, _ = web_i18n.extract()
        for key in ("Werkzeuge", "Wartung …", "Firmware installieren …"):
            self.assertIn(key, keys)

    def test_catalog_complete(self):
        cov = web_i18n.coverage()
        self.assertEqual(cov["missing"], [])
        for name in web_i18n.LANGUAGE_NAMES[1:]:
            done, total = cov[name]
            self.assertEqual(done, total, name)

    def test_menu_translated(self):
        with web_i18n.use_language(2):
            self.assertEqual(web_i18n.tr("Werkzeuge"), "Gereedschap")
            self.assertEqual(web_i18n.tr("Wartung"), "Onderhoud")


class StandardDescription(unittest.TestCase):
    def test_standard_description(self):
        from _web import web_timeline
        german = ("Mit diesem Blatt kann die Konfiguration eines LED Musters erstellt werden.\nDie Gelb hinterlegten Felder und die Tabellen können verändert werden.\n"
                  "Die Spalten der Tabelle beschreiben einen Abschnitt des Musters welches für eine bestimmte Zeit angezeigt wird. Die Dauer wird in der ersten Tabelle eingetragen."
                  "Die Zeiten können in Minuten ('Min') oder Sekunden ('Sec'= angegeben werden. Wird keine Einheit angegeben dann ist die Zeitangabe in Millisekunden ('ms').\n"
                  "Achtung zwischen Zahl und Einheit muss ein Leerzeichen stehen und die Groß- und Kleinschreibung muss exakt stimmen. Wenn Spalten die gleiche Anzeigedauer haben, "
                  "dann sollte die Zeit nur in den ersten Spalten angegeben werden zur Minimierung des Speicherverbrauchs. Die Folgenden Zeilen können als Formel Angegeben werden "
                  "damit man sieht wie lange der Abschnitt dauert. Im Beispiel unten ist das bei den Spalten 4 bis 8 gemacht.\nIn der zweiten Tabelle wird mit einem x markiert welche "
                  "LED in dem Abschnitt leuchten soll. Wenn mehrere Helligkeiststufen benutzt werden, dann wird die Helligkeit als Zahl eingetragen. Die Anzahl der Abschnitte wird "
                  "automatisch anhand der eingetragenen Markierungen bestimmt. Wenn am Ende leere Abschnitte verwendet werden sollen, dann muss in die letzte Spalte ein Punkt eingefügt werden.")
        with web_i18n.use_language(0):
            self.assertEqual(web_timeline.shown_description(german), german)
        with web_i18n.use_language(2):
            self.assertTrue(web_timeline.shown_description(german).startswith("Dit blad kan worden gebruikt"))
            self.assertNotIn("{Attrib}", web_timeline.shown_description(german))
            self.assertEqual(web_timeline.shown_description("Eigene Beschreibung"), "Eigene Beschreibung")
        with web_i18n.use_language(4):
            self.assertTrue(web_timeline.shown_description(german).startswith("Con questo foglio"))


if __name__ == "__main__":
    unittest.main()
