# Datei-Version: 1.00 (2026-12-29) - test_timeline_time_export.py
# Name: test_timeline_time_export.py
# Path: test_timeline_time_export.py
# Version: 1.00
# Last Update: 2026-12-29
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-29 Erlaubte Zeiteinheiten durch die originale Blattberechnung und den Pattern-Parser prüfen.
import unittest  # v1.00
from copy import deepcopy  # v1.00
from _web.timeline_editor import TimelineEditor, Step, Channel, GotoActivation  # v1.00
from _web.timeline_bridge import read_pattern, write_pattern  # v1.00
from multiplexer_core import parse_pattern  # v1.00
import test_timeline_v37 as fixtures  # v1.00

class TimeExportTests(unittest.TestCase):  # v1.00
    @classmethod  # v1.00
    def setUpClass(cls):fixtures.WorkbookTests.setUpClass()  # v1.00
    @classmethod  # v1.00
    def tearDownClass(cls):fixtures.WorkbookTests.tearDownClass()  # v1.00
    def setUp(self):  # v1.00
        fixture=fixtures.WorkbookTests()  # v1.00
        fixture.setUp()  # v1.00
        self.page,self.ws=fixture.page,fixture.ws  # v1.00
    def export(self,raw,fade=False):  # v1.00
        previous=read_pattern(self.page,self.ws)  # v1.00
        pattern=deepcopy(previous)  # v1.00
        pattern.channels,pattern.bits,pattern.maximum=3,8,255  # v1.00
        pattern.goto_mode=GotoActivation.NONE  # v1.00
        pattern.fade=pattern.from_current=fade  # v1.00
        pattern.channel_defs=[Channel() for _ in range(3)]  # v1.00
        pattern.steps=[Step(duration=raw,values=['255','0','0']),Step(values=['0','255','0'])]  # v1.00
        write_pattern(self.page,self.ws,pattern,previous)  # v1.00
        code=str(self.ws.Cells(20,5).Value)  # v1.00
        self.assertNotIn('!Error:',code)  # v1.00
        self.assertEqual(pattern.steps[0].duration,raw)  # v1.00
        return parse_pattern(code),code  # v1.00
    def test_screenshot_500_seconds_generates_valid_slow_pattern(self):  # v1.00
        result,code=self.export('500 s',fade=True)  # v1.00
        self.assertTrue(code.startswith('XPatternT'),code)  # v1.00
        self.assertEqual(result.effective_times(),[500000,500000])  # v1.00
        self.assertIn('PF_SLOW',code)  # v1.00
        self.assertIn('/16',code)  # v1.00
    def test_every_accepted_unit_survives_original_calculation(self):  # v1.00
        for unit,factor in TimelineEditor.DURATION_UNITS.items():  # v1.00
            with self.subTest(unit=unit):  # v1.00
                number=100 if factor==1 else 2  # v1.00
                result,_=self.export(str(number)+unit)  # v1.00
                self.assertEqual(result.effective_times(),[number*factor,number*factor])  # v1.00
    def test_upper_limit_and_decimal_comma_keep_physical_duration(self):  # v1.00
        for raw,expected in [('17 minuten',1020000),('0,5 seconds',500),('65536 ms',65536),('60 s',60000)]:  # v1.00
            with self.subTest(raw=raw):  # v1.00
                result,_=self.export(raw)  # v1.00
                self.assertEqual(result.effective_times(),[expected,expected])  # v1.00

if __name__=='__main__':unittest.main()  # v1.00
