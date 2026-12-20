# Datei-Version: 1.00 (2026-12-21)
# Name: test_zugziel_port.py | Version: 1.00 | Author: Jürgen Winkler
# Path: test_zugziel_port.py | Last Update: 2026-12-21
# Licence: LGPL V2.1
# History: 1.00 2026-12-21 Neu: Geräteauswahl des Zugzielanzeigers über den gemeinsamen Dialog: gleiche Hardware, unbekannte Anschlüsse mit dem Kontrollkästchen, andere MobaLedLib Geräte mit Sicherheitsabfrage, ESP32-S3, Nano und Pico gesperrt, verbundener Anschluss, Rückgabe und keine Änderung am Blatt (ohne Browser).
import asyncio  # v1.00
import time  # v1.00
import unittest  # v1.00
from unittest.mock import patch  # v1.00
from _web import web_zugziel_port as zp  # v1.00


def _nicegui_ui():  # v1.00: dasselbe ui-Objekt, das choose_esp32_port beim Aufruf importiert (andere Tests ersetzen nicegui in sys.modules durch eine Attrappe)
    from nicegui import ui
    return ui


class FakeClient:  # v1.00: ersetzt die NiceGUI-Seite
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class FakeTimer:  # v1.00
    def __init__(self, *args, **kwargs):
        self.deactivated = self.deleted = False

    def deactivate(self):
        self.deactivated = True

    def delete(self):
        self.deleted = True


class GenericDialogTests(unittest.TestCase):  # v1.00
    def test_dialog_module_has_no_sheet_or_lichtmaschinen_dependency(self):  # v1.00: in frischem Prozess prüfen
        import subprocess, sys  # v1.00
        code = ("import sys; import _web.web_device_select; "
                "bad=[m for m in sys.modules if m.startswith(('proggen', 'headless.headless_zugziel', '_web.web_form_comport', '_web.web_zugziel'))]; "
                "print(bad)")
        out = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, cwd=zp.__file__.rsplit('_web', 1)[0])  # v1.00
        self.assertEqual(out.returncode, 0, out.stderr)  # v1.00
        self.assertEqual(out.stdout.strip(), '[]')  # v1.00


class ZzaPortFormTests(unittest.TestCase):  # v1.00
    def test_rows_show_only_the_given_esp32_ports(self):  # v1.00
        form = zp.ZzaPortForm([('COM3', 'CP210x (COM3)'), ('COM4', 'CP210x (COM4)')])
        self.assertEqual([r['dev'] for r in form._rows], ['COM3', 'COM4'])
        self.assertTrue(all(r['shown'] == 'ESP32' and r['typ'] == 'Pro' for r in form._rows))
        self.assertTrue(all(form._is_selectable(r) for r in form._rows))

    def test_preselect_and_single_port_selection(self):  # v1.00
        self.assertEqual(zp.ZzaPortForm([('COM3', 'a'), ('COM4', 'b')], preselect='COM4')._sel_dev, 'COM4')
        self.assertEqual(zp.ZzaPortForm([('COM3', 'a')])._sel_dev, 'COM3')
        self.assertIsNone(zp.ZzaPortForm([('COM3', 'a'), ('COM4', 'b')])._sel_dev)

    def test_refresh_keeps_selection_and_drops_unplugged_port(self):  # v1.00
        form = zp.ZzaPortForm([('COM3', 'a'), ('COM4', 'b')])
        form._sel_dev = 'COM4'
        form.refresh([('COM4', 'b'), ('COM5', 'c')])
        self.assertEqual(form._sel_dev, 'COM4')
        form.refresh([('COM5', 'c')])
        self.assertEqual(form._sel_dev, 'COM5')  # einziges Gerät wird gewählt

    def test_refresh_redraws_list_when_ports_change(self):  # v1.00
        form = zp.ZzaPortForm([('COM3', 'a')])
        drawn = []
        form._ui = {'render_list': lambda: drawn.append(1)}
        form.refresh([('COM3', 'a')])
        self.assertEqual(drawn, [])  # unverändert: nicht neu zeichnen
        form.refresh([('COM3', 'a'), ('COM4', 'b')])
        self.assertEqual(drawn, [1])

    def test_nothing_is_written_to_the_sheet(self):  # v1.00: Typ, Blatt und Chip bleiben unberührt
        form = zp.ZzaPortForm([('COM3', 'a')])
        row = form._rows[0]
        self.assertFalse(form._needs_confirm(row))
        self.assertFalse(form._keep_unknown())
        self.assertFalse(form._is_other_type(row))  # v1.00: keine Typabfrage, Geräte anderer Hardware sind gesperrt
        self.assertTrue(form._set_type('ESP32', 'Pro'))  # v1.00: ohne Wirkung
        self.assertEqual(form._type_options('COM3'), [])  # v1.00
        self.assertEqual(form._board_view()['image'], zp.ZZA_IMAGE)


class ChooseEsp32PortTests(unittest.TestCase):  # v1.00
    def _run(self, pressed, select=None, allow_foreign=True):  # v1.00: Dialog ersetzt, liefert den gewählten Anschluss
        seen = {}

        async def fake_dialog(form, spec):
            seen['spec'] = spec
            form._sel_dev = select
            return pressed

        with patch.object(_nicegui_ui(), 'timer', FakeTimer), \
                patch('_web.web_device_select.select_device', fake_dialog):
            result = asyncio.run(zp.choose_esp32_port(FakeClient(), [('COM3', 'CP210x (COM3)')], preselect='COM3', allow_foreign=allow_foreign, query=lambda dev: {}))  # v1.00
        return result, seen['spec']

    def test_ok_returns_selected_port(self):  # v1.00
        result, _spec = self._run(3, select='COM3')
        self.assertEqual(result, 'COM3')

    def test_cancel_returns_none(self):  # v1.00
        result, _spec = self._run(2, select='COM3')
        self.assertIsNone(result)

    def test_dialog_uses_zza_image_and_shows_the_unknown_box_for_other_devices(self):  # v1.00  # v1.00
        _result, spec = self._run(2)
        self.assertEqual(spec['image'], zp.ZZA_IMAGE)
        self.assertTrue(spec['unknown_box'])  # v1.00: ESP32 mit anderer Firmware wählbar
        self.assertIsInstance(spec['client'], FakeClient)
        self.assertEqual(spec['confirm_title'], 'Anderes MobaLedLib Gerät verwenden?')  # v1.00: derselbe Dialog wie bei der LichtMaschine
        self.assertEqual(spec['groups']['Fremd'], 'MobaLedLib Geräte mit anderer Plattform')  # v1.00

    def test_without_foreign_devices_the_unknown_box_is_hidden(self):  # v1.00: Gerätestand-Dialog: nur Zugzielanzeiger
        _result, spec = self._run(2, allow_foreign=False)
        self.assertFalse(spec['unknown_box'])

    def test_timer_is_stopped_and_removed_after_dialog(self):  # v1.00
        timers = []

        def make_timer(*args, **kwargs):
            timers.append(FakeTimer())
            return timers[-1]

        async def fake_dialog(form, spec):
            return 2

        with patch.object(_nicegui_ui(), 'timer', make_timer), \
                patch('_web.web_device_select.select_device', fake_dialog):
            asyncio.run(zp.choose_esp32_port(FakeClient(), [('COM3', 'a')], query=lambda dev: {}))  # v1.00
        self.assertTrue(timers[0].deactivated and timers[0].deleted)


def wait_for_info(form, count):  # v1.00: der Hintergrund-Thread fragt die Anschlüsse nacheinander ab
    for _ in range(200):
        if len(form._info) >= count:
            return
        time.sleep(0.01)
    raise AssertionError('Abfrage nicht fertig: %s' % form._info)


ANSWERS = {  # v1.00
    'COM3': {'type': 'ZUGZIELANZEIGER', 'ver': '1.03', 'platform': 'ESP32'},
    'COM4': {'type': 'LICHTMASCHINE', 'ver': '6.21', 'platform': 'ESP32'},
    'COM5': {},  # keine Antwort: Erstinstallation oder ältere Firmware
}
PORTS3 = [('COM3', 'a'), ('COM4', 'b'), ('COM5', 'c')]


class ForeignDeviceTests(unittest.TestCase):  # v1.00
    def _form(self, **kwargs):
        calls = []

        def query(dev):
            calls.append(dev)
            return ANSWERS[dev]
        form = zp.ZzaPortForm(PORTS3, query=query, allow_foreign=True, **kwargs)
        wait_for_info(form, 3)
        form._calls = calls
        return form

    def test_zza_and_unanswered_esp32_stay_in_the_main_group_with_version(self):
        form = self._form()
        rows = {r['dev']: r for r in form._rows}
        self.assertEqual(sorted(rows), ['COM3', 'COM4', 'COM5'])  # COM4 (andere Firmware, gleiche Hardware) steht auch ohne 'Unbekannte Ports zeigen in der Liste
        self.assertEqual(rows['COM3']['typ'], 'Pro')
        self.assertEqual(rows['COM4']['typ'], 'Servo')
        self.assertEqual(form._info_version('COM3'), '1.03')
        self.assertEqual(rows['COM5']['shown'], 'ESP32')  # keine Antwort: bleibt wählbar (Erstinstallation)

    def test_foreign_firmware_is_listed_in_the_other_group(self):
        form = self._form()
        rows = {r['dev']: r for r in form._rows}
        self.assertEqual(rows['COM4']['typ'], 'Servo')
        self.assertEqual(rows['COM4']['shown'], 'LICHTMASCHINE')
        self.assertEqual([r['dev'] for r in form._rows], ['COM3', 'COM5', 'COM4'])  # Zugzielanzeiger zuerst
        self.assertTrue(form._is_selectable(rows['COM4']))
        self.assertTrue(form._needs_confirm(rows['COM4']))  # OK fragt 'Anderes MobaLedLib Gerät verwenden?'
        self.assertFalse(form._needs_confirm(rows['COM3']))

    def test_foreign_device_is_never_selected_automatically(self):
        form = zp.ZzaPortForm([('COM4', 'b')], query=lambda dev: ANSWERS[dev], allow_foreign=True, preselect='COM4')
        wait_for_info(form, 1)
        form._compute_new()
        self.assertIsNone(form._sel_dev)  # auch nicht als einziges oder vorgewähltes Gerät

    def test_foreign_device_chosen_by_the_user_stays_selected(self):
        form = self._form()
        form._sel_dev, form._sel_user = 'COM4', True  # vom Anwender gewählt
        form._compute_new()
        self.assertEqual(form._sel_dev, 'COM4')

    def test_confirmed_foreign_device_is_not_blocked_by_the_upload_check(self):
        import asyncio
        from headless import headless_firmware_identity as identity
        identity._CONFIRMED.clear()
        form = self._form()
        form._compute_new()
        with patch.object(identity, 'query_usb', return_value='LICHTMASCHINE'):
            with self.assertRaises(ValueError):  # ohne Bestätigung gesperrt
                identity.ensure_target('COM4', 'ZUGZIELANZEIGER')
            asyncio.run(form._before_accept(form._row('COM4')))
            self.assertEqual(identity.ensure_target('COM4', 'ZUGZIELANZEIGER'), 'LICHTMASCHINE')
        with patch.object(identity, 'query_usb', return_value='PICOSERVO'):
            with self.assertRaises(ValueError):  # andere Firmware: die Bestätigung gilt nicht
                identity.ensure_target('COM4', 'ZUGZIELANZEIGER')
        identity._CONFIRMED.clear()

    def test_without_foreign_devices_nothing_is_queried(self):
        calls = []
        form = zp.ZzaPortForm(PORTS3, query=lambda dev: calls.append(dev), allow_foreign=False)
        time.sleep(0.05)
        self.assertEqual(calls, [])
        self.assertEqual([r['dev'] for r in form._rows], ['COM3', 'COM4', 'COM5'])

    def test_each_port_is_queried_once_and_the_list_is_redrawn(self):
        form = zp.ZzaPortForm([('COM3', 'a')], query=lambda dev: ANSWERS[dev], allow_foreign=True)
        redrawn = []

        class Loop:  # statt der Ereignisschleife der Seite: sofort ausführen
            def call_soon_threadsafe(self, fn):
                fn()
        form._ui = {'render_list': lambda: redrawn.append(1)}
        form._loop = Loop()
        wait_for_info(form, 1)
        for _ in range(100):
            if redrawn:
                break
            time.sleep(0.01)
        form.refresh([('COM3', 'a')])
        time.sleep(0.05)
        self.assertTrue(redrawn)
        self.assertEqual(len(form._info), 1)
        form.close()


class HardwareRowsTests(unittest.TestCase):  # v1.00: wie die Geräteauswahl der LichtMaschine
    ROWS = [('COM3', 'a', 'ESP32'), ('COM25', 'b', 'ESP32S3'), ('COM7', 'c', 'unknown'), ('COM5', 'd', 'Pico'), ('COM16', 'e', 'Nano')]

    def test_without_the_box_only_the_same_hardware_is_listed(self):
        form = zp.ZzaPortForm(self.ROWS)
        self.assertEqual([(r['dev'], r['typ']) for r in form._rows], [('COM3', 'Pro'), ('COM25', 'Pro')])  # kein unbekannter Anschluss, keine andere Hardware

    def test_esp32_s3_is_shown_but_not_selectable(self):
        form = zp.ZzaPortForm(self.ROWS)
        s3 = form._row('COM25')
        self.assertEqual(s3['shown'], 'ESP32-S3')
        self.assertTrue(s3['block_hint'])
        self.assertFalse(form._is_selectable(s3))
        self.assertTrue(form._is_selectable(form._row('COM3')))
        self.assertEqual(form._sel_dev, 'COM3')  # der S3 wird nie gewählt, der einzige wählbare ESP32 schon

    def test_with_the_box_unknown_ports_are_added_and_selectable(self):
        form = zp.ZzaPortForm(self.ROWS)
        form._show_unknown = True
        form._compute_new()
        self.assertEqual([(r['dev'], r['typ']) for r in form._rows], [('COM3', 'Pro'), ('COM25', 'Pro'), ('COM5', 'Fremd'), ('COM16', 'Fremd'), ('COM7', 'unbekannt')])  # Fremd vor Unbekannt, nach Nummer
        unknown = form._row('COM7')
        self.assertTrue(form._is_selectable(unknown))
        self.assertFalse(form._needs_confirm(unknown))  # wie bei der LichtMaschine: keine Sicherheitsabfrage
        self.assertEqual(form._default_group(), 'Pro')  # bei OK gilt er als Zugzielanzeiger
        form._show_unknown = False
        form._compute_new()
        self.assertNotIn('COM7', [r['dev'] for r in form._rows])

    def test_other_platform_devices_are_shown_with_the_box_but_blocked(self):
        form = zp.ZzaPortForm(self.ROWS)
        self.assertNotIn('COM5', [r['dev'] for r in form._rows])  # ohne Kontrollkästchen nur die gleiche Hardware
        form._show_unknown = True
        form._compute_new()
        for dev, shown in (('COM5', 'Pico'), ('COM16', 'Nano')):
            row = form._row(dev)
            self.assertEqual((row['typ'], row['shown']), ('Fremd', shown))
            self.assertFalse(form._is_selectable(row))  # in ProgGen wählbar, im Zugzielanzeiger gesperrt
            self.assertTrue(row['block_hint'])
        self.assertEqual(form._sel_dev, 'COM3')  # gesperrte Zeilen werden nie gewählt

    def test_only_the_classic_esp32_is_queried(self):
        asked = []
        form = zp.ZzaPortForm(self.ROWS, query=lambda dev: asked.append(dev) or {}, allow_foreign=True)
        wait_for_info(form, 1)
        time.sleep(0.05)
        self.assertEqual(asked, ['COM3'])

    def test_unknown_port_chosen_by_the_user_stays_selected(self):
        form = zp.ZzaPortForm(self.ROWS)
        form._show_unknown = True
        form._compute_new()
        form._sel_dev, form._sel_user = 'COM7', True
        form._compute_new()
        self.assertEqual(form._sel_dev, 'COM7')


class ConnectedPortTests(unittest.TestCase):  # v1.00: der Anschluss der bestehenden LichtMaschine-Verbindung
    def test_connected_port_is_listed_as_another_device_without_being_opened(self):
        asked = []
        form = zp.ZzaPortForm([('COM3', 'a', 'ESP32'), ('COM4', 'b', 'ESP32')], query=lambda dev: asked.append(dev) or {'type': 'ZUGZIELANZEIGER'},
                              allow_foreign=True, connected='*com3')  # ARDUINO_current_portname kann mit '*' beginnen
        wait_for_info(form, 1)
        time.sleep(0.05)
        self.assertEqual(asked, ['COM4'])  # COM3 wird nicht geöffnet: dort hält ProgGen die Verbindung
        row = form._row('COM3')
        self.assertEqual((row['typ'], row['shown']), ('Servo', 'LICHTMASCHINE'))
        self.assertTrue(form._needs_confirm(row))  # OK fragt 'Anderes MobaLedLib Gerät verwenden?'
        self.assertEqual(form._sel_dev, 'COM4')  # nie von selbst gewählt

    def test_confirmed_connected_port_is_registered_for_the_upload(self):
        import asyncio
        from headless import headless_firmware_identity as identity
        identity._CONFIRMED.clear()
        form = zp.ZzaPortForm([('COM3', 'a', 'ESP32')], query=lambda dev: {}, allow_foreign=True, connected='COM3')
        asyncio.run(form._before_accept(form._row('COM3')))
        self.assertTrue(identity.is_confirmed_foreign('COM3', 'ZUGZIELANZEIGER', 'LICHTMASCHINE'))
        identity._CONFIRMED.clear()

    def test_connected_port_without_known_platform_is_also_another_device(self):
        form = zp.ZzaPortForm([('COM9', 'x', 'unknown')], query=lambda dev: {}, allow_foreign=True, connected='COM9')
        self.assertEqual([(r['dev'], r['typ']) for r in form._rows], [('COM9', 'Servo')])  # auch ohne Kontrollkästchen

    def test_without_connection_nothing_changes(self):
        form = zp.ZzaPortForm([('COM3', 'a', 'ESP32')], query=lambda dev: {'type': 'ZUGZIELANZEIGER'}, allow_foreign=True)
        wait_for_info(form, 1)
        self.assertEqual(form._row('COM3')['typ'], 'Pro')


class ConfirmOtherDeviceTests(unittest.TestCase):  # v1.00: Sicherheitsabfrage ohne Geräteliste (WLAN-Upload)
    def _ask(self, answer):
        from unittest.mock import AsyncMock
        with patch('_web.web_device_select.confirm_dialog', AsyncMock(return_value=answer)) as dialog:
            result = asyncio.run(zp.confirm_other_device(FakeClient(), '192.0.2.1', 'LICHTMASCHINE', shown='lichtmaschine.local'))
        return result, dialog

    def test_yes_registers_the_confirmation_for_the_upload_check(self):
        from headless import headless_firmware_identity as identity
        identity._CONFIRMED.clear()
        result, dialog = self._ask(True)
        self.assertTrue(result)
        self.assertTrue(identity.is_confirmed_foreign('192.0.2.1', 'ZUGZIELANZEIGER', 'LICHTMASCHINE'))
        title, text = dialog.await_args.args[1:3]
        self.assertEqual(title, 'Anderes MobaLedLib Gerät verwenden?')  # derselbe Titel wie in der Geräteauswahl
        self.assertIn('lichtmaschine.local', text)  # %1: das eingegebene Ziel
        self.assertIn('(LICHTMASCHINE)', text)  # %2: das gefundene Gerät
        identity._CONFIRMED.clear()

    def test_no_registers_nothing(self):
        from headless import headless_firmware_identity as identity
        identity._CONFIRMED.clear()
        result, _dialog = self._ask(False)
        self.assertFalse(result)
        self.assertFalse(identity.is_confirmed_foreign('192.0.2.1', 'ZUGZIELANZEIGER', 'LICHTMASCHINE'))

    def test_selection_and_wlan_use_the_same_texts(self):
        _result, spec = ChooseEsp32PortTests()._run(2)
        texts = zp.confirm_other_texts()
        for key, value in texts.items():
            self.assertEqual(spec[key], value)


if __name__ == '__main__':  # v1.00
    unittest.main()  # v1.00
