# Datei-Version: 1.01 (2026-12-28) - test_timeline_tabs.py
# Name: test_timeline_tabs.py
# Path: test_timeline_tabs.py
# Version: 1.01
# Last Update: 2026-12-28
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.01  2026-12-28  Texte aus csv/Languages.csv (Version 6.93: Web_Languages.csv ist dort enthalten). Zeilen mit '# v1.01'
#   1.00 2026-12-04 moosbewohner: Kopieren, Umbenennen, Reihenfolge, Farben, Verstecken und Sprachen geprüft.
import unittest  # v1.00
import csv  # v1.00
from pathlib import Path  # v1.00
from uuid import uuid4  # v1.00
from types import SimpleNamespace  # v1.00
from unittest.mock import AsyncMock,Mock,patch  # v1.00
import test_timeline_v37 as base  # v1.00
from _web.timeline_tabs import duplicate_timeline,LABELS,WT  # v1.00

class TimelineTabTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    setUpClass=classmethod(base.WorkbookTests.setUpClass.__func__)  # v1.00
    tearDownClass=classmethod(base.WorkbookTests.tearDownClass.__func__)  # v1.00

    def setUp(self):  # v1.00
        base.WorkbookTests.setUp(self)  # v1.00
        self.ws=self.page.first_sheet()  # v1.00

    def copy(self):  # v1.00
        with self.page.activated():  # v1.00
            self.page.use(self.ws)  # v1.00
            return duplicate_timeline(self.page,self.ws,'Test_'+uuid4().hex[:8])  # v1.00

    def view(self):  # v1.00
        from _web.web_timeline import TimelineView  # v1.00
        view=object.__new__(TimelineView)  # v1.00
        view.page=self.page;view.ws=self.ws;view.busy=False  # v1.00
        view.ctrl=SimpleNamespace(getConfigData=lambda key:False)  # v1.00
        view.rebuild_tabs=Mock()  # v1.00
        async def action(callback,**kwargs):  # v1.00
            with self.page.activated():callback(view.ws)  # v1.00
            return True  # v1.00
        async def goto(ws):view.ws=ws  # v1.00
        view.action=action;view.goto_sheet=AsyncMock(side_effect=goto)  # v1.00
        return view  # v1.00

    def test_duplicate_preserves_values_colors_and_pictures(self):  # v1.00
        from _web.timeline_pictures import insert_picture  # v1.00
        with self.page.activated():  # v1.00
            self.page.use(self.ws)  # v1.00
            self.ws.Cells(50,6).Value=77  # v1.00
            self.ws.set_tab_color('#ff0000')  # v1.00
            insert_picture(self.page,self.ws,str(Path(__file__).parent/'images_btn/Buttons_TL.png'))  # v1.00
        copy=self.copy()  # v1.00
        self.assertEqual(copy.Cells(50,6).Value,77)  # v1.00
        self.assertEqual(copy.tab_color,'#ff0000')  # v1.00
        self.assertEqual(len(self.page.pictures_of(copy)),len(self.page.pictures_of(self.ws)))  # v1.00
        self.assertFalse(copy.user_hidden)  # v1.00
        with self.page.activated():  # v1.00
            self.page.use(copy)  # v1.00
            copy.Cells(50,6).Value=12  # v1.00
        self.assertEqual(self.ws.Cells(50,6).Value,77)  # v1.00

    def test_duplicate_invalid_names_adds_nothing(self):  # v1.00
        before=list(self.page.workbook.sheets)  # v1.00
        for name in ['Main','Languages',self.ws.Name,'bad/name']:  # v1.00
            with self.assertRaises(ValueError):  # v1.00
                duplicate_timeline(self.page,self.ws,name)  # v1.00
        self.assertEqual(self.page.workbook.sheets,before)  # v1.00

    async def test_rename_uses_original_sheet_lookup(self):  # v1.00
        copy=self.copy();view=self.view();new='Renamed_'+uuid4().hex[:8];old=copy.Name  # v1.00
        with patch.object(WT,'ask_name',new=AsyncMock(return_value=new)):  # v1.00
            await view.tab_rename(old)  # v1.00
        self.assertIs(self.page.find_sheet(new),copy)  # v1.00
        self.assertIsNone(self.page.find_sheet(old))  # v1.00

    async def test_reorder_and_color_use_workbook_functions(self):  # v1.00
        a=self.copy();b=self.copy();view=self.view()  # v1.00
        before=[w.Name for w in self.page.workbook.sheets]  # v1.00
        visible=view.visible_names();plan=WT.plan_step(before,visible,b.Name,-1)  # v1.00
        self.assertIsNotNone(plan)  # v1.00
        await view.tab_step(b.Name,-1)  # v1.00
        self.assertEqual([w.Name for w in self.page.workbook.sheets],plan)  # v1.00
        await view.tab_color(a.Name,'#f00')  # v1.00
        self.assertEqual(a.tab_color,'#ff0000');self.assertTrue(a.DataChanged)  # v1.00

    async def test_hide_active_switches_and_last_visible_is_protected(self):  # v1.00
        a=self.copy();b=self.copy();view=self.view();view.ws=a  # v1.00
        for ws in self.page.workbook.sheets:  # v1.00
            if ws.Name in view.timeline_names():ws.user_hidden=ws not in (a,b)  # v1.00
        await view.tab_hide(a.Name)  # v1.00
        self.assertTrue(a.user_hidden);self.assertIs(view.ws,b)  # v1.00
        self.assertNotIn(a.Name,view.visible_names())  # v1.00
        self.assertIn(a.Name,view.hidden_timeline_names())  # v1.00
        await view.tab_hide(b.Name)  # v1.00
        self.assertFalse(b.user_hidden)  # v1.00

    def test_all_new_texts_use_real_translator(self):  # v1.00
        from _web.web_i18n import use_language,tr  # v1.00
        # rows={r[0]:r for r in csv.reader((Path(__file__).parent/'csv/Web_Languages.csv').open(encoding='utf-8-sig'),delimiter=';') if r}  # v1.00  # v1.01 (entfallen)
        from _web.web_i18n import catalog_rows  # v1.01
        rows={r[0]:r for r in catalog_rows()}  # v1.01
        keys=list(LABELS.values())+['Timeline umbenennen','Neuer Name der Timeline','Timeline duplizieren','Beschreibung bearbeiten']  # v1.00
        for lang in range(7):  # v1.00
            with use_language(lang):  # v1.00
                for key in keys:  # v1.00
                    self.assertTrue(rows[key][lang]);self.assertEqual(tr(key),rows[key][lang])  # v1.00
