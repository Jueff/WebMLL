# Datei-Version: 1.03 (2026-12-25) - test_timeline_standard.py
# Name: test_timeline_standard.py
# Path: test_timeline_standard.py
# Version: 1.03
# Last Update: 2026-12-25
# Author: moosbewohner, Harold Linke
# Licence: LGPL V2.1
# History of Change:
#   1.03  2026-12-25  Version 6.74 (Issue 234): build_patt benutzt offer_download von MainPage. Zeilen mit '# v1.03'
#   1.02  2026-12-24  Version 6.66 (Issue 241, Schritt D): ohne no_tk
#   1.01 2026-12-17 Harold Linke: Version 6.42: build_patt setzt mux_to_generator (Rückkehr zum Programmgenerator aus dem Multiplexer, Pull Request 216). Zeilen mit '# v1.01'
#   1.00 2026-12-13 Einziger Timeline-Reiter, alte Adresse, entfernte Sichtbarkeitsoption und neuer Host.
import ast  # v1.00
import unittest  # v1.00
from contextlib import nullcontext  # v1.00
from pathlib import Path  # v1.00
from types import SimpleNamespace  # v1.00
from unittest.mock import patch,Mock  # v1.00
from _web import web_tabs  # v1.00

ROOT=Path(__file__).resolve().parent  # v1.00

class TimelineStandardTests(unittest.TestCase):  # v1.00
    def test_existing_addresses_select_same_timeline(self):  # v1.00
        for path in ('TimelineEditor','TimelineEditor2','Patterngenerator'):  # v1.00
            self.assertEqual(web_tabs.TAB_URLS[web_tabs.canonical_name('/'+path)],'patt')  # v1.00
        self.assertNotIn('patt2',web_tabs.TAB_TITLES)  # v1.00

    def test_retired_option_is_removed_even_when_previously_loaded(self):  # v1.00
        ctrl=SimpleNamespace(MacroParamDef=SimpleNamespace(data={}),MacroDef=SimpleNamespace(data={'ConfigurationPage':{'Params':['ShowTimelineEditor2','ShowZ21Simulator']}}))  # v1.00
        web_tabs.apply_param_overrides(ctrl)  # v1.00
        self.assertNotIn('ShowTimelineEditor2',ctrl.MacroDef.data['ConfigurationPage']['Params'])  # v1.00
        self.assertNotIn('ShowTimelineEditor2',web_tabs.PARAM_ADDITIONS)  # v1.00
        self.assertNotIn('patt',web_tabs.OPTIONAL_TABS)  # v1.00

    def test_old_visibility_setting_cannot_hide_standard_timeline(self):  # v1.00
        for value in ('','0','1',False,True):  # v1.00
            ctrl=SimpleNamespace(getConfigData=lambda key: value if key=='ShowTimelineEditor2' else False)  # v1.00
            self.assertTrue(web_tabs.tab_enabled('patt',ctrl))  # v1.00

    def test_exactly_one_timeline_header_at_original_position(self):  # v1.00
        tree=ast.parse((ROOT/'webmobaledlib.py').read_text(encoding='utf-8'))  # v1.00
        calls=sorted((n for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='tab' and n.args and isinstance(n.args[0],ast.Constant)),key=lambda n:n.lineno)  # v1.00
        names=[n.args[0].value for n in calls]  # v1.00
        self.assertEqual(names.count('patt'),1)  # v1.00
        self.assertNotIn('patt2',names)  # v1.00
        self.assertEqual(names[names.index('pg')+1],'patt')  # v1.00
        call=next(n for n in calls if n.args[0].value=='patt')  # v1.00
        self.assertEqual(next(k.value.value for k in call.keywords if k.arg=='label'),'Timeline Editor')  # v1.00

    def test_canonical_tab_builds_new_editor_with_shared_workbook(self):  # v1.00
        from _web import web_timeline  # v1.00
        tree=ast.parse((ROOT/'webmobaledlib.py').read_text(encoding='utf-8'))  # v1.00
        function=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='build_patt')  # v1.00
        page,ctrl=object(),object()  # v1.00
#       scope={'patt_container':nullcontext(),'patt_state':{},'_PATT':{'page':page},'ctrl':ctrl,'font_scales':lambda ctrl:{'grid':1.25},'offer_download':Mock(),'logger':Mock(),'ui':Mock()}  # v1.00  # v1.01 (entfallen)
        scope={'patt_container':nullcontext(),'patt_state':{},'_PATT':{'page':page},'ctrl':ctrl,'font_scales':lambda ctrl:{'grid':1.25},'main_page':Mock(),'logger':Mock(),'ui':Mock(),'tabs':Mock()}  # v1.01  # v1.03
        view=SimpleNamespace()  # v1.01: build_patt setzt view.mux_to_generator (6.42)
#       with patch.object(web_timeline,'build',return_value='new-view') as build:  # v1.00  # v1.01 (entfallen)
        with patch.object(web_timeline,'build',return_value=view) as build:  # v1.01
            exec(compile(ast.Module(body=[function],type_ignores=[]),'webmobaledlib.py','exec'),scope)  # v1.00
            scope['build_patt']()  # v1.00
        build.assert_called_once()  # v1.00
        self.assertIs(build.call_args.args[1],page)  # v1.00
#       self.assertEqual(scope['patt_state']['view'],'new-view')  # v1.00  # v1.01 (entfallen)
        self.assertIs(scope['patt_state']['view'],view)  # v1.01
        scope['patt_state']['view'].mux_to_generator()  # v1.01
        scope['tabs'].set_value.assert_called_once_with('pg')  # v1.01
        self.assertEqual(build.call_args.args[2](),1.25)  # v1.00
        scope['logger'].exception.assert_not_called()  # v1.00

    def test_exchange_returns_to_canonical_tab(self):  # v1.00
        from _web.web_timeline import TimelineView  # v1.00
        self.assertEqual(TimelineView.exchange_tab,'patt')  # v1.00

if __name__=='__main__':  # v1.00
    unittest.main()  # v1.00
