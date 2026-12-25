# Datei-Version: 1.03 (2026-12-24) - test_timeline_transfer.py
# Name: test_timeline_transfer.py
# Path: test_timeline_transfer.py
# Version: 1.03
# Last Update: 2026-12-24
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.03  2026-12-24  Version 6.66 (Issue 241, Schritt D): ohne no_tk
#   1.02  2026-12-24  Version 6.65 (Issue 241, Schritt C): an _web/forms/ angepasst
#   1.01 2026-12-10 moosbewohner: Ersetzen, neues Blatt und Abbrechen im Abruf sowie Adressabfrage vor Direktupload prüfen. Initialisierung neuer Importblätter und Version nach Neuladen prüfen. Import-Rückkehr und Auswahl des neu importierten Blatts prüfen.
#   1.00 2026-12-06 moosbewohner: Timeline-Direktübertragung verwendet die gemeinsame Setup-Funktion.
import unittest  # v1.00
from unittest.mock import Mock,AsyncMock,MagicMock,patch  # v1.01
from types import SimpleNamespace  # v1.00

class TransferTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    def banner(self,send=True,valid=True,hook=True):  # v1.00
        from _web.forms.exchange_banner import ExchangeBanner  # v1.00
        banner=object.__new__(ExchangeBanner);order=[]  # v1.00
        form=SimpleNamespace(kind='dest',IsActive=True,Callback_Proc=Mock(),SendToArduino=False,GoBack=False)  # v1.00
        def ok():  # v1.00
            order.append(('export',form.SendToArduino))  # v1.00
            if valid:form.IsActive=False;form.Callback_Proc(True,form.SendToArduino,False)  # v1.00
        async def worker(fn):fn()  # v1.00
        async def transfer():order.append(('transfer',None))  # v1.00
        form.OK_Button_Click=ok;banner.form=form;banner.chk_arduino=SimpleNamespace(value=send);banner.chk_back=SimpleNamespace(value=True)  # v1.00
        banner.run_in_worker=worker;banner._restore=Mock();banner.refresh_pg=Mock(side_effect=lambda:order.append(('refresh',None)));banner.show_tab=Mock()  # v1.00
        banner.transfer_setup=AsyncMock(side_effect=transfer) if hook else None  # v1.00
        banner.selected_export_target=Mock(return_value=(object(),30));banner.ensure_export_address=Mock(return_value=True)  # v1.01
        return banner,form,order  # v1.00

    async def test_export_then_shared_upload_without_legacy_usb(self):  # v1.00
        b,f,order=self.banner();callback=f.Callback_Proc;await b.on_ok()  # v1.00
        self.assertEqual(order,[('export',False),('refresh',None),('transfer',None)])  # v1.00
        self.assertIs(f.Callback_Proc,callback);b.show_tab.assert_called_once_with('patt')  # v1.00

    async def test_unchecked_only_exports(self):  # v1.00
        b,f,order=self.banner(send=False);await b.on_ok();b.transfer_setup.assert_not_awaited()  # v1.00
        self.assertEqual(order[0],('export',False))  # v1.00

    async def test_invalid_selection_does_not_transfer(self):  # v1.00
        b,f,order=self.banner(valid=False);await b.on_ok();b.transfer_setup.assert_not_awaited();b.show_tab.assert_not_called()  # v1.00

    async def test_old_callers_without_hook_keep_legacy_behavior(self):  # v1.00
        b,f,order=self.banner(hook=False);await b.on_ok();self.assertEqual(order[0],('export',True))  # v1.00

    async def test_failed_export_restores_callback_and_never_uploads(self):  # v1.00
        b,f,order=self.banner();callback=f.Callback_Proc;f.OK_Button_Click=Mock(side_effect=RuntimeError('test export failure'))  # v1.00
        with patch('_web.forms.exchange_banner.ui.notify'):await b.on_ok()  # v1.00
        self.assertIs(f.Callback_Proc,callback);b.transfer_setup.assert_not_awaited();b.refresh_pg.assert_not_called()  # v1.00

    async def test_source_returns_to_new_timeline(self):  # v1.01
        b,f,_=self.banner(send=False)  # v1.01
        f.kind='src';f.web_return_tab='patt2'  # v1.01
        await b.on_ok()  # v1.01
        b.show_tab.assert_called_once_with('patt2')  # v1.01

    async def test_abort_returns_to_calling_timeline(self):  # v1.01
        b,f,_=self.banner(send=False);f.web_return_tab='patt2';f.Abort_Button_Click=Mock();b.hide_form=Mock()  # v1.01
        await b.on_abort()  # v1.01
        b.show_tab.assert_called_once_with('patt2')  # v1.01

    async def test_import_waits_for_row_selection_then_shows_imported_sheet(self):  # v1.01
        from _web.web_timeline import TimelineView  # v1.01
        from _web.web_pattgen import PatternView  # v1.01
        view=object.__new__(TimelineView);view.busy=False;view.editor=Mock();view.on_import=AsyncMock()  # v1.01
        old=SimpleNamespace(Name='Alt');new=SimpleNamespace(Name='Importiert')  # v1.01
        view.ws=old;view.page=SimpleNamespace(workbook=SimpleNamespace(ActiveSheet=old),attach_controls=Mock());view.timeline_names=lambda:['Alt','Importiert']  # v1.01
        await view.import_pattern()  # v1.01
        self.assertIs(view.ws,old);view.editor.commit.assert_called_once();self.assertTrue(view._import_pending)  # v1.01
        view.page.workbook.ActiveSheet=new  # v1.01
        with patch.object(PatternView,'refresh') as refresh:view.refresh();refresh.assert_called_once()  # v1.01
        self.assertIs(view.ws,new);self.assertFalse(view._import_pending)  # v1.01

    async def test_reload_updates_version_after_read(self):  # v1.01
        from nicegui import ui  # v1.01
        from _web.web_timeline import TimelineView  # v1.01
        from _web.timeline_editor import Pattern  # v1.01
        view=object.__new__(TimelineView);view._applying=False;view.ws=SimpleNamespace(Name='Importiert',RGB_LED_CheckBox=SimpleNamespace(Value=False),tksheet=SimpleNamespace(version=10))  # v1.01
        view._shown_version=1;view.timeline_names=lambda:['Importiert'];view.apply_toolbar_size=Mock();view.update_description=Mock();view.rebuild_tabs=Mock();view.editor_area=MagicMock()  # v1.01
        view.page=Mock();view.store=Mock();view.show_pictures=Mock()  # v1.01
        def read(*args):view.ws.tksheet.version=11;return Pattern()  # v1.01
        with patch('_web.web_timeline.read_pattern',side_effect=read),patch('_web.web_timeline.TimelineEditor'):view.reload_editor()  # v1.01
        self.assertEqual(view._shown_version,11);self.assertFalse(view._applying)  # v1.01

    async def test_import_choice_replace_new_cancel(self):  # v1.01
        from _web.web_timeline import TimelineView  # v1.01
        from _web.web_pattgen import PatternView  # v1.01
        import proggen.F00_mainbuttons as F00  # v1.01
        for choice in ['replace','new',None]:  # v1.01
            with self.subTest(choice=choice):  # v1.01
                callback=Mock();form=SimpleNamespace(Callback_Proc=callback)  # v1.01
                target=SimpleNamespace(Name='Ziel',Visible=True)  # v1.01
                view=object.__new__(TimelineView);view.page=Mock();view.page.workbook=SimpleNamespace(sheets=[target]);view.page.activated=MagicMock();view.timeline_names=lambda:['Ziel']  # v1.01
                with patch.object(PatternView,'on_import',new=AsyncMock()),patch.object(F00,'Select_ProgGen_Src_Form',form,create=True):await view.on_import()  # v1.01
                with patch('_web.web_timeline.web_dialogs.call_in_loop',return_value=(choice,'Ziel')):form.Callback_Proc(True,'Name','Makro',10)  # v1.01
                if choice is None:callback.assert_not_called();view.page.use.assert_not_called()  # v1.01
                else:  # v1.01
                    callback.assert_called_once_with(True,'Name','Makro',10,overwrite_sheet=choice=='replace',new_sheet=choice=='new')  # v1.01
                    if choice=='replace':view.page.use.assert_called_once_with(target)  # v1.01
                    else:view.page.use.assert_not_called()  # v1.01

    async def test_cancelled_address_does_not_upload(self):  # v1.01
        b,f,order=self.banner();b.ensure_export_address.return_value=False  # v1.01
        await b.on_ok()  # v1.01
        b.transfer_setup.assert_not_awaited();b.ensure_export_address.assert_called_once()  # v1.01
        self.assertEqual(order,[('export',False),('refresh',None)])  # v1.01

    async def test_address_preparation_is_only_for_direct_upload(self):  # v1.01
        b,f,_=self.banner(send=False);await b.on_ok();b.ensure_export_address.assert_not_called()  # v1.01

    async def test_direct_address_prompt_preserves_existing_and_accepts_text(self):  # v1.01
        from _web.forms.exchange_banner import ExchangeBanner  # v1.01
        import proggen.M25_Columns as M25  # v1.01
        import pgcommon.G00_common as G00  # v1.01
        for existing,entered,expected,result in [('', '27','27',True),('', 'SwitchB7','SwitchB7',True),('12',None,'12',True),('', '', '',False)]:  # v1.01
            with self.subTest(existing=existing,entered=entered):  # v1.01
                cells={4:SimpleNamespace(Value=existing),12:SimpleNamespace(Value='// Activation: N_Buttons\nInCh_to_TmpVar(#InCh, 3)'),15:SimpleNamespace(Value=3)}  # v1.01
                ws=SimpleNamespace(Activate=Mock(),Cells=lambda row,col:cells[col])  # v1.01
                with patch.object(M25,'Make_sure_that_Col_Variables_match'),patch.object(M25,'Get_Address_Col',return_value=4),patch.object(M25,'Config__Col',12),patch.object(M25,'InCnt___Col',15),patch.object(M25,'Page_ID','DCC'),patch('ExcelAPI.XLA_Application.MsgBox',return_value=7 if entered=='SwitchB7' else 6),patch.object(G00,'InputBox',return_value=entered) as prompt:  # v1.01
                    self.assertEqual(ExchangeBanner.ensure_export_address(object(),ws,30),result)  # v1.01
                    if existing:prompt.assert_not_called()  # v1.01
                    else:prompt.assert_called_once()  # v1.01
                self.assertEqual(cells[4].Value,expected)  # v1.01

    async def test_cancelled_control_choice_keeps_address_empty(self):  # v1.01
        from _web.forms.exchange_banner import ExchangeBanner  # v1.01
        import proggen.M25_Columns as M25  # v1.01
        cells={4:SimpleNamespace(Value=''),12:SimpleNamespace(Value='// Activation: N_Buttons\nInCh_to_TmpVar(#InCh, 3)'),15:SimpleNamespace(Value=3)}  # v1.01
        ws=SimpleNamespace(Activate=Mock(),Cells=lambda row,col:cells[col])  # v1.01
        with patch.object(M25,'Make_sure_that_Col_Variables_match'),patch.object(M25,'Get_Address_Col',return_value=4),patch.object(M25,'Config__Col',12),patch.object(M25,'InCnt___Col',15),patch.object(M25,'Page_ID','DCC'),patch('ExcelAPI.XLA_Application.MsgBox',return_value=2),patch('pgcommon.G00_common.InputBox') as prompt:  # v1.01
            self.assertFalse(ExchangeBanner.ensure_export_address(object(),ws,30));prompt.assert_not_called()  # v1.01
        self.assertEqual(cells[4].Value,'');self.assertEqual(cells[15].Value,3)  # v1.01

    async def test_goto_input_policy_from_real_activation_macros(self):  # v1.01
        from _web.forms.exchange_banner import ExchangeBanner  # v1.01
        from _web.timeline_activation import activation_lines  # v1.01
        for kind in ['N_Buttons','N_OneTimeBut','Binary','Counter','RandButton','RandomTime','RandomCount','RandomPingPong','Nothing','']:  # v1.01
            with self.subTest(kind=kind):  # v1.01
                code='\n'.join(activation_lines(kind,4)+['PatternT1(#LED,0,SI_LocalVar,3,0,255,0,PM_NORMAL,500,0)'])  # v1.01
                expected='required' if kind in {'N_Buttons','N_OneTimeBut','Binary','Counter','RandButton'} else ('automatic' if kind.startswith('Random') else 'none')  # v1.01
                self.assertEqual(ExchangeBanner.export_input_policy(code),expected)  # v1.01
        for kind in ['N_Buttons1','N_OneTimeBut1','Binary1','Unknown']:  # v1.01
            self.assertEqual(ExchangeBanner.export_input_policy('// Activation: '+kind+'\nMacro(#InCh)'),'required')  # v1.01

    async def test_automatic_goto_keeps_address_empty_and_preserves_existing_input(self):  # v1.01
        from _web.forms.exchange_banner import ExchangeBanner  # v1.01
        from _web.timeline_activation import activation_lines  # v1.01
        import proggen.M25_Columns as M25  # v1.01
        for kind,existing in [('RandomTime',''),('RandomCount',''),('RandomPingPong',''),('RandomTime','SwitchB7'),('Nothing','')]:  # v1.01
            with self.subTest(kind=kind,existing=existing):  # v1.01
                config='\n'.join(activation_lines(kind,4)+['PatternT1(#LED,0,SI_LocalVar,3,0,255,0,PM_NORMAL,500,0)'])  # v1.01
                cells={4:SimpleNamespace(Value=existing),12:SimpleNamespace(Value=config),15:SimpleNamespace(Value=1)}  # v1.01
                ws=SimpleNamespace(Activate=Mock(),Cells=lambda row,col:cells[col])  # v1.01
                with patch.object(M25,'Make_sure_that_Col_Variables_match'),patch.object(M25,'Get_Address_Col',return_value=4),patch.object(M25,'Config__Col',12),patch.object(M25,'InCnt___Col',15),patch('ExcelAPI.XLA_Application.MsgBox') as question,patch('pgcommon.G00_common.InputBox') as prompt:  # v1.01
                    self.assertTrue(ExchangeBanner.ensure_export_address(object(),ws,30));question.assert_not_called();prompt.assert_not_called()  # v1.01
                self.assertEqual(cells[4].Value,existing)  # v1.01
                self.assertEqual(cells[15].Value,1)  # v1.01
                if not existing and kind!='Nothing':  # v1.01
                    self.assertNotIn('#InCh',cells[12].Value);self.assertIn('SI_1',cells[12].Value)  # v1.01
                else:self.assertEqual(cells[12].Value,config)  # v1.01
