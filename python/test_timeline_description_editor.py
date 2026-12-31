# Datei-Version: 1.00 (2026-12-30) - test_timeline_description_editor.py
# Name: test_timeline_description_editor.py
# Path: test_timeline_description_editor.py
# Version: 1.00
# Last Update: 2026-12-30
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-30 Visuellen Editor, formatierte eigene Beschreibungen, Abbruch und PCF-Rundlauf prüfen.
import os,tempfile  # v1.00
_DATA=tempfile.TemporaryDirectory(prefix='mll-description-editor-')  # v1.00
os.environ.setdefault('MLL_DATA_DIR',_DATA.name)  # v1.00
os.environ['MLL_HEADLESS']='1'  # v1.00
import asyncio,unittest  # v1.00
from types import SimpleNamespace  # v1.00
from unittest.mock import Mock,AsyncMock  # v1.00
from pathlib import Path  # v1.00
from nicegui import ui,Client  # v1.00
from _web.web_timeline import TimelineView,description_editor_html,default_timeline_description  # v1.00
from _web.web_i18n import use_language  # v1.00
from test_editor_waiting import drain  # v1.00
import test_timeline_v37 as fixtures  # v1.00

class FormatConversionTests(unittest.TestCase):  # v1.00
    def test_existing_markdown_is_loaded_as_formatted_text(self):  # v1.00
        html=description_editor_html('**Fett** und *kursiv*\nNeue Zeile')  # v1.00
        self.assertIn('<strong>Fett</strong>',html)  # v1.00
        self.assertIn('<em>kursiv</em>',html)  # v1.00
        self.assertIn('<br',html)  # v1.00
        self.assertNotIn('**Fett**',html)  # v1.00
    def test_formatted_html_keeps_underline_and_lists(self):  # v1.00
        text='<div><b>Fett</b><i>Kursiv</i><u>Unterstrichen</u><ul><li>Eintrag</li></ul></div>'  # v1.00
        html=description_editor_html(text)  # v1.00
        for part in ['<b>Fett</b>','<i>Kursiv</i>','<u>Unterstrichen</u>','<ul>','<li>Eintrag</li>']:self.assertIn(part,html)  # v1.00

class RichDescriptionDialogTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    async def asyncSetUp(self):  # v1.00
        self.client=Client(ui.page('/rich-description-test'))  # v1.00
        self.view=TimelineView.__new__(TimelineView)  # v1.00
        self.view.ws=SimpleNamespace(Name='Main')  # v1.00
        self.view.busy=False  # v1.00
        self.view.page=SimpleNamespace(description=Mock(return_value='**Eigene Notizen**'),is_data_sheet=Mock(return_value=True),set_description=Mock(),workbook=SimpleNamespace(sheets=[self.view.ws]))  # v1.00
        async def action(callback):return callback(self.view.ws)  # v1.00
        self.view.action=AsyncMock(side_effect=action)  # v1.00
        self.tasks=[]  # v1.00
    async def asyncTearDown(self):  # v1.00
        self.client.delete()  # v1.00
        for task in self.tasks:  # v1.00
            if not task.done():task.cancel()  # v1.00
        await asyncio.gather(*self.tasks,return_exceptions=True)  # v1.00
        await drain()  # v1.00
    async def open_editor(self,language=0):  # v1.00
        async def edit():  # v1.00
            with use_language(language),self.client:await self.view.edit_description()  # v1.00
        task=asyncio.create_task(edit())  # v1.00
        self.tasks.append(task)  # v1.00
        await asyncio.sleep(0)  # v1.00
        if task.done():await task  # v1.00
        dialog=next(e for e in self.client.elements.values() if isinstance(e,ui.dialog))  # v1.00
        editor=next(e for e in self.client.elements.values() if isinstance(e,ui.editor))  # v1.00
        return task,dialog,editor  # v1.00
    def click(self,text):  # v1.00
        button=next(e for e in self.client.elements.values() if isinstance(e,ui.button) and e.text==text)  # v1.00
        next(listener for listener in button._event_listeners.values() if listener.type=='click').handler(None)  # v1.00
    async def test_real_toolbar_and_formatted_initial_content(self):  # v1.00
        task,dialog,editor=await self.open_editor()  # v1.00
        self.assertIn('<strong>Eigene Notizen</strong>',editor.value)  # v1.00
        tools=[tool for group in editor._props['toolbar'] for tool in group]  # v1.00
        for tool in ['bold','italic','underline','strike','unordered','ordered','undo','redo','removeFormat']:self.assertIn(tool,tools)  # v1.00
        self.assertEqual(editor._props['definitions']['bold']['tip'],'Fett')  # v1.00
        self.assertTrue(editor._props['sanitize'])  # v1.00
        with self.client:self.click('Abbrechen')  # v1.00
        await task  # v1.00
        self.view.page.set_description.assert_not_called()  # v1.00
    async def test_toolbar_tooltip_uses_selected_language(self):  # v1.00
        task,dialog,editor=await self.open_editor(1)  # v1.00
        self.assertEqual(editor._props['definitions']['bold']['tip'],'Bold')  # v1.00
        with self.client:dialog.submit(None)  # v1.00
        await task  # v1.00
    async def test_unchanged_save_preserves_original_markdown(self):  # v1.00
        task,dialog,editor=await self.open_editor()  # v1.00
        with self.client:self.click('Speichern')  # v1.00
        await task  # v1.00
        self.view.page.set_description.assert_not_called()  # v1.00
    async def test_changed_text_keeps_formatting_when_saved_and_reopened(self):  # v1.00
        task,dialog,editor=await self.open_editor()  # v1.00
        text='<div><b>Bahnhof Süd</b><br><i>Hinweis</i><ul><li>Gleis 1</li></ul></div>'  # v1.00
        with self.client:  # v1.00
            editor.set_value(text)  # v1.00
            self.click('Speichern')  # v1.00
        await task  # v1.00
        self.view.page.set_description.assert_called_once_with(self.view.ws,text)  # v1.00
        self.view.page.description.return_value=text  # v1.00
        with self.client:  # v1.00
            self.view.render_timeline_description()  # v1.00
            self.view.update_description()  # v1.00
        self.assertTrue(self.view.desc_help.visible)  # v1.00
        self.assertFalse(self.view.desc_input.visible)  # v1.00
        self.assertIn('<b>Bahnhof Süd</b>',self.view.desc_help._props['innerHTML'])  # v1.00
    async def test_changing_sheet_during_dialog_does_not_save_to_other_sheet(self):  # v1.00
        task,dialog,editor=await self.open_editor()  # v1.00
        self.view.ws=SimpleNamespace(Name='Andere')  # v1.00
        with self.client:  # v1.00
            editor.set_value('<b>Geändert</b>')  # v1.00
            self.click('Speichern')  # v1.00
        await task  # v1.00
        self.view.page.set_description.assert_not_called()  # v1.00

class RichDescriptionWorkbookTests(unittest.TestCase):  # v1.00
    setUpClass=classmethod(fixtures.WorkbookTests.setUpClass.__func__)  # v1.00
    tearDownClass=classmethod(fixtures.WorkbookTests.tearDownClass.__func__)  # v1.00
    def setUp(self):  # v1.00
        fixtures.WorkbookTests.setUp(self)  # v1.00
        from _web.timeline_bridge import read_pattern,write_pattern  # v1.00
        from _web.timeline_editor import Step,Channel  # v1.00
        from copy import deepcopy  # v1.00
        before=read_pattern(self.page,self.ws)  # v1.00
        pattern=deepcopy(before)  # v1.00
        pattern.channels,pattern.bits,pattern.maximum=3,8,255  # v1.00
        pattern.channel_defs=[Channel() for _ in range(3)]  # v1.00
        pattern.steps=[Step(duration='500 ms',values=['255','0','0'])]  # v1.00
        write_pattern(self.page,self.ws,pattern,before)  # v1.00
    def test_pcf_export_and_import_preserve_formatted_description(self):  # v1.00
        text='<div><b>Bahnhof Süd</b><br><i>Wichtig</i><ul><li>Gleis 1</li></ul></div>'  # v1.00
        self.page.set_description(self.ws,text)  # v1.00
        path,name=self.page.save_for_download(self.ws)  # v1.00
        raw=Path(path).read_bytes().decode(self.page.file_encoding(path))  # v1.00
        raw=raw.replace('SheetName¯Main','SheetName¯FormatierteBeschreibung',1)  # v1.00
        copy=Path(self.folder.name)/'formatted.MLL_pcf'  # v1.00
        copy.write_bytes(raw.encode('utf-8'))  # v1.00
        self.page.load_upload(str(copy))  # v1.00
        loaded=self.page.find_sheet('FormatierteBeschreibung')  # v1.00
        self.assertIsNotNone(loaded)  # v1.00
        self.assertEqual(self.page.description(loaded),text)  # v1.00
        html=description_editor_html(self.page.description(loaded))  # v1.00
        self.assertIn('<b>Bahnhof Süd</b>',html)  # v1.00
        self.assertIn('<li>Gleis 1</li>',html)  # v1.00

if __name__=='__main__':unittest.main()  # v1.00
