# Datei-Version: 1.02 (2026-12-04) - test_timeline_v37.py
# Name: test_timeline_v37.py
# Path: test_timeline_v37.py
# Version: 1.02
# Last Update: 2026-12-04
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.02 2026-12-04 moosbewohner: Proportionale Bildskalierung auf Spaltenbreite und unveränderte Quelle prüfen.
#   1.01 2026-12-04 moosbewohner: Bildspalten, Größen und gemeinsamer Bildlauf mit der Timeline geprüft.
#   1.00 2026-12-04 moosbewohner: V37-Referenzen und echte WebMLL-Dateianbindung geprüft.
import os  # v1.00
import tempfile  # v1.00
import unittest  # v1.00
from copy import deepcopy  # v1.00
from pathlib import Path  # v1.00
from unittest.mock import patch  # v1.00
import no_tk  # v1.00
no_tk.install(force=True)  # v1.00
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
        catalog={r[0]:r for r in csv.reader((Path(__file__).parent/'csv/Web_Languages.csv').open(encoding='utf-8-sig'),delimiter=';') if r}  # v1.00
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
#     def test_pictures_are_centered_under_even_columns_without_changing_size(self):  # v1.01  # v1.02 (entfallen)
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
#             self.assertEqual((pic['w'],pic['h']),(before['w'],before['h']))  # v1.01  # v1.02 (entfallen)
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
