# Datei-Version: 1.02 (2026-12-28)
# Name: test_firmware_identity.py
# Path: test_firmware_identity.py
# Version: 1.02
# Last Update: 2026-12-28
# Author: moosbewohner
# Licence: LGPL V2.1
# History of Change:
#   1.02 2026-12-28 wlan_state (Issue 65, Schritt 4).
#   1.01 2026-12-27 Bestaetigter anderer Typ wird nicht gesperrt, unbestaetigter weiterhin.
#   1.00 2026-12-17 Identifikation, Rückwärtskompatibilität und Upload-Sperren prüfen.
#   2026-12-20 Gerätekanal mit Plattform ZZA und ältere ESP32-Kennung prüfen.
import unittest  # v1.00
from unittest.mock import Mock, patch  # v1.00
from headless import headless_firmware_identity as identity  # v1.00


class IdentityTests(unittest.TestCase):  # v1.00
    def test_usb_uses_existing_studio_query(self):  # v1.00
        with patch('proggen.M07_COM_Port_New.Query_Info', return_value=(None, {'type':'zugzielanzeiger'})) as query:  # v1.00
            self.assertEqual(identity.query_usb('COM7'), 'ZUGZIELANZEIGER')  # v1.00
            query.assert_called_once_with('COM7', 'esp32', Timeout=0.6)  # v1.00

    def test_legacy_config_reply_identifies_lightmachine(self):  # v1.00
        with patch('proggen.M07_COM_Port_New.Query_Info', return_value=({'sig':'abc'}, None)):  # v1.00
            self.assertEqual(identity.query_usb('COM7'), 'LICHTMASCHINE')  # v1.00

    def test_no_reply_allows_first_installation_but_reports_unknown(self):  # v1.00
        report = Mock()  # v1.00
        with patch.object(identity, 'query_usb', return_value=''):  # v1.00
            self.assertEqual(identity.ensure_target('COM7', 'ZUGZIELANZEIGER', report=report), '')  # v1.00
        self.assertIn('Keine Gerätekennung', report.call_args.args[0])  # v1.00

    def test_known_other_devices_are_rejected_in_both_directions(self):  # v1.00
        for expected, actual in [('LICHTMASCHINE','ZUGZIELANZEIGER'), ('ZUGZIELANZEIGER','LICHTMASCHINE'), ('ZUGZIELANZEIGER','PICOSERVO')]:  # v1.00
            for wlan in (False, True):  # v1.00
                with self.subTest(expected=expected, actual=actual, wlan=wlan), patch.object(identity, 'query_usb', return_value=actual), patch.object(identity, 'query_wlan', return_value=actual):  # v1.00
                    with self.assertRaises(ValueError):identity.ensure_target('target', expected, wlan=wlan)  # v1.00

    def check(self, port, expected, actual, board='ESP32'):  # v1.01: True, wenn ensure_target das Hochladen zulaesst
        from proggen import M07_COM_Port_New as M07New  # v1.01
        with patch.object(identity, 'query_usb', return_value=actual), patch.object(M07New.M02a, 'Get_BoardTyp', return_value=board):  # v1.01
            try:  # v1.01
                identity.ensure_target(port, expected)  # v1.01
            except ValueError:  # v1.01
                return False  # v1.01
            return True  # v1.01

    def confirm(self, port, targets=None, board='ESP32'):  # v1.01
        from proggen import M07_COM_Port_New as M07New  # v1.01
        self.addCleanup(M07New.Set_Foreign_Confirmed, port, False)  # v1.01
        with patch.object(M07New.M02a, 'Get_BoardTyp', return_value=board):  # v1.01
            M07New.Set_Foreign_Confirmed(port, True, targets=targets)  # v1.01
        return M07New  # v1.01

    def test_confirmed_other_device_is_allowed_and_reported(self):  # v1.01
        report = Mock()  # v1.01
        M07New = self.confirm('COM7')  # v1.01
        with patch.object(identity, 'query_usb', return_value='ZUGZIELANZEIGER'), patch.object(M07New.M02a, 'Get_BoardTyp', return_value='ESP32'):  # v1.01
            self.assertEqual(identity.ensure_target('COM7', 'LICHTMASCHINE', report=report), 'ZUGZIELANZEIGER')  # v1.01
        self.assertIn('ZUGZIELANZEIGER', report.call_args.args[0])  # v1.01

    def test_unconfirmed_other_device_is_still_rejected(self):  # v1.01
        self.assertFalse(self.check('COM7', 'LICHTMASCHINE', 'ZUGZIELANZEIGER'))  # v1.01

    def test_confirmation_counts_only_for_its_target(self):  # v1.01: sonst ueberschreibt der Zugzielanzeiger die LichtMaschine ohne Rueckfrage (und umgekehrt)
        self.confirm('COM7')  # v1.01: der Zugzielanzeiger soll LichtMaschine werden
        self.assertFalse(self.check('COM7', 'ZUGZIELANZEIGER', 'LICHTMASCHINE'))  # v1.01
        self.assertTrue(self.check('COM7', 'LICHTMASCHINE', 'ZUGZIELANZEIGER'))  # v1.01
        self.confirm('COM8', targets={'ZZA', 'ZUGZIELANZEIGER'})  # v1.01: Dialog ohne Blatt
        self.assertTrue(self.check('COM8', 'ZUGZIELANZEIGER', 'LICHTMASCHINE', board='AM328'))  # v1.01: unabhaengig vom Board des Blatts
        self.assertFalse(self.check('COM8', 'LICHTMASCHINE', 'ZUGZIELANZEIGER'))  # v1.01

    def test_confirmation_ends_with_the_upload(self):  # v1.01
        M07New = self.confirm('COM7')  # v1.01
        M07New.Foreign_Upload_Done('com7')  # v1.01
        self.assertFalse(self.check('COM7', 'LICHTMASCHINE', 'ZUGZIELANZEIGER'))  # v1.01: ein anderes Geraet am selben Anschluss
        with patch.object(M07New.M02a, 'Get_BoardTyp', return_value='ESP32'):  # v1.01
            self.assertTrue(M07New.Is_Foreign_Confirmed('COM7'))  # v1.01: die Pruefung der USB-Kennung fragt nicht noch einmal
        self.confirm('COM7')  # v1.01
        self.assertTrue(self.check('COM7', 'LICHTMASCHINE', 'LICHTMASCHINE'))  # v1.01: das gesuchte Geraet hat sich gemeldet
        self.assertFalse(self.check('COM7', 'LICHTMASCHINE', 'ZUGZIELANZEIGER'))  # v1.01

    def test_matching_type_is_allowed(self):  # v1.00
        with patch.object(identity, 'query_usb', return_value='ZUGZIELANZEIGER'):  # v1.00
            self.assertEqual(identity.ensure_target('COM7', 'ZUGZIELANZEIGER'), 'ZUGZIELANZEIGER')  # v1.00

    def test_wlan_uses_existing_authenticated_channel_and_closes_it(self):  # v1.00
        link = Mock()  # v1.00
        link.ser.read_until.side_effect = [b'noise\n', b'~MLLINFO type=ZUGZIELANZEIGER platform=ESP32 ver=1.01\n']  # v1.00
        with patch('headless.headless_dyn_config.TcpLink', return_value=link) as factory:  # v1.00
            self.assertEqual(identity.query_wlan('zza.local', 'secret'), 'ZUGZIELANZEIGER')  # v1.00
        factory.assert_called_once_with('zza.local', 'secret', timeout=1.5)  # v1.00
        link.ser.write.assert_called_once_with(b'~MLLINFO\n')  # v1.00
        link.close.assert_called_once()  # v1.00

    def test_wlan_authentication_and_identity_over_real_local_socket(self):  # v1.00
        import socket, threading, hmac  # v1.00
        from _web.web_serial import TcpPort  # v1.00
        listener = socket.socket()  # v1.00
        listener.bind(('127.0.0.1', 0))  # v1.00
        listener.listen(1)  # v1.00
        listener.settimeout(3)  # v1.00
        port = listener.getsockname()[1]  # v1.00
        errors = []  # v1.00
        def device():  # v1.00
            try:  # v1.00
                connection, _ = listener.accept()  # v1.00
                with connection:  # v1.00
                    connection.settimeout(3)  # v1.00
                    stream = connection.makefile('rb')  # v1.00
                    with stream:  # v1.00
                        nonce = b'0123456789abcdef0123456789abcdef'  # v1.00
                        connection.sendall(nonce+b'\n')  # v1.00
                        self.assertEqual(stream.readline().strip(), hmac.digest(b'test-key', nonce, 'sha256').hex().encode('ascii'))  # v1.00
                        connection.sendall(b'OK\n')  # v1.00
                        self.assertEqual(stream.readline(), b'~MLLINFO\n')  # v1.00
                        connection.sendall(b'~MLLINFO type=ZUGZIELANZEIGER platform=ZZA ver=1.03\r\n')  # v1.00
            except BaseException as error:errors.append(error)  # v1.00
            finally:listener.close()  # v1.00
        thread = threading.Thread(target=device, daemon=True)  # v1.00
        thread.start()  # v1.00
        with patch('_web.web_serial.TcpPort', side_effect=lambda host, requested_port, **kwargs: TcpPort('127.0.0.1', port, **kwargs)):  # v1.00
            self.assertEqual(identity.query_wlan('zza.local', 'test-key'), 'ZUGZIELANZEIGER')  # v1.00
        thread.join(4)  # v1.00
        self.assertFalse(thread.is_alive())  # v1.00
        self.assertEqual(errors, [])  # v1.00

    def test_wlan_state_over_real_socket(self):  # v1.02
        import socket, threading, hmac
        from _web.web_serial import TcpPort

        def state(password, answer=True, bad=0, late=False):
            """bad: so viele Anmeldungen scheitern auch mit richtigem Passwort, late: erst nach der Frist des ESP32"""
            listener = socket.create_server(('127.0.0.1', 0))
            port = listener.getsockname()[1]

            def device():
                for attempt in range(3):
                    try:
                        connection, _ = listener.accept()
                    except OSError:
                        return
                    login(connection, attempt < bad)

            def login(connection, reject):
                with connection, connection.makefile('rb') as stream:
                    nonce = b'0123456789abcdef' * 2
                    connection.sendall(nonce + b'\n')
                    answer = stream.readline().strip()
                    if late:
                        clock[0] += 5
                    if not reject and answer == hmac.digest(b'richtig', nonce, 'sha256').hex().encode('ascii'):
                        connection.sendall(b'OK\n')
            if answer:
                thread = threading.Thread(target=device, daemon=True)
                thread.start()
            else:
                listener.close()                             # aeltere Firmware: der Anschluss 2323 ist zu
            clock = [0.0]
            with patch.object(identity, 'SESSION_PAUSE', 0), patch('time.monotonic', lambda: clock[0]), patch('_web.web_serial.TcpPort', side_effect=lambda host, _port, **kwargs: TcpPort('127.0.0.1', port, **kwargs)):
                try:
                    return identity.wlan_state('127.0.0.1', password)
                finally:
                    listener.close()
        self.assertEqual(state('richtig'), 'ok')
        self.assertEqual(state('falsch'), 'password')
        self.assertEqual(state('richtig', answer=False), 'ok')
        self.assertEqual(state('richtig', bad=1), 'ok')  # Harolds Test: die erste Anmeldung nach dem Trennen scheitert
        self.assertEqual(state('richtig', bad=3, late=True), 'ok')
        with patch('_web.web_serial.TcpPort', side_effect=TimeoutError()):
            self.assertEqual(identity.wlan_state('127.0.0.1', 'richtig'), 'unreachable')
        with patch('socket.gethostbyname', side_effect=OSError()):
            self.assertEqual(identity.wlan_state('fehlt.local', 'richtig'), 'unreachable')

    def test_legacy_wlan_without_device_channel_remains_updatable(self):  # v1.00
        with patch('headless.headless_dyn_config.TcpLink', side_effect=OSError('no listener')):  # v1.00
            self.assertEqual(identity.query_wlan('zza.local', ''), '')  # v1.00

    def test_lightmachine_ota_checks_type_before_uploader(self):  # v1.00
        from headless import headless_esp32_ota as ota  # v1.00
        with patch('socket.gethostbyname', return_value='192.0.2.1'), patch.object(identity, 'query_wlan', return_value='ZUGZIELANZEIGER'), patch.object(ota, 'find_uploader') as uploader:  # v1.00
            with self.assertRaises(ValueError):ota.upload('zza.local', '', 'firmware.bin', b'\xe9'+b'\0'*63)  # v1.00
            uploader.assert_not_called()  # v1.00

    def test_lightmachine_usb_checks_type_before_esptool(self):  # v1.00
        from headless import headless_esp32_ota as ota  # v1.00
        with patch.object(identity, 'query_usb', return_value='ZUGZIELANZEIGER'), patch.object(ota, '_esptool_tools') as tool:  # v1.00
            with self.assertRaises(ValueError):ota.flash_usb('COM7', b'', b'', Mock())  # v1.00
            tool.assert_not_called()  # v1.00


if __name__ == '__main__':  # v1.00
    unittest.main()  # v1.00
