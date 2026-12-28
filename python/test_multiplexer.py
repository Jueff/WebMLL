# Datei-Version: 1.01 (2026-12-26) - test_multiplexer.py
# Name: test_multiplexer.py
# Path: test_multiplexer.py
# Version: 1.01
# Last Update: 2026-12-26
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.01 2026-12-26 moosbewohner: PF_SLOW entsprechend der Firmware mit Faktor 16 prüfen.
#   1.00 2026-12-17 Multiplexer-Editor, originale Makroanbindung und zugehörige Prüfungen.
import tempfile  # v1.00
import unittest  # v1.00
from pathlib import Path  # v1.00
from multiplexer_core import *  # v1.00


class PatternTests(unittest.TestCase):  # v1.00
    def test_pcf_ignores_disabled_goto_residue_and_keeps_start_channel(self):  # v1.00
        text = '\n'.join(['SheetName¯Test', 'Schalter Nummer: ¯SI_LocalVar',  # v1.00
            'Startkanal der RGB LED: ¯1', 'Anzahl der Ausgabe Kanäle: ¯2',  # v1.00
            'Bits pro Wert: ¯4', 'Goto Mode: ¯', 'Goto Aktivierung: ¯',  # v1.00
            'Mode: ¯PM_NORMAL', 'Dauer¯500 ms', 'Goto Tabelle¯E¯S',  # v1.00
            'LED_Tab¯Kanal1¯x¯0', 'LED_Tab¯Kanal2¯0¯x'])  # v1.00
        patterns, errors = patterns_from_pcf(text.encode('utf-8'))  # v1.00
        self.assertEqual(errors, [])  # v1.00
        self.assertEqual((patterns[0].start, patterns[0].channels), (1, 2))  # v1.00
        self.assertNotIn('SI_LocalVar', patterns[0].code)  # v1.00
        self.assertEqual(patterns[0].values, [[15, 0], [0, 15]])  # v1.00
        _, errors = patterns_from_pcf(text.replace('Goto Mode: ¯', 'Goto Mode: ¯1').encode('utf-8'))  # v1.00
        self.assertTrue(errors)  # v1.00

    def test_single_rgb_preview(self):  # v1.00
        p = encode_pattern([[255, 210, 0]*4], [100])  # v1.00
        self.assertEqual(p.rgb_preview_count(), 4)  # v1.00
        self.assertEqual(p.frame(0)[0], [[255, 210, 0]]*4)  # v1.00
        self.assertEqual(len(p.frame(0, 'Single LEDs')[0]), 12)  # v1.00
        p.colors = [(255, 0, 0)]*12  # v1.00
        self.assertEqual(p.rgb_preview_count(), 0)  # v1.00
        self.assertEqual(encode_pattern([[1, 2]], [100]).rgb_preview_count(), 0)  # v1.00
        self.assertEqual(encode_pattern([[1, 2, 3]], [100], start=1).rgb_preview_count(), 0)  # v1.00

    def test_excel_preview(self):  # v1.00
        p = encode_pattern([[0, 1, 240]], [100])  # v1.00
        self.assertEqual(p.frame(0, brightness=128)[0], [[0, 1, 128]])  # v1.00
        self.assertEqual(p.frame(0, brightness=128, excel=True)[0], [[0, 150, 203]])  # v1.00
        self.assertEqual(p.frame(0, brightness=0, excel=True)[0], [[0, 0, 0]])  # v1.00
        self.assertEqual(p.frame(0, 'Single LEDs', excel=True)[0][1], [150]*3)  # v1.00

    def test_infer_led_type(self):  # v1.00
        for kind, n in [('RGB LEDs', 12), ('Single LEDs', 4)]:  # v1.00
            code = encode_pattern([[1]*n], [100]).code  # v1.00
            for key in ['', 'LED_Type=']:  # v1.00
                data = f'[Multiplexer_Test]\nNumber_Of_LEDs=4\n{key}\nOption 2 Pattern={code}'  # v1.00
                g = read_ini(data.encode())[0]  # v1.00
                self.assertEqual(g.led_type, kind)  # v1.00
                self.assertEqual(read_ini(write_ini([g]))[0].led_type, kind)  # v1.00

    def test_roundtrip_all_bit_widths_and_starts(self):  # v1.00
        for bits in range(1, 9):  # v1.00
            for start in range(3):  # v1.00
                for channels in [1, 2, 3, 5, 12]:  # v1.00
                    with self.subTest(bits=bits, start=start, channels=channels):  # v1.00
                        mask = (1 << bits)-1  # v1.00
                        values = [[(s+c) % (mask+1) for c in range(channels)] for s in range(7)]  # v1.00
                        p = encode_pattern(values, [100, 250], bits=bits, start=start)  # v1.00
                        self.assertEqual(p.values, values)  # v1.00
                        self.assertEqual(parse_pattern(p.code).values, values)  # v1.00
                        self.assertEqual(p.times, [100, 250])  # v1.00

    def test_original_example(self):  # v1.00
        p = parse_pattern('PatternT1(LED,4,InCh,12,0,128,0,PM_NORMAL,100 ms,48,0,0,0,12,0,0,0,3,0,0,192)')  # v1.00
        self.assertEqual(p.channels, 12)  # v1.00
        self.assertEqual(len(p.values), 4)  # v1.00
        self.assertEqual(p.values[0], [0, 0, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0])  # v1.00

    def test_frame_start_green_and_blue(self):  # v1.00
        p = encode_pattern([[255, 64, 128, 0, 0]]*2, [100], start=1)  # v1.00
        self.assertEqual(p.frame(0)[0], [[0, 255, 64], [128, 0, 0]])  # v1.00
        p = encode_pattern([[255, 64, 128, 0]]*2, [100], start=2)  # v1.00
        self.assertEqual(p.frame(0)[0], [[0, 0, 255], [64, 128, 0]])  # v1.00

    def test_hsv_and_fade(self):  # v1.00
        p = encode_pattern([[0, 255, 255]]*2, [100], mode='PM_NORMAL+PM_HSV')  # v1.00
        self.assertEqual(p.frame(0)[0], [[255, 0, 0]])  # v1.00
        p = encode_pattern([[255, 0, 0], [0, 0, 255]], [1000], family='APattern')  # v1.00
        self.assertEqual(p.frame(500)[0], [[128, 0, 128]])  # v1.00

    def test_single_led_colors(self):  # v1.00
        p = encode_pattern([[255, 128], [0, 255]], [100])  # v1.00
        p.colors = [(255, 0, 0), (0, 255, 0)]  # v1.00
        self.assertEqual(p.frame(0, 'Single LEDs')[0], [[255, 0, 0], [0, 128, 0]])  # v1.00

    def test_time_and_flags(self):  # v1.00
        self.assertEqual(time_ms('0,5 Sek'), 500)  # v1.00
        self.assertEqual(time_ms('1 Min'), 60000)  # v1.00
        p = encode_pattern([[0], [255], [0]], [100], mode='PM_PINGPONG+PF_SLOW')  # v1.00
        self.assertEqual(p.order(), [0, 1, 2, 1])  # v1.00
        # self.assertEqual(p.effective_times(), [400]*3)  # v1.00  # v1.01 (entfallen)
        self.assertEqual(p.effective_times(), [1600]*3)  # v1.01

    def test_bad_input_and_goto(self):  # v1.00
        p = demo_groups()[0].options[0].code  # v1.00
        for text in ['gar kein Code', p.replace('#InCh', 'SI_LocalVar'), p+p,
                     p.replace('PM_NORMAL', 'PM_SEQUENZ_NO_RESTART')]:  # v1.00
            with self.assertRaises(ValidationError):  # v1.00
                parse_pattern(text)  # v1.00
        with self.assertRaises(ValidationError):  # v1.00
            parse_pattern('PatternT1(0,224,SI_1,12,0,255,0,PM_NORMAL,500 ms,1)')  # v1.00


class GroupTests(unittest.TestCase):  # v1.00
    def test_synchronous_group_limit_50(self):  # v1.00
        group = demo_groups()[0]  # v1.00
        group.repeats = 50  # v1.00
        group.validate()  # v1.00
        loaded = read_ini(write_ini([group]))[0]  # v1.00
        self.assertEqual(loaded.repeats, 50)  # v1.00
        self.assertEqual(generate_code(loaded).count('// LED-Gruppe'), 50)  # v1.00
        group.repeats = 51  # v1.00
        with self.assertRaises(ValidationError):  # v1.00
            group.validate()  # v1.00
        with self.assertRaises(ValidationError):  # v1.00
            read_ini(write_ini([loaded]).replace(b'Preview_Repeats = 50', b'Preview_Repeats = 51'))  # v1.00

    def test_simulation_without_valid_group_name(self):  # v1.00
        g = demo_groups()[0]  # v1.00
        for g.name in ('', 'Multiplexer_', 'G1?', 'G2'):  # v1.00
            g.validate_simulation()  # v1.00
            g.validate_simulation(require_active=False)  # v1.00
            with self.assertRaises(ValidationError):  # v1.00
                write_ini([g])  # v1.00
            with self.assertRaises(ValidationError):  # v1.00
                generate_code(g)  # v1.00
        for option in g.options:  # v1.00
            option.selected = False  # v1.00
        with self.assertRaises(ValidationError):  # v1.00
            g.validate_simulation()  # v1.00
        g.validate_simulation(require_active=False)  # v1.00
        g.leds += 1  # v1.00
        with self.assertRaises(ValidationError):  # v1.00
            g.validate_simulation(require_active=False)  # v1.00

    def test_ini_roundtrip_and_selection(self):  # v1.00
        g = demo_groups()[0]  # v1.00
        g.options[1].selected = False  # v1.00
        g.description = 'Grün und Weiß'  # v1.00
        g.mode, g.repeats = 'zufällig', 3  # v1.00
        g.options[0].colors = [[255, 0, 0]]*4  # v1.00
        for excel in [False, True]:  # v1.00
            loaded = read_ini(write_ini([g], excel))[0]  # v1.00
            self.assertEqual(loaded.description, g.description)  # v1.00
            self.assertFalse(loaded.options[1].selected)  # v1.00
            self.assertEqual(loaded.repeats, 3)  # v1.00
            self.assertEqual(loaded.options[0].colors, [(255, 0, 0)]*4)  # v1.00
            self.assertEqual(generate_code(loaded), generate_code(g))  # v1.00

    def test_actual_generation_selection_and_repeats(self):  # v1.00
        g = demo_groups()[0]  # v1.00
        g.options[1].selected = False  # v1.00
        g.repeats = 2  # v1.00
        code = generate_code(g)  # v1.00
        self.assertEqual(code.count('\nRandMux('), 1)  # v1.00
        self.assertIn('RandMux(#LocInCh+0, #LocInCh+2, #InCh, RF_SEQ,', code)  # v1.00
        g.mode = 'zufällig'  # v1.00
        self.assertIn('RandMux(#LocInCh+0, #LocInCh+2, #InCh, 0,', generate_code(g))  # v1.00
        self.assertEqual(code.count('// LED-Gruppe'), 2)  # v1.00
        self.assertIn('#LED+4', code)  # v1.00
        self.assertIn('#LocInCh+2', code)  # v1.00
        self.assertNotIn('#LocInCh+3', code)  # v1.00
        self.assertNotIn('Sanfter Farbwechsel', code)  # v1.00
        self.assertEqual(code.count('Zustand 0 = aus'), 2)  # v1.00

    def test_single_channels_cross_chip_boundary(self):  # v1.00
        g = Group(leds=2, led_type='Single LEDs', repeats=3)  # v1.00
        p = encode_pattern([[255, 0], [0, 255]], [100])  # v1.00
        g.options[0] = Option('Zwei einzelne LEDs', p.code)  # v1.00
        code = generate_code(g)  # v1.00
        codes = re.findall(r'(?m)^PatternT\d+\(.*\)$', code)  # v1.00
        patterns = [parse_pattern(x) for x in codes]  # v1.00
        self.assertEqual([x.start for x in patterns[1::2]], [0, 2, 1])  # v1.00
        self.assertEqual([x.args[0] for x in patterns[1::2]], ['#LED', '#LED', '#LED+1'])  # v1.00

    def test_stop_pattern_matches_six_leds(self):  # v1.00
        g = Group(leds=6)  # v1.00
        p = encode_pattern([[255]*18, [0]*18], [100])  # v1.00
        g.options[0] = Option('Sechs LEDs', p.code)  # v1.00
        code = generate_code(g)  # v1.00
        stop = parse_pattern(next(x for x in code.splitlines() if x.startswith('PatternT')))  # v1.00
        self.assertEqual(stop.channels, 18)  # v1.00
        self.assertTrue(all(v == 0 for row in stop.values for v in row))  # v1.00

    def test_eight_options_and_nine_inputs(self):  # v1.00
        g = demo_groups()[0]  # v1.00
        g.options = [Option(str(i), g.options[0].code) for i in range(8)]  # v1.00
        self.assertIn('#LocInCh+8', generate_code(g))  # v1.00
        self.assertIn('Preview_Selected = 255', write_ini([g]).decode('utf-8-sig'))  # v1.00

    def test_validation(self):  # v1.00
        g = demo_groups()[0]  # v1.00
        g.leds = 5  # v1.00
        with self.assertRaises(ValidationError):  # v1.00
            g.validate()  # v1.00
        g = demo_groups()[0]  # v1.00
        g.min_ms = g.max_ms+1  # v1.00
        with self.assertRaises(ValidationError):  # v1.00
            g.validate()  # v1.00
        g = Group()  # v1.00
        with self.assertRaises(ValidationError):  # v1.00
            generate_code(g)  # v1.00
        with self.assertRaises(ValidationError):  # v1.00
            write_ini([Group(), Group()])  # v1.00

    def test_atomic_save(self):  # v1.00
        with tempfile.TemporaryDirectory() as folder:  # v1.00
            path = Path(folder)/'Multiplexer.ini'  # v1.00
            save_atomic(path, demo_groups())  # v1.00
            before = path.read_bytes()  # v1.00
            invalid = demo_groups()  # v1.00
            invalid[0].name = 'ungültiger Name'  # v1.00
            with self.assertRaises(ValidationError):  # v1.00
                save_atomic(path, invalid)  # v1.00
            self.assertEqual(path.read_bytes(), before)  # v1.00

    def test_long_pattern_and_legacy_ini(self):  # v1.00
        p = encode_pattern([[x % 256 for x in range(12)]]*200, [100])  # v1.00
        self.assertGreater(len(p.code), 1500)  # v1.00
        g = Group()  # v1.00
        g.options[0] = Option('Lang', p.code)  # v1.00
        loaded = read_ini(write_ini([g]))[0]  # v1.00
        self.assertEqual(loaded.options[0].pattern().values, p.values)  # v1.00
        legacy = b'[Header]\n******************\n[Multiplexer_Test]\nNumber_Of_LEDs=4\nLED_Type=RGB LEDs\nOption 1 Pattern=To be filled!\n'  # v1.00
        self.assertEqual(read_ini(legacy)[0].options[0].code, '')  # v1.00


class PcfTests(unittest.TestCase):  # v1.00
    def test_table_import(self):  # v1.00
        s = chr(175)  # v1.00
        lines = ['SheetName'+s+'Test', 'Anzahl der Ausgabe Kanäle:'+s+'3', 'Bits pro Wert:'+s+'1',
                 'Dauer'+s+'100 ms', 'LED_Tab'+s+'Rot'+s+'x'+s+'',
                 'LED_Tab'+s+'Grün'+s+''+s+'x', 'LED_Tab'+s+'Blau'+s+''+s+'.']  # v1.00
        patterns, errors = patterns_from_pcf('\n'.join(lines).encode('cp1252'))  # v1.00
        self.assertEqual(errors, [])  # v1.00
        self.assertEqual(patterns[0].values, [[1, 0, 0], [0, 1, 0]])  # v1.00

    def test_goto_rejected_explicitly(self):  # v1.00
        data = ('SheetName¯Signal\nGoto Mode:¯1\n').encode('cp1252')  # v1.00
        patterns, errors = patterns_from_pcf(data)  # v1.00
        self.assertEqual(patterns, [])  # v1.00
        self.assertIn('Goto', errors[0])  # v1.00


if __name__ == '__main__':  # v1.00
    unittest.main()  # v1.00
