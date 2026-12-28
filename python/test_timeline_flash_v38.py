# Datei-Version: 1.02 (2026-12-28) - test_timeline_flash_v38.py
# Name: test_timeline_flash_v38.py
# Path: test_timeline_flash_v38.py
# Version: 1.02
# Last Update: 2026-12-28
# Author: Michael (raily74)
# Licence: LGPL V2.1
# History of Change:
#   1.02  2026-12-28  Texte aus csv/Languages.csv (Version 6.93: Web_Languages.csv ist dort enthalten). Zeilen mit '# v1.02'
#   1.01  2026-12-24  Version 6.66 (Issue 241, Schritt D): ohne no_tk
#   1.00 2026-12-10 moosbewohner: Michael (raily74): Flash Bedarf gegen die gespeicherten Excel-Werte (Pattern_Configurator_WEB.xlsm, Blaetter Signalsaeule und RGB_Regenbogen_2025) und Uebersetzungen der neuen Texte pruefen.
import json  # v1.00
import sys  # v1.00
import unittest  # v1.00
from pathlib import Path  # v1.00
sys.path.insert(0,str(Path(__file__).resolve().parent))  # v1.00
from _web.timeline_editor import TimelineEditor, Pattern, Step, Channel, StartChannel, GotoActivation  # v1.00

# Eingaben und Ergebnis (Zeiten, Pattern-Bytes, Goto-Bytes, Flash Bedarf) aus den Excel-Beispielblaettern.  # v1.00
EXCEL_REFS = json.loads(r'''{"signal": {"channels": 3, "bits_per_value": 2, "start": 0, "dauer": [20, 20, 700, 500, 500, 500, 500, 1, 1, 1, 1, 1, 1, 1, null, null, null], "goto": ["E", "SP", "G1", "SP", "G2", "SP", "G3", "SE", "SE", "SE", "SE", "SE", "SE", "SE", "SE", "SE", "SE"], "rows": [[null, 3, null, 3, null, 3, null, null, null, null, null, null, null, null, 2, 2, 2], [null, null, null, 2, null, 2, null, 3, 3, 3, 3, 3, 3, 3, 2, 2, 2], [null, null, null, null, null, null, null, null, null, null, null, null, null, null, 2, 2, 2]], "expect": {"timer": 28, "data": 13, "flash": 52, "goto": 17, "pattern_bytes": ",192,0,44,192,2,48,12,195,48,12,163,170,42"}}, "regenbogen": {"channels": 24, "bits_per_value": 7, "start": 0, "dauer": ["3 Sek", 100, 500, null, null, null, null, null, null, null, null, null, null, null, null], "goto": ["E", "SE", "SE", "SP", null, null, null, null, "G1", "SP", null, null, null, null, "G2"], "rows": [[".", null, null, null, 15, 25, 15, null, null, 15, null, null, null, 15, 27], [".", null, null, null, null, null, 12, 27, 12, 12, 27, 12, null, null, null], [".", null, null, 75, 30, null, null, null, 25, null, null, 25, 75, 30, null], [".", null, null, null, null, 12, 27, 12, null, 12, 27, 12, null, null, null], [".", 20, 20, null, null, null, null, null, null, null, null, null, null, null, null], [".", null, null, 15, 25, 15, null, null, null, 15, null, null, null, 15, 27], [".", 20, 20, null, null, null, null, null, null, null, null, null, null, null, null], [".", null, null, 30, null, null, null, 25, 75, null, null, 25, 75, 30, null], [".", null, null, null, 12, 27, 12, null, null, 12, 27, 12, null, null, null], [".", null, null, null, null, null, 25, 75, 30, null, null, 25, 75, 30, null], [".", null, null, 25, 15, null, null, null, 15, 15, null, null, null, 15, 27], [".", 20, 20, null, null, null, null, null, null, null, null, null, null, null, null], [".", null, null, 15, null, null, null, 15, 25, 15, null, null, null, 15, 27], [".", null, null, 12, 27, 12, null, null, null, 12, 27, 12, null, null, null], [".", null, null, null, null, 25, 75, 30, null, null, null, 25, 75, 30, null], [".", null, null, 27, 12, null, null, null, 12, 12, 27, 12, null, null, null], [".", 20, 20, null, null, null, null, null, null, null, null, null, null, null, null], [".", null, null, null, null, null, 15, 25, 15, 15, null, null, null, 15, 27], [".", 20, 20, null, null, null, null, null, null, null, null, null, null, null, null], [".", null, null, null, 25, 75, 30, null, null, null, null, 25, 75, 30, null], [".", null, null, 12, null, null, null, 12, 27, 12, 27, 12, null, null, null], [".", null, null, 25, 75, 30, null, null, null, null, null, 25, 75, 30, null], [".", null, null, null, null, 15, 25, 15, null, 15, null, null, null, 15, 27], [".", 20, 20, null, null, null, null, null, null, null, null, null, null, null, null]], "expect": {"timer": 6, "data": 315, "flash": 332, "goto": 15, "pattern_bytes": ",0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,64,1,80,0,0,0,128,2,0,0,0,20,0,5,0,0,0,40,0,0,0,64,1,80,0,0,0,128,2,0,0,0,20,0,5,0,0,0,40,0,192,18,0,120,0,60,0,64,6,240,96,0,54,0,0,0,192,200,0,0,15,128,7,0,200,0,0,12,192,3,0,216,0,24,0,0,32,3,88,2,0,25,0,128,1,120,0,0,27,0,0,0,96,100,0,0,0,96,9,240,60,0,15,6,96,3,0,0,0,140,12,0,0,0,44,1,128,7,192,3,0,100,0,128,13,128,1,0,0,50,128,37,0,240,0,120,0,128,12,0,192,0,60,0,0,70,6,0,0,0,150,0,207,3,144,1,0,24,128,7,0,176,1,0,0,15,6,128,1,120,0,0,12,192,3,240,96,0,24,128,7,0,192,0,60,0,128,13,96,3,0,0,0,27,0,0,0,216,0,54,0,0,0,176,1,0,0,0,70,134,1,0,0,50,140,12,0,0,96,100,24,0,0,32,195,200,0,0,0,192,18,0,0,0,150,128,37,0,0,0,44,1,0,0,96,9,88,2,0,15,128,7,0,120,0,60,0,207,3,240,0,120,0,128,7,192,3,240,60,0,27,0,0,0,216,0,0,0,192,6,176,1,0,0,128,13,0,0,0,108,0"}}}''')  # v1.00


def engine(pattern):  # v1.00
    editor=object.__new__(TimelineEditor)  # v1.00
    editor.pattern=pattern  # v1.00
    editor.result_provider=None  # v1.00
    return editor  # v1.00


def pattern_from_excel(ref):  # v1.00
    cell=lambda v:'' if v in (None,'') else str(v)  # v1.00
    steps=[Step(duration=cell(ref['dauer'][i]),goto=cell(ref['goto'][i]),values=[cell(ref['rows'][ch][i]) for ch in range(ref['channels'])]) for i in range(len(ref['dauer']))]  # v1.00
    return Pattern(channels=ref['channels'],bits=ref['bits_per_value'],start=StartChannel(int(ref['start'])),steps=steps,channel_defs=[Channel() for _ in range(ref['channels'])],goto_mode=GotoActivation.RANDOM_TIME)  # v1.00


class FlashTests(unittest.TestCase):  # v1.00
    def test_flash_matches_excel_examples(self):  # v1.00
        for name,ref in EXCEL_REFS.items():  # v1.00
            with self.subTest(sheet=name):  # v1.00
                editor=engine(pattern_from_excel(ref))  # v1.00
                parts=editor.flash_parts()  # v1.00
                expect=ref['expect']  # v1.00
                self.assertEqual(parts['timer'],expect['timer'])  # v1.00
                self.assertEqual(parts['data'],expect['data'])  # v1.00
                self.assertEqual(parts['goto'],expect['goto'])  # v1.00
                self.assertEqual(editor.flash(),expect['flash'])  # v1.00

    def test_goto_bytes_are_not_part_of_the_excel_sum(self):  # v1.00
        editor=engine(pattern_from_excel(EXCEL_REFS['signal']))  # v1.00
        parts=editor.flash_parts()  # v1.00
        self.assertGreater(parts['goto'],0)  # v1.00
        self.assertEqual(editor.flash(),parts['fix']+parts['timer']+parts['data'])  # v1.00

    def test_empty_pattern_costs_only_the_fixed_bytes(self):  # v1.00
        editor=engine(Pattern(steps=[Step(values=['','','']) for _ in range(3)]))  # v1.00
        self.assertEqual(editor.flash(),TimelineEditor.FLASH_FIX_BYTES)  # v1.00
        self.assertEqual(TimelineEditor.FLASH_WARN_BYTES,2000)  # v1.00

    def test_new_texts_are_translated(self):  # v1.00
        import csv  # v1.00
        from _web.web_i18n import use_language,tr  # v1.00
        keys=['Flash-Bedarf: {total} Bytes','{fix} fest + {timer} für {times} Zeiten + {data} Pattern-Daten','(zusätzlich {goto} Goto-Bytes, in Excel nicht mitgezählt)','Speicher im Arduino für dieses Muster. Weniger Zeiten, weniger Helligkeitsstufen oder weniger Spalten sparen Speicher.']  # v1.00
        # catalog={r[0]:r for r in csv.reader((Path(__file__).parent/'csv/Web_Languages.csv').open(encoding='utf-8-sig'),delimiter=';') if r}  # v1.00  # v1.02 (entfallen)
        from _web.web_i18n import catalog_rows  # v1.02
        catalog={r[0]:r for r in catalog_rows()}  # v1.02
        values={'total':52,'fix':11,'timer':28,'times':14,'data':13,'goto':17}  # v1.00
        for language in range(7):  # v1.00
            with use_language(language):  # v1.00
                for key in keys:  # v1.00
                    with self.subTest(language=language,key=key):  # v1.00
                        self.assertTrue(catalog[key][language].strip())  # v1.00
                        self.assertEqual(tr(key,**values),catalog[key][language].format(**values))  # v1.00


if __name__=='__main__':  # v1.00
    unittest.main()  # v1.00
