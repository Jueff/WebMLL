# Datei-Version: 1.09 (2026-12-30) - test_timeline_v37.py
# Name: test_timeline_v37.py
# Path: test_timeline_v37.py
# Version: 1.09
# Last Update: 2026-12-30
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.09  2026-12-30  Issue 519: Speichern ändert die Kanalzahl nicht, sondern warnt. Zeilen mit '# v1.09'
#   1.08  2026-12-28  Texte aus csv/Languages.csv (Version 6.93: Web_Languages.csv ist dort enthalten). Zeilen mit '# v1.08'
#   1.07  2026-12-24  Version 6.66 (Issue 241, Schritt D): ohne no_tk
#   1.06  2026-12-24  Version 6.65 (Issue 241, Schritt C): an _web/forms/ angepasst
#   1.05  2026-12-24  Version 6.64 (Issue 241): auskommentierte alte Zeilen (vor 6.20 entfallen) entfernt
#   1.04 2026-12-11 moosbewohner: Speicherung und Kopie beider Darstellungs-Ausnahmen prüfen.
#   1.03 2026-12-10 moosbewohner: Originalberechnung mit kleinem/großem x und n gegen Makrofamilien prüfen. ZIP-Import mit Auswahl, Abbruch, Alle und Namenskollisionen sowie Export-Dateinamen prüfen. 18/45-Kanäle, reservierte Kanäle und echte Dateiexporte prüfen. Mehrzeilige Beschreibung gegen Excel-Line-Input prüfen. RGB-Schalter mit dem Original-VBA-Trennverhalten prüfen. Excel-/UTF-8-Export und nicht darstellbare Zeichen prüfen. Neues Original-Importblatt erhält RGB-Steuerelement vor Anzeige. Explizite Timeline-Auswahl exportieren, übrige Blätter ausschließen. Herkunft, geänderte Beispiele und eigene Kopien gegen Massenlöschen schützen. Gemeinsame Zielschäfte und Reihenfolge innerer/äußerer Sprünge. Rote Sprünge mit Punkten, getrennten Höhen und versetzten Zielanschlüssen. Originale Counter-/Zufallsmakros mit ganzzahliger Startpunktanzahl prüfen. v38-Übernahme mit echten Aktivierungs-/Blattdaten und Minuten prüfen. Goto-Verbindungen für kombinierte, vorwärts/rückwärts und eigene Ziele prüfen. 60 Sek / 0 ms gegen Originalberechnung prüfen. Spezialmodule validieren und Originalblatteinstellungen erhalten. Goto-Kombinationen gegen Original und Aktivierungsparameter-Rundlauf. Schriftfarbe nach erneutem Lesen und Dateiexport/-import erhalten.
#   1.02 2026-12-04 moosbewohner: Proportionale Bildskalierung auf Spaltenbreite und unveränderte Quelle prüfen.
#   1.01 2026-12-04 moosbewohner: Bildspalten, Größen und gemeinsamer Bildlauf mit der Timeline geprüft.
#   1.00 2026-12-04 moosbewohner: V37-Referenzen und echte WebMLL-Dateianbindung geprüft.
import os  # v1.00
import tempfile  # v1.00
import unittest  # v1.00
from copy import deepcopy  # v1.00
from pathlib import Path  # v1.00
from unittest.mock import patch  # v1.00
from _web.timeline_editor import TimelineEditor, Pattern, Step, Channel, GotoActivation  # v1.00
from _web.timeline_columns import delete_step, inspect_delete  # v1.00
from _web.timeline_history import History, EditorSnapshot  # v1.00
from _web.timeline_bridge import read_pattern, write_pattern, fingerprint  # v1.00


def engine(pattern=None):  # v1.00
    editor=object.__new__(TimelineEditor)  # v1.00
    editor.pattern=pattern or Pattern()  # v1.00
    editor.result_provider=None  # v1.00
    return editor  # v1.00


class CoreTests(unittest.TestCase):  # v1.00
    def test_goto_connection_targets_and_svg(self):  # v1.03
        import xml.etree.ElementTree as ET  # v1.03
        e=engine(Pattern(steps=[Step(goto=t) for t in ('SP','G1','SP','SG2','G1','PG3','G9')]))  # v1.03
        self.assertEqual(e.goto_connections(),[(1,0),(3,2),(4,0),(5,5)])  # v1.03
        svg=ET.fromstring(e.goto_connections_svg())  # v1.03
        paths=svg.findall('.//{http://www.w3.org/2000/svg}g/{http://www.w3.org/2000/svg}path')  # v1.03
        self.assertEqual(sorted((p.attrib['data-goto-source'],p.attrib['data-goto-target']) for p in paths),[('2','1'),('4','3'),('5','1'),('6','6')])  # v1.03
        self.assertTrue(all(' Q ' in p.attrib['d'] and ' H ' in p.attrib['d'] for p in paths))  # v1.03
        self.assertEqual(len(svg.findall('{http://www.w3.org/2000/svg}circle')),4)  # v1.03
        same_target=[p for p in paths if p.attrib['data-goto-target']=='1']  # v1.03
        self.assertNotEqual(same_target[0].attrib['data-goto-lane'],same_target[1].attrib['data-goto-lane'])  # v1.03
        self.assertEqual(sum(p.attrib['marker-end']!='none' for p in same_target),1)  # v1.03
        self.assertEqual(same_target[0].attrib['d'].split()[-4],same_target[1].attrib['d'].split()[-4])  # v1.03
        e.pattern.steps=[Step(goto='G1'),Step(goto='P')]  # v1.03
        self.assertEqual(e.goto_connections(),[(0,1)])  # v1.03
        e.pattern.steps=[Step(goto='G1')]  # v1.03
        self.assertEqual(e.goto_connections_svg(),'')  # v1.03

    def test_shared_goto_target_short_inside_long_outside(self):  # v1.03
        import xml.etree.ElementTree as ET  # v1.03
        for tokens in [('P','G1','','G1'),('G1','','G1','P')]:  # v1.03
            e=engine(Pattern(steps=[Step(goto=t) for t in tokens]))  # v1.03
            svg=ET.fromstring(e.goto_connections_svg())  # v1.03
            paths=svg.findall('.//{http://www.w3.org/2000/svg}g/{http://www.w3.org/2000/svg}path')  # v1.03
            self.assertEqual(len(paths),2)  # v1.03
            self.assertLess(int(paths[0].attrib['data-goto-lane']),int(paths[1].attrib['data-goto-lane']))  # v1.03
            self.assertEqual(paths[0].attrib['data-goto-target'],paths[1].attrib['data-goto-target'])  # v1.03
            self.assertEqual(paths[1].attrib['marker-end'],'none')  # v1.03

    def test_eight_excel_bit_packing_vectors(self):  # v1.00
        reference={1:([15],64),2:([249,0],132),3:([209,8,0],200),4:([33,67,0],12),5:([65,12,2,0],80),6:([129,48,16,0,0],148),7:([1,193,128,0,0,0],216),8:([1,2,3,4,0,0],28)}  # v1.00
        e=engine()  # v1.00
        for bits,(data,meta) in reference.items():  # v1.00
            with self.subTest(bits=bits):  # v1.00
                e.pattern.bits=bits  # v1.00
                e.pattern.steps=[Step(values=['1','2','3']),Step(values=['4','0','0'])]  # v1.00
                packed,free=e.packed_pattern()  # v1.00
                self.assertEqual(packed,data)  # v1.00
                self.assertEqual(e.metadata_byte(free),meta)  # v1.00

    def test_goto_reference_vectors(self):  # v1.00
        e=engine()  # v1.00
        for token,pos,value in [('S',0,0),('SE',0,63),('SP',0,64),('SPE',0,127),('SE',1,191),('SP',1,192),('SPE',1,255),('SG1',1,129),('SG2',2,130),('G3',4,3)]:  # v1.00
            with self.subTest(token=token,pos=pos):self.assertEqual(e.goto_value(token,pos),value)  # v1.00

    def test_cyclic_times_and_gap_detection(self):  # v1.00
        e=engine();e.pattern.steps=[Step(values=['1','','']) for _ in range(7)]  # v1.00
        for i,value in enumerate(['1000','2 Sec','500']):e.pattern.steps[i].duration=value  # v1.00
        self.assertEqual(e.effective_durations(),[1000,2000,500,1000,2000,500,1000])  # v1.00
        self.assertFalse(e.duration_issues())  # v1.00
        e.pattern.steps[1].duration=''  # v1.00
        self.assertEqual([x.column for x in e.duration_issues()],[1])  # v1.00
        self.assertFalse(e.explicit_duration_pattern())  # v1.00

    def test_time_units_and_invalid_input(self):  # v1.00
        e=engine()  # v1.00
        for value in ['1000','1 Sec','1Sec','1 sek','1Sek']:self.assertEqual(e.parse_duration(value),1000)  # v1.00
        for value in ['abc','-1','1 hour']:self.assertIsNone(e.parse_duration(value))  # v1.00

    def test_delete_target_reconciles_surviving_jumps(self):  # v1.00
        e=engine();steps=[Step(goto='P'),Step(goto='P'),Step(goto='G2')]  # v1.00
        self.assertEqual(inspect_delete(steps,1,e.parse_goto_token).incoming_jumps,1)  # v1.00
        after=delete_step(deepcopy(steps),0,e.parse_goto_token,e.goto_token,Step,append_blank=False)  # v1.00
        self.assertEqual([s.goto for s in after],['P','G1'])  # v1.00
        after=delete_step(deepcopy(steps),1,e.parse_goto_token,e.goto_token,Step,append_blank=False)  # v1.00
        self.assertEqual([s.goto for s in after],['P',''])  # v1.00

    def test_insert_keeps_physical_target_and_history_is_independent(self):  # v1.00
        e=engine();e.pattern.steps=[Step(goto='P'),Step(goto='P'),Step(goto='G2')]  # v1.00
        target=e.pattern.steps[1].step_id  # v1.00
        history=History();history.checkpoint(EditorSnapshot(deepcopy(e.pattern)))  # v1.00
        e.pattern.steps.insert(1,Step())  # v1.00
        self.assertEqual(e.pattern.steps[2].step_id,target)  # v1.00
        self.assertEqual(e.goto_value(e.pattern.steps[3].goto,3),2)  # v1.00
        previous=history.undo(EditorSnapshot(deepcopy(e.pattern)))  # v1.00
        self.assertEqual(len(previous.pattern.steps),3)  # v1.00
        self.assertEqual(len(history.redo(previous).pattern.steps),4)  # v1.00

    def test_invalid_color_falls_back_without_crash(self):  # v1.00
        e=engine()  # v1.00
        self.assertEqual(e.normalize_hex('#GGGGGG'),'#FFFFFF')  # v1.00
        self.assertEqual(e.normalize_hex('#F00'),'#FF0000')  # v1.00
        self.assertEqual(e.contrast_text_color('#FF0000'),'#FFFFFF')  # v1.00
        self.assertEqual(e.contrast_text_color('#FFFF00'),'#000000')  # v1.00

    def test_instances_do_not_share_pattern(self):  # v1.00
        one,two=engine(),engine()  # v1.00
        one.pattern.steps.append(Step(values=['8']))  # v1.00
        self.assertEqual(two.pattern.steps,[])  # v1.00


class WorkbookTests(unittest.TestCase):  # v1.00
    @classmethod  # v1.00
    def setUpClass(cls):  # v1.00
        cls.folder=tempfile.TemporaryDirectory(prefix='mll-timeline-v37-',ignore_cleanup_errors=True)  # v1.00
        cls.env=patch.dict(os.environ,{'MLL_DATA_DIR':cls.folder.name})  # v1.00
        cls.env.start()  # v1.00
        import webmobaledlib as program  # v1.00
        program.start_backend()  # v1.00
        cls.program=program  # v1.00

    @classmethod  # v1.00
    def tearDownClass(cls):  # v1.00
        cls.env.stop()  # v1.00
        cls.folder.cleanup()  # v1.00

    def setUp(self):  # v1.00
        from headless.headless_pattgen import HeadlessPatternGeneratorPage  # v1.00
        self.page=HeadlessPatternGeneratorPage(self.program.ctrl)  # v1.00
        self.ws=self.page.sheet('Main')  # v1.00

    def test_original_calculation_accepts_lowercase_fade_flags(self):  # v1.03
        results={}  # v1.03
        with self.page.activated():  # v1.03
            self.page.use(self.ws)  # v1.03
            self.ws.Cells(28,5).Value='500 ms'  # v1.03
            self.ws.Cells(31,5).Value='1'  # v1.03
            for flag in ['x','X','1','n','N','0']:  # v1.03
                self.ws.Cells(11,5).Value=flag  # v1.03
                self.page.recalculate()  # v1.03
                results[flag]=str(self.ws.Cells(20,5).Value)  # v1.03
        self.assertEqual(results['x'],results['X'])  # v1.03
        self.assertTrue(results['X'].startswith('XPatternT'),results['X'])  # v1.03
        self.assertTrue(results['1'].startswith('APatternT'),results['1'])  # v1.03
        self.assertEqual(results['n'],results['N']);self.assertEqual(results['N'],results['0'])  # v1.03
        self.assertTrue(results['0'].startswith('PatternT'),results['0'])  # v1.03

    def test_new_empty_timeline_has_no_inherited_sequence(self):  # v1.03
        from _web.timeline_tabs import create_empty_timeline  # v1.03
        from _web.timeline_bridge import read_pattern  # v1.03
        with self.page.activated():  # v1.03
            self.page.use(self.ws)  # v1.03
            self.ws.Cells(28,6).Value='500 ms'  # v1.03
            self.ws.Cells(47,6).Value='SP'  # v1.03
            self.ws.Cells(50,6).Value='1'  # v1.03
            target=create_empty_timeline(self.page,'Leere_Test_Timeline')  # v1.03
            pattern=read_pattern(self.page,target)  # v1.03
        self.assertEqual(pattern.name,'Leere_Test_Timeline')  # v1.03
        self.assertTrue(all(not step.duration and not step.goto and not any(step.values) for step in pattern.steps))  # v1.03
        self.assertEqual(str(self.ws.Cells(50,6).Value),'1')  # v1.03

    def test_checkbox_change_recalculates_without_automatic_events(self):  # v1.03
        from _web.timeline_bridge import read_pattern,write_pattern  # v1.03
        from copy import deepcopy  # v1.03
        import ExcelAPI.XLA_Application as X02  # v1.03
        p=read_pattern(self.page,self.ws)  # v1.03
        previous=deepcopy(p)  # v1.03
        old=X02.Application.EnableCalculation  # v1.03
        X02.Application.EnableCalculation=False  # v1.03
        try:  # v1.03
            for fade,current,ease,slow in [(True,False,False,False),(True,True,False,False),(True,True,True,False),(True,True,False,True),(False,False,False,False)]:  # v1.03
                p.fade=fade;p.from_current=current;p.ease=ease;p.slow=slow  # v1.03
                write_pattern(self.page,self.ws,p,previous)  # v1.03
                code=str(self.ws.Cells(20,5).Value)  # v1.03
                self.assertTrue(code.startswith('XPatternT' if current else 'APatternT' if fade else 'PatternT'),code)  # v1.03
                self.assertEqual('PF_EASEINOUT' in code,ease)  # v1.03
                self.assertEqual('PF_SLOW' in code,slow)  # v1.03
                previous=deepcopy(p)  # v1.03
            self.assertFalse(X02.Application.EnableCalculation)  # v1.03
        finally:X02.Application.EnableCalculation=old  # v1.03

    def test_mixed_rgb_selection_is_persisted_per_timeline(self):  # v1.04
        from _web.timeline_bridge import read_pattern,write_pattern  # v1.04
        from copy import deepcopy  # v1.04
        before=read_pattern(self.page,self.ws);pattern=deepcopy(before);pattern.rgb_shared_leds=[2,4];pattern.rgb_separate_leds=[1,3]  # v1.04
        write_pattern(self.page,self.ws,pattern,before)  # v1.04
        self.assertEqual(read_pattern(self.page,self.ws).rgb_shared_leds,[2,4])  # v1.04
        self.assertEqual(read_pattern(self.page,self.ws).rgb_separate_leds,[1,3])  # v1.04
        self.assertEqual(self.ws.tksheet.persistent_controls_dict['timeline_rgb_shared_leds'],[2,4])  # v1.04
        from _web.timeline_tabs import create_empty_timeline,duplicate_timeline  # v1.04
        with self.page.activated():  # v1.04
            self.page.use(self.ws)  # v1.04
            copy=duplicate_timeline(self.page,self.ws,'Gemischte_Kopie')  # v1.04
        self.assertEqual(read_pattern(self.page,copy).rgb_shared_leds,[2,4])  # v1.04
        self.assertEqual(read_pattern(self.page,copy).rgb_separate_leds,[1,3])  # v1.04
        empty=create_empty_timeline(self.page,'Gemischte_Leer')  # v1.04
        self.assertEqual(read_pattern(self.page,empty).rgb_shared_leds,[])  # v1.04
        self.assertEqual(read_pattern(self.page,empty).rgb_separate_leds,[])  # v1.04

    def test_original_new_import_sheet_initialized_before_refresh(self):  # v1.03
        from _web.web_timeline import TimelineView  # v1.03
        from _web.web_pattgen import PatternView  # v1.03
        import pattgen.M08_Load_Sheet_Data as M08  # v1.03
        with self.page.activated():  # v1.03
            self.page.use(self.ws)  # v1.03
            M08.Create_New_Sheet('Import_Controls_Test',Add_to_Duplicate_Name='_',AfterSheetName='Main')  # v1.03
            imported=self.page.workbook.ActiveSheet  # v1.03
        try:  # v1.03
            self.assertFalse(hasattr(imported,'RGB_LED_CheckBox'))  # v1.03
            view=object.__new__(TimelineView);view.page=self.page;view.ws=self.ws;view._import_pending=True  # v1.03
            with patch.object(PatternView,'refresh'):view.refresh()  # v1.03
            self.assertIs(view.ws,imported);self.assertTrue(hasattr(imported,'RGB_LED_CheckBox'))  # v1.03
            pattern=read_pattern(self.page,imported);self.assertIsInstance(pattern.rgb_together,bool)  # v1.03
        finally:self.page.delete_sheet(imported)  # v1.03

    def test_excel_export_charset_and_unicode_preservation(self):  # v1.03
        import zipfile  # v1.03
        import ExcelAPI.XLA_Application as X02  # v1.03
        old=self.ws.Cells(50,5).Value  # v1.03
        def set_name(value):  # v1.03
            events=X02.Application.EnableEvents;X02.Application.EnableEvents=False  # v1.03
            try:self.ws.Cells(50,5).Value=value  # v1.03
            finally:X02.Application.EnableEvents=events  # v1.03
        def payload(path):  # v1.03
            if path.endswith('.zip'):  # v1.03
                with zipfile.ZipFile(path) as z:return z.read(next(n for n in z.namelist() if n.endswith('.MLL_pcf')))  # v1.03
            return Path(path).read_bytes()  # v1.03
        try:  # v1.03
            set_name('Grün ÄÖÜ ß')  # v1.03
#             excel,_=self.page.save_for_download(ws=self.ws,excel_charset=True);raw=payload(excel)  # v1.03  # v1.03 (entfallen)
            excel,excel_name=self.page.save_for_download(ws=self.ws,excel_charset=True);raw=payload(excel)  # v1.03
            self.assertTrue(excel_name.endswith(('_oldVersion.MLL_pcf','_oldVersion.zip')))  # v1.03
            if excel_name.endswith('.zip'):  # v1.03
                with zipfile.ZipFile(excel) as archive:self.assertTrue(any(name.endswith('_oldVersion.MLL_pcf') for name in archive.namelist()))  # v1.03
            self.assertTrue(raw.startswith(b'SheetName\xaf'));self.assertNotIn(b'SheetName\xc2\xaf',raw)  # v1.03
            self.assertIn('Grün ÄÖÜ ß',raw.decode('cp1252'))  # v1.03
#             modern,_=self.page.save_for_download(ws=self.ws,excel_charset=False);raw=payload(modern)  # v1.03  # v1.03 (entfallen)
            modern,modern_name=self.page.save_for_download(ws=self.ws,excel_charset=False);raw=payload(modern)  # v1.03
            self.assertNotIn('_oldVersion.',modern_name)  # v1.03
            self.assertTrue(raw.startswith(b'SheetName\xc2\xaf'));self.assertIn('Grün ÄÖÜ ß',raw.decode('utf-8'))  # v1.03
            set_name('Signal 🚂')  # v1.03
            with self.assertRaises(ValueError):self.page.save_for_download(ws=self.ws,excel_charset=True)  # v1.03
            modern,_=self.page.save_for_download(ws=self.ws,excel_charset=False)  # v1.03
            self.assertIn('Signal 🚂',payload(modern).decode('utf-8'))  # v1.03
        finally:set_name(old)  # v1.03

    def test_excel_rgb_checkbox_value_survives_vba_tab_normalization(self):  # v1.03
        import zipfile  # v1.03
        old=self.ws.RGB_LED_CheckBox.Value  # v1.03
        try:  # v1.03
            for enabled in (True,False):  # v1.03
                self.ws.RGB_LED_CheckBox.Value=enabled  # v1.03
                path,_=self.page.save_for_download(ws=self.ws,excel_charset=True)  # v1.03
                if path.endswith('.zip'):  # v1.03
                    with zipfile.ZipFile(path) as z:raw=z.read(next(n for n in z.namelist() if n.endswith('.MLL_pcf')))  # v1.03
                else:raw=Path(path).read_bytes()  # v1.03
                lines=[line for line in raw.decode('cp1252').splitlines() if line.startswith('RGB_LED_CheckBox')]  # v1.03
                self.assertTrue(lines)  # v1.03
                for line in lines:  # v1.03
                    tokens=line.replace('\t','¯').split('¯')  # v1.03
                    self.assertEqual(tokens,['RGB_LED_CheckBox','1' if enabled else '0'])  # v1.03
        finally:self.ws.RGB_LED_CheckBox.Value=old  # v1.03

    def test_excel_description_has_one_record_per_physical_line(self):  # v1.03
        import zipfile  # v1.03
        from headless.headless_pattgen import parse_text_boxes  # v1.03
        pcd=self.ws.persistent_controls_dict;old=pcd.get('pcf_objects')  # v1.03
        objects=['msoTextBox0¯10;20;300;100¯Erste Zeile','Zweite Zeile','Dritte Zeile{Attrib}B1,5','msoTextBox1¯0;0;100;30¯Another','line']  # v1.03
        try:  # v1.03
            pcd['pcf_objects']=objects  # v1.03
            path,_=self.page.save_for_download(ws=self.ws,excel_charset=True)  # v1.03
            if path.endswith('.zip'):  # v1.03
                with zipfile.ZipFile(path) as z:raw=z.read(next(n for n in z.namelist() if n.endswith('.MLL_pcf')))  # v1.03
            else:raw=Path(path).read_bytes()  # v1.03
            lines=raw.decode('cp1252').splitlines()  # v1.03
            self.assertTrue(all('¯' in line for line in lines if line))  # v1.03
            self.assertIn('msoTextBox0¯10;20;300;100¯Erste Zeile|Zweite Zeile|Dritte Zeile{Attrib}B1,5',lines)  # v1.03
            boxes=parse_text_boxes(lines);box=next(b for b in boxes if b['head']=='msoTextBox0' and b['geo']=='10;20;300;100')  # v1.03
            self.assertEqual(box['text'],'Erste Zeile\nZweite Zeile\nDritte Zeile');self.assertEqual(box['attrib'],'B1,5')  # v1.03
            self.assertEqual(pcd['pcf_objects'],objects)  # v1.03
        finally:  # v1.03
            if old is None:pcd.pop('pcf_objects',None)  # v1.03
            else:pcd['pcf_objects']=old  # v1.03

    def test_export_channel_warnings(self):  # v1.09
        from headless.headless_pattgen import channel_count_warnings  # v1.09
        lines=['SheetName¯A','Anzahl der Ausgabe Kanäle: ¯18']+['LED_Tab¯LED'+str(i)+'¯1' for i in range(45)]+['LED_Tab¯Nur Bezeichnung','LED_Tab¯','LED_Attr¯14¯i255','SheetName¯B','Anzahl der Ausgabe Kanäle: ¯8','LED_Tab¯LED1¯1']  # v1.09
        original=list(lines);result=channel_count_warnings(lines)  # v1.09
        self.assertEqual(lines,original);self.assertEqual(len(result),1)  # v1.09
        for part in ('A','18','45'):self.assertIn(part,result[0])  # v1.09
        with self.assertRaises(ValueError):channel_count_warnings(['SheetName¯C','Anzahl der Ausgabe Kanäle: ¯256'])  # v1.09

    def test_real_export_counts_values_beyond_configured_channels(self):  # v1.03
        import zipfile  # v1.03
        import pattgen.M08_Load_Sheet_Data as M08  # v1.03
        import ExcelAPI.XLA_Application as X02  # v1.03
        with self.page.activated():  # v1.03
            M08.Create_New_Sheet('Export_Channel_Count_Test',Add_to_Duplicate_Name='_',AfterSheetName='Main')  # v1.03
            sheet=self.page.workbook.ActiveSheet;self.page.attach_controls()  # v1.03
            events=X02.Application.EnableEvents;X02.Application.EnableEvents=False  # v1.03
            try:sheet.Cells(5,5).Value=3;sheet.Cells(50,6).Value=1;sheet.Cells(61,6).Value=7  # v1.03
            finally:X02.Application.EnableEvents=events  # v1.03
        try:  # v1.03
            for excel in (False,True):  # v1.03
                path,_=self.page.save_for_download(ws=sheet,excel_charset=excel)  # v1.03
                if path.endswith('.zip'):  # v1.03
                    with zipfile.ZipFile(path) as z:raw=z.read(next(n for n in z.namelist() if n.endswith('.MLL_pcf')))  # v1.03
                else:raw=Path(path).read_bytes()  # v1.03
                text=raw.decode('cp1252' if excel else 'utf-8')  # v1.03
                self.assertIn('Anzahl der Ausgabe Kanäle: ¯3',text);self.assertEqual(len(self.page.save_warnings),1)  # v1.09: Issue 519
                records=[line.split('¯') for line in text.splitlines() if line.startswith('LED_Tab¯')]  # v1.03
                self.assertEqual(records[11][2],'7')  # v1.03
            self.assertEqual(int(sheet.Cells(5,5).Value),3);self.assertEqual(str(sheet.Cells(61,6).Value),'7')  # v1.03
        finally:self.page.delete_sheet(sheet)  # v1.03

    def test_zip_import_selected_all_and_cancel(self):  # v1.03
        from unittest.mock import Mock  # v1.03
        import zipfile  # v1.03
        from _web.timeline_tabs import duplicate_timeline  # v1.03
        names=['ZIP_Import_A','ZIP_Import_B'];copies=[]  # v1.03
        try:  # v1.03
            with self.page.activated():  # v1.03
                for name in names:copies.append(duplicate_timeline(self.page,self.ws,name))  # v1.03
            path,_=self.page.save_for_download(selected=copies,excel_charset=False)  # v1.03
            archive=Path(self.folder.name)/'import-choice.zip'  # v1.03
            if path.endswith('.zip'):archive.write_bytes(Path(path).read_bytes())  # v1.03
            else:  # v1.03
                with zipfile.ZipFile(archive,'w') as z:z.write(path,'timelines.MLL_pcf')  # v1.03
            for sh in copies:self.page.delete_sheet(sh)  # v1.03
            copies=[];before=[sh.Name for sh in self.page.workbook.sheets]  # v1.03
            chooser=Mock(return_value=None)  # v1.03
            self.assertEqual(self.page.load_upload(str(archive),select_timelines=chooser),([],[]));chooser.assert_called_once_with(names)  # v1.03
            self.assertEqual([sh.Name for sh in self.page.workbook.sheets],before)  # v1.03
            selected,skipped=self.page.load_upload(str(archive),select_timelines=lambda available:[names[1]])  # v1.03
            self.assertEqual(selected,[names[1]]);self.assertEqual(skipped,[]);self.assertIsNone(self.page.find_sheet(names[0]))  # v1.03
            existing=self.page.find_sheet(names[1]);version=existing.tksheet.version  # v1.03
            added,skipped=self.page.load_upload(str(archive),select_timelines=lambda available:available)  # v1.03
            self.assertEqual(added,[names[0]]);self.assertEqual(skipped,[names[1]])  # v1.03
            self.assertIs(self.page.find_sheet(names[1]),existing);self.assertEqual(existing.tksheet.version,version)  # v1.03
            with self.assertRaises(ValueError):self.page.load_upload(str(archive),select_timelines=lambda available:['Unbekannt'])  # v1.03
        finally:  # v1.03
            for name in names:  # v1.03
                sh=self.page.find_sheet(name)  # v1.03
                if sh is not None:self.page.delete_sheet(sh)  # v1.03

    def test_explicit_timeline_file_selection(self):  # v1.03
        from _web.timeline_tabs import duplicate_timeline  # v1.03
        import zipfile  # v1.03
        copies=[]  # v1.03
        try:  # v1.03
            with self.page.activated():  # v1.03
                self.page.use(self.ws)  # v1.03
                for name in ['Datei_Export_1','Datei_Export_2','Datei_Nicht_exportieren']:  # v1.03
                    copies.append(duplicate_timeline(self.page,self.ws,name))  # v1.03
            copies[1].Visible=False  # v1.03
            path,filename=self.page.save_for_download(selected=copies[:2])  # v1.03
            if filename.endswith('.zip'):  # v1.03
                with zipfile.ZipFile(path) as archive:  # v1.03
                    member=next(n for n in archive.namelist() if n.endswith('.MLL_pcf'))  # v1.03
                    target=Path(self.folder.name)/'selection.MLL_pcf';target.write_bytes(archive.read(member));path=str(target)  # v1.03
            self.assertEqual(self.page.sheet_names_in_file(path),['Datei_Export_1','Datei_Export_2'])  # v1.03
            with self.assertRaises(ValueError):self.page.save_for_download(selected=[])  # v1.03
            with self.assertRaises(ValueError):self.page.save_for_download(selected=[self.page.sheet('Languages')])  # v1.03
        finally:  # v1.03
            for sh in copies:  # v1.03
                sh.Visible=True  # v1.03
                self.page.delete_sheet(sh)  # v1.03

    def test_example_delete_translations(self):  # v1.03
        from _web.web_i18n import load_catalog,use_language,tr  # v1.03
        catalog=load_catalog()  # v1.03
        for key in ['Geladene Beispiele löschen','Eigene, geänderte und ältere Beispiele ohne Herkunftskennzeichnung bleiben erhalten.','Keine unveränderten, gekennzeichneten Beispiele zum Löschen vorhanden.','Diese geladenen Beispiele löschen? Eigene und geänderte Timelines bleiben erhalten.']:  # v1.03
            for language in range(7):  # v1.03
                with self.subTest(key=key,language=language),use_language(language):  # v1.03
                    self.assertTrue(catalog[key][language])  # v1.03
                    self.assertEqual(tr(key),catalog[key][language])  # v1.03

    def test_loaded_examples_delete_only_unmodified_originals(self):  # v1.03
        from _web.timeline_tabs import duplicate_timeline  # v1.03
        collection=self.page.example_collections()[0][0]  # v1.03
        added,_=self.page.load_examples([collection])  # v1.03
        self.assertGreaterEqual(len(added),2)  # v1.03
        changed=self.page.find_sheet(added[0])  # v1.03
        changed.tksheet.setColorAt(50,4,'#123456')  # v1.03
        with self.page.activated():  # v1.03
            self.page.use(changed)  # v1.03
            own=duplicate_timeline(self.page,changed,'Eigene_Testkopie')  # v1.03
        self.assertNotIn(changed,self.page.loaded_examples())  # v1.03
        self.assertNotIn(own,self.page.loaded_examples())  # v1.03
        self.assertNotIn('loaded_example',own.persistent_controls_dict)  # v1.03
        unchanged=self.page.find_sheet(added[1]);unchanged.Visible=False  # v1.03
        self.assertIn(unchanged,self.page.loaded_examples())  # v1.03
        before=changed.persistent_controls_dict['loaded_example'].copy()  # v1.03
        _,skipped=self.page.load_examples([collection])  # v1.03
        self.assertIn(changed.Name,skipped)  # v1.03
        self.assertEqual(changed.persistent_controls_dict['loaded_example'],before)  # v1.03
        names={ws.Name for ws in self.page.loaded_examples()}  # v1.03
        count=self.page.delete_loaded_examples(names)  # v1.03
        self.assertEqual(count,len(names))  # v1.03
        self.assertIn(changed,self.page.workbook.sheets)  # v1.03
        self.assertIn(own,self.page.workbook.sheets)  # v1.03
        self.assertIn(self.ws,self.page.workbook.sheets)  # v1.03
        for ws in (changed,own):self.page.delete_sheet(ws)  # v1.03

    def test_original_activation_macros_integer_start_points(self):  # v1.03
        from pattgen import M13_Goto_Act as M13,M06_Goto_Graph as M06  # v1.03
        with patch.object(M06,'Goto_Start_Points',4):  # v1.03
            text,_=M13.Get_Counter_Act_Macro('CF_ROTATE, 30 Sek',0)  # v1.03
            self.assertIn(', 4)',text)  # v1.03
            self.assertIn(', 4)',M13.Get_RandomB_Act_Macro('CF_ROTATE, 30 Sek'))  # v1.03
            for flag in (' | CF_RANDOM',' | CF_ROTATE',' | CF_PINGPONG'):  # v1.03
                text,local=M13.Get_RandTimeAct_Macro('5 Sek, 120 Sek',0,flag)  # v1.03
                self.assertIn(', 4)',text)  # v1.03
                self.assertIn('Random(#LocInCh',text)  # v1.03
                self.assertEqual(local,1)  # v1.03

    def test_v38_invalid_activation_is_not_written(self):  # v1.03
        from unittest.mock import Mock  # v1.03
        p=Pattern(goto_mode=GotoActivation.COUNTER,activation_timeout='2 Min.')  # v1.03
        editor=engine(p);editor.on_change=Mock()  # v1.03
        editor.commit()  # v1.03
        editor.on_change.assert_not_called()  # v1.03
        p.activation_timeout='30 Sek'  # v1.03
        editor.commit()  # v1.03
        editor.on_change.assert_called_once_with(p)  # v1.03

    def test_v38_translations(self):  # v1.03
        from _web.web_i18n import load_catalog,use_language,tr  # v1.03
        catalog=load_catalog()  # v1.03
        for key in ['Eingang invertieren','Reset, wenn lange betätigt','Am Ende wieder von vorne beginnen','Auf- und Abzähler (Richtung am Ende umkehren)','Ungültige Aktivierungszeit. Erlaubt sind 0 bis 1048560 ms, z. B. 30 Sek oder 2 Min.','Diese Zeile nutzt die Aktivierung der vorangegangenen Zeile.','Minimale Zeit','Maximale Zeit']:  # v1.03
            for language in range(7):  # v1.03
                with self.subTest(key=key,language=language),use_language(language):  # v1.03
                    self.assertTrue(catalog[key][language])  # v1.03
                    self.assertEqual(tr(key),catalog[key][language])  # v1.03

    def test_v38_activation_roundtrip(self):  # v1.03
        from _web.timeline_bridge import activation  # v1.03
        before=read_pattern(self.page,self.ws);p=deepcopy(before)  # v1.03
        p.goto_mode=GotoActivation.COUNTER  # v1.03
        p.activation_flags='CF_RESET_LONG | CF_ROTATE | CF_SKIP0'  # v1.03
        p.activation_timeout='1,5 Min'  # v1.03
        p.steps[0].goto='S';p.steps[1].goto='SE'  # v1.03
        write_pattern(self.page,self.ws,p,before)  # v1.03
        q=read_pattern(self.page,self.ws)  # v1.03
        self.assertEqual(q.activation_flags,p.activation_flags)  # v1.03
        self.assertEqual(q.activation_timeout,'1.5 Min')  # v1.03
        e=engine(q);text,error=e.transfer_text()  # v1.03
        self.assertFalse(error)  # v1.03
        self.assertIn('CF_RESET_LONG | CF_ROTATE | CF_SKIP0',text)  # v1.03
        self.assertIn('New_Local_Var()',text)  # v1.03
        self.assertIn('#LED',text)  # v1.03
        self.assertEqual(e.transfer_columns()['InCnt'],'1')  # v1.03
        q.activation_timeout='2 Min.'  # v1.03
        self.assertTrue(e.activation_issues())  # v1.03
        self.assertIsNone(e.transfer_text()[0])  # v1.03
        for value,result in [('2 Min',120000),('1,3 Min',78000),('17.476 Min',1048560),('17.4761 Min',None)]:  # v1.03
            self.assertEqual(e.parse_duration(value),result)  # v1.03

    def test_zero_duration_matches_original(self):  # v1.03
        from ExcelAPI import XLA_Application as X02  # v1.03
        from pattgen import M02_Main as M02  # v1.03
        with self.page.activated():  # v1.03
            self.page.use(self.ws)  # v1.03
            with patch.object(X02.Application,'EnableEvents',False):  # v1.03
                self.ws.Cells(28,6).Value='60 Sek'  # v1.03
                self.ws.Cells(28,7).Value='0 ms'  # v1.03
            original=str(M02.Calc_TimesStr(X02.Range('F28:G28'),X02.Range('Mode')))  # v1.03
            self.assertNotIn('!Error',original)  # v1.03
            self.assertIn('0 ms',original)  # v1.03
        editor=engine(Pattern(channels=1,steps=[Step(duration='60 Sek',values=['1']),Step(duration='0 ms',values=['1'])]))  # v1.03
        self.assertFalse(editor.duration_issues())  # v1.03
        self.assertEqual(editor.effective_durations(),[60000,0])  # v1.03
        for invalid in ('-1 ms','abc'):  # v1.03
            editor.pattern.steps[1].duration=invalid  # v1.03
            self.assertEqual([issue.column for issue in editor.duration_issues()],[1])  # v1.03

    def test_original_goto_parameter_dialog_and_validation(self):  # v1.03
        from headless.headless_pattgen import _description_number  # v1.03
        from _web.forms import pattern_params  # v1.03
        from ExcelAPI import XLA_Application as X02  # v1.03
        form=pattern_params.UserForm_Other()  # v1.03
        with self.page.activated():  # v1.03
            self.page.use(self.ws)  # v1.03
            meta=form.meta('Timeout')  # v1.03
            self.assertEqual(meta['max'],1048560)  # v1.03
            self.assertIsNone(pattern_params.check_param_value(meta,'5 Min'))  # v1.03
            self.assertIsNotNone(pattern_params.check_param_value(meta,'9000000'))  # v1.03
            with patch.object(pattern_params.wd,'call_in_loop',return_value=['0','30 Sek']):  # v1.03
                form.Show_UserForm_Other('Flags,Timeout','Counter','Test')  # v1.03
            self.assertEqual(form.UserForm_Res,'Counter(0, 30 Sek)')  # v1.03
        self.assertEqual(_description_number(12.5),'12.5')  # v1.03

    def test_timeline_build(self):  # v1.03
        from _web import web_timeline  # v1.03
        with patch.object(web_timeline,'TimelineView') as view:  # v1.03
            result=web_timeline.build('ctrl','page','scale')  # v1.03
            self.assertIs(result,view.return_value)  # v1.03

    def test_original_random_goto_time_units(self):  # v1.03
        from ExcelAPI import XLA_Application as X02  # v1.03
        for name in ('RandomTime','RandomCount','RandomPingPong'):  # v1.03
            with self.page.activated():  # v1.03
                self.page.use(self.ws)  # v1.03
                with patch.object(X02.Application,'EnableEvents',False):  # v1.03
                    self.ws.Cells(13,5).Value=name+'(5 Sek, 2 Min)'  # v1.03
            pattern=read_pattern(self.page,self.ws)  # v1.03
            self.assertEqual((pattern.min_time,pattern.max_time),(5000,120000))  # v1.03

    def test_special_module_translations(self):  # v1.03
        import ast  # v1.03
        from _web import timeline_modules  # v1.03
        from _web.web_i18n import load_catalog, use_language, tr  # v1.03
        tree=ast.parse(Path(timeline_modules.__file__).read_text(encoding='utf-8'))  # v1.03
        keys={node.args[0].value for node in ast.walk(tree) if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=='tr' and node.args and isinstance(node.args[0],ast.Constant)}  # v1.03
        catalog=load_catalog()  # v1.03
        for key in keys:  # v1.03
            for language in range(7):  # v1.03
                with self.subTest(key=key,language=language),use_language(language):  # v1.03
                    self.assertTrue(catalog[key][language])  # v1.03
                    self.assertEqual(tr(key,maximum=11),catalog[key][language].format(maximum=11))  # v1.03

    def test_special_module_values_roundtrip(self):  # v1.03
        from _web.timeline_modules import module_values, write_modules  # v1.03
        mapping='8, 6, 7, 3, 0, 1, 2, 10, 11, 4, 5, 9'  # v1.03
        values=module_values('Charlieplexing', '12', mapping, 'Schwellen', '100, 300, 900')  # v1.03
        write_modules(self.page,self.ws,values)  # v1.03
        self.assertEqual(tuple(str(self.ws.Cells(row,5).Value) for row in (15,16,17,18)),values)  # v1.03
        before=read_pattern(self.page,self.ws); changed=deepcopy(before)  # v1.03
        changed.name='Spezialmodul-Test'  # v1.03
        write_pattern(self.page,self.ws,changed,before)  # v1.03
        self.assertEqual(tuple(str(self.ws.Cells(row,5).Value) for row in (15,16,17,18)),values)  # v1.03
        write_modules(self.page,self.ws,('', '', '', ''))  # v1.03
        self.assertEqual(str(self.ws.Cells(18,5).Value),'')  # v1.03

    def test_special_module_invalid_values(self):  # v1.03
        from _web.timeline_modules import module_values  # v1.03
        for address,assignment,analog,thresholds in [('256','','Aus',''),('1.5','','Aus',''),('0','1,2','Aus',''),('0',','.join(['12']*12),'Aus',''),('0','','Schwellen','1'),('0','','Schwellen','1,-1'),('0','','Schwellen',','.join(['1']*11))]:  # v1.03
            with self.subTest(address=address,assignment=assignment,thresholds=thresholds):  # v1.03
                with self.assertRaises(ValueError):module_values('',address,assignment,analog,thresholds)  # v1.03
        self.assertEqual(module_values('','','','Ein','')[3],'1')  # v1.03

    def test_edit_roundtrip_and_original_calculation(self):  # v1.00
        before=read_pattern(self.page,self.ws);p=deepcopy(before)  # v1.00
        p.name='Neue Timeline';p.steps[0].duration='500 ms';p.steps[0].values[0]='123'  # v1.00
        write_pattern(self.page,self.ws,p,before)  # v1.00
        q=read_pattern(self.page,self.ws)  # v1.00
        self.assertEqual(q.name,p.name)  # v1.00
        self.assertEqual(q.steps[0].values[0],'123')  # v1.00
        self.assertEqual(q.steps[0].duration,'500 ms')  # v1.00
        self.assertIn('Pattern',str(self.ws.Cells(20,5).Value))  # v1.00
        self.assertNotIn("[''",str(self.ws.Cells(20,5).Value))  # v1.00

    def test_original_hidden_settings_are_preserved(self):  # v1.00
        from ExcelAPI import XLA_Application as X02  # v1.00
        with self.page.activated():  # v1.00
            self.page.use(self.ws)  # v1.00
            with patch.object(X02.Application,'EnableEvents',False):  # v1.00
                self.ws.Cells(2,5).Value=7  # v1.00
                self.ws.Cells(4,5).Value='SI_9'  # v1.00
                self.ws.Cells(15,5).Value='SPECIAL_TEST'  # v1.00
                self.ws.Cells(17,5).Value='eigene Zuordnung'  # v1.00
        before=read_pattern(self.page,self.ws);p=deepcopy(before);p.steps[0].duration='1000'  # v1.00
        write_pattern(self.page,self.ws,p,before)  # v1.00
        self.assertEqual(self.ws.Cells(2,5).Value,7)  # v1.00
        self.assertEqual(self.ws.Cells(4,5).Value,'SI_9')  # v1.00
        self.assertEqual(self.ws.Cells(15,5).Value,'SPECIAL_TEST')  # v1.00
        self.assertEqual(self.ws.Cells(17,5).Value,'eigene Zuordnung')  # v1.00

    def test_goto_and_random_time_settings_are_written(self):  # v1.00
        before=read_pattern(self.page,self.ws);p=deepcopy(before)  # v1.00
        p.goto_mode=GotoActivation.RANDOM_TIME;p.min_time=2000;p.max_time=9000  # v1.00
        p.steps[0].goto='S';p.steps[1].goto='E'  # v1.00
        write_pattern(self.page,self.ws,p,before)  # v1.00
        self.assertEqual(self.ws.Cells(12,5).Value,1)  # v1.00
        self.assertEqual(self.ws.Cells(13,5).Value,'RandomTime(2000,9000)')  # v1.00
        q=read_pattern(self.page,self.ws)  # v1.00
        self.assertEqual(q.goto_mode,p.goto_mode)  # v1.00
        self.assertEqual((q.min_time,q.max_time),(2000,9000))  # v1.00

    def test_export_file_contains_values_and_colors(self):  # v1.00
        before=read_pattern(self.page,self.ws);p=deepcopy(before)  # v1.00
        p.name='TimelineDatei';p.steps[0].duration='750';p.steps[0].values[0]='111'  # v1.00
        p.channel_defs[0].name='Rot';p.channel_defs[0].background='#FF0000';p.channel_defs[0].foreground='#FFFFFF'  # v1.00
        write_pattern(self.page,self.ws,p,before)  # v1.00
        path,name=self.page.save_for_download(self.ws)  # v1.00
        text=Path(path).read_text(encoding=self.page.file_encoding(path))  # v1.00
        self.assertIn('TimelineDatei',text)  # v1.00
        self.assertIn('LED_Tab¯Rot¯111',text)  # v1.00
        self.assertIn('Dauer¯750',text)  # v1.00
        self.assertIn('i255',text)  # v1.00
        self.assertEqual(read_pattern(self.page,self.ws).channel_defs[0].foreground.upper(),'#FFFFFF')  # v1.03
        self.assertNotIn("[''",text)  # v1.00

    def test_shrinking_columns_clears_previous_values(self):  # v1.00
        before=read_pattern(self.page,self.ws);p=deepcopy(before)  # v1.00
        p.steps=p.steps[:2]  # v1.00
        write_pattern(self.page,self.ws,p,before)  # v1.00
        self.assertEqual(self.ws.Cells(50,8).Value,'')  # v1.00
        self.assertEqual(self.ws.Cells(52,9).Value,'')  # v1.00


    def test_saved_file_reloads_through_original_loader(self):  # v1.00
        before=read_pattern(self.page,self.ws);p=deepcopy(before)  # v1.00
        p.name='DateiTest';p.steps[0].duration='750';p.steps[0].values[0]='111'  # v1.00
        p.channel_defs[0].background='#FF0000';p.channel_defs[0].foreground='#FFFFFF'  # v1.00
        write_pattern(self.page,self.ws,p,before)  # v1.00
        path,name=self.page.save_for_download(self.ws)  # v1.00
        text=Path(path).read_bytes().decode(self.page.file_encoding(path))  # v1.00
        text=text.replace('SheetName¯Main','SheetName¯TimelineRoundtrip',1)  # v1.00
        copy=Path(self.folder.name)/'roundtrip.MLL_pcf';copy.write_bytes(text.encode('utf-8'))  # v1.00
        self.page.load_upload(str(copy))  # v1.00
        loaded=self.page.find_sheet('TimelineRoundtrip')  # v1.00
        self.assertIsNotNone(loaded,(text.splitlines()[0],[s.Name for s in self.page.workbook.sheets]))  # v1.00
        q=read_pattern(self.page,loaded)  # v1.00
        self.assertEqual(q.name,'DateiTest')  # v1.00
        self.assertEqual(q.steps[0].values[0],'111')  # v1.00
        self.assertEqual(q.steps[0].duration,'750')  # v1.00
        self.assertEqual(q.channel_defs[0].background.upper(),'#FF0000')  # v1.00
        self.assertEqual(q.channel_defs[0].foreground.upper(),'#FFFFFF')  # v1.03

    def test_goto_combinations_match_original_calculation(self):  # v1.03
        from ExcelAPI import XLA_Application as X02  # v1.03
        from pattgen.M02_Main import Calculate_Goto  # v1.03
        tokens=['S','P','E','SP','PE','PG1','SPG2','SPEG2','G62']  # v1.03
        before=read_pattern(self.page,self.ws);p=deepcopy(before);p.channels=3  # v1.03
        p.goto_mode=GotoActivation.BUTTONS;p.steps=[Step(duration='500',goto=t,values=['1']*3) for t in tokens]  # v1.03
        write_pattern(self.page,self.ws,p,before)  # v1.03
        with self.page.activated():  # v1.03
            self.page.use(self.ws)  # v1.03
            raw=Calculate_Goto(3,1,X02.CRange((47,6),(47,14),ws=self.ws),X02.CRange((50,6),(52,14),ws=self.ws))  # v1.03
        original=[int(x) for x in raw.strip().strip(',').split(',')]  # v1.03
        e=engine(p);self.assertEqual(e.encoded_goto(),original)  # v1.03
        self.assertEqual(e.goto_token(start=True,position=True,end=True,jump=2),'SPEG2')  # v1.03
        for token in ['G','G0','G63','G999','G-1','GX']:  # v1.03
            with self.assertRaises(ValueError):e.goto_value(token,1)  # v1.03

    def test_counter_and_random_button_parameters_roundtrip(self):  # v1.03
        from _web.timeline_bridge import activation  # v1.03
        for mode in [GotoActivation.COUNTER,GotoActivation.RAND_BUTTON]:  # v1.03
            before=read_pattern(self.page,self.ws);p=deepcopy(before)  # v1.03
            p.goto_mode=mode;p.activation_flags='CF_ROTATE';p.activation_timeout='5 Sec'  # v1.03
            p.channels=3;p.bits=4;p.steps=[Step(duration='500',goto=g,values=['1']*3) for g in ['','E','S','E']]  # v1.03
            write_pattern(self.page,self.ws,p,before);q=read_pattern(self.page,self.ws)  # v1.03
            self.assertEqual(q.activation_flags,'CF_ROTATE');self.assertEqual(q.activation_timeout,'5 Sek')  # v1.03
            self.assertEqual(activation(q),mode.value+'(CF_ROTATE,5 Sek)')  # v1.03
            old=deepcopy(q);q.name='Unveränderte Parameter';write_pattern(self.page,self.ws,q,old)  # v1.03
            self.assertEqual(str(self.ws.Cells(10,5).Value).count('PM_NORMAL'),1)  # v1.03
            self.assertEqual(str(self.ws.Cells(13,5).Value),mode.value+'(CF_ROTATE,5 Sek)')  # v1.03

    def test_existing_activation_parameters_survive_unrelated_edit(self):  # v1.00
        from ExcelAPI import XLA_Application as X02  # v1.00
        with self.page.activated():  # v1.00
            self.page.use(self.ws)  # v1.00
            with patch.object(X02.Application,'EnableEvents',False):  # v1.00
                self.ws.Cells(12,5).Value=1  # v1.00
                self.ws.Cells(13,5).Value='Counter(CF_ROTATE,5000)'  # v1.00
        before=read_pattern(self.page,self.ws);p=deepcopy(before);p.name='CounterTest'  # v1.00
        write_pattern(self.page,self.ws,p,before)  # v1.00
        self.assertEqual(self.ws.Cells(13,5).Value,'Counter(CF_ROTATE,5000)')  # v1.00


class ZLanguageTests(unittest.TestCase):  # v1.00
    def test_all_new_texts_with_real_translator(self):  # v1.00
        import csv  # v1.00
        from _web.web_i18n import use_language,tr  # v1.00
        # catalog={r[0]:r for r in csv.reader((Path(__file__).parent/'csv/Web_Languages.csv').open(encoding='utf-8-sig'),delimiter=';') if r}  # v1.00  # v1.08 (entfallen)
        from _web.web_i18n import catalog_rows  # v1.08
        catalog={r[0]:r for r in catalog_rows()}  # v1.08
        keys=['Abbrechen', 'Abschaltung blockieren', 'Aktiviert nach einer zufälligen Zeit den nächsten Startpunkt.', 'Aktiviert nach einer zufälligen Zeit einen zufälligen Startpunkt.', 'Anzahl der benötigten Ausgabekanäle. Jeweils drei pro WS2811/WS2812; 1 bis 255 zulässig.', 'Art des Ablaufs (Mode)', 'Aus', 'Ausgabekanäle', 'Beginnt langsam, wird in der Mitte schneller und läuft am Ende weich aus.', 'Bezeichnung', 'Bild einfügen', 'Bitte eine Dauer für den Ablauf eingeben.', 'Blatt', 'Blau', 'Darstellung', 'Das Blatt wurde inzwischen geändert. Der Timeline-Editor wird neu geladen.', 'Datenbytes (vorläufig): {count}', 'Dauer (ms)', 'Der zuletzt gedrückte Taster wählt den Startpunkt; erneutes Drücken startet erneut.', 'Die Spalte enthält ein Sequenzende.', 'Die Spalte enthält ein Sprungziel. {count} andere Sprünge verweisen darauf.', 'Die Spalte enthält einen Sequenzstart.', 'Durchgehender Ablauf als eine einzelne Sequenz.', 'Ein', 'Ein Tastendruck aktiviert einen zufälligen Startpunkt. Keine Schaltzeiten nötig.', 'Ein einmalig eingegebener Ablauf setzt sich automatisch im selben Rhythmus fort. Das spart Eingabearbeit und Flash-Speicher bei wiederkehrenden Takten.', 'Ein/Aus', 'Einmal-Taster', 'Einmalig, Abbruch möglich', 'Einmalig, Neustart möglich', 'Einmalig, unterbrechungsfrei', 'Einstellungen ausblenden', 'Einstellungen einblenden', 'Ergebnis kopieren', 'Erzeugtes MobaLedLib Pattern', 'Es werden nur vorhandene Sprungziele angeboten.', 'Export zu ProgGen', 'Farbe entfernen', 'Farbe setzen', 'Fasst mehrere Zustände auf einer Adresse zusammen.', 'Für Zufallssprung, Zufallstakt und Zufallstakt-Pendel', 'Grafische Anzeige', 'Grün', 'HSV-Werte statt RGB-Werte verwenden', 'Helligkeit', 'Helligkeit inaktiv', 'Helligkeitswerte', 'Hintergrundfarbe der Bezeichnung', 'Import von ProgGen', 'Kanal-Nr.', 'Kehrt die Wirkung des Steuereingangs um: Aus wird zu Ein und Ein wird zu Aus.', 'Kein Sprung', 'Letzte Spaltenoperation rückgängig', 'Makroname', 'Maximal 148 Spalten sind im Pattern-Dateiformat möglich.', 'Maximale Helligkeit', 'Maximale Zeit (ms)', 'Mehr Stufen ermöglichen feinere Übergänge, benötigen aber mehr Speicher. 2 = Ein/Aus; 4 = 25-%-Schritte; 256 = maximale Feinheit.', 'Mindestens eine Timeline-Spalte muss erhalten bleiben.', 'Minimale Helligkeit', 'Minimale Zeit (ms)', 'Neues Blatt', 'Noch kein Sprungziel vorhanden. Markiere zuerst eine Spalte als Sprungziel.', 'Nur für Taster, Einmal-Taster und Schalter.', 'Optionen', 'Profioption: Die drei Kanäle stehen für H, S und V, jeweils 0 bis 255.', 'RGB-Kanäle darstellen', 'RGB-LED (WS2811 oder WS2812)', 'Richtungswechsel, endlos', 'Rot', 'Sanft beschleunigen und abbremsen', 'Schalter', 'Schaltzeiten', 'Schaltzustand umkehren', 'Spalte danach einfügen', 'Spalte davor einfügen', 'Spalte löschen', 'Spalte {number} löschen?', 'Spaltenoperation wiederholen', 'Spezialmodus', 'Springen zu Sprungziel {number}', 'Springen zu …', 'Springt zu den gespeicherten Zielen der darüberliegenden TmpVar-Zeile.', 'Sprungziel {number}  ·  Spalte {column}', 'Sprünge zu einem gelöschten Ziel werden entfernt. Andere Sprünge behalten ihr Ziel.', 'Start-Kanal', 'Startpunkt 0 ignorieren', 'Startpunkte', 'Startpunkte aktivieren', 'Startpunkte im Ablauf (Goto)', 'Steuert Startpunkte über einen Zähler; ein Timeout setzt ihn auf 0.', 'Steuerung des Ablaufs (Flags)', 'Taster', 'Test Pattern', 'Timeline-Editor', 'Timeline-Änderung konnte nicht gespeichert werden. Einzelheiten stehen im Protokoll.', 'Ungültige Dauer. Bitte eine positive Zeit in ms oder z. B. 1 Sec eingeben.', 'Vom aktuellen Wert beginnen', 'Weicher Übergang', 'Wie Taster, aber wiederholtes Drücken wird ignoriert. Benötigt 2 Byte RAM.', 'Wie Zufallstakt, mit Richtungswechsel am Ende.', 'Wiedergabemodus', 'Zeit fehlt. Innerhalb des Zeitrhythmus müssen alle Felder ausgefüllt sein.', 'Zeit in ms oder z. B. 1 Sec / 1 Sek. Leere Folgefelder wiederholen den Zeitrhythmus.', 'Zeitangaben unvollständig oder ungültig. Bitte rote Felder korrigieren.', 'Zeitfehler zuerst korrigieren', 'Zielspeicher', 'Zufallssprung', 'Zufallstakt', 'Zufallstakt-Pendel', 'Zufallstaste', 'Zähler', 'gemeinsam', 'ohne (nur eine Sequenz)', 'separat', 'v0.37 Beta', '¼ Geschwindigkeit', 'Übernehmen', '⚠ {count} Zeitfehler: Bitte rot markierte Felder korrigieren.']  # v1.00
        for language in range(7):  # v1.00
            with use_language(language):  # v1.00
                for key in keys:  # v1.00
                    with self.subTest(language=language,key=key):  # v1.00
                        row=catalog[key]  # v1.00
                        self.assertTrue(row[language].strip())  # v1.00
                        values={'count':2,'number':1,'column':4}  # v1.00
                        self.assertEqual(tr(key,**values),row[language].format(**values))  # v1.00

class ZPictureLayoutTests(unittest.TestCase):  # v1.01
    def test_pictures_fit_columns_and_preserve_aspect_ratio_and_source(self):  # v1.02
        from _web.web_timeline import picture_layout  # v1.01
        shapes=[{'kind':'pic','url':str(i),'x':477.4+122*i,'y':1398.1+i,'w':52.7,'h':252.65} for i in range(8)]  # v1.01
        shapes+=[{'kind':'pic','url':'large_board','x':1453.9,'y':1404.3,'w':41.85,'h':114.7},{'kind':'pic','url':'small_board','x':1444.6,'y':1522.1,'w':58.9,'h':57.35}]  # v1.01
        original=deepcopy(shapes)  # v1.01
        pictures=picture_layout(shapes)  # v1.01
        for i,pic in enumerate(pictures):  # v1.01
            self.assertAlmostEqual(pic['x']+pic['w']/2,312+66*(1.5+2*i))  # v1.01
            self.assertEqual(pic['y'],0)  # v1.01
            before=next(p for p in original if p['url']==pic['url'])  # v1.01
            self.assertEqual(pic['w'],66)  # v1.02
            self.assertAlmostEqual(pic['h']/pic['w'],before['h']/before['w'])  # v1.02
        self.assertEqual([p['url'] for p in pictures[-2:]],['small_board','large_board'])  # v1.01
        self.assertEqual(shapes,original)  # v1.01
        for pic in picture_layout(shapes,step_width=80):  # v1.02
            self.assertEqual(pic['w'],80)  # v1.02

    def test_empty_pictures_and_nonpicture_shapes(self):  # v1.01
        from _web.web_timeline import picture_layout  # v1.01
        self.assertEqual(picture_layout([]),[])  # v1.01
        self.assertEqual(picture_layout([{'kind':'curve','x':0}]),[])  # v1.01

    def test_picture_renderer_is_inside_the_table_scroll_container(self):  # v1.01
        from nicegui import ui,context  # v1.01
        parents=[]  # v1.01
        def pictures(pattern):  # v1.01
            parents.append(context.slot.parent)  # v1.01
            ui.element('div')  # v1.01
        view=TimelineEditor(picture_renderer=pictures)  # v1.01
        try:  # v1.01
            self.assertEqual(len(parents),1)  # v1.01
            self.assertIn('timelinebox',parents[0]._classes)  # v1.01
        finally:  # v1.01
            view.root.delete()  # v1.01


if __name__=='__main__':  # v1.00
    unittest.main()  # v1.00
