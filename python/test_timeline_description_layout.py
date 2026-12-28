# Datei-Version: 1.00 (2026-12-27) - test_timeline_description_layout.py
# Name: test_timeline_description_layout.py
# Path: test_timeline_description_layout.py
# Version: 1.00
# Last Update: 2026-12-27
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-27 Beschreibung unter Einstellungen neben Ausgabe, stabile Notizen und geöffneten Zustand prüfen.
import unittest  # v1.00
from copy import deepcopy  # v1.00
from types import SimpleNamespace  # v1.00
from unittest.mock import Mock  # v1.00
from nicegui import ui,Client  # v1.00
from _web.timeline_editor import TimelineEditor,Pattern,Step  # v1.00
from _web.web_timeline import TimelineView  # v1.00
from test_editor_waiting import drain  # v1.00

class DescriptionLayoutTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    async def asyncSetUp(self):  # v1.00
        self.client=Client(ui.page('/description-layout-test'))  # v1.00
        self.view=TimelineView.__new__(TimelineView)  # v1.00
        self.view.ws=SimpleNamespace(Name='Main')  # v1.00
        self.view.page=SimpleNamespace(description=Mock(return_value='Eigene Notizen zum Bahnhof Süd'),is_data_sheet=Mock(return_value=True),set_description=Mock())  # v1.00
        with self.client:  # v1.00
            self.editor=TimelineEditor(Pattern(channels=3,steps=[Step(duration='100 ms',values=['x','',''])]),description_renderer=self.view.render_timeline_description)  # v1.00
            self.view.update_description()  # v1.00
        await drain()  # v1.00

    async def asyncTearDown(self):  # v1.00
        await drain()  # v1.00
        self.client.delete()  # v1.00

    async def test_description_is_below_settings_and_left_of_result(self):  # v1.00
        summary=next(e for e in self.client.elements.values() if 'timeline-summary-row' in e.classes)  # v1.00
        left,right,controls=summary.default_slot.children  # v1.00
        self.assertIn('timeline-description-slot',left.classes)  # v1.00
        self.assertIn('timeline-result-slot',right.classes)  # v1.00
        self.assertIn('timeline-settings-slot',controls.classes)  # v1.00
        buttons=[e for e in controls.descendants() if isinstance(e,ui.button)]  # v1.00
        self.assertEqual(len(buttons),1)  # v1.00
        self.assertEqual(buttons[0].text,'Einstellungen ausblenden')  # v1.00
        self.assertIs(self.view.desc_expansion.parent_slot.parent,left)  # v1.00
        parent=summary.parent_slot.parent  # v1.00
        self.assertIs(self.editor.topcards.parent_slot.parent,parent)  # v1.00
        self.assertLess(parent.default_slot.children.index(self.editor.topcards),parent.default_slot.children.index(summary))  # v1.00
        self.assertTrue(any('result' in e.classes for e in right.descendants()))  # v1.00

    async def test_result_refresh_preserves_description_and_open_state(self):  # v1.00
        expansion=self.view.desc_expansion  # v1.00
        before=deepcopy(self.editor.pattern)  # v1.00
        with self.client:  # v1.00
            expansion.set_value(True)  # v1.00
            await self.editor.result.refresh()  # v1.00
        await drain()  # v1.00
        self.assertIs(self.view.desc_expansion,expansion)  # v1.00
        self.assertFalse(expansion.is_deleted)  # v1.00
        self.assertTrue(expansion.value)  # v1.00
        self.assertTrue(self.view._timeline_description_open)  # v1.00
        self.assertEqual(self.view.desc_input.value,'Eigene Notizen zum Bahnhof Süd')  # v1.00
        self.assertEqual(self.editor.pattern,before)  # v1.00
        buttons=[e for e in self.client.elements.values() if isinstance(e,ui.button) and e.text=='Einstellungen ausblenden']  # v1.00
        self.assertEqual(len(buttons),1)  # v1.00
        with self.client:self.editor.set_top_hidden(True)  # v1.00
        await drain()  # v1.00
        self.assertFalse(self.editor.topcards.visible)  # v1.00
        self.assertTrue(any(isinstance(e,ui.button) and e.text=='Einstellungen einblenden' for e in self.client.elements.values()))  # v1.00
        self.view.page.set_description.assert_not_called()  # v1.00

if __name__=='__main__':unittest.main()  # v1.00
