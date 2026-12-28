# Datei-Version: 1.09 (2026-12-28) - test_timeline_cells.py
# Name: test_timeline_cells.py
# Path: test_timeline_cells.py
# Version: 1.09
# Last Update: 2026-12-28
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.09  2026-12-28  Texte aus csv/Languages.csv (Version 6.93: Web_Languages.csv ist dort enthalten). Zeilen mit '# v1.09'
#   1.08 2026-12-22 Vorschau-Transparenz mit unveränderten RGB-Werten und hellen Vorgaben prüfen.
#   1.07 2026-12-14 Harold Linke: MLL_HEADLESS=1 vor allen Importen (die Zelltests laden ExcelAPI.XLA_Application vor webmobaledlib, ohne HEADLESS fehlte CWorkbook.ActiveSheet in WorkbookColorTests); unittest.main() am Ende (Issue 168)
#   1.06 2026-12-11 moosbewohner: Physische Kanalgruppen, gemischte Ansichten und unveränderte Daten prüfen.
#   1.05 2026-12-10 moosbewohner: Gruppenfarbe über LED-Nummer als eine Änderung prüfen. Separate RGB-Kanäle, Startfarben und Ansichtswechsel prüfen. RGB-Grafikgruppen, Startfarben und unveränderte Kanalwerte prüfen. HSV-Umschaltung mit Goto-Punkten und 15 Kanälen. RGB-Nummerierung bei allen Startkanälen und unvollständigen LEDs. Farbvorlagen speichern die Bezeichnung und behalten RGB-Werte; sieben Sprachen.
#   1.04 2026-12-06 moosbewohner: Sofortige RGB/HSV-Umschaltung und Aktualisierungsreihenfolge prüfen.
#   1.03 2026-12-06 moosbewohner: HSV-Gruppengrafik, Rampen und Startdreieck prüfen.
#   1.02 2026-12-06 moosbewohner: HSV-Werte, Gruppen und Vorschau prüfen.
#   1.01 2026-12-06 moosbewohner: Fokusverlust darf Menü und Eingaben nicht löschen.
#   1.00 2026-12-06 moosbewohner: RGB-Zellwerte, Bitstufen, Undo, Einfügen und Originalberechnung prüfen.
import os  # v1.07
os.environ['MLL_HEADLESS']='1'  # v1.07: vor allen Importen wie in webmobaledlib; die Zelltests laden ExcelAPI.XLA_Application zuerst (Issue 168)
import unittest,csv  # v1.00
from pathlib import Path  # v1.00
from types import SimpleNamespace  # v1.00
from unittest.mock import Mock  # v1.00
from copy import deepcopy  # v1.00
import copy  # v1.08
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

    def test_preview_opacity_keeps_rgb_components_and_light_defaults(self):  # v1.08
        e = self.editor()  # v1.08
        before = copy.deepcopy(e.pattern)  # v1.08
        for alpha in (.504, .378, .23):  # v1.08
            self.assertEqual(e.rgba('#ffe100', alpha), f'rgba(255,225,0,var(--tl-alpha-{round(alpha * 1000)},{alpha:.3f}))')  # v1.08
        self.assertEqual(e.pattern, before)  # v1.08

    def test_color_presets_persist_designation_without_changing_values(self):  # v1.05
        import asyncio  # v1.05
        from contextlib import nullcontext  # v1.05
        from unittest.mock import AsyncMock  # v1.05
        from _web.timeline_editor import CHANNEL_COLOR_PRESETS  # v1.05
        e=self.editor();e.ensure_values();e.root=nullcontext();e.timeline.refresh=AsyncMock();e.history_controls.refresh=AsyncMock();before=deepcopy(e.pattern.steps)  # v1.05
        for index,(caption,color) in enumerate(CHANNEL_COLOR_PRESETS):  # v1.05
            asyncio.run(e.set_channel_color(index,color));channel=e.pattern.channel_defs[index]  # v1.05
            self.assertEqual(channel.background,color);self.assertEqual(channel.raw_led_attr,e.led_attr_text(channel))  # v1.05
            self.assertIn('i'+str(e.rgb_hex_to_excel_int(color)),channel.raw_led_attr)  # v1.05
        self.assertEqual(e.pattern.steps,before);self.assertEqual(e.on_change.call_count,4)  # v1.05
        self.assertEqual(e.pattern.channel_defs[1].foreground,'#000000');self.assertEqual(e.pattern.channel_defs[3].foreground,'#000000')  # v1.05
        asyncio.run(e.remove_channel_color(3));self.assertEqual(e.pattern.channel_defs[3].background,'#FFFFFF')  # v1.05
        self.assertFalse(e.pattern.channel_defs[3].bold)  # v1.05

    def test_preset_labels_in_all_seven_languages(self):  # v1.05
        from _web.timeline_editor import CHANNEL_COLOR_PRESETS  # v1.05
        from _web.web_i18n import use_language,tr  # v1.05
        # rows={r[0]:r for r in csv.reader((Path(__file__).parent/'csv/Web_Languages.csv').open(encoding='utf-8-sig'),delimiter=';') if r}  # v1.05  # v1.09 (entfallen)
        from _web.web_i18n import catalog_rows  # v1.09
        rows={r[0]:r for r in catalog_rows()}  # v1.09
        for lang in range(7):  # v1.05
            with use_language(lang):  # v1.05
                for caption,color in CHANNEL_COLOR_PRESETS:self.assertEqual(tr(caption),rows[caption][lang])  # v1.05

#     def test_channel_number_groups_keep_three_rows_for_every_start(self):  # v1.05  # v1.06 (entfallen)
    def test_channel_number_groups_follow_physical_start(self):  # v1.06
        e=self.editor()  # v1.05
        for start in StartChannel:  # v1.05
            e.pattern.start=start  # v1.05
#             for count in (3,4,5,6,7):  # v1.05  # v1.06 (entfallen)
            for count in (1,2,3,4,5,6,7):  # v1.06
                e.pattern.channels=count  # v1.05
                for ch in range(count):  # v1.05
                    led,first,end,letters=e.channel_number_group(ch)  # v1.05
#                     self.assertEqual(led,ch//3+1)  # v1.05  # v1.06 (entfallen)
#                     self.assertEqual(first,(ch//3)*3);self.assertEqual(end,min(first+3,count))  # v1.05  # v1.06 (entfallen)
#                     self.assertTrue(first<=ch<end<=count)  # v1.05  # v1.06 (entfallen)
                    physical=(int(start)+ch)//3  # v1.06
                    self.assertEqual(led,physical+1)  # v1.06
                    self.assertEqual(first,max(0,physical*3-int(start)))  # v1.06
                    self.assertEqual(end,min(count,(physical+1)*3-int(start)))  # v1.06
                    self.assertEqual(letters[ch-first],('R','G','B')[(int(start)+ch)%3])  # v1.05
        e.pattern.hsv=True;self.assertIsNone(e.channel_number_group(0))  # v1.05
#         e.pattern.hsv=False;e.pattern.channels=2;self.assertIsNone(e.channel_number_group(0))  # v1.05  # v1.06 (entfallen)

#     def test_rgb_graphics_stay_in_displayed_led_groups(self):  # v1.05  # v1.06 (entfallen)
    def test_rgb_graphics_follow_physical_groups(self):  # v1.06
        e=self.editor();e.pattern.rgb_together=True;e.pattern.graphic=True;e.ensure_values()  # v1.05
        for start in StartChannel:  # v1.05
            e.pattern.start=start;e.pattern.steps[0].values=['0']*6  # v1.05
#             red=next(ch for ch in range(3) if (int(start)+ch)%3==0)  # v1.05  # v1.06 (entfallen)
#             e.pattern.steps[0].values[red]='15';before=deepcopy(e.pattern)  # v1.05  # v1.06 (entfallen)
#             for ch in range(6):self.assertEqual(e.rgb_visual_group(ch),tuple(range((ch//3)*3,(ch//3)*3+3)))  # v1.05  # v1.06 (entfallen)
#             self.assertEqual(e.rgb_visual_at((0,1,2),0),(255,0,0))  # v1.05  # v1.06 (entfallen)
#             self.assertIn('rgb(255,0,0)',e.pattern_visual_html(0,0))  # v1.05  # v1.06 (entfallen)
#             for ch in (1,2,4,5):self.assertEqual(e.pattern_visual_html(ch,0),'')  # v1.05  # v1.06 (entfallen)
            first=(3-int(start))%3  # v1.06
            e.pattern.steps[0].values[first]='15';before=deepcopy(e.pattern)  # v1.06
            for ch in range(first):self.assertIsNone(e.rgb_visual_group(ch))  # v1.06
            self.assertEqual(e.rgb_visual_group(first),(first,first+1,first+2))  # v1.06
            self.assertEqual(e.rgb_visual_at((first,first+1,first+2),0),(255,0,0))  # v1.06
            self.assertIn('rgb(255,0,0)',e.pattern_visual_html(first,0))  # v1.06
            for ch in (first+1,first+2):self.assertEqual(e.pattern_visual_html(ch,0),'')  # v1.06
            self.assertEqual(e.pattern,before)  # v1.05
#         e.pattern.channels=5;self.assertIsNone(e.rgb_visual_group(3))  # v1.05  # v1.06 (entfallen)

    def test_separate_rgb_graphics_use_each_channel_and_start_color(self):  # v1.05
        from _web.timeline_editor import CHANNEL_COLOR_PRESETS  # v1.05
        e=self.editor();e.ensure_values();e.pattern.rgb_together=False;e.pattern.fade=True  # v1.05
        for start in StartChannel:  # v1.05
            e.pattern.start=start;before=deepcopy(e.pattern)  # v1.05
            for ch in range(6):  # v1.05
                html=e.pattern_visual_html(ch,0)  # v1.05
                self.assertIn('pattern-visual',html);self.assertNotIn('rgb-shared-visual',html)  # v1.05
                color=CHANNEL_COLOR_PRESETS[(int(start)+ch)%3][1]  # v1.05
                rgb=tuple(int(color[i:i+2],16) for i in (1,3,5))  # v1.05
                self.assertIn('rgba('+','.join(str(v) for v in rgb),html)  # v1.05
            self.assertEqual(e.pattern,before)  # v1.05
        e.pattern.channel_defs[1].background='#123456'  # v1.05
        self.assertIn('rgba(18,52,86',e.pattern_visual_html(1,0))  # v1.05

    def test_rgb_display_switch_stores_before_rebuilding(self):  # v1.05
        import asyncio  # v1.05
        from contextlib import nullcontext  # v1.05
        e=self.editor();e.root=nullcontext();order=[];before=deepcopy(e.pattern.steps)  # v1.05
        e.on_change=lambda p:order.append(('store',p.rgb_together))  # v1.05
        async def refreshed():order.append(('timeline',e.pattern.rgb_together))  # v1.05
        e.timeline.refresh=refreshed  # v1.05
        for value,expected in [('gemeinsam',True),('separat',False)]:  # v1.05
            order.clear();asyncio.run(e.set_rgb_display(SimpleNamespace(value=value)))  # v1.05
            self.assertEqual(order,[('store',expected),('timeline',expected)])  # v1.05
            self.assertEqual(e.pattern.steps,before)  # v1.05

    def test_led_number_color_menu_changes_only_its_group_once(self):  # v1.05
        import asyncio  # v1.05
        from contextlib import nullcontext  # v1.05
        from unittest.mock import AsyncMock  # v1.05
        e=self.editor();e.ensure_values();e.root=nullcontext();e.timeline.refresh=AsyncMock();e.history_controls.refresh=AsyncMock()  # v1.05
        before=deepcopy(e.pattern);asyncio.run(e.set_channel_color(4,'#FFE100',led_group=True))  # v1.05
        self.assertEqual([c.background for c in e.pattern.channel_defs],['#FFFFFF']*3+['#FFE100']*3)  # v1.05
        self.assertEqual(e.pattern.steps,before.steps);self.assertEqual(len(e.editor_history.undo_stack),1)  # v1.05
        self.assertEqual(e.on_change.call_count,1)  # v1.05
        asyncio.run(e.set_channel_color(4,'#FFFFFF',led_group=True))  # v1.05
        self.assertTrue(all(c.background=='#FFFFFF' for c in e.pattern.channel_defs))  # v1.05
        e.pattern.channels=5;asyncio.run(e.set_channel_color(3,'#000000',led_group=True))  # v1.05
        self.assertEqual([e.pattern.channel_defs[i].foreground for i in (3,4)],['#FFFFFF']*2)  # v1.05

    def test_first_partial_led_menu_does_not_color_next_led(self):  # v1.06
        import asyncio  # v1.06
        for start,count in [(StartChannel.GRUEN,2),(StartChannel.BLAU,1)]:  # v1.06
            from contextlib import nullcontext  # v1.06
            from unittest.mock import AsyncMock  # v1.06
            e=self.editor();e.ensure_values();e.pattern.start=start;e.root=nullcontext();e.timeline.refresh=AsyncMock();e.history_controls.refresh=AsyncMock();before=deepcopy(e.pattern)  # v1.06
            asyncio.run(e.set_channel_color(0,'#000000',led_group=True))  # v1.06
            self.assertEqual([c.background for c in e.pattern.channel_defs[:count]],['#000000']*count)  # v1.06
            self.assertEqual(e.pattern.channel_defs[count:],before.channel_defs[count:])  # v1.06
            self.assertEqual(e.pattern.steps,before.steps)  # v1.06

    def test_mixed_rgb_view_changes_only_selected_led(self):  # v1.06
        import asyncio  # v1.06
        from contextlib import nullcontext  # v1.06
        from unittest.mock import AsyncMock  # v1.06
        e=self.editor();e.ensure_values();e.pattern.rgb_together=False;e.pattern.rgb_shared_leds=[2]  # v1.06
        for ch in range(3):self.assertIsNone(e.shared_rgb_group(ch))  # v1.06
        for ch in range(3,6):self.assertEqual(e.shared_rgb_group(ch),(3,4,5))  # v1.06
        before=deepcopy(e.pattern.steps);e.root=nullcontext();e.timeline.refresh=AsyncMock()  # v1.06
        asyncio.run(e.set_led_rgb_display(1,True));self.assertEqual(e.pattern.rgb_shared_leds,[1,2])  # v1.06
        asyncio.run(e.set_led_rgb_display(2,False));self.assertEqual(e.pattern.rgb_shared_leds,[1])  # v1.06
        self.assertEqual(e.pattern.steps,before);self.assertFalse(e.pattern.rgb_together)  # v1.06
        e.pattern.start=StartChannel.GRUEN;self.assertIsNone(e.shared_rgb_group(0))  # v1.06
        e.pattern.rgb_shared_leds=[2];self.assertEqual(e.shared_rgb_group(2),(2,3,4))  # v1.06
        e.pattern.hsv=True;self.assertIsNone(e.shared_rgb_group(2))  # v1.06

    def test_common_rgb_view_allows_separate_led_and_reenable(self):  # v1.06
        import asyncio  # v1.06
        from contextlib import nullcontext  # v1.06
        from unittest.mock import AsyncMock  # v1.06
        e=self.editor();e.ensure_values();e.pattern.rgb_together=True;e.root=nullcontext();e.timeline.refresh=AsyncMock()  # v1.06
        before=deepcopy(e.pattern.steps)  # v1.06
        asyncio.run(e.set_led_rgb_display(2,False))  # v1.06
        self.assertEqual(e.pattern.rgb_separate_leds,[2]);self.assertEqual(e.shared_rgb_group(0),(0,1,2));self.assertIsNone(e.shared_rgb_group(3))  # v1.06
        self.assertTrue(e.pattern.rgb_together);self.assertEqual(e.pattern.steps,before)  # v1.06
        asyncio.run(e.set_led_rgb_display(2,True))  # v1.06
        self.assertEqual(e.pattern.rgb_separate_leds,[]);self.assertEqual(e.shared_rgb_group(3),(3,4,5))  # v1.06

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

#     def test_color_respects_displayed_groups_and_hsv(self):  # v1.05  # v1.06 (entfallen)
#         e=self.editor();e.pattern.start=StartChannel.GRUEN  # v1.05  # v1.06 (entfallen)
#         self.assertTrue(e.apply_rgb_color(0,0,'#ffffff'));self.assertEqual(e.pattern.steps[0].values[:3],['15']*3)  # v1.05  # v1.06 (entfallen)
#         self.assertTrue(e.apply_rgb_color(0,3,'#ffffff'));self.assertEqual(e.pattern.steps[0].values[3:6],['15']*3)  # v1.05  # v1.06 (entfallen)
#         e.pattern.channels=5;before=deepcopy(e.pattern.steps)  # v1.05  # v1.06 (entfallen)
    def test_color_respects_physical_groups_and_hsv(self):  # v1.06
        e=self.editor();e.pattern.start=StartChannel.GRUEN;before=deepcopy(e.pattern.steps)  # v1.06
        self.assertFalse(e.apply_rgb_color(0,0,'#ffffff'));self.assertEqual(e.pattern.steps,before)  # v1.06
        self.assertTrue(e.apply_rgb_color(0,2,'#ffffff'));self.assertEqual(e.pattern.steps[0].values[2:5],['15']*3)  # v1.06
        self.assertEqual(e.pattern.steps[0].values[:2],before[0].values[:2])  # v1.06
        e.pattern.channels=4;before=deepcopy(e.pattern.steps)  # v1.06
        self.assertFalse(e.apply_rgb_color(0,3,'#ff0000'));self.assertEqual(e.pattern.steps,before)  # v1.05
        e.pattern.channels=6;e.pattern.hsv=True  # v1.05
        self.assertFalse(e.apply_rgb_color(0,3,'#ff0000'));self.assertEqual(e.pattern.steps,before)  # v1.05
        with self.assertRaises(ValueError):e.apply_rgb_color(0,3,'invalid')  # v1.05

    def test_picked_rgb_color_matches_start_channel_and_preview(self):  # v1.05
        for start in StartChannel:  # v1.05
            for bits in (1,4,8):  # v1.05
                for together in (False,True):  # v1.05
                    e=self.editor();e.pattern.start=start;e.pattern.bits=bits;e.pattern.rgb_together=together  # v1.05
#                     before=deepcopy(e.pattern.steps);self.assertTrue(e.apply_rgb_color(0,4,'#ff8040'))  # v1.05  # v1.06 (entfallen)
                    first=(3-int(start))%3;group=tuple(range(first,first+3))  # v1.06
                    before=deepcopy(e.pattern.steps);self.assertTrue(e.apply_rgb_color(0,first,'#ff8040'))  # v1.06
                    expected=[round(v*((1<<bits)-1)/255) for v in (255,128,64)]  # v1.05
#                     for ch in range(3,6):self.assertEqual(e.pattern_cell_value(e.pattern.steps[0].values[ch]),expected[(int(start)+ch)%3])  # v1.05  # v1.06 (entfallen)
#                     self.assertEqual(e.pattern.steps[0].values[:3],before[0].values[:3])  # v1.05  # v1.06 (entfallen)
                    for ch in group:self.assertEqual(e.pattern_cell_value(e.pattern.steps[0].values[ch]),expected[(int(start)+ch)%3])  # v1.06
                    for ch in set(range(6))-set(group):self.assertEqual(e.pattern.steps[0].values[ch],before[0].values[ch])  # v1.06
                    self.assertEqual(e.pattern.steps[1],before[1])  # v1.05
#                     preview=e.rgb_visual_at((3,4,5),0)  # v1.05  # v1.06 (entfallen)
#                     self.assertEqual(preview,tuple(round(v*255/((1<<bits)-1)) for v in expected))  # v1.05  # v1.06 (entfallen)
                    self.assertEqual(e.rgb_visual_at(group,0),tuple(round(v*255/((1<<bits)-1)) for v in expected))  # v1.06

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

    def test_goto_numbering_preserves_refresh_and_hsv_switch(self):  # v1.05
        import asyncio  # v1.05
        from contextlib import nullcontext  # v1.05
        e=self.editor();e.root=nullcontext();e.pattern.goto_mode=base.GotoActivation.BUTTONS  # v1.05
        e.pattern.steps=[Step(goto='SP',values=['8']*6),Step(goto='E',values=['0']*6),Step(goto='SP',values=['4']*6)]  # v1.05
        e.pattern.channels=15;e.ensure_values();before=deepcopy(e.pattern.steps)  # v1.05
        refresh=e.result  # v1.05
        for i in range(len(e.pattern.steps)):e.goto_visual_html(i)  # v1.05
        self.assertIs(e.result,refresh)  # v1.05
        self.assertEqual(e.sequence_numbers(),{0:'Grundzustand',2:'1'})  # v1.05
        self.assertEqual(e.target_numbers(),{0:1,2:2})  # v1.05
        async def refreshed():pass  # v1.05
        e.result.refresh=refreshed;e.timeline.refresh=refreshed  # v1.05
        for value,expected in [('Ein',True),('Aus',False)]:  # v1.05
            asyncio.run(e.set_hsv_mode(SimpleNamespace(value=value)))  # v1.05
            self.assertEqual(e.pattern.hsv,expected)  # v1.05
            self.assertEqual(e.pattern.steps,before)  # v1.05
            self.assertEqual(e.channel_number_group(0) is None,expected)  # v1.05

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
        # rows={r[0]:r for r in csv.reader((Path(__file__).parent/'csv/Web_Languages.csv').open(encoding='utf-8-sig'),delimiter=';') if r}  # v1.00  # v1.09 (entfallen)
        from _web.web_i18n import catalog_rows  # v1.09
        rows={r[0]:r for r in catalog_rows()}  # v1.09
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


if __name__=='__main__':  # v1.07
    unittest.main()  # v1.07
