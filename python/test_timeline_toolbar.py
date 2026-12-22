# Datei-Version: 1.06 (2026-12-22) - test_timeline_toolbar.py
# Name: test_timeline_toolbar.py
# Path: test_timeline_toolbar.py
# Version: 1.06
# Last Update: 2026-12-22
# Author: moosbewohner, Harold Linke
# Licence: LGPL V2.1
# History of Change:
#   1.06 2026-12-22 Schutz von Main mit erlaubter Mehrfachauswahl anderer Timelines prüfen.
#   1.05 2026-12-17 Harold Linke: Version 6.42: Knopf Multiplexer (Pull Request 216) am Ende der Werkzeugleiste erwartet. Zeilen mit '# v1.05'
#   1.04 2026-12-10 moosbewohner: Mehrfachlöschung schützt Hilfsblätter und nicht ausgewählte Timelines; Abbruch prüfen. Neue Einzelicons für Übertragen und Abrufen prüfen. Beispiele-Knopf und neue unveränderte Anwendericons prüfen. Dateiimport/-export neben Neuer Timeline und Platzhaltericons prüfen.
#   1.03 2026-12-04 moosbewohner: Regression der ungültigen Auswahl auf Blattreiter umstellen.
#   1.02 2026-12-04 moosbewohner: Hilfsblätter und veraltete Blattauswahl abfangen.
#   1.01 2026-12-04 moosbewohner: Gelieferte Symbole statt Platzhalter und vorhandene Bilddateien prüfen.
#   1.00 2026-12-04 moosbewohner: Reihenfolge, bestehende Funktionen, Löschrückfrage und Übersetzungen geprüft.
import ast  # v1.00
import csv  # v1.00
import unittest  # v1.00
from pathlib import Path  # v1.00
from types import SimpleNamespace  # v1.00
from unittest.mock import Mock,AsyncMock  # v1.00

ROOT=Path(__file__).parent  # v1.00
SOURCE=ROOT/'_web/web_timeline.py'  # v1.00

def tools():  # v1.00
    tree=ast.parse(SOURCE.read_text(encoding='utf-8'))  # v1.00
    return ast.literal_eval(next(n.value for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='TIMELINE_TOOLS' for t in n.targets)))  # v1.00

def delete_method():  # v1.00
    tree=ast.parse(SOURCE.read_text(encoding='utf-8'))  # v1.00
    view=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='TimelineView')  # v1.00
    node=next(n for n in view.body if isinstance(n,ast.AsyncFunctionDef) and n.name=='on_delete_timeline')  # v1.00
    scope={'ui':SimpleNamespace(notify=Mock()),'tr':lambda text,**values:text.format(**values)}  # v1.00
    exec(compile(ast.Module(body=[node],type_ignores=[]),str(SOURCE),'exec'),scope)  # v1.00
    return scope['on_delete_timeline']  # v1.00

class ToolbarTests(unittest.TestCase):  # v1.00
    def test_confirmed_order_and_existing_function_mapping(self):  # v1.00
        rows=tools()  # v1.00
#       self.assertEqual([r[0] for r in rows],['Timeline übertragen','Timeline abrufen','Timeline simulieren','Timeline löschen','Neue Timeline','Import','Export','Beispiele'])  # v1.04  # v1.05 (entfallen)
        self.assertEqual([r[0] for r in rows],['Timeline übertragen','Timeline abrufen','Timeline simulieren','Timeline löschen','Neue Timeline','Import','Export','Beispiele','Multiplexer'])  # v1.05
#       self.assertEqual([r[-1] for r in rows],['on_export','import_pattern','on_test','on_delete_timeline','on_new_sheet','import_timeline_file','export_timeline_file','on_examples'])  # v1.04  # v1.05 (entfallen)
        self.assertEqual([r[-1] for r in rows],['on_export','import_pattern','on_test','on_delete_timeline','on_new_sheet','import_timeline_file','export_timeline_file','on_examples','on_multiplexer'])  # v1.05
#         self.assertEqual([r[2] for r in rows[:2]],['upload','download'])  # v1.00  # v1.01 (entfallen)
        self.assertEqual([r[1] for r in rows[:2]],['Timeline_send.png','Timeline_retrieve.png'])  # v1.04
        self.assertEqual([r[2] for r in rows[:2]],['',''])  # v1.01
#         for row in rows[2:]:self.assertTrue((ROOT/'images_btn'/row[1]).is_file())  # v1.00  # v1.01 (entfallen)
        for row in rows:self.assertTrue((ROOT/'images_btn'/row[1]).is_file())  # v1.01

    def test_toolbar_texts_in_all_languages(self):  # v1.00
        from _web.web_i18n import use_language,tr  # v1.00
        catalog={r[0]:r for r in csv.reader((ROOT/'csv/Web_Languages.csv').open(encoding='utf-8-sig'),delimiter=';') if r}  # v1.00
        keys=[r[0] for r in tools()]+['Timeline „{name}“ löschen? Das kann nicht rückgängig gemacht werden.','Main und die Hilfsseiten können nicht gelöscht werden.']  # v1.00
        for language in range(7):  # v1.00
            with use_language(language):  # v1.00
                for key in keys:  # v1.00
                    with self.subTest(language=language,key=key):  # v1.00
                        self.assertTrue(catalog[key][language])  # v1.00
                        self.assertEqual(tr(key,name='Demo'),catalog[key][language].format(name='Demo'))  # v1.00

class DeleteTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    def make_view(self):  # v1.00
        target=SimpleNamespace(Name='Demo')  # v1.00
        page=SimpleNamespace(is_data_sheet=Mock(return_value=True),delete_sheet=Mock(return_value=True),first_sheet=Mock(return_value='Main'))  # v1.00
        view=SimpleNamespace(ws=target,page=page,busy=False,confirm_timeline_delete=AsyncMock(return_value=True),goto_sheet=AsyncMock())  # v1.04
        async def action(callback,**kwargs):  # v1.00
            callback(view.ws)  # v1.00
            return True  # v1.00
        view.action=AsyncMock(side_effect=action)  # v1.00
        return view  # v1.00

    async def test_cancel_does_not_delete(self):  # v1.00
        view=self.make_view();view.confirm_timeline_delete.return_value=False  # v1.04
        await delete_method()(view)  # v1.00
        view.page.delete_sheet.assert_not_called();view.action.assert_not_awaited()  # v1.00

    async def test_main_and_helpers_are_protected(self):  # v1.00
        view=self.make_view();view.page.is_data_sheet.return_value=False  # v1.00
        view.choose_delete_timelines=Mock()  # v1.06
        await delete_method()(view)  # v1.00
        view.confirm_timeline_delete.assert_not_awaited();view.page.delete_sheet.assert_not_called()  # v1.04
        view.choose_delete_timelines.assert_called_once_with()  # v1.06

    async def test_confirmed_delete_uses_original_sheet_function(self):  # v1.00
        view=self.make_view();target=view.ws  # v1.00
        await delete_method()(view)  # v1.00
        view.confirm_timeline_delete.assert_awaited_once();view.page.delete_sheet.assert_called_once_with(target)  # v1.04
        view.goto_sheet.assert_awaited_once_with('Main')  # v1.00

    async def test_changed_selection_does_not_delete_another_timeline(self):  # v1.00
        view=self.make_view()  # v1.00
        async def change_selection(*args):  # v1.00
            view.ws=SimpleNamespace(Name='Andere')  # v1.00
            return True  # v1.00
        view.confirm_timeline_delete.side_effect=change_selection  # v1.04
        await delete_method()(view)  # v1.00
        view.page.delete_sheet.assert_not_called()  # v1.00

class SheetSelectionTests(unittest.IsolatedAsyncioTestCase):  # v1.02
    def make_view(self):  # v1.02
        from _web.web_timeline import TimelineView  # v1.02
        main=SimpleNamespace(Name='Main')  # v1.02
        data=SimpleNamespace(Name='Signal 1')  # v1.02
        view=object.__new__(TimelineView)  # v1.02
#         view.page=SimpleNamespace(find_sheet=lambda name:main if name=='Main' else None,data_sheets=lambda:[data],first_sheet=lambda:data)  # v1.03 (entfallen)
        helper=SimpleNamespace(Name='Goto_Activation_Entries')  # v1.03
        view.page=SimpleNamespace(find_sheet=lambda name:main if name=='Main' else None,data_sheets=lambda:[data],first_sheet=lambda:data,workbook=SimpleNamespace(sheets=[main,data,helper]),visible_sheets=lambda hidden:[main,data,helper] if hidden else [main,data])  # v1.03
#         view.ws=main;view.selection=SimpleNamespace(value='Goto_Activation_Entries',update=Mock())  # v1.02  # v1.03 (entfallen)
        view.ws=main;view.sheet_tabs=SimpleNamespace(set_value=Mock())  # v1.03
        view.ctrl=SimpleNamespace(getConfigData=lambda key:True)  # v1.02
        return view  # v1.02

    def test_sheet_visibility_follows_original_show_hidden_setting(self):  # v1.03
        view=self.make_view()  # v1.03
        self.assertEqual(view.visible_names(),['Main','Signal 1','Goto_Activation_Entries'])  # v1.03
        view.ctrl.getConfigData=lambda key:False  # v1.03
        self.assertEqual(view.visible_names(),['Main','Signal 1'])  # v1.03

    async def test_stale_helper_selection_does_not_open_or_parse_sheet(self):  # v1.02
        view=self.make_view()  # v1.02
        await view.on_sheet_tab(SimpleNamespace(value='Goto_Activation_Entries'))  # v1.02
#         self.assertEqual(view.ws.Name,'Main');self.assertEqual(view.selection.value,'Main')  # v1.02  # v1.03 (entfallen)
        self.assertEqual(view.ws.Name,'Main')  # v1.03
#         view.selection.update.assert_called_once()  # v1.02  # v1.03 (entfallen)
        view.sheet_tabs.set_value.assert_called_once_with('Main')  # v1.03

    def test_helper_is_never_parsed_as_timeline_data(self):  # v1.03
        view=self.make_view()  # v1.03
        self.assertEqual(view.timeline_names(),['Main','Signal 1'])  # v1.03

#     def test_helpers_remain_hidden_even_when_show_hidden_is_enabled(self):  # v1.02  # v1.03 (entfallen)
#         view=self.make_view()  # v1.02  # v1.03 (entfallen)
#         self.assertEqual(view.visible_names(),['Main','Signal 1'])  # v1.02  # v1.03 (entfallen)
#         for helper in ['PG-Temp','Languages','Goto_Activation_Entries','Special_Mode_Dlg','Par_Description','Named_Ranges']:  # v1.02  # v1.03 (entfallen)
#             self.assertNotIn(helper,view.visible_names())  # v1.02  # v1.03 (entfallen)
#     def test_current_helper_is_not_added_back_to_choices(self):  # v1.02  # v1.03 (entfallen)
#         view=self.make_view();view.ws=SimpleNamespace(Name='Languages')  # v1.02  # v1.03 (entfallen)
#         self.assertEqual(view.visible_names(),['Main','Signal 1'])  # v1.02  # v1.03 (entfallen)

if __name__=='__main__':  # v1.00
    unittest.main()  # v1.00

class MultiDeleteTests(unittest.IsolatedAsyncioTestCase):  # v1.04
    async def test_only_selected_data_sheets_and_cancel(self):  # v1.04
        import no_tk  # v1.04
        no_tk.install(force=True)  # v1.04
        from _web.web_timeline import TimelineView  # v1.04
        for accepted in [False,True]:  # v1.04
            with self.subTest(accepted=accepted):  # v1.04
                main=SimpleNamespace(Name='Main',Visible=True);a=SimpleNamespace(Name='A',Visible=False);b=SimpleNamespace(Name='B',Visible=True);stale=SimpleNamespace(Name='Alt',Visible=True)  # v1.04
                sheets=[main,a,b];deleted=[]  # v1.04
                def delete(sh):deleted.append(sh.Name);sheets[:]=[item for item in sheets if item is not sh];return True  # v1.04
                view=object.__new__(TimelineView);view.busy=False;view.ws=a  # v1.04
                view.page=SimpleNamespace(workbook=SimpleNamespace(sheets=sheets),is_data_sheet=lambda sh:sh is not main,delete_sheet=delete,first_sheet=lambda:b)  # v1.04
                view.confirm=AsyncMock(return_value=accepted);view.goto_sheet=AsyncMock()  # v1.04
                async def action(callback,**kwargs):callback(view.ws);return True  # v1.04
                view.action=AsyncMock(side_effect=action);dialog=SimpleNamespace(close=Mock())  # v1.04
                await view.delete_timeline_selection([a,a,main,stale],dialog)  # v1.04
                self.assertEqual(deleted,['A'] if accepted else []);self.assertEqual([sh.Name for sh in sheets],['Main','B'] if accepted else ['Main','A','B'])  # v1.04
                if accepted:dialog.close.assert_called_once();view.goto_sheet.assert_awaited_once_with(b)  # v1.04
                else:dialog.close.assert_not_called();view.action.assert_not_awaited();self.assertFalse(a.Visible)  # v1.04

class NewTimelineTests(unittest.IsolatedAsyncioTestCase):  # v1.04
    async def test_cancel_or_copy_uses_chosen_action(self):  # v1.04
        from _web.web_timeline import TimelineView  # v1.04
        for choice in [None,'copy']:  # v1.04
            view=object.__new__(TimelineView);view.busy=False;view.ws=SimpleNamespace(Name='Signal')  # v1.04
            view.choose_new_timeline=AsyncMock(return_value=choice);view.tab_duplicate=AsyncMock();view.action=AsyncMock()  # v1.04
            await view.on_new_sheet()  # v1.04
            view.action.assert_not_awaited()  # v1.04
            if choice=='copy':view.tab_duplicate.assert_awaited_once_with('Signal')  # v1.04
            else:view.tab_duplicate.assert_not_awaited()  # v1.04
