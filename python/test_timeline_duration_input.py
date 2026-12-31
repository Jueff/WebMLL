# Datei-Version: 1.03 (2026-12-30) - test_timeline_duration_input.py
# Name: test_timeline_duration_input.py
# Path: test_timeline_duration_input.py
# Version: 1.03
# Last Update: 2026-12-30
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.03 2026-12-30 Einheitliche Normalisierung zusätzlich zu den Zeitkorrekturen aus main prüfen.
#   1.02 2026-12-30 Issue 510: gespeichert wird eine Einheit, die auch die Tabelle versteht
#   1.01 2026-12-28 Zahl ohne Einheit gilt als ms, bisherige Schreibweisen bleiben erlaubt
#   1.00 2026-12-26 Einheitenpflicht, automatische Leerzeichen, 17-Minuten-Grenze und abgelehnte Eingaben prüfen.
import unittest  # v1.00
from unittest.mock import Mock  # v1.00
from _web.timeline_editor import TimelineEditor,Pattern,Step  # v1.00
from _web.web_i18n import use_language  # v1.00

class DurationInputTests(unittest.TestCase):  # v1.00
    def setUp(self):  # v1.00
        self.editor=TimelineEditor.__new__(TimelineEditor)  # v1.00
        self.editor.pattern=Pattern(channels=1,steps=[Step(duration='100 ms',values=['x'])])  # v1.00
        self.editor.refresh_result=Mock()  # v1.00

    def test_units_case_spaces_and_decimals(self):  # v1.00
        for raw,expected in [('100ms','100 ms'),('100Ms','100 ms'),('2sec','2 Sec'),('2 sek','2 Sec'),('2Sek','2 Sec'),('1Min','1 Min'),('1,5 min','1,5 Min'),('0 ms','0 ms'),(' 100   ms ','100 ms'),('500','500 ms'),('2 s','2 Sec'),('1s','1 Sec'),('1 Minute','1 Min'),('3Sekunden','3 Sec'),('1 msec','1 ms')]:  # v1.03
            with self.subTest(raw=raw):self.assertEqual(self.editor.normalize_duration_input(raw),(expected,None))  # v1.00

    def test_invalid_syntax_rejected(self):  # v1.01
        for raw in ['-1 ms','abc','1 hour','1e3 ms','1 ms extra','1/4 sec','nan min','1\tms']:  # v1.00
            with self.subTest(raw=raw):self.assertIsNotNone(self.editor.normalize_duration_input(raw)[1])  # v1.00

    def test_accepted_units_match_the_parser(self):  # v1.01: jede angenommene Eingabe ergibt mit parse_duration denselben Wert
        for unit,factor in self.editor.DURATION_UNITS.items():  # v1.01
            text,error=self.editor.normalize_duration_input('2'+unit)  # v1.01
            self.assertEqual((error,self.editor.parse_duration(text)),(None,2*factor),unit)  # v1.01

    def test_sheet_understands_every_accepted_unit(self):  # v1.02: Issue 510, die Tabelle rechnet mit dem gespeicherten Text denselben Wert
        from pattgen.M30_Tools import Convert_TimeStr_to_ms  # v1.02
        for unit,factor in self.editor.DURATION_UNITS.items():  # v1.02
            for spelling in {unit,unit.upper(),unit.capitalize()}:  # v1.02
                text,_=self.editor.normalize_duration_input('1,5'+spelling)  # v1.02
                self.assertEqual(Convert_TimeStr_to_ms(text),1 if factor==1 else 1.5*factor,spelling)  # v1.02

    def test_limit_is_independent_of_unit_and_checked_before_rounding(self):  # v1.00
        for raw in ['17 Min','1020 sec','1020000 ms']:  # v1.00
            self.assertIsNone(self.editor.normalize_duration_input(raw)[1])  # v1.00
        for raw in ['17.00001 Min','1020.0001 sek','1020000.1 ms','1048560 ms','999999999999999999999999 min']:  # v1.00
            with use_language(0):error=self.editor.normalize_duration_input(raw)[1]  # v1.00
            self.assertIn('17 Minuten',error)  # v1.00

    def test_invalid_changes_never_overwrite_existing_duration(self):  # v1.00
        for raw in ['-100','18 Min','unknown']:  # v1.00
            self.assertFalse(self.editor.set_duration_input(0,raw))  # v1.00
            self.assertEqual(self.editor.pattern.steps[0].duration,'100 ms')  # v1.00
        self.editor.refresh_result.assert_not_called()  # v1.00
        self.assertTrue(self.editor.set_duration_input(0,'2Sek'))  # v1.00
        self.assertEqual(self.editor.pattern.steps[0].duration,'2 Sec')  # v1.03
        self.editor.refresh_result.assert_called_once()  # v1.00

    def test_empty_following_fields_remain_available(self):  # v1.00
        self.assertEqual(self.editor.normalize_duration_input(''),('',None))  # v1.00
        self.assertTrue(self.editor.set_duration_input(0,''))  # v1.00

if __name__=='__main__':unittest.main()  # v1.00
