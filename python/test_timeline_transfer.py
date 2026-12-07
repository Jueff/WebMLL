# Datei-Version: 1.00 (2026-12-06) - test_timeline_transfer.py
# Name: test_timeline_transfer.py
# Path: test_timeline_transfer.py
# Version: 1.00
# Last Update: 2026-12-06
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-06 moosbewohner: Timeline-Direktübertragung verwendet die gemeinsame Setup-Funktion.
import unittest  # v1.00
from unittest.mock import Mock,AsyncMock,patch  # v1.00
from types import SimpleNamespace  # v1.00
import no_tk  # v1.00
no_tk.install(force=True)  # v1.00

class TransferTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    def banner(self,send=True,valid=True,hook=True):  # v1.00
        from _web.web_form_exchange import ExchangeBanner  # v1.00
        banner=object.__new__(ExchangeBanner);order=[]  # v1.00
        form=SimpleNamespace(kind='dest',IsActive=True,Callback_Proc=Mock(),SendToArduino_CheckBox=SimpleNamespace(Value=False),GoBack_CheckBox=SimpleNamespace(Value=False))  # v1.00
        def ok():  # v1.00
            order.append(('export',form.SendToArduino_CheckBox.Value))  # v1.00
            if valid:form.IsActive=False;form.Callback_Proc(True,form.SendToArduino_CheckBox.Value,False)  # v1.00
        async def worker(fn):fn()  # v1.00
        async def transfer():order.append(('transfer',None))  # v1.00
        form.OK_Button_Click=ok;banner.form=form;banner.chk_arduino=SimpleNamespace(value=send);banner.chk_back=SimpleNamespace(value=True)  # v1.00
        banner.run_in_worker=worker;banner._restore=Mock();banner.refresh_pg=Mock(side_effect=lambda:order.append(('refresh',None)));banner.show_tab=Mock()  # v1.00
        banner.transfer_setup=AsyncMock(side_effect=transfer) if hook else None  # v1.00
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
        with patch('_web.web_form_exchange.ui.notify'):await b.on_ok()  # v1.00
        self.assertIs(f.Callback_Proc,callback);b.transfer_setup.assert_not_awaited();b.refresh_pg.assert_not_called()  # v1.00
