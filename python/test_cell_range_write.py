# Datei-Version: 1.00 (2026-12-29) - test_cell_range_write.py
# Name: test_cell_range_write.py
# Path: test_cell_range_write.py
# Version: 1.00
# Last Update: 2026-12-29
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-28 Bereichsschreiben, Zeitprüfung, Blattschutz und Rückgängig prüfen.
import os, tempfile, unittest
_DATA = tempfile.TemporaryDirectory()
os.environ['MLL_DATA_DIR'] = _DATA.name
os.environ['MLL_HEADLESS'] = '1'
from types import SimpleNamespace
from unittest.mock import Mock, AsyncMock, patch
from nicegui import ui, Client
from _web.timeline_editor import TimelineEditor, Pattern, Step, Channel
from _web.main.editing import Editing
from _web.web_i18n import use_language, tr
from test_editor_waiting import drain

class TimelineRangeTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.client = Client(ui.page('/range-test'))
        with use_language(0), self.client:
            self.editor = TimelineEditor(Pattern(channels=2, channel_defs=[Channel(), Channel()],
                steps=[Step(duration='100 ms', values=['1','2']), Step(duration='200 ms', values=['3','4'])]), on_change=Mock())
        await drain()
    async def asyncTearDown(self):
        await drain()
        self.client.delete()
    async def write(self, items, op='paste'):
        with use_language(0), self.client:
            self.editor.write_cell_range(SimpleNamespace(args={'op':op,'items':items}))
        await drain()
    async def test_paste_updates_values_and_calls_host(self):
        self.editor.on_change.reset_mock()
        await self.write([[1,0,'x'], [2,1,'.']])
        self.assertEqual(self.editor.pattern.steps[0].values[0],'x')
        self.assertEqual(self.editor.pattern.steps[1].values[1],'.')
        self.editor.on_change.assert_called()
    async def test_invalid_duration_aborts_entire_batch(self):
        with patch('_web.timeline_editor.ui.notify') as notify:
            await self.write([[1,0,'x'],[0,1,'18 min']])
        self.assertEqual(self.editor.pattern.steps[0].values[0],'1')
        self.assertEqual(self.editor.pattern.steps[1].duration,'200 ms')
        notify.assert_called_once()
    async def test_duration_normalization_and_limit(self):
        await self.write([[0,0,'17min']])
        self.assertEqual(self.editor.pattern.steps[0].duration,'17 Min')  # v1.00
    async def test_undo_redo(self):
        await self.write([[1,0,'x']])
        await self.write([], 'undo')
        self.assertEqual(self.editor.pattern.steps[0].values[0],'1')
        await self.write([], 'redo')
        self.assertEqual(self.editor.pattern.steps[0].values[0],'x')
    async def test_invalid_types_do_not_partly_write(self):
        await self.write([[1,0,'x'],[True,1,'9']])
        self.assertEqual(self.editor.pattern.steps[0].values[0],'1')

class ProgGenRangeTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        ws=object()
        self.page=SimpleNamespace(state={'ws':ws}, grid=SimpleNamespace(options={
            'rowData':[{'_r':3}, {'_r':4,'_ro':True}],
            'columnDefs':[{'field':'c1'}, {'field':'c2','editable':False}, {'field':'c3'}]}),
            columns=SimpleNamespace(readonly_columns=lambda ws:{3},typ_column=lambda ws:1))
        self.editing=Editing(self.page)
        self.editing.first_data_row0=Mock(return_value=3)
        self.editing.undo_cell=Mock(return_value='old')
        self.editing.write_cells=AsyncMock(return_value=True)
        self.editing.refresh_icons_after_paste=AsyncMock()
    async def test_rejects_stale_sheet(self):
        await self.editing.on_range_write(SimpleNamespace(args={'sheet':'old', 'items':[[3,1,'new']]}))
        self.editing.write_cells.assert_not_called()
    async def test_protected_columns_rows_and_headers_are_not_written(self):
        import proggen.M09_Language as language
        with patch.object(language, 'CANONICAL_TOKENS', False):
            await self.editing.on_range_write(SimpleNamespace(args={'sheet':str(id(self.page.state['ws'])),
                'items':[[2,1,'header'],[3,1,'new'],[3,2,'readonly'],[3,3,'protected'],[4,1,'lockedrow']]}))
        self.assertEqual(self.editing.write_cells.await_args.args[0],[((3,1),'new')])

class TranslationTests(unittest.TestCase):
    def test_fill_label_translated_in_all_languages(self):
        expected=['Zellen ausfüllen','Fill cells','Cellen vullen','Remplir les cellules','Riempi celle','Rellenar celdas','Udfyld celler']
        for number,text in enumerate(expected):
            with use_language(number):self.assertEqual(tr('Zellen ausfüllen'),text)

if __name__ == '__main__':unittest.main()
