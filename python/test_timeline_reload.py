# Datei-Version: 1.00 (2026-12-26) - test_timeline_reload.py
# Name: test_timeline_reload.py
# Path: test_timeline_reload.py
# Version: 1.00
# Last Update: 2026-12-26
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-26 Genau einen echten Editor je Neuaufbau und angeschlossene Sicherungsfunktion prüfen.
import unittest  # v1.00
from types import SimpleNamespace  # v1.00
from unittest.mock import Mock,patch  # v1.00
from nicegui import ui,Client  # v1.00
from _web.web_timeline import TimelineView  # v1.00
from _web.timeline_editor import Pattern,Step  # v1.00
from test_editor_waiting import drain  # v1.00

class TimelineReloadTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    async def test_reloading_keeps_exactly_one_editor_with_backup_callback(self):  # v1.00
        client=Client(ui.page('/timeline-reload-test'))  # v1.00
        try:  # v1.00
            view=TimelineView.__new__(TimelineView)  # v1.00
            view._applying=False  # v1.00
            view.ws=SimpleNamespace(Name='Main',RGB_LED_CheckBox=True,tksheet=SimpleNamespace(version=1),Cells=Mock(return_value=SimpleNamespace(Value='PatternT1(...)')))  # v1.00
            view.page=SimpleNamespace(attach_controls=Mock())  # v1.00
            view.timeline_names=lambda:['Main']  # v1.00
            view.apply_toolbar_size=Mock();view.update_description=Mock();view.rebuild_tabs=Mock();view.show_pictures=Mock();view.render_timeline_description=Mock()  # v1.00
            with client:view.editor_area=ui.column()  # v1.00
            pattern=Pattern(channels=3,steps=[Step(duration='100 ms',values=['x','',''])])  # v1.00
            with patch('_web.web_timeline.read_pattern',return_value=pattern),client:  # v1.00
                view.reload_editor()  # v1.00
                await drain()  # v1.00
                first=view.editor  # v1.00
                self.assertEqual(len(view.editor_area.default_slot.children),1)  # v1.00
                self.assertIs(view.editor_area.default_slot.children[0],view.editor.root)  # v1.00
                self.assertEqual(view.editor.duplicate_callback,view.backup_before_channel_reduction)  # v1.00
                view.reload_editor()  # v1.00
                await drain()  # v1.00
                self.assertTrue(first.root.is_deleted)  # v1.00
                self.assertIsNot(view.editor,first)  # v1.00
                self.assertEqual(len(view.editor_area.default_slot.children),1)  # v1.00
                self.assertEqual(view.editor.duplicate_callback,view.backup_before_channel_reduction)  # v1.00
                self.assertFalse(view._applying)  # v1.00
        finally:client.delete()  # v1.00

if __name__=='__main__':unittest.main()  # v1.00
