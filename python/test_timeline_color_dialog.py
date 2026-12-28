# Datei-Version: 1.01 (2026-12-28) - test_timeline_color_dialog.py
# Name: test_timeline_color_dialog.py
# Path: test_timeline_color_dialog.py
# Version: 1.01
# Last Update: 2026-12-28
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.01  2026-12-28  Texte aus csv/Languages.csv (Version 6.93: Web_Languages.csv ist dort enthalten). Zeilen mit '# v1.01'
#   1.00 2026-12-10 moosbewohner: HEX/RGB-Wechsel, Grenzwerte und Übersetzungen prüfen.
import csv  # v1.00
import unittest  # v1.00
from pathlib import Path  # v1.00
from _web.timeline_color_dialog import ColorValue,COLOR_ERROR  # v1.00

class ColorDialogTests(unittest.TestCase):  # v1.00
    def test_roundtrip_preserves_all_channel_values(self):  # v1.00
        for value in range(256):  # v1.00
            original='#%02X%02X%02X'%(value,255-value,(value*37)%256)  # v1.00
            model=ColorValue(original,'HEX')  # v1.00
            for mode in ('RGB','HEX','RGB','HEX'):  # v1.00
                model.switch(mode,model.text);self.assertEqual(model.hex,original)  # v1.00

    def test_rgb_edits_are_used_after_switch_to_hex(self):  # v1.00
        model=ColorValue('#ffffff')  # v1.00
        model.switch('HEX','rgb(12, 34, 56)');self.assertEqual(model.text,'#0C2238')  # v1.00
        model.switch('RGB','#abc');self.assertEqual(model.text,'rgb(170,187,204)')  # v1.00
        model.update('255,0,128');self.assertEqual(model.hex,'#FF0080')  # v1.00

    def test_invalid_input_never_overwrites_valid_color(self):  # v1.00
        model=ColorValue('#123456')  # v1.00
        for invalid in ('rgb(256,0,0)','rgb(-1,0,0)','rgb(1.5,0,0)','rgba(1,2,3,1)','rgb(1,2)','red','', '#123456'):  # v1.00
            with self.subTest(value=invalid):  # v1.00
                with self.assertRaises(ValueError):model.switch('HEX',invalid)  # v1.00
                self.assertEqual((model.hex,model.mode),('#123456','RGB'))  # v1.00
        model.switch('HEX',model.text)  # v1.00
        for invalid in ('#12','#12345G','123456','rgb(1,2,3)'):  # v1.00
            with self.assertRaises(ValueError):model.update(invalid)  # v1.00
            self.assertEqual(model.hex,'#123456')  # v1.00

    def test_rejects_unknown_mode(self):  # v1.00
        with self.assertRaises(ValueError):ColorValue('#112233','HSV')  # v1.00

    def test_dialog_texts_in_all_seven_languages(self):  # v1.00
        from _web.web_i18n import use_language,tr  # v1.00
        keys=['HEX-Farbe für Schritt {step}','RGB-Farbe für Schritt {step}','Farbformat','HEX-Farbe','RGB-Farbe',COLOR_ERROR]  # v1.00
        # with (Path(__file__).parent/'csv/Web_Languages.csv').open(encoding='utf-8-sig') as f:rows={r[0]:r for r in csv.reader(f,delimiter=';') if r}  # v1.00  # v1.01 (entfallen)
        from _web.web_i18n import catalog_rows  # v1.01
        rows={r[0]:r for r in catalog_rows()}  # v1.01
        for lang in range(7):  # v1.00
            with use_language(lang):  # v1.00
                for key in keys:  # v1.00
                    self.assertTrue(rows[key][lang]);self.assertEqual(tr(key,step=3),rows[key][lang].format(step=3))  # v1.00
