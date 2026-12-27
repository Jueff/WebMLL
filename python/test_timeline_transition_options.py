# Datei-Version: 1.00 (2026-12-26) - test_timeline_transition_options.py
# Name: test_timeline_transition_options.py
# Path: test_timeline_transition_options.py
# Version: 1.00
# Last Update: 2026-12-26
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-26 Klickbare graue Unteroptionen, automatischen Übergang und erzeugte Pattern-Flags prüfen.
import asyncio  # v1.00
import unittest  # v1.00
from copy import deepcopy  # v1.00
from nicegui import ui,Client,background_tasks  # v1.00
from _web.timeline_editor import TimelineEditor,Pattern,Step  # v1.00
from _web.web_i18n import use_language  # v1.00

async def drain():  # v1.00
    for _ in range(12):  # v1.00
        tasks=[t for t in background_tasks.running_tasks if not t.done() and t.get_name().startswith('refresh ')]  # v1.00
        if not tasks:return  # v1.00
        await asyncio.gather(*tasks)  # v1.00
    raise AssertionError('UI-Aktualisierung nicht abgeschlossen')  # v1.00

class TransitionOptionsTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    async def asyncSetUp(self):  # v1.00
        self.client=Client(ui.page('/transition-options-test'))  # v1.00
        with use_language(0),self.client:  # v1.00
            self.editor=TimelineEditor(Pattern(channels=3,steps=[Step(duration='500',values=['1','0','0']),Step(duration='500',values=['0','1','0'])]))  # v1.00
        await drain()  # v1.00
        self.original_values=deepcopy([step.values for step in self.editor.pattern.steps])  # v1.00

    async def asyncTearDown(self):  # v1.00
        await drain()  # v1.00
        self.client.delete()  # v1.00

    def checkbox(self,label):  # v1.00
        return next(e for e in self.client.elements.values() if getattr(e,'text',None)==label)  # v1.00

    async def change(self,label,value):  # v1.00
        with use_language(0),self.client:self.checkbox(label).set_value(value)  # v1.00
        await drain()  # v1.00
        self.assertEqual([step.values for step in self.editor.pattern.steps],self.original_values)  # v1.00

    async def test_inactive_suboptions_are_dimmed_but_clickable(self):  # v1.00
        for label in ['Vom aktuellen Wert beginnen','Sanft beschleunigen und abbremsen']:  # v1.00
            field=self.checkbox(label)  # v1.00
            self.assertTrue(field.enabled)  # v1.00
            self.assertIn('child',field._classes)  # v1.00
            self.assertIn('dim',field._classes)  # v1.00

    async def test_from_current_enables_fade_and_xpattern(self):  # v1.00
        await self.change('Vom aktuellen Wert beginnen',True)  # v1.00
        self.assertTrue(self.editor.pattern.fade)  # v1.00
        self.assertTrue(self.editor.pattern.from_current)  # v1.00
        self.assertTrue(self.checkbox('Weicher Übergang').value)  # v1.00
        self.assertNotIn('dim',self.checkbox('Vom aktuellen Wert beginnen')._classes)  # v1.00
        self.assertTrue(self.editor.result_text().startswith('XPatternT'))  # v1.00

    async def test_ease_enables_fade_and_flag(self):  # v1.00
        await self.change('Sanft beschleunigen und abbremsen',True)  # v1.00
        self.assertTrue(self.editor.pattern.fade)  # v1.00
        self.assertTrue(self.editor.pattern.ease)  # v1.00
        self.assertIn('PF_EASEINOUT',self.editor.result_text())  # v1.00
        self.assertTrue(self.editor.result_text().startswith('APatternT'))  # v1.00

    async def test_disabling_fade_resets_both_suboptions(self):  # v1.00
        await self.change('Vom aktuellen Wert beginnen',True)  # v1.00
        await self.change('Sanft beschleunigen und abbremsen',True)  # v1.00
        await self.change('Weicher Übergang',False)  # v1.00
        self.assertFalse(self.editor.pattern.fade or self.editor.pattern.from_current or self.editor.pattern.ease)  # v1.00
        self.assertTrue(self.editor.result_text().startswith('PatternT'))  # v1.00
        self.assertNotIn('PF_EASEINOUT',self.editor.result_text())  # v1.00
        self.assertIn('dim',self.checkbox('Vom aktuellen Wert beginnen')._classes)  # v1.00

    async def test_unchecking_a_suboption_keeps_fade_enabled(self):  # v1.00
        await self.change('Vom aktuellen Wert beginnen',True)  # v1.00
        await self.change('Vom aktuellen Wert beginnen',False)  # v1.00
        self.assertTrue(self.editor.pattern.fade)  # v1.00
        self.assertFalse(self.editor.pattern.from_current)  # v1.00
        self.assertTrue(self.editor.result_text().startswith('APatternT'))  # v1.00

