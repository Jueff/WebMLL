# Datei-Version: 1.02 (2026-12-27)
# Name: test_zugziel_studio_save.py
# Path: test_zugziel_studio_save.py
# Version: 1.02
# Last Update: 2026-12-27
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.02 2026-12-27 Issue 356: Temp-Ordner ueber headless_tempdir.new_folder, er wird beim Beenden geloescht
#   1.01 2026-12-25 Version 6.68 (Issue 234): permanent_save steht in der Klasse Saving (_web/main/saving.py). Zeilen mit '# v1.01'
#   1.00 2026-12-17 Studio-Speichern sichert aktive ZZA-Eingaben und bricht bei Fehlern ab.
import os  # v1.01
import sys  # v1.01
from pathlib import Path  # v1.00
from types import SimpleNamespace  # v1.00
import unittest  # v1.00
from unittest.mock import AsyncMock, Mock, patch  # v1.00  # v1.01

sys.path.insert(0, str(Path(__file__).resolve().parent))  # v1.01
from headless import headless_tempdir  # noqa: E402
os.environ.setdefault("MLL_DATA_DIR", headless_tempdir.new_folder("mll_zugziel_"))  # v1.01
from _web.main import saving  # noqa: E402  # v1.01


class StudioSaveTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    def setup_save(self, *, tab='zugziel', valid=True, building=False):  # v1.00
        order = []  # v1.00
        async def save():  # v1.00
            order.append('zza')  # v1.00
            return valid  # v1.00
        async def worker(work):  # v1.00
            order.append('studio')  # v1.00
        view = SimpleNamespace(building=building, save=AsyncMock(side_effect=save))  # v1.00
        scope = {'state': {'busy': False}, 'run': SimpleNamespace(io_bound=AsyncMock(side_effect=worker)), 'ui': Mock()}  # v1.01
        for name, value in {'_AUTOSAVE': {}, 'run': scope['run'], 'ui': scope['ui'], 'tr': lambda s, **kwargs: s, 'logger': Mock(),  # v1.01
                            'time': SimpleNamespace(strftime=lambda pattern: '12:00')}.items():  # v1.01
            patcher = patch.object(saving, name, value)  # v1.01
            patcher.start()  # v1.01
            self.addCleanup(patcher.stop)  # v1.01
        page = SimpleNamespace(state=scope['state'], zugziel_state={'view': view}, tabs=SimpleNamespace(value=tab), autosave_label=Mock())  # v1.01
        scope['permanent_save'] = saving.Saving(page).permanent_save  # v1.01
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
