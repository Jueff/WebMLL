# Datei-Version: 1.00 (2026-12-29) - test_timeline_duration_placeholders.py
# Name: test_timeline_duration_placeholders.py
# Path: test_timeline_duration_placeholders.py
# Version: 1.00
# Last Update: 2026-12-29
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-29 Folgezeiten mit ursprünglicher Einheit, gemischten Rhythmen und unveränderten Daten prüfen.
import unittest  # v1.00
from copy import deepcopy  # v1.00
from nicegui import ui,Client  # v1.00
from _web.timeline_editor import TimelineEditor,Pattern,Step  # v1.00
from test_editor_waiting import drain  # v1.00

class DurationPlaceholderTests(unittest.TestCase):  # v1.00
    def editor(self,times,used=None):  # v1.00
        editor=TimelineEditor.__new__(TimelineEditor)  # v1.00
        editor.pattern=Pattern(channels=1,steps=[Step(duration=t,values=['x' if used is None or i<used else '']) for i,t in enumerate(times)])  # v1.00
        return editor  # v1.00
    def test_seconds_are_not_shown_as_bare_milliseconds(self):  # v1.00
        editor=self.editor(['100 Sec','',''])  # v1.00
        self.assertEqual(editor.inherited_duration_labels(),['','100 Sec','100 Sec'])  # v1.00
        self.assertEqual(editor.effective_durations(),[100000,100000,100000])  # v1.00
    def test_mixed_rhythm_preserves_each_source_unit(self):  # v1.00
        editor=self.editor(['2 s','500 ms','','',''])  # v1.00
        self.assertEqual(editor.inherited_duration_labels(),['','','2 Sec','500 ms','2 Sec'])  # v1.00
        self.assertEqual(editor.effective_durations(),[2000,500,2000,500,2000])  # v1.00
    def test_numeric_minutes_and_decimal_seconds(self):  # v1.00
        for raw,label in [('500','500 ms'),('2 minuten','2 Min'),('1,5 s','1,5 Sec')]:  # v1.00
            with self.subTest(raw=raw):  # v1.00
                self.assertEqual(self.editor([raw,'']).inherited_duration_labels(),['',label])  # v1.00
    def test_unused_columns_and_invalid_rhythms_stay_empty(self):  # v1.00
        self.assertEqual(self.editor(['100 Sec','',''],used=2).inherited_duration_labels(),['','100 Sec',''])  # v1.00
        self.assertEqual(self.editor(['100 Sec','','500 ms','']).inherited_duration_labels(),['','','',''])  # v1.00
    def test_labels_do_not_change_stored_values_or_times(self):  # v1.00
        editor=self.editor(['100 Sec','',''])  # v1.00
        before=deepcopy(editor.pattern)  # v1.00
        times=editor.effective_durations()  # v1.00
        editor.inherited_duration_labels()  # v1.00
        self.assertEqual(editor.pattern,before)  # v1.00
        self.assertEqual(editor.effective_durations(),times)  # v1.00

class DurationPlaceholderUiTests(unittest.IsolatedAsyncioTestCase):  # v1.00
    async def test_real_following_input_has_unit_and_empty_value(self):  # v1.00
        client=Client(ui.page('/duration-placeholder-test'))  # v1.00
        try:  # v1.00
            with client:  # v1.00
                editor=TimelineEditor(Pattern(channels=1,steps=[Step(duration='100 Sec',values=['x']),Step(values=['x'])]))  # v1.00
            await drain()  # v1.00
            field=next(e for e in client.elements.values() if e._props.get('data-mll-cell')=='0:1')  # v1.00
            self.assertEqual(field._props.get('placeholder'),'100 Sec')  # v1.00
            self.assertEqual(field.value,'')  # v1.00
            self.assertEqual(editor.pattern.steps[1].duration,'')  # v1.00
        finally:client.delete()  # v1.00

if __name__=='__main__':unittest.main()  # v1.00
