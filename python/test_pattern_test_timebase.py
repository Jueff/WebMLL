# Datei-Version: 1.00 (2026-12-22)
# Name: test_pattern_test_timebase.py
# Path: test_pattern_test_timebase.py
# Version: 1.00
# Last Update: 2026-12-22
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-22: Tatsächliche Timeline-Berechnung und PF_SLOW-Zeitbasis prüfen.
from copy import deepcopy  # v1.00
import unittest  # v1.00

import test_timeline_v37 as fixtures  # v1.00
from _web.timeline_bridge import read_pattern, write_pattern  # v1.00
from _web.timeline_editor import Step, GotoActivation, PlaybackMode  # v1.00
from headless.headless_pattern_test import build_test_data, PatternPlayer  # v1.00
from headless.headless_pattern_test import _timer_factor  # v1.00


class TimerFlagTests(unittest.TestCase):  # v1.00
    def test_symbolic_and_numeric_modes(self):  # v1.00
        for mode, factor in [('PM_NORMAL', 1), ('PM_PINGPONG+PF_EASEINOUT', 1), ('PF_SLOW', 16), ('PM_NORMAL|PF_SLOW', 16), ('PM_PINGPONG+PF_SLOW+PF_EASEINOUT', 16), ('0x40', 16), ('64', 16), ('0x08+0x40', 16), ('8|64', 16), ('0x20', 1), ('NOT_PF_SLOW', 1)]:  # v1.00
            with self.subTest(mode=mode):  # v1.00
                self.assertEqual(_timer_factor(mode), factor)  # v1.00


class TimelineTimebaseTests(unittest.TestCase):  # v1.00
    @classmethod  # v1.00
    def setUpClass(cls):  # v1.00
        fixtures.WorkbookTests.setUpClass()  # v1.00: eigener temporärer Datenordner

    @classmethod  # v1.00
    def tearDownClass(cls):  # v1.00
        fixtures.WorkbookTests.tearDownClass()  # v1.00

    def setUp(self):  # v1.00
        fixture = fixtures.WorkbookTests()  # v1.00
        fixture.setUp()  # v1.00
        self.page, self.ws = fixture.page, fixture.ws  # v1.00

    def calculate(self, durations, slow=False, mode='PM_NORMAL'):  # v1.00
        pattern = read_pattern(self.page, self.ws)  # v1.00
        previous = deepcopy(pattern)  # v1.00
        pattern.channels, pattern.bits = 1, 1  # v1.00
        pattern.goto_mode = GotoActivation.NONE  # v1.00
        pattern.mode, pattern.slow = PlaybackMode(mode), slow  # v1.00
        pattern.steps = [Step(duration=value, values=['1' if i % 2 == 0 else '.']) for i, value in enumerate(durations)]  # v1.00
        write_pattern(self.page, self.ws, pattern, previous)  # v1.00
        with self.page.activated():  # v1.00
            data = build_test_data(self.page, self.ws)  # v1.00
        self.assertTrue(data['ok'])  # v1.00
        return data, str(self.ws.Cells(20, 5).Value)  # v1.00

    def test_slow_flag_preserves_entered_duration(self):  # v1.00
        for slow in (False, True):  # v1.00
            with self.subTest(slow=slow):  # v1.00
                data, code = self.calculate(['1000 ms', '1000 ms'], slow)  # v1.00
                self.assertEqual('PF_SLOW' in code, slow)  # v1.00
                self.assertEqual(data['durations'], [1000, 1000])  # v1.00
                self.assertEqual(PatternPlayer(data['steps'], data['durations']).duration_ms(), 1000)  # v1.00

    def test_automatic_slow_timer_for_long_durations(self):  # v1.00
        data, code = self.calculate(['70 Sec', '120 Sec'])  # v1.00
        self.assertIn('PF_SLOW', code)  # v1.00
        self.assertEqual(data['durations'], [70000, 120000])  # v1.00

    def test_one_minute_stays_one_minute_with_either_timebase(self):  # v1.00
        for slow, expected in [(False, 60000), (True, 60000), (True, 60000), (False, 60000)]:  # v1.00
            data, code = self.calculate(['1 Min', '1 Min'], slow)  # v1.00
            self.assertEqual(data['durations'], [expected, expected])  # v1.00
            self.assertEqual(str(self.ws.Cells(28, 6).Value), '1 Min')  # v1.00
            if slow:  # v1.00
                self.assertIn('1 Min/16', code)  # v1.00



    def test_restore_timebase_before_integer_rounding(self):  # v1.00
        data, _ = self.calculate(['1001 ms', '501 ms'], True)  # v1.00
        self.assertEqual(data['durations'], [1001, 501])  # v1.00

    def test_long_times_up_to_original_maximum(self):  # v1.00
        for duration in (65535, 65536, 1048560):  # v1.00
            with self.subTest(duration=duration):  # v1.00
                data, code = self.calculate([str(duration) + ' ms', str(duration) + ' ms'])  # v1.00
                self.assertEqual(data['durations'], [duration, duration])  # v1.00
                self.assertEqual('PF_SLOW' in code, duration > 65535)  # v1.00
                self.assertEqual(PatternPlayer(data['steps'], data['durations']).duration_ms(), duration)  # v1.00

    def test_pingpong_and_time_rhythm_remain_unchanged(self):  # v1.00
        data, _ = self.calculate(['1 Sec', '2 Sec', '', ''], True, 'PM_PINGPONG')  # v1.00
        self.assertTrue(data['pingpong'])  # v1.00
        player = PatternPlayer(data['steps'], data['durations'], pingpong=True)  # v1.00
        actual = []  # v1.00
        for _ in range(4):  # v1.00
            actual.append(player.duration_ms())  # v1.00
            player.advance()  # v1.00
        self.assertEqual(actual, [1000, 2000, 1000, 2000])  # v1.00


if __name__ == '__main__':  # v1.00
    unittest.main()  # v1.00
