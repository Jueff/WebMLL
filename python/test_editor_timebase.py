# Datei-Version: 1.00 (2026-12-26) - test_editor_timebase.py
# Name: test_editor_timebase.py
# Path: test_editor_timebase.py
# Version: 1.00
# Last Update: 2026-12-26
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-26 Zeitbasis, Originalausdrücke und lange TLE-/PCF-Übergaben gegenprüfen.
import os  # v1.00
os.environ['MLL_HEADLESS']='1'  # v1.00
import unittest  # v1.00
from copy import deepcopy  # v1.00
from decimal import Decimal  # v1.00
from pattern_timebase import timer_factor,time_value,encoded_times  # v1.00
from multiplexer_core import encode_pattern,parse_pattern,patterns_from_pcf,ValidationError  # v1.00
from _web.timeline_editor import TimelineEditor,Pattern,Step  # v1.00

class TimebaseTests(unittest.TestCase):  # v1.00
    def test_numeric_and_symbolic_slow_modes(self):  # v1.00
        for mode in ('PF_SLOW','PM_NORMAL+PF_SLOW','64','0x40','0|64'):  # v1.00
            with self.subTest(mode=mode):  # v1.00
                p=encode_pattern([[0,0,0],[255,0,0]],[100],mode=mode)  # v1.00
                self.assertEqual(p.effective_times(),[1600,1600])  # v1.00
                self.assertEqual(timer_factor(mode),16)  # v1.00

    def test_divided_times_keep_fraction_until_scaling(self):  # v1.00
        code=encode_pattern([[0,0,0],[255,0,0]],[100],mode='PF_SLOW').code  # v1.00
        for value,expected in [('1000 ms/16',1000),('1001/16',1001),('1 Min/16',60000),('1 Sec/16 + 500 ms/16',1500)]:  # v1.00
            with self.subTest(value=value):  # v1.00
                p=parse_pattern(code.replace('100 ms',value))  # v1.00
                self.assertEqual(p.effective_times(),[expected,expected])  # v1.00
        self.assertEqual(time_value('1000 ms/16'),Decimal('62.5'))  # v1.00

    def test_invalid_expressions_are_rejected(self):  # v1.00
        for value in ('1/0','-1','1 ms;print(1)','__import__("os")','1/16/16','1 ms +','999999999 ms'):  # v1.00
            with self.subTest(value=value),self.assertRaises(ValueError):time_value(value)  # v1.00

    def test_standalone_timeline_compiler_encodes_long_steps(self):  # v1.00
        e=TimelineEditor.__new__(TimelineEditor)  # v1.00
        e.result_provider=None  # v1.00
        for duration in (1000,65535,65536,70000,1048560):  # v1.00
            e.pattern=Pattern(channels=3,bits=8,steps=[Step(duration=str(duration),values=['255','0','0']),Step(values=['0','255','0'])])  # v1.00
            original=deepcopy(e.pattern)  # v1.00
            p=parse_pattern(e.result_text())  # v1.00
            self.assertEqual(p.effective_times(),[duration,duration])  # v1.00
            self.assertEqual(timer_factor(p.args[7]),16 if duration>65535 else 1)  # v1.00
            self.assertEqual(e.pattern,original)  # v1.00

    def test_pcf_import_uses_physical_times(self):  # v1.00
        for duration,mode,expected in [('70 Sec','PM_NORMAL',70000),('1001 ms','PM_NORMAL+PF_SLOW',1001)]:  # v1.00
            text='\n'.join(['SheetName¯Zeitprobe','Anzahl der Ausgabe Kanäle: ¯3','Bits pro Wert: ¯8','Mode: ¯'+mode,'Dauer¯'+duration,'LED_Tab¯R¯255¯0','LED_Tab¯G¯0¯255','LED_Tab¯B¯0¯0'])  # v1.00
            patterns,errors=patterns_from_pcf(text.encode('utf-8'))  # v1.00
            self.assertEqual(errors,[])  # v1.00
            self.assertEqual(patterns[0].effective_times(),[expected,expected])  # v1.00

    def test_short_time_and_original_code_remain_unchanged(self):  # v1.00
        code=encode_pattern([[255,0,0],[0,255,0]],[500]).code  # v1.00
        p=parse_pattern(code)  # v1.00
        self.assertEqual(p.code,code)  # v1.00
        self.assertEqual(p.effective_times(),[500,500])  # v1.00
        mode,args=encoded_times([1000],'PM_NORMAL')  # v1.00
        self.assertEqual((mode,args),('PM_NORMAL',['1000']))  # v1.00

if __name__=='__main__':unittest.main()  # v1.00
