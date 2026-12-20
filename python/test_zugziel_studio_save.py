# Datei-Version: 1.00 (2026-12-17)
# Name: test_zugziel_studio_save.py
# Path: test_zugziel_studio_save.py
# Version: 1.00
# Last Update: 2026-12-17
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-17 Studio-Speichern sichert aktive ZZA-Eingaben und bricht bei Fehlern ab.
import ast  # v1.00
from pathlib import Path  # v1.00
from types import SimpleNamespace  # v1.00
import unittest  # v1.00
from unittest.mock import AsyncMock, Mock  # v1.00


class StudioSaveTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    def setup_save(self, *, tab='zugziel', valid=True, building=False):  # v1.00
        tree = ast.parse(Path(__file__).with_name('webmobaledlib.py').read_text(encoding='utf-8'))  # v1.00
        node = next(n for n in ast.walk(tree) if isinstance(n, ast.AsyncFunctionDef) and n.name == 'permanent_save')  # v1.00
        order = []  # v1.00
        async def save():  # v1.00
            order.append('zza')  # v1.00
            return valid  # v1.00
        async def worker(work):  # v1.00
            order.append('studio')  # v1.00
        view = SimpleNamespace(building=building, save=AsyncMock(side_effect=save))  # v1.00
        scope = {'state': {'busy': False}, '_AUTOSAVE': {}, 'zugziel_state': {'view': view},  # v1.00
                 'tabs': SimpleNamespace(value=tab), 'run': SimpleNamespace(io_bound=AsyncMock(side_effect=worker)),  # v1.00
                 'ui': Mock(), 'tr': lambda s, **kwargs:s, 'logger': Mock(),  # v1.00
                 'autosave_label': Mock(), 'time': SimpleNamespace(strftime=lambda pattern:'12:00')}  # v1.00
        exec(compile(ast.Module(body=[node], type_ignores=[]), '<studio-save>', 'exec'), scope)  # v1.00
        return scope, view, order  # v1.00

    async def test_studio_save_collects_zza_before_workbook_save(self):  # v1.00
        scope, view, order = self.setup_save()  # v1.00
        await scope['permanent_save']()  # v1.00
        self.assertEqual(order, ['zza', 'studio'])  # v1.00
        view.save.assert_awaited_once()  # v1.00
        self.assertFalse(scope['state']['busy'])  # v1.00

    async def test_failed_zza_save_does_not_report_success(self):  # v1.00
        scope, view, order = self.setup_save(valid=False)  # v1.00
        await scope['permanent_save']()  # v1.00
        self.assertEqual(order, ['zza'])  # v1.00
        scope['run'].io_bound.assert_not_awaited()  # v1.00
        scope['ui'].notify.assert_not_called()  # v1.00
        self.assertFalse(scope['state']['busy'])  # v1.00

    async def test_other_studio_tabs_do_not_query_hidden_zza_grids(self):  # v1.00
        scope, view, order = self.setup_save(tab='pg')  # v1.00
        await scope['permanent_save']()  # v1.00
        self.assertEqual(order, ['studio'])  # v1.00
        view.save.assert_not_awaited()  # v1.00

    async def test_running_upload_blocks_studio_save(self):  # v1.00
        scope, view, order = self.setup_save(building=True)  # v1.00
        await scope['permanent_save']()  # v1.00
        self.assertEqual(order, [])  # v1.00
        scope['ui'].notify.assert_called_once()  # v1.00
        self.assertFalse(scope['state']['busy'])  # v1.00


if __name__ == '__main__':  # v1.00
    unittest.main()  # v1.00
