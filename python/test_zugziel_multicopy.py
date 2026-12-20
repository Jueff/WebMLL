# Datei-Version: 1.00 (2026-12-19)
# Name: test_zugziel_multicopy.py | Version: 1.00 | Author: moosbewohner
# Path: test_zugziel_multicopy.py | Last Update: 2026-12-19
# Licence: LGPL V2.1
# History: 1.00 2026-12-19 Mehrfachkopien, stabile DCC-Plätze und atomaren Abbruch prüfen.
import copy  # v1.00
import unittest  # v1.00
from headless import headless_zugziel as data  # v1.00

class MultiCopyTests(unittest.TestCase):  # v1.00
    def project(self):  # v1.00
        p=data.new_project()  # v1.00
        p['rails']=[{'gleis':'1','seite':'L','pins':[0]}]  # v1.00
        p['table']=[['']*10 for _ in range(5)]  # v1.00
        p['table'][0][5]='Original'  # v1.00
        return p  # v1.00

    def test_paste_on_occupied_row_appends_at_new_address_without_shifting(self):  # v1.00
        p=self.project(); before=copy.deepcopy(p['table'])  # v1.00
        indices=data.paste_rows(p,0,[before[0][2:],before[0][2:]])  # v1.00
        self.assertEqual(indices,[2,3])  # v1.00
        self.assertEqual(p['table'][:2],before[:2])  # v1.00
        self.assertEqual([p['table'][i][:2] for i in indices],[['305','Rot'],['305','Grün']])  # v1.00
        self.assertEqual(p['table'][2][5],'Original')  # v1.00

    def test_free_target_and_extension_keep_all_existing_slots(self):  # v1.00
        p=self.project();p['table'][3][5]='Other'  # v1.00
        before=copy.deepcopy(p['table'])  # v1.00
        indices=data.paste_rows(p,4,[['','1200','ICE','Berlin','','','','']]*3)  # v1.00
        self.assertEqual(indices,[4,5,6])  # v1.00
        self.assertEqual(p['table'][:4],before[:4])  # v1.00
        self.assertEqual(p['table'][4][3],'12:00')  # v1.00
        self.assertEqual([p['table'][i][0] for i in indices],['306','306','307'])  # v1.00

    def test_occupied_target_range_never_overwrites_or_renumbers(self):  # v1.00
        p=self.project();p['table'][4][5]='Last'  # v1.00
        before=copy.deepcopy(p['table'])  # v1.00
        indices=data.paste_rows(p,3,[['']*8,['']*8])  # v1.00
        self.assertEqual(indices,[6,7])  # v1.00
        self.assertEqual(p['table'][:5],before)  # v1.00

    def test_bad_rows_and_capacity_overflow_are_atomic(self):  # v1.00
        for rows in ([['']*8,['bad']], [['']*8]*2001, []):  # v1.00
            p=self.project();before=copy.deepcopy(p)  # v1.00
            with self.assertRaises(ValueError):data.paste_rows(p,0,rows)  # v1.00
            self.assertEqual(p,before)  # v1.00

    def test_dcc_overflow_is_atomic(self):  # v1.00
        p=self.project();p['config']['first_dcc_addr']='2044';before=copy.deepcopy(p)  # v1.00
        with self.assertRaises(ValueError):data.paste_rows(p,4,[['x']*8])  # v1.00
        self.assertEqual(p,before)  # v1.00

class MultiCopyEditorTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    async def test_copy_sorted_selection_snapshots_only_content(self):  # v1.00
        from test_zugziel import RowClipboardTests  # v1.00
        editor=RowClipboardTests().editor()  # v1.00
        editor.project['table'][2][5]='Second'  # v1.00
        editor.grid.get_selected_rows.return_value=[{'_row':2},{'_row':0}]  # v1.00
        await editor.copy_context_row('station')  # v1.00
        self.assertEqual(len(editor._row_clipboard),2)  # v1.00
        self.assertEqual(editor._row_clipboard[0][3],'Berlin Hbf')  # v1.00
        self.assertEqual(editor._row_clipboard[1][3],'Second')  # v1.00
        self.assertTrue(all(len(row)==8 for row in editor._row_clipboard))  # v1.00
        editor.project['table'][0][5]='Changed'  # v1.00
        self.assertEqual(editor._row_clipboard[0][3],'Berlin Hbf')  # v1.00

    async def test_failed_save_restores_complete_table_after_extending(self):  # v1.00
        from test_zugziel import RowClipboardTests  # v1.00
        from unittest.mock import patch  # v1.00
        editor=RowClipboardTests().editor()  # v1.00
        editor._row_clipboard=[['']*8 for _ in range(8)]  # v1.00
        editor.stations.save.side_effect=OSError('Test')  # v1.00
        before=copy.deepcopy(editor.project['table'])  # v1.00
        with patch('_web.web_zugziel.ui.notify'):  # v1.00
            await editor.paste_context_row('station')  # v1.00
        self.assertEqual(editor.project['table'],before)  # v1.00
        editor.grid.run_grid_method.assert_not_called()  # v1.00

    async def test_delete_multiple_rows_preserves_addresses_and_unselected_content(self):  # v1.00
        from test_zugziel import RowClipboardTests  # v1.00
        from unittest.mock import Mock  # v1.00
        editor=RowClipboardTests().editor()  # v1.00
        editor.project['table'][1][5]='Keep'  # v1.00
        editor.project['table'][2][5]='Delete'  # v1.00
        before=copy.deepcopy(editor.project['table'])  # v1.00
        editor.grid.run_grid_method=Mock()  # v1.00
        editor.grid.get_selected_rows.return_value=[{'_row':2},{'_row':0}]  # v1.00
        await editor.delete_context_row('station')  # v1.00
        self.assertEqual(len(editor.project['table']),len(before))  # v1.00
        for i in [0,2]:  # v1.00
            self.assertFalse(any(editor.project['table'][i][2:]))  # v1.00
            self.assertEqual(editor.project['table'][i][:2],before[i][:2])  # v1.00
        self.assertEqual(editor.project['table'][1],before[1])  # v1.00
        updates=editor.grid.run_grid_method.call_args.args[1]['update']  # v1.00
        self.assertEqual([row['_row'] for row in updates],[0,2])  # v1.00

    async def test_failed_multi_delete_restores_all_rows(self):  # v1.00
        from test_zugziel import RowClipboardTests  # v1.00
        from unittest.mock import Mock, patch  # v1.00
        editor=RowClipboardTests().editor()  # v1.00
        editor.grid.run_grid_method=Mock()  # v1.00
        editor.grid.get_selected_rows.return_value=[{'_row':0},{'_row':1}]  # v1.00
        before=copy.deepcopy(editor.project['table'])  # v1.00
        editor.stations.save.side_effect=OSError('Test')  # v1.00
        with patch('_web.web_zugziel.ui.notify'):  # v1.00
            await editor.delete_context_row('station')  # v1.00
        self.assertEqual(editor.project['table'],before)  # v1.00
        editor.grid.run_grid_method.assert_not_called()  # v1.00

if __name__=='__main__':unittest.main()  # v1.00
