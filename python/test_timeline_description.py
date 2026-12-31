# Datei-Version: 1.02 (2026-12-30) - test_timeline_description.py
# Name: test_timeline_description.py
# Path: test_timeline_description.py
# Version: 1.02
# Last Update: 2026-12-30
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.02 2026-12-30 Eigene Beschreibungen ebenfalls formatiert statt als Textfeld anzeigen.
#   1.01  2026-12-28  Texte aus csv/Languages.csv (Version 6.93: Web_Languages.csv ist dort enthalten). Zeilen mit '# v1.01'
#   1.00 2026-12-26 Mehrsprachige Standardhilfe anzeigen, eigene Notizen schützen und Anzeige ohne Speicherung prüfen.
import csv  # v1.00
from pathlib import Path  # v1.00
from types import SimpleNamespace  # v1.00
import unittest  # v1.00
from unittest.mock import Mock  # v1.00
from nicegui import ui,Client  # v1.00
from _web.web_i18n import use_language  # v1.00
from _web.web_timeline import TimelineView,default_timeline_description,timeline_description,TIMELINE_DESCRIPTION_PARTS  # v1.00

class DescriptionTests(unittest.TestCase):  # v1.00
    def test_blank_description_uses_requested_help(self):  # v1.00
        with use_language(0):  # v1.00
            text=timeline_description('')  # v1.00
            self.assertEqual(text,'\n\n'.join(TIMELINE_DESCRIPTION_PARTS))  # v1.00
            self.assertIn('**Ablauf aufbauen:**',text)  # v1.00
            self.assertIn('Punkt (.) oder eine 0',text)  # v1.00
            self.assertIn('*Beschreibung bearbeiten*',text)  # v1.00

    def test_original_descriptions_in_every_language_use_new_help(self):  # v1.00
        path=Path(__file__).parent/'csv/PA_Languages.csv'  # v1.00
        with path.open(encoding='utf-8-sig',newline='') as stream:  # v1.00
            row=next(r for r in csv.reader(stream,delimiter=';') if len(r)>3 and r[1]=='Mit diesem Blatt kann die Konfiguration')  # v1.00
        with use_language(0):  # v1.00
            for original in row[2:9]:  # v1.00
                if original.strip():self.assertEqual(timeline_description(original),default_timeline_description())  # v1.00

    def test_custom_description_remains_exact(self):  # v1.00
        original='Eigene Notizen\nLED 1: Bahnhof Süd\n**Wichtig**: 12 V; nicht verändern.'  # v1.00
        for language in range(7):  # v1.00
            with use_language(language):self.assertEqual(timeline_description(original),original)  # v1.00

    def test_help_translations_are_complete(self):  # v1.00
        # with (Path(__file__).parent/'csv/Web_Languages.csv').open(encoding='utf-8-sig',newline='') as stream:  # v1.00  # v1.01 (entfallen)
            # catalog={r[0]:r for r in csv.reader(stream,delimiter=';') if r}  # v1.00  # v1.01 (entfallen)
        from _web.web_i18n import catalog_rows  # v1.01
        catalog={r[0]:r for r in catalog_rows()}  # v1.01
        for language in range(7):  # v1.00
            with use_language(language):  # v1.00
                expected='\n\n'.join(catalog[key][language] for key in TIMELINE_DESCRIPTION_PARTS)  # v1.00
                self.assertEqual(default_timeline_description(),expected)  # v1.00
                self.assertTrue(all(catalog[key][language].strip() for key in TIMELINE_DESCRIPTION_PARTS))  # v1.00

class DescriptionViewTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    async def test_switching_description_never_writes_to_sheet(self):  # v1.00
        client=Client(ui.page('/description-test'))  # v1.00
        try:  # v1.00
            view=TimelineView.__new__(TimelineView)  # v1.00
            view.ws=SimpleNamespace(Name='Main')  # v1.00
            view.page=SimpleNamespace(is_data_sheet=lambda ws:True,description=Mock(return_value=''),set_description=Mock())  # v1.00
            with client:  # v1.00
                view.desc_input=ui.textarea()  # v1.00
                view.desc_help=ui.markdown()  # v1.00
                view.desc_expansion=ui.expansion('Beschreibung')  # v1.00
                view.description_edit_button=ui.button('Bearbeiten')  # v1.00
            with use_language(0):view.update_description()  # v1.00
            self.assertTrue(view.desc_help.visible)  # v1.00
            self.assertFalse(view.desc_input.visible)  # v1.00
            self.assertEqual(view.desc_help.content,default_timeline_description())  # v1.00
            view.page.description.return_value='Eigene Notizen bleiben unverändert.'  # v1.00
            view.update_description()  # v1.00
            self.assertTrue(view.desc_help.visible)  # v1.02
            self.assertFalse(view.desc_input.visible)  # v1.02
            self.assertEqual(view.desc_input.value,'Eigene Notizen bleiben unverändert.')  # v1.00
            view.page.set_description.assert_not_called()  # v1.00
        finally:client.delete()  # v1.00
