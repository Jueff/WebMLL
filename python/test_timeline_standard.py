# Datei-Version: 1.05 (2026-12-28) - test_timeline_standard.py
# Name: test_timeline_standard.py
# Path: test_timeline_standard.py
# Version: 1.05
# Last Update: 2026-12-28
# Author: moosbewohner, Harold Linke
# Licence: LGPL V2.1
# History of Change:
#   1.05  2026-12-28  Version 7.03 (Issue 419): build_patt merkt sich den geladenen Stand der Muster. Zeilen mit '# v1.05'
#   1.04  2026-12-25  Version 6.75 (Issue 234): build_patt aus der Klasse TabPages laden statt aus dem Quelltext. Zeilen mit '# v1.04'
#   1.03  2026-12-25  Version 6.74 (Issue 234): build_patt benutzt offer_download von MainPage. Zeilen mit '# v1.03'
#   1.02  2026-12-24  Version 6.66 (Issue 241, Schritt D): ohne no_tk
#   1.01 2026-12-17 Harold Linke: Version 6.42: build_patt setzt mux_to_generator (Rückkehr zum Programmgenerator aus dem Multiplexer, Pull Request 216). Zeilen mit '# v1.01'
#   1.00 2026-12-13 Einziger Timeline-Reiter, alte Adresse, entfernte Sichtbarkeitsoption und neuer Host.
import ast  # v1.00
import unittest  # v1.00
from contextlib import nullcontext  # v1.00
from pathlib import Path  # v1.00
from types import SimpleNamespace  # v1.00
from unittest.mock import patch,MagicMock,Mock  # v1.00  # v1.04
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
        from _web.main import tab_pages  # v1.04
        # page,main_page=object(),MagicMock()  # v1.04  # v1.05 (entfallen)
        page,main_page=SimpleNamespace(workbook=object()),MagicMock()  # v1.05
        view=SimpleNamespace()  # v1.01: build_patt setzt view.mux_to_generator (6.42)
        area=tab_pages.TabPages(main_page)  # v1.04
        area.patt_container=nullcontext()  # v1.04
        with patch.object(web_timeline,'build',return_value=view) as build,patch.dict(tab_pages._PATT,page=page),patch.object(tab_pages,'font_scales',return_value={'grid':1.25}),patch.object(tab_pages,'logger') as logger:  # v1.04
            area.build_patt()  # v1.04
            self.assertEqual(build.call_args.args[2](),1.25)  # v1.04
        build.assert_called_once()  # v1.00
        self.assertIs(build.call_args.args[1],page)  # v1.00
        self.assertIs(area.patt_state['view'],view)  # v1.04
        view.mux_to_generator()  # v1.04
        main_page.tabs.set_value.assert_called_once_with('pg')  # v1.04
        main_page.saving.remember_loaded.assert_called_once_with(page.workbook)  # v1.05
        logger.exception.assert_not_called()  # v1.04

    def test_exchange_returns_to_canonical_tab(self):  # v1.00
        from _web.web_timeline import TimelineView  # v1.00
        self.assertEqual(TimelineView.exchange_tab,'patt')  # v1.00

if __name__=='__main__':  # v1.00
    unittest.main()  # v1.00
