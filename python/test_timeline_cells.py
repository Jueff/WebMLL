# Datei-Version: 1.04 (2026-12-06) - test_timeline_cells.py
# Name: test_timeline_cells.py
# Path: test_timeline_cells.py
# Version: 1.04
# Last Update: 2026-12-06
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.04 2026-12-06 moosbewohner: Sofortige RGB/HSV-Umschaltung und Aktualisierungsreihenfolge prüfen.
#   1.03 2026-12-06 moosbewohner: HSV-Gruppengrafik, Rampen und Startdreieck prüfen.
#   1.02 2026-12-06 moosbewohner: HSV-Werte, Gruppen und Vorschau prüfen.
#   1.01 2026-12-06 moosbewohner: Fokusverlust darf Menü und Eingaben nicht löschen.
#   1.00 2026-12-06 moosbewohner: RGB-Zellwerte, Bitstufen, Undo, Einfügen und Originalberechnung prüfen.
import unittest,csv  # v1.00
from pathlib import Path  # v1.00
from types import SimpleNamespace  # v1.00
from unittest.mock import Mock  # v1.00
from copy import deepcopy  # v1.00
import test_timeline_v37 as base  # v1.00
from _web.timeline_editor import Pattern,Step,StartChannel  # v1.00
from _web.timeline_history import History  # v1.00

class CellTests(unittest.TestCase):  # v1.00
    def editor(self):  # v1.00
        editor=base.engine(Pattern(channels=6,bits=4,steps=[Step(values=['1']*6),Step(values=['2']*6)]))  # v1.00
        editor.editor_history=History();editor.on_change=Mock()  # v1.00
        editor.timeline=SimpleNamespace(refresh=Mock())  # v1.00
        editor.result=SimpleNamespace(refresh=Mock(side_effect=editor.commit))  # v1.00
        editor.history_controls=SimpleNamespace(refresh=Mock())  # v1.00
        return editor  # v1.00

    def test_white_writes_15_to_three_rgb_channels_in_selected_step(self):  # v1.00
        e=self.editor();before=deepcopy(e.pattern)  # v1.00
        self.assertTrue(e.apply_rgb_color(1,4,'#ffffff'))  # v1.00
        self.assertEqual(e.pattern.steps[1].values,['2','2','2','15','15','15'])  # v1.00
        self.assertEqual(e.pattern.steps[0].values,before.steps[0].values)  # v1.00
        self.assertEqual(len(e.editor_history.undo_stack),1);e.on_change.assert_called_once()  # v1.00

    def test_red_green_and_zero_follow_original_bit_quantization(self):  # v1.00
        e=self.editor()  # v1.00
        for bits in range(1,9):  # v1.00
            e.pattern.bits=bits  # v1.00
            e.apply_rgb_color(0,1,'#ff8000')  # v1.00
            m=(1<<bits)-1  # v1.00
            self.assertEqual(e.pattern.steps[0].values[:3],[str(m),str(round(128*m/255)) if round(128*m/255) else '',''])  # v1.00
        e.apply_rgb_color(0,1,'#000000');self.assertEqual(e.pattern.steps[0].values[:3],['','',''])  # v1.00

    def test_color_respects_complete_physical_groups_and_hsv(self):  # v1.00
        e=self.editor();e.pattern.start=StartChannel.GRUEN;before=deepcopy(e.pattern.steps)  # v1.00
        self.assertFalse(e.apply_rgb_color(0,0,'#ffffff'));self.assertEqual(e.pattern.steps,before)  # v1.00
        self.assertTrue(e.apply_rgb_color(0,3,'#ffffff'));self.assertEqual(e.pattern.steps[0].values[2:5],['15']*3)  # v1.00
        e.pattern.hsv=True;before=deepcopy(e.pattern.steps)  # v1.00
        self.assertFalse(e.apply_rgb_color(0,3,'#ff0000'));self.assertEqual(e.pattern.steps,before)  # v1.00
        with self.assertRaises(ValueError):e.apply_rgb_color(0,3,'invalid')  # v1.00

    def test_paste_block_and_undo_restore_independent_values(self):  # v1.00
        e=self.editor();before=deepcopy(e.pattern)  # v1.00
        e.paste_cell_text(0,1,'3\t4\n5\t6\n')  # v1.00
        self.assertEqual([s.values[1:3] for s in e.pattern.steps],[['3','5'],['4','6']])  # v1.00
        e.undo_edit();self.assertEqual(e.pattern.steps,before.steps)  # v1.00
        e.redo_edit();self.assertEqual(e.pattern.steps[0].values[1:3],['3','5'])  # v1.00

    def test_blur_only_updates_graphics_without_rebuilding_inputs(self):  # v1.01
        e=self.editor();graphic=Mock();e.cell_visuals={(0,0):graphic};e.pattern_visual_html=Mock(return_value='<svg></svg>')  # v1.01
        e.refresh_cell_visuals()  # v1.01
        graphic.set_content.assert_called_once_with('<svg></svg>');e.timeline.refresh.assert_not_called()  # v1.01
        source=(Path(__file__).parent/'_web/timeline_editor.py').read_text(encoding='utf-8')  # v1.01
        self.assertIn("value_input.on('blur', lambda e: self.refresh_cell_visuals())",source)  # v1.01

    def test_hsv_toggle_awaits_both_refreshes_without_cell_edit(self):  # v1.04
        import asyncio  # v1.04
        from contextlib import nullcontext  # v1.04
        e=self.editor();e.root=nullcontext();order=[];before=deepcopy(e.pattern.steps)  # v1.04
        e.on_change=lambda p:order.append(('store',p.hsv))  # v1.04
        async def result():order.append(('result',e.pattern.hsv))  # v1.04
        async def timeline():order.append(('timeline',e.pattern.hsv))  # v1.04
        e.result.refresh=result;e.timeline.refresh=timeline  # v1.04
        for value,expected in [('Ein',True),('Aus',False)]:  # v1.04
            order.clear();asyncio.run(e.set_hsv_mode(SimpleNamespace(value=value)))  # v1.04
            self.assertEqual(order,[('store',expected),('result',expected),('timeline',expected)])  # v1.04
            self.assertEqual(e.pattern.steps,before)  # v1.04

    def test_hsv_values_and_color_preview(self):  # v1.02
        e=self.editor();e.ensure_values();e.pattern.channel_defs=[base.Channel() for _ in range(6)];e.pattern.hsv=True;e.pattern.steps[0].values[:3]=['0','x','x']  # v1.02
        self.assertEqual(e.hsv_values(1,0),(0,255,255))  # v1.02
        html=e.pattern_visual_html(0,0);self.assertIn('rgb(255,0,0)',html);self.assertIn('H 0 · S 255 · V 255',html)  # v1.02
        e.pattern.steps[0].values[:3]=['0','','x'];self.assertIn('rgb(255,255,255)',e.pattern_visual_html(0,0))  # v1.02
        e.pattern.graphic=False;self.assertEqual(e.pattern_visual_html(0,0),'')  # v1.02

    def test_hsv_shared_ramps_follow_value_channel_and_sequence_start(self):  # v1.03
        e=self.editor();e.pattern.hsv=True;e.pattern.fade=True;e.pattern.from_current=True  # v1.03
        e.pattern.steps[0].values[:3]=['0','15','0'];e.pattern.steps[1].values[:3]=['0','15','15']  # v1.03
        html=e.hsv_visual_html(0,1)  # v1.03
        self.assertIn('rgb-shared-visual',html);self.assertIn('linear-gradient',html)  # v1.03
        self.assertIn('polygon(0 100.00%,100% 0.00%',html)  # v1.03
        self.assertEqual(e.hsv_visual_html(1,1),'');self.assertEqual(e.hsv_visual_html(2,1),'')  # v1.03
        self.assertIn('x-possible',e.hsv_visual_html(0,0))  # v1.03
        e.pattern.fade=False;html=e.hsv_visual_html(0,1);self.assertNotIn('linear-gradient',html);self.assertNotIn('x-possible',html)  # v1.03
        self.assertIn('polygon(0 0.00%,100% 0.00%',html)  # v1.03

    def test_hsv_groups_respect_start_and_keep_values(self):  # v1.02
        e=self.editor();e.pattern.hsv=True;e.pattern.start=StartChannel.GRUEN;before=deepcopy(e.pattern)  # v1.02
        self.assertIsNone(e.hsv_values(0,0));self.assertIsNotNone(e.hsv_values(3,0))  # v1.02
        e.hsv_visual_html(3,0);self.assertEqual(e.pattern,before)  # v1.02

    def test_color_texts_are_translated(self):  # v1.00
        from _web.web_i18n import use_language,tr  # v1.00
        rows={r[0]:r for r in csv.reader((Path(__file__).parent/'csv/Web_Languages.csv').open(encoding='utf-8-sig'),delimiter=';') if r}  # v1.00
        for lang in range(7):  # v1.00
            with use_language(lang):  # v1.00
                for key in ['LED-Farbe wählen','RGB-Farbe für Schritt {step}','Bitte eine gültige RGB-Farbe wählen.','Die Farbauswahl benötigt vollständige RGB-Kanäle ohne HSV-Modus.']:  # v1.00
                    self.assertTrue(rows[key][lang]);self.assertEqual(tr(key,step=2),rows[key][lang].format(step=2))  # v1.00

class WorkbookColorTests(unittest.TestCase):  # v1.00
    setUpClass=classmethod(base.WorkbookTests.setUpClass.__func__)  # v1.00
    tearDownClass=classmethod(base.WorkbookTests.tearDownClass.__func__)  # v1.00
    def test_color_matches_original_and_survives_pattern_file(self):  # v1.00
        from _web.timeline_bridge import read_pattern,write_pattern  # v1.00
        base.WorkbookTests.setUp(self);self.ws=self.page.first_sheet()  # v1.00
        p=read_pattern(self.page,self.ws);p.channels=3;p.bits=4;p.start=StartChannel.ROT;p.rgb_together=True  # v1.00
        before=read_pattern(self.page,self.ws);write_pattern(self.page,self.ws,p,before)  # v1.00
        e=CellTests().editor();e.pattern=read_pattern(self.page,self.ws);before=deepcopy(e.pattern)  # v1.00
        e.apply_rgb_color(0,1,'#ffffff');write_pattern(self.page,self.ws,e.pattern,before)  # v1.00
        actual=[str(self.ws.Cells(50+i,6).Value) for i in range(3)]  # v1.00
        self.assertEqual(actual,['15']*3)  # v1.00
        with self.page.activated():self.page.set_step_color(self.ws,51,7,'#ffffff')  # v1.00
        self.assertEqual([str(self.ws.Cells(50+i,7).Value) for i in range(3)],actual)  # v1.00
        path,name=self.page.save_for_download(self.ws)  # v1.00
        text=Path(path).read_bytes().decode(self.page.file_encoding(path))  # v1.00
        text=text.replace('SheetName¯'+self.ws.Name,'SheetName¯RGBRoundtrip',1)  # v1.00
        copy=Path(self.folder.name)/'rgb-roundtrip.MLL_pcf';copy.write_bytes(text.encode('utf-8'))  # v1.00
        self.page.load_upload(str(copy))  # v1.00
        loaded=self.page.find_sheet('RGBRoundtrip')  # v1.00
        self.assertIsNotNone(loaded,(text[:200],self.ws.Name,[s.Name for s in self.page.workbook.sheets]))  # v1.00
        self.assertEqual(read_pattern(self.page,loaded).steps[0].values[:3],['15']*3)  # v1.00
        self.assertIn('Pattern',str(loaded.Cells(20,5).Value))  # v1.00
