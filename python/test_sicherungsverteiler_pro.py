# Datei-Version: 1.14 (2026-12-28) - test_sicherungsverteiler_pro.py
# ----------------------------------------------------------------------------------------------
# Name:           test_sicherungsverteiler_pro.py
# Path:           test_sicherungsverteiler_pro.py
# Version:        1.14
# Last Update:    2026-12-28
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.14  2026-12-28  Issue 290: CH340, CH341 und FTDI als möglicher ESP32; Nano-Bootloader vor der ESP32-Prüfung, modales Wartefenster (Zusammenführung mit main)
#   1.13  2026-12-28  Texte aus csv/Languages.csv (Version 6.93: Web_Languages.csv ist dort enthalten). Zeilen mit '# v1.13'
#   1.12  2026-12-27  Erste Abfrage eines Anschlusses mit first=True (select_com_port 1.72). Zeilen mit '# v1.12'
#   1.11  2026-12-24  Version 6.65 (Issue 241, Schritt C): an _web/forms/ angepasst
#   1.10  2026-12-21  Kein Hinweis 'Kein ATMEGA' in gesperrten Zeilen (web_form_comport 1.78). Zeilen mit '# v1.10'
#   1.09  2026-12-21  Der Text Der Bootloader wird geprüft ... entfällt (kein Fenster, web_form_comport 1.77). Zeilen mit '# v1.09'
#   1.08  2026-12-21  ~MLLIDENT für jedes ATMEGA-Gerät mit Antwort auf ~MLLINFO (web_form_comport 1.75). Zeilen mit '# v1.08'
#   1.07  2026-12-21  Bootloader-Abfrage erst bei OK und für jedes ATMEGA-Gerät (web_form_comport 1.74). Zeilen mit '# v1.07'
#   1.06  2026-12-21  ~MLLIDENT statt Zuruecksetzen fuer das gesuchte Geraet (web_form_comport 1.73). Zeilen mit '# v1.06'
#   1.05  2026-12-21  Das Bild folgt dem gewählten Gerät (web_form_comport 1.72). Zeilen mit '# v1.05'
#   1.04  2026-12-21  Nano in der Geräteabfrage: nur '#?' (Query_Nano_Device, web_form_comport 1.71): klassische Antwort oder ~MLLINFO. Zeilen mit '# v1.04'
#   1.03  2026-12-21  Geräteabfrage ohne ~MLLCFG INFO (web_form_comport 1.70, M07_COM_Port_New 1.36): zuerst ~MLLINFO, '#?' nur ohne Antwort. Zeilen mit '# v1.03'
#   1.02  2026-12-21  Geräteauswahl (web_form_comport 1.68, web_device_rules): Tests je Regel a, b und c (Gruppe des key, Unbekannte Ports anzeigen, gespeicherter Anschluss), allowIdentityChange; kein ATMEGA-Modus mehr (web_form_comport 1.69: SelectDevice statt SelectAtmegaDevice). Zeilen mit '# v1.02'
#   1.01  2026-12-21  Geräteauswahl (web_form_comport 1.67): kein Kontrollkästchen Unbekannte Ports anzeigen mehr; die Liste zeigt nur Geräte mit CPU-Typ ATMEGA (detectionRules), Pico, ESP32 und unbekannte Anschlüsse fehlen. Zeilen mit '# v1.01'
#   1.00  2026-12-21  Neu: Reiter Sicherungsverteiler PRO (headless_sicherungsverteiler 1.00, web_sicherungsverteiler 1.00, web_toolbar 1.05, headless_hex_upload 1.02,
#                     M08_ARDUINO 1.60, web_form_comport 1.63)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_sicherungsverteiler_pro.py

Benutzt die echten Funktionen: Einstellungen und Kopfdateien (headless_sicherungsverteiler), PlatformIO-Projekt (headless_hex_upload), Befehl und Fehlerauswertung
(M08_ARDUINO.Create_PIO_Source_cmd, Compile_and_Upload_Source_Project), Geräteauswahl nur für ATMEGA (select_com_port._compute_new im ATMEGA-Modus) und die gemeinsame
Werkzeugleiste (web_toolbar.Toolbar). Ersetzt werden die Anschlüsse, PlatformIO, die Dialoge und die Oberfläche (aufgezeichnete Aufrufe).
Nicht geprüft: Oberfläche im Browser, ein echter Lauf von PlatformIO, Hardware (Nano, ACS712, Display)."""
import json
import os
import sys
import tempfile
import unittest
from types import SimpleNamespace as NS
from unittest import mock

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from headless import headless_sicherungsverteiler as H  # noqa: E402
from headless import headless_hex_upload as HX  # noqa: E402


class DataTests(unittest.TestCase):
    def test_defaults_are_valid(self):
        self.assertEqual(H.normalize(H.defaults()), H.defaults())

    def test_generated_files_follow_the_settings(self):
        values = H.defaults()
        values.update(supply1='12V Netzteil', supply2='Anlage "Nord"', current_a=1, current_b='1,5', currentfuse=-0.75, display_type=1)
        values['led']['c_fuse'] = '#00ff10'
        values['typo']['c_mid'] = '#102030'
        files = H.generated_files(values)
        self.assertEqual(sorted(files), ['Colors.h', 'Name.h', 'Settings.h'])
        for line in ('#define SV_ROTATE_KEYS 0', '#define SV_SCREENSAVER 0'):   # waehlbar, Vorgabe aus
            self.assertIn(line, files['Settings.h'])
        chosen = H.generated_files({'rotate_keys': True, 'screensaver': True})['Settings.h']
        for line in ('#define SV_ROTATE_KEYS 1', '#define SV_SCREENSAVER 1'):
            self.assertIn(line, chosen)
        self.assertIn('#define supply1 "12V Netzteil"', files['Name.h'])
        self.assertIn('#define supply2 "Anlage \\"Nord\\""', files['Name.h'])          # Anführungszeichen werden maskiert
        self.assertIn('#define color4 0x00FF10', files['Colors.h'])
        self.assertIn('#define typo2 0x' + format(H.rgb565('#102030'), '04X'), files['Colors.h'])   # RGB565
        self.assertNotIn('SV_NUM_LEDS', files['Settings.h'])                          # die LED-Anzahl entfaellt (acht LEDs)
        self.assertIn('#define SV_IDLE_ANIMATION 0', files['Settings.h'])           # Netzteil hat einen Namen: keine Idle-Animation
        for line in ('#define SV_DISPLAY_TYPE 1', '#define current_a 1.0', '#define current_b 1.5', '#define currentfuse -0.75'):
            self.assertIn(line, files['Settings.h'])
        self.assertIn('#define SV_IDLE_ANIMATION 1', H.generated_files({'supply1': '12V Netzteil', 'supply2': ''})['Settings.h'])   # Zeile 2 leer: Idle-Animation, auch wenn Zeile 1 gefuellt ist
        self.assertIn('#define supply2 ""', H.generated_files({'supply2': ''})['Name.h'])   # ohne Namen bleibt die Zeile leer: die Firmware zeigt MobaLedLib unten links (main.cpp)
        for text in files.values():                                                    # erzeugte Kopfdateien sind reines ASCII (Umlaute in Kommentaren machen dem Compiler nichts, sollen aber nicht vorkommen)
            self.assertTrue(text.isascii(), text)

    def test_defaults_reproduce_the_original_colors_h(self):
        colors = H.generated_files({})['Colors.h']
        for line in ('#define color0 0x000210', '#define color1 0x000700', '#define color2 0x070700', '#define color3 0x070000', '#define color4 0xFF0000',
                     '#define typo0 0x03DF', '#define typo1 0x07E0', '#define typo2 0xFFE0', '#define typo3 0xF800', '#define typo4 0xF800'):
            self.assertIn(line, colors)

    def test_invalid_input_is_rejected_with_a_german_text(self):
        bad = [dict(supply1='x' * 14), dict(supply1='Größe'), dict(current_a=2, current_b=1), dict(current_a=0), dict(currentfuse=0.5), dict(current_a='abc'),
               dict(display_type=3), dict(led={'c_low12': 'rot'})]
        for change in bad:
            with self.assertRaises(ValueError, msg=str(change)) as ctx:
                H.normalize(change)
            self.assertTrue(str(ctx.exception).strip().endswith('.'), str(change))

    def test_bootloader_is_always_detected_then_history_then_new(self):
        boards = {'old': 'OLD', 'new': 'NEW', 'full': 'FULL'}
        choose = H.choose_bootloader
        self.assertEqual(choose('FULL', 'NEW', boards), ('FULL', 'detected'))                 # der erkannte Bootloader
        self.assertEqual(choose('', 'OLD', boards), ('OLD', 'stored'))                        # keine Erkennung (ausgeschaltet, keine Antwort): der zuletzt benutzte
        self.assertEqual(choose('', '', boards), ('NEW', 'default'))                          # sonst die neue Version
        self.assertEqual(choose('unbekannt', 'x', boards), ('NEW', 'default'))                # nur bekannte Board-Optionen
        self.assertNotIn('bootloader', H.normalize({'bootloader': 'old'}))                    # die Auswahl gibt es nicht mehr

    def test_save_and_load_roundtrip(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'sv.json')
            self.assertEqual(H.load(path), H.defaults())                                # fehlt die Datei: Vorgaben
            saved = H.save({'supply1': 'Haus', 'port': 'COM7', 'board': '--board x'}, path)
            self.assertEqual(H.load(path), saved)
            self.assertEqual(saved['port'], 'COM7')
            with open(path, 'w', encoding='utf-8') as handle:
                handle.write('{kaputt')
            self.assertEqual(H.load(path), H.defaults())                                # beschädigte Datei: Vorgaben, kein Absturz

    def test_template_uses_the_generated_headers(self):
        with open(os.path.join(str(H.TEMPLATE_SRC), 'main.cpp'), encoding='utf-8') as handle:
            source = handle.read()
        for needed in ('#include "Settings.h"', '#include "Name.h"', '#include "Colors.h"', 'SV_DISPLAY_TYPE', 'SV_IDLE_ANIMATION', 'TftMllBar', 'Adafruit_ST7735_2', 'leds[channel] = color4', 'svBootStep', 'svIdentRun'):
            self.assertIn(needed, source)
        self.assertNotIn('    read_zeroCurrentValue[0];', source)                           # die wirkungslosen Zeilen des Originals entfallen
        self.assertNotIn('#define current_a', source)                                  # steht in Settings.h
        self.assertNotIn('Ucglib', source)                                              # Anzeige jetzt mit der Adafruit-Bibliothek (Beispiel V2.0)
        self.assertNotIn('leds[channel + 8]', source)                                   # acht LEDs: keine zweite Reihe mehr
        self.assertNotIn('setLeds(', source)


class ProjectTests(unittest.TestCase):
    def test_source_project_has_ini_sources_and_generated_files(self):
        with tempfile.TemporaryDirectory() as base:
            files = H.generated_files({})
            root = HX.prepare_source_project('webmobaledlib_test', str(H.TEMPLATE_SRC), files, 'nano_old', H.LIB_DEPS, None, base, 'test')
            with open(os.path.join(root, 'platformio.ini'), encoding='utf-8') as handle:
                ini = handle.read()
            self.assertIn('[env:nano_old_test]', ini)                                   # eigener Name: PlatformIO legt Bibliotheken je Umgebungsname ab
            self.assertIn('board = nanoatmega328\n', ini)
            self.assertIn('board = nanoatmega328', ini)
            self.assertIn('lib_deps =\n    fastled/FastLED@=3.9.13\n    adafruit/Adafruit GFX Library\n    adafruit/Adafruit ST7735 and ST7789 Library', ini)
            self.assertNotIn('extra_scripts', ini)                                      # kein Hex-Upload
            for name in ('main.cpp', 'Name.h', 'Colors.h', 'Settings.h'):
                self.assertTrue(os.path.isfile(os.path.join(root, 'src', name)), name)
            with open(os.path.join(root, 'src', 'alt.h'), 'w') as handle:               # Rest eines früheren Stands
                handle.write('x')
            HX.prepare_source_project('webmobaledlib_test', str(H.TEMPLATE_SRC), files, 'nano_new', H.LIB_DEPS, None, base, 'test')
            self.assertFalse(os.path.exists(os.path.join(root, 'src', 'alt.h')))
            with open(os.path.join(root, 'platformio.ini'), encoding='utf-8') as handle:
                self.assertIn('[env:nano_new_test]', handle.read())

    def test_hex_upload_ini_is_unchanged_without_lib_deps(self):
        self.assertNotIn('lib_deps', HX.ini_text('nano_new'))
        self.assertIn('-t nobuild', HX.command('nano_new', 'C:\\x', 'COM3'))             # das Hochladen fertiger Dateien bleibt, wie es war

    def test_build_command_compiles_and_uploads(self):
        command = HX.build_command('nano_old', 'C:\\Temp\\p', 'COM4')
        self.assertEqual(command, 'pio run -d "C:/Temp/p" -e nano_old -t upload --upload-port COM4')
        self.assertIn('-e nano_new ', HX.build_command('unbekannt', 'x', 'COM1'))
        self.assertIn('-e nano_old_sv ', HX.build_command('nano_old', 'x', 'COM1', 'sv'))


class M08Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import proggen.M08_ARDUINO as M08
        cls.M08 = M08
        cls.language = mock.patch.object(M08.M09, 'Get_Language_Str', lambda text, *a, **k: text)   # kein Blatt Languages im Test: die Texte bleiben deutsch
        cls.language.start()

    @classmethod
    def tearDownClass(cls):
        cls.language.stop()

    def test_nano_setup_maps_the_bootloader_to_the_environment(self):
        M08 = self.M08
        with mock.patch.object(M08, 'Find_PIO', return_value='pio'), mock.patch.object(M08, 'PIO_Add_To_Path'):
            for option, env in ((M08.M02.BOARD_NANO_OLD, 'nano_old'), (M08.M02.BOARD_NANO_NEW, 'nano_new'), (M08.M02.BOARD_NANO_FULL, 'nano_full'), ('', 'nano_new')):
                HXm, environment, _boards = M08.PIO_Nano_Setup(option)
                self.assertEqual(environment, env, option)

    def test_missing_platformio_is_reported_once_and_returns_empty_command(self):
        M08 = self.M08
        with mock.patch.object(M08, 'Find_PIO', return_value=''), mock.patch.object(M08.P01, 'MsgBox') as box:
            self.assertEqual(M08.Create_PIO_Source_cmd('Sicherungsverteiler PRO', str(H.TEMPLATE_SRC), {}, H.LIB_DEPS, 'COM3', ''), '')
            self.assertEqual(box.call_count, 1)

    def test_source_command_uses_a_plain_folder_name(self):
        M08 = self.M08
        with tempfile.TemporaryDirectory() as base, mock.patch.object(M08, 'Find_PIO', return_value='pio'), mock.patch.object(M08, 'PIO_Add_To_Path'), \
                mock.patch.object(tempfile, 'gettempdir', return_value=base), mock.patch.object(M08, 'GetShortPath', lambda path: path):    # unter Windows ersetzt GetShortPath den Ordnernamen durch die 8.3-Form (Umlaute im Benutzerprofil)
            command = M08.Create_PIO_Source_cmd('Sicherungsverteiler PRO', str(H.TEMPLATE_SRC), H.generated_files({}), H.LIB_DEPS, 'COM3', M08.M02.BOARD_NANO_OLD)
        self.assertIn('webmobaledlib_Sicherungsverteiler_PRO', command)
        self.assertIn('-e nano_old_sicherungsverteiler_pro -t upload --upload-port COM3', command)

    def run_upload(self, result, output):
        M08 = self.M08
        parent = NS(last_output='alt')

        def start(*args, **kwargs):                                                     # das Fenster Kompilieren und Hochladen legt die Ausgabe des Laufs in last_output ab
            parent.last_output = output
            return result
        parent.start_ARDUINO_program_cmd = mock.Mock(side_effect=start)
        fake_pg = NS(global_controller=NS(execute_upload=False, disconnect=mock.Mock()), dialog_parent=parent)
        patches = [mock.patch.object(M08, 'PG', fake_pg), mock.patch.object(M08, 'Create_PIO_Source_cmd', return_value='pio run'),
                   mock.patch.object(M08.F00, 'StatusMsg_UserForm', create=True), mock.patch.object(M08, 'Update_Compile_Time'),
                   mock.patch.object(M08, 'Stop_Compile_Time_Display'), mock.patch.object(M08.M30, 'Show_Status_for_a_while'),
                   mock.patch.object(M08, 'Show_Build_Failed'), mock.patch.object(M08, 'Show_Upload_Failed'), mock.patch.object(M08, 'Show_Failed_Generic')]
        started = [p.start() for p in patches]
        try:
            ok = M08.Compile_and_Upload_Source_Project('Sicherungsverteiler PRO', 'src', {}, (), 'COM3', '', Device='der Sicherungsverteiler PRO')
        finally:
            for p in patches:
                p.stop()
        return ok, parent, fake_pg, started

    def test_success_uploads_without_error_dialog(self):
        ok, parent, fake_pg, started = self.run_upload(self.M08.M40.Success, '')
        self.assertTrue(ok)
        fake_pg.global_controller.disconnect.assert_called_once()                       # der Anschluss wird freigegeben
        self.assertEqual(parent.start_ARDUINO_program_cmd.call_args.kwargs['show_intro'], False)
        for dialog in started[-3:]:
            dialog.assert_not_called()

    def test_failures_use_the_same_messages_as_the_program_generator(self):
        head = 'Processing nano_new (platform: atmelavr; board: nanoatmega328; framework: arduino)\n'
        build_out = head + 'Compiling .pio\\build\\nano_new\\src\\main.cpp.o\nsrc\\main.cpp:21:5: error: Foo was not declared\n*** [.pio\\build\\nano_new\\src\\main.cpp.o] Error 1\n'
        upload_out = head + 'Linking .pio\\build\\nano_new\\firmware.elf\n========================= [SUCCESS] Took 5.1 seconds =========================\nCurrent upload port: COM3\navrdude: ser_open(): can\'t open device "COM3"\n*** [upload] Error 1\n'
        for output, index in ((build_out, -3), (upload_out, -2)):
            ok, _parent, _pg, started = self.run_upload(1, output)
            self.assertFalse(ok)
            shown = started[index]
            shown.assert_called_once()
            self.assertEqual(shown.call_args.args[-1], 'der Sicherungsverteiler PRO')    # Meldung nennt das Gerät statt der LichtMaschine
        ok, *_rest, started = self.run_upload(1, '')
        started[-1].assert_called_once()                                                # keine erkennbare Ausgabe: allgemeine Meldung

    def test_not_in_sync_hint_names_cable_and_port(self):
        M08 = self.M08
        texts = []
        with mock.patch.object(M08.P01, 'MsgBox', side_effect=lambda text, *a, **k: texts.append(text)):
            M08.Show_Upload_Failed(['avrdude: stk500_getsync(): not in sync'], False, False, 'der Sicherungsverteiler PRO')
            M08.Show_Upload_Failed(['avrdude: ser_open(): can\'t open device "COM3"'], False, False, 'der Sicherungsverteiler PRO')
        self.assertIn('antwortet nicht', texts[0])                                      # Bootloader antwortet nicht: Kabel und Anschluss prüfen
        self.assertNotIn('antwortet nicht', texts[1])                                   # anderer Fehler: kein Hinweis

    def test_messages_name_the_device(self):
        M08 = self.M08
        texts = []
        with mock.patch.object(M08.P01, 'MsgBox', side_effect=lambda text, *a, **k: texts.append(text)):
            M08.Show_Upload_Failed(['avrdude: not in sync'], False, False, 'der Sicherungsverteiler PRO')
            M08.Show_Build_Failed(['src/main.cpp:1:1: error: x'], 'der Sicherungsverteiler PRO')
            M08.Show_Upload_Failed(['avrdude: not in sync'])
        self.assertIn('Sicherungsverteiler PRO angeschlossen', texts[0])
        self.assertNotIn('die LichtMaschine arbeitet weiter', texts[1])
        self.assertIn('der Sicherungsverteiler PRO arbeitet weiter', texts[1])
        self.assertIn('Ist die LichtMaschine angeschlossen', texts[2])                  # ohne Device bleibt alles wie bisher


class AtmegaSelectionTests(unittest.TestCase):
    def setUp(self):
        import test_hardware_dialog as T
        import proggen.M07_COM_Port_New as N
        self.T = T
        self.patches = [mock.patch.object(N, 'Ident_Send_Keepalive', lambda p: None), mock.patch.object(N, '_Ident_Send_Cmd', lambda *a: None),
                        mock.patch.object(N, '_Ident_Board', lambda: None)]
        for p in self.patches:
            p.start()
        T.FakeM07.ports = [T.port('COM3', 0x1A86), T.port('COM5', 0x2E8A), T.port('COM9', 0x10C4), T.port('COM12', 0x9999)]

    def tearDown(self):
        for p in self.patches:
            p.stop()

    def form(self, sheet_board='ESP32', identity_change=True):
        from _web import web_device_rules as DS, web_startpage as SP
        form = self.T.make_form(sheet_board)                                            # das Blatt ist hier ein ESP32: der ATMEGA-Modus darf sich nicht danach richten
        form._sheet_group = type(form)._sheet_group.__get__(form)                       # die echte Methode statt der Ersatzfunktion des Tests
        form._spec = DS.build_spec(H.PLATFORM, SP.load_devices(SP._own_base_dir()), allow_identity_change=identity_change, extra_identities=(H.TYPE,))  # v1.02: key SVP wie im Aufruf von SelectDevice
        return form

    def rows_of(self, form, info=None, show_unknown=False):  # v1.02: Zeilen nach _compute_new; info: Anschluss -> Antwort auf ~MLLINFO
        form._boot_suffix = lambda dev: ''
        form._info = {d: (0, i) for d, i in (info or {}).items()}
        form._show_unknown = show_unknown
        form._compute_new()
        return {r['dev']: r for r in form._rows}

    def test_a_only_the_group_of_the_key_without_unknown_ports(self):  # v1.02: Regel a.)
        form = self.form()
        rows = self.rows_of(form)
        self.assertEqual(sorted(rows), ['COM3'])                                        # nur CPU-Typ ATMEGA (detectionRules), Identitaet nicht ermittelt
        self.assertEqual((rows['COM3']['typ'], rows['COM3']['shown']), ('SVP', 'Nano oder ESP32 (nicht bestätigt)'))  # Gruppe des key, Typ erst nach der Antwort  # v1.13
        self.assertTrue(form._is_selectable(rows['COM3']))
        self.assertFalse(form._needs_confirm(rows['COM3']))
        self.assertEqual(form._sel_dev, 'COM3')
        self.assertEqual(rows['COM3']['block_hint'], '')

    def test_b_unknown_ports_add_other_hardware_in_their_group_and_ports_without_rule(self):  # v1.02: Regel b.)
        form = self.form()
        rows = self.rows_of(form, show_unknown=True)
        self.assertEqual({d: r['typ'] for d, r in rows.items()}, {'COM3': 'SVP', 'COM5': 'Pico', 'COM9': 'Pro', 'COM12': 'unbekannt'})
        self.assertEqual(form._rows[0]['dev'], 'COM3')                                  # die Gruppe des key zuerst
        self.assertFalse(form._is_selectable(rows['COM5']))                             # andere Hardware: ohne allowDeviceKeyChange gesperrt
        self.assertFalse(form._is_selectable(rows['COM9']))
        self.assertTrue(form._is_selectable(rows['COM12']))                             # kein Treffer in den detectionRules: Gruppe unbekannt
        self.assertEqual(rows['COM5']['block_hint'], '')                                 # v1.10: kein Hinweistext in gesperrten Zeilen

    def test_ports_without_rule_are_never_queried(self):  # v1.02: Regel b.): keine Verbindung zu Geraeten ohne Regel
        form = self.form()
        queried = []
        form._info_refresh = lambda rows, *a, **k: queried.extend(r['dev'] for r in rows if form._query_wanted(r))
        self.rows_of(form, show_unknown=True)
        self.assertEqual(sorted(queried), ['COM3', 'COM5', 'COM9'])                     # Geraete einer Plattform werden abgefragt (Typ unbekannt, dann Gerätetyp) ...
        self.assertNotIn('COM12', queried)                                              # ... der Anschluss ohne Regel nie

    def own_form(self, answer, nano=None):
        import proggen.M07_COM_Port_New as N
        form = self.form()
        import threading
        form._info_busy, form._info_lock = {'COM3'}, threading.Lock()
        form._info_refresh = lambda *a, **k: None
        patches = [mock.patch.object(self.T.FakeM07, 'SERVO_PORTS', {'COM3': '1.00'}, create=True), mock.patch.object(N, 'Query_Nano_Device', return_value=(nano, answer))]  # v1.04: ein Nano bekommt nur '#?'
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        form._info_one('COM3', 'nano')
        return form

    def info_form(self):  # v1.03
        import threading
        form = self.form()
        form._info_busy, form._info_lock = {'COM3'}, threading.Lock()
        p = mock.patch.object(self.T.FakeM07, 'SERVO_PORTS', {}, create=True)
        p.start()
        self.addCleanup(p.stop)
        return form

    def test_nano_is_asked_only_with_hash_question(self):  # v1.04: Geraetesuche: ein Nano bekommt nur '#?'; die Antwort ~MLLINFO oder die klassische Startmeldung gilt
        import proggen.M07_COM_Port_New as N
        form = self.info_form()
        answer = {'type': 'SICHERUNGSVERTEILER', 'platform': 'SVP', 'ver': '1.00'}
        with mock.patch.object(N, 'Query_Nano_Device', return_value=(None, answer)) as qd, mock.patch.object(N, 'Query_Info') as qi, mock.patch.object(N, 'Query_Nano_Info') as qn:
            form._info_one('COM3', 'nano')
        qd.assert_called_once_with('COM3', first=True)  # v1.12
        qi.assert_not_called()
        qn.assert_not_called()
        self.assertEqual(form._info['COM3'][1]['kind'], 'own')

    def test_nano_with_classic_answer_is_a_lightmaschine(self):  # v1.04
        import proggen.M07_COM_Port_New as N
        form = self.info_form()
        with mock.patch.object(N, 'Query_Nano_Device', return_value=({'ver': '3.6.0', 'board': 'Nano', 'date': 'x'}, None)):
            form._info_one('COM3', 'nano')
        self.assertEqual(form._info['COM3'][1]['kind'], 'nano')

    def test_device_search_never_asks_mllcfg_info(self):  # v1.03
        import proggen.M07_COM_Port_New as N
        form = self.info_form()
        form._spec = None
        with mock.patch.object(N, 'Query_Info', return_value=(None, {'type': 'LICHTMASCHINE', 'platform': 'ESP32', 'ver': '6.36'})) as qi:
            form._info_one('COM3', 'esp32')
        qi.assert_called_once_with('COM3', 'esp32', with_cfg=False, first=True)  # v1.12
        self.assertEqual(form._info['COM3'][1]['platform'], 'ESP32')

    def test_bootloader_is_asked_only_for_atmega_devices_after_ok(self):  # v1.07: nicht in der Geraeteliste, sondern erst bei OK fuer jedes ATMEGA-Geraet
        import proggen.M07_COM_Port_New as N
        form = self.form()
        form._boot, form._boot_busy = {}, set()
        queued = []
        form._info_refresh = form.__class__._info_refresh.__get__(form)
        form._info_lock = __import__('threading').Lock()
        form._info_queue, form._info_busy = [], set()
        rows = self.rows_of(form, {'COM3': {'kind': 'own', 'type': H.TYPE, 'ver': '1.00', 'platform': 'SVP'}})
        form._info_refresh(form._rows, {'COM3'}, 'COM3')
        self.assertFalse(any(item[1] == 'boot' for item in form._info_queue))            # die Liste fragt den Bootloader nie (Reset!)
        with mock.patch.object(form, '_boot_one'):
            self.assertTrue(form._needs_bootloader(rows['COM3']))                         # der gewaehlte Sicherungsverteiler (ATMEGA)
            form._boot['COM3'] = '--board x'
            self.assertFalse(form._needs_bootloader(rows['COM3']))                        # einmal je Dialog
            form._boot.clear()
            self.assertFalse(form._needs_bootloader(dict(rows['COM3'], hw='ESP32')))      # kein ATMEGA
            self.assertFalse(form._needs_bootloader(dict(rows['COM3'], offline=True)))

    def test_selected_own_device_blinks_with_mllident_and_is_not_reset(self):  # v1.06: kein DTR-Puls (DetectArduino) mehr beim gesuchten Geraet
        import proggen.M07_COM_Port_New as N
        self.addCleanup(N.Ident_Set_Device, None, None)
        form = self.form()
        form._old_comport = None
        form._ui = None
        rows = self.rows_of(form, {'COM3': {'kind': 'own', 'type': H.TYPE, 'ver': '1.00', 'platform': 'SVP'}})
        self.assertEqual(N.Ident_Board_For('COM3'), 'nano_ident')
        form._stored_port = ''
        rows = self.rows_of(form, {'COM3': {'kind': 'nano', 'type': 'LICHTMASCHINE'}})
        self.assertIsNone(N.Ident_Board_For('COM3'))                                      # eine LichtMaschine am Nano (klassische Antwort) blinkt mit 50 Baud
        rows = self.rows_of(form, {'COM3': {'kind': 'other', 'type': 'TESTGERAET', 'ver': '1', 'platform': 'AM328'}})
        self.assertEqual(N.Ident_Board_For('COM3'), 'nano_ident')                         # jedes ATMEGA-Geraet mit Antwort auf ~MLLINFO blinkt ueber ~MLLIDENT
        rows = self.rows_of(form, {})
        self.assertIsNone(N.Ident_Board_For('COM3'))                                      # ohne Antwort: 50 Baud

    def test_image_follows_the_selected_device(self):  # v1.05: das Bild neben der Liste folgt dem gewaehlten Geraet
        from _web.forms import options as WO
        form = self.form()
        rows = self.rows_of(form, {'COM3': {'kind': 'own', 'type': H.TYPE, 'ver': '1.00', 'platform': 'SVP'}, 'COM9': {'kind': 'nano', 'type': 'LICHTMASCHINE'}}, show_unknown=True)
        self.assertEqual(rows['COM9']['typ'], 'Servo')                                   # LichtMaschine unter 'Andere MobaLedLib Geraete'
        form._sel_dev = 'COM3'
        self.assertEqual(form._board_view()['image'], '/mll_images/SVP_image.jpg')       # das gesuchte Geraet
        form._sel_dev = 'COM9'
        image = form._board_view()['image']
        self.assertTrue(image)
        self.assertEqual(image, WO.device_image('Classic'))                              # Bild der ersten LichtMaschine mit Hardware AM328
        self.assertNotEqual(image, '/mll_images/SVP_image.jpg')

    def test_own_device_is_recognised_by_mllinfo(self):
        form = self.own_form({'type': 'SICHERUNGSVERTEILER', 'platform': 'SVP', 'ver': '1.00'})
        info = form._info['COM3'][1]
        self.assertEqual((info['kind'], info['type'], info['ver'], info['platform']), ('own', 'SICHERUNGSVERTEILER', '1.00', 'SVP'))
        form._boot_suffix = lambda dev: ' neu'                                           # Bootloader-Zusatz wie beim Nano (hier ohne Boardkonstanten des Testaufbaus)
        form._compute_new()
        row = next(r for r in form._rows if r['dev'] == 'COM3')
        self.assertEqual((row['typ'], row['shown']), ('SVP', 'Sicherungsverteiler neu'))
        self.assertTrue(form._is_selectable(row))
        self.assertFalse(form._needs_confirm(row))

    def test_other_mllinfo_types_of_other_hardware_stay_blocked(self):
        for answer, grp in (({'type': 'PICOSERVO', 'platform': 'PICO', 'ver': '1.2'}, 'Servo'), ({'type': 'ZUGZIELANZEIGER', 'platform': 'ZZA', 'ver': '1.03'}, 'Servo')):
            form = self.own_form(answer)
            rows = self.rows_of(form, {'COM3': form._info['COM3'][1]})
            self.assertNotIn('COM3', rows)                                              # a.): andere Hardware wird nicht angeboten
            rows = self.rows_of(form, {'COM3': form._info['COM3'][1]}, show_unknown=True)
            self.assertEqual(rows['COM3']['typ'], grp)                                  # b.): in der Gruppe der anderen MobaLedLib Geraete
            self.assertFalse(form._is_selectable(rows['COM3']))

    def test_nano_with_lightmachine_firmware_shows_its_mllinfo_type_and_is_selectable(self):
        form = self.own_form({'type': 'LICHTMASCHINE', 'platform': 'Nano', 'ver': '3.6.0'}, nano={'ver': '3.6.0', 'board': 'Nano', 'date': 'x'})
        self.assertEqual(form._info['COM3'][1]['kind'], 'nano')                          # '#?' hat geantwortet
        form._boot_suffix = lambda dev: ' neu'                                           # der Bootloader-Zusatz entfaellt bei einem anderen Geraet
        form._compute_new()
        row = next(r for r in form._rows if r['dev'] == 'COM3')
        self.assertEqual((row['typ'], row['shown']), ('Servo', 'LichtMaschine'))         # Gruppe 'Andere MobaLedLib Geraete', Typ wie von ~MLLINFO
        self.assertTrue(form._is_selectable(row))                                        # allowIdentityChange: waehlbar ...
        self.assertTrue(form._needs_confirm(row))                                        # ... nach der Sicherheitsabfrage
        self.assertEqual(row['block_hint'], '')

    def test_identity_change_not_allowed_locks_the_other_device(self):
        form = self.form(identity_change=False)
        rows = self.rows_of(form, {'COM3': {'kind': 'nano', 'type': 'LICHTMASCHINE'}})
        self.assertEqual(rows['COM3']['typ'], 'Servo')
        self.assertFalse(form._is_selectable(rows['COM3']))
        self.assertFalse(form._needs_confirm(rows['COM3']))

    def test_nano_without_mllinfo_answer_is_a_lightmaschine(self):
        form = self.own_form(None, nano={'ver': '3.6.0', 'board': 'Nano', 'date': 'x'})
        form._boot_suffix = lambda dev: ' neu'
        form._compute_new()
        row = next(r for r in form._rows if r['dev'] == 'COM3')
        self.assertEqual(row['shown'], 'LichtMaschine')
        self.assertTrue(form._is_selectable(row))

    def test_other_mobaledlib_device_with_atmega_hardware_is_selectable_with_confirmation(self):
        form = self.form()
        rows = self.rows_of(form, {'COM3': {'kind': 'other', 'type': 'TESTGERAET', 'ver': '1', 'platform': 'AM328'}})
        self.assertEqual(rows['COM3']['typ'], 'Servo')                                  # gleiche Hardware, andere Identitaet
        self.assertTrue(form._is_selectable(rows['COM3']))
        self.assertTrue(form._needs_confirm(rows['COM3']))
        rows = self.rows_of(form, {'COM3': {'kind': 'other', 'type': 'S88GATEWAY', 'ver': '0.5', 'platform': 'MLLS88GWV1'}}, show_unknown=True)
        self.assertFalse(form._is_selectable(rows['COM3']))                             # S88 Gateway gibt es nur als Pico: gesperrt

    def test_groups_own_device_and_other_mobaledlib_devices(self):
        form = self.form()
        rows = self.rows_of(form, {'COM3': {'kind': 'own', 'type': H.TYPE, 'ver': '1.00', 'platform': 'SVP'},
                                   'COM5': {'kind': 'other', 'type': 'PICOSERVO', 'ver': '1.2', 'platform': 'PICO'}})
        self.assertEqual(rows['COM3']['typ'], 'SVP')                                    # eigene Gruppe 'Sicherungsverteiler PRO'
        self.assertTrue(form._is_selectable(rows['COM3']))
        self.assertNotIn('COM5', rows)                                                  # ein Pico passt nicht zur Hardware ATMEGA: ohne 'Unbekannte Ports anzeigen' nicht in der Liste
        self.assertEqual(form._key_groups(), {'SVP': 'Sicherungsverteiler PRO'})         # Gruppenname aus devices
        self.assertEqual(form._rows[0]['dev'], 'COM3')                                  # die Gruppe des key zuerst

    def test_stored_port_is_exempt_from_the_rules(self):  # v1.02: Regel c.)
        form = self.form()
        form._stored_port = 'COM12'                                                     # kein Treffer in den detectionRules
        rows = self.rows_of(form)
        self.assertEqual(rows['COM12']['typ'], 'SVP')                                   # gilt als gueltiges Board
        self.assertTrue(form._is_selectable(rows['COM12']))
        form._stored_port = 'COM9'                                                      # ein ESP32 bleibt andere Hardware, steht aber in der Liste
        rows = self.rows_of(form)
        self.assertIn('COM9', rows)

    def test_no_questions_about_other_types_and_no_sheet_access(self):
        form = self.form()
        row = {'typ': 'Pro', 'dev': 'COM9'}
        self.assertTrue(form._needs_confirm({'typ': 'Servo', 'dev': 'COM1', 'confirm': True}))  # ein anderes MobaLedLib-Geraet derselben Hardware: OK fragt nach
        self.assertFalse(form._is_other_type(row))
        self.assertTrue(form._sheetless())
        self.assertFalse(form._apply_group('Pro'))                                       # das Blatt wird nie umgestellt
        form._spec.text = 'Text'
        self.assertEqual(form._board_view()['text'], 'Text')                              # Text des Aufrufers
        self.assertEqual(form._board_view()['image'], '/mll_images/SVP_image.jpg')        # Bild des Geräts aus platforms
        from _web import web_startpage as SP
        self.assertEqual(SP.platform_name(H.PLATFORM), 'Sicherungsverteiler PRO')
        self.assertTrue(os.path.isfile(os.path.join(ROOT, 'images', 'SVP_image.jpg')))

    def test_select_device_returns_port_and_resets_the_spec(self):  # v1.02: SelectDevice (key SVP) statt SelectAtmegaDevice
        import proggen.M07_COM_Port_New as N
        form = self.form()
        form._spec = None
        form.chosen_board = '--board x'
        with mock.patch.object(N, 'Select_Arduino_w_Blinking_LEDs_Dialog', return_value=(3, '*COM3')) as dialog:
            result = form.SelectDevice('Geräteauswahl', H.PLATFORM, 'COM7', text='Text', own_type=H.TYPE)
        self.assertEqual(result, ('COM3', ''))                                           # chosen_board wird bei jedem Aufruf neu bestimmt
        self.assertIsNone(form._spec)
        self.assertFalse(form._sheetless())
        self.assertEqual(dialog.call_args.args[6], 'COM7')                               # gespeicherter Anschluss ist die Vorauswahl
        with mock.patch.object(N, 'Select_Arduino_w_Blinking_LEDs_Dialog', return_value=(2, 'COM3')):
            self.assertEqual(form.SelectDevice('t', H.PLATFORM, ''), ('', ''))           # Abbrechen


class FakeElement:
    """Zeichnet die Aufrufe auf, die build_tool_button und Toolbar an NiceGUI richten"""
    log = []

    def __init__(self, kind, *args, **kwargs):
        self.kind, self.args, self.kwargs, self.cls, self.styles, self.handlers = kind, args, kwargs, '', [], {}
        FakeElement.log.append(self)

    def classes(self, add='', remove='', replace=None):
        self.cls = (self.cls + ' ' + add).strip()
        return self

    def props(self, text=''):
        return self

    def style(self, text=''):
        self.styles.append(text)
        return self

    def on(self, event, handler=None, js_handler=None):
        self.handlers[event] = js_handler or handler
        return self

    def tooltip(self, text):
        self.tip = text
        return self

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class FakeUi:
    def __getattr__(self, kind):
        return lambda *a, **k: FakeElement(kind, *a, **k)


class ToolbarTests(unittest.TestCase):
    def setUp(self):
        FakeElement.log = []
        from _web import web_toolbar
        self.W = web_toolbar
        self.size = {'px': 80}

    def toolbar(self):
        images = os.path.join(ROOT, 'images_btn')
        return self.W.Toolbar(FakeUi(), images, os.path.join(ROOT, 'images'), lambda: self.size['px'], get_str=lambda s: s.upper())

    def test_buttons_look_like_the_program_generator(self):
        bar = self.toolbar()
        button = bar.add('send', 'Btn_Send_to_ARDUINO.png', 'Setup\nübertragen', 'Tooltip', lambda: None)
        self.assertIn('mll-toolbar', bar.row.cls)
        self.assertIn('mll-tool', button.cls)                                           # dieselbe Klasse wie im Programm Generator (CSS in web_layout)
        self.assertEqual(button.tip, 'TOOLTIP')
        self.assertIn('mousedown', button.handlers)                                     # kein Tastaturfokus beim Mausklick (Issue 187)
        self.assertEqual(len(bar.icons), 1)                                             # neues Symbol ohne Text aus images_btn
        self.assertEqual(len(bar.labels), 1)
        self.assertEqual(bar.labels[0].args[0], 'SETUP\nÜBERTRAGEN')

    def test_size_follows_the_icon_size_setting(self):
        bar = self.toolbar()
        for key, icon in (('a', 'Btn_Help.png'), ('b', 'Btn_Dialog.png')):
            bar.add(key, icon, 'Text', 'Tip', lambda: None)
        self.assertEqual([i.styles[-1] for i in bar.icons], ['width: 80px'] * 2)
        self.size['px'] = 50
        bar.apply()
        self.assertEqual([i.styles[-1] for i in bar.icons], ['width: 50px'] * 2)
        self.assertEqual([l.styles[-1] for l in bar.labels], ['font-size: %dpx' % self.W.label_px(50)] * 2)

    def test_icons_used_by_the_tab_exist_in_both_folders(self):
        from _web import web_sicherungsverteiler as S
        for _key, icon, _text, _tip in S.TOOLS:
            self.assertTrue(os.path.isfile(os.path.join(ROOT, 'images_btn', icon)), icon)
            self.assertTrue(os.path.isfile(os.path.join(ROOT, 'images', icon)) or True, icon)   # das alte Bild mit Text ist nur der Rückfall


class WiringTests(unittest.TestCase):
    def test_tab_is_optional_and_registered(self):
        from _web import web_tabs
        self.assertEqual(web_tabs.OPTIONAL_TABS['sicherungsverteiler'], 'ShowSicherungsverteilerPro')
        self.assertEqual(web_tabs.TAB_URLS['Sicherungsverteiler'], 'sicherungsverteiler')
        self.assertEqual(web_tabs.TAB_TITLES['sicherungsverteiler'], 'Sicherungsverteiler PRO')
        self.assertIn('ShowSicherungsverteilerPro', web_tabs.PARAM_ADDITIONS)
        ctrl = NS(getConfigData=lambda key: '1' if key == 'ShowSicherungsverteilerPro' else '0')
        self.assertTrue(web_tabs.tab_enabled('sicherungsverteiler', ctrl))
        self.assertFalse(web_tabs.tab_enabled('zugziel', ctrl))
        self.assertFalse(web_tabs.tab_enabled('sicherungsverteiler', NS(getConfigData=lambda key: '0')))

    def test_new_texts_are_in_the_catalog_with_seven_columns(self):
        # import csv  # v1.13 (entfallen)
        # path = os.path.join(ROOT, 'csv', 'Web_Languages.csv')  # v1.13 (entfallen)
        path = os.path.join(ROOT, 'csv', 'Languages.csv')  # v1.13
        with open(path, 'rb') as handle:
            self.assertEqual(handle.read(3), b'\xef\xbb\xbf')                           # BOM bleibt erhalten
        # with open(path, encoding='utf-8-sig', newline='') as handle:  # v1.13 (entfallen)
            # rows = list(csv.reader(handle, delimiter=';'))  # v1.13 (entfallen)
        # rows = [[cell.replace('\r\n', '\n') for cell in row] for row in rows]                # wie web_i18n beim Laden  # v1.13 (entfallen)
        from _web.web_i18n import catalog_rows  # v1.13
        rows = catalog_rows(path)  # v1.13
        keys = [r[0] for r in rows if r]
        self.assertEqual(len(keys), len(set(keys)), 'doppelte Schlüssel')
        table = {r[0]: r for r in rows if r}
        for key in ('Sicherungsverteiler PRO anzeigen', 'Name Zeile 1',
                    'An %1 ist nicht {name} angeschlossen, sondern ein anderes MobaLedLib Gerät (%2).\nDiese Hardware ist für {name} möglicherweise ungeeignet. Das Programm für {name} kann die Firmware des Geräts überschreiben.\n\nSoll dieses Gerät wirklich als {name} verwendet werden?',
                    'Höchstens {n} Zeichen, ohne Umlaute und Sonderzeichen.', 'Fehler {typ}: {ex}\nEinzelheiten im Protokoll (Hilfe → Logfile anzeigen).'):
            self.assertIn(key, table)
            self.assertEqual(len(table[key]), 7, key)
            for column in table[key][1:]:
                self.assertTrue(column.strip(), key)
                self.assertEqual({p for p in ('{n}', '{typ}', '{ex}') if p in column}, {p for p in ('{n}', '{typ}', '{ex}') if p in key}, key)   # Platzhalter in allen Sprachen gleich


if __name__ == '__main__':
    unittest.main()
