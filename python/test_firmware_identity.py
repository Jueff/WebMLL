# Datei-Version: 1.01 (2026-12-20)
# Name: test_firmware_identity.py
# Path: test_firmware_identity.py
# Version: 1.01
# Last Update: 2026-12-20
# Author: moosbewohner, Jürgen Winkler
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-17 Identifikation, Rückwärtskompatibilität und Upload-Sperren prüfen.
#   2026-12-20 Gerätekanal mit Plattform ZZA und ältere ESP32-Kennung prüfen.
#   1.01 2026-12-20 query_usb_info (Version, Plattform) und vom Anwender bestätigtes anderes Gerät (confirm_foreign). Zeilen mit '# v1.01'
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

    def test_usb_info_has_type_version_and_platform(self):  # v1.01
        with patch('proggen.M07_COM_Port_New.Query_Info', return_value=(None, {'type': 'zugzielanzeiger', 'ver': '1.03', 'platform': 'ESP32'})):  # v1.01
            self.assertEqual(identity.query_usb_info('COM7'), {'type': 'ZUGZIELANZEIGER', 'ver': '1.03', 'platform': 'ESP32'})  # v1.01
        with patch('proggen.M07_COM_Port_New.Query_Info', return_value=(None, None)):  # v1.01
            self.assertEqual(identity.query_usb_info('COM7'), {'type': '', 'ver': '', 'platform': ''})  # v1.01

    def test_confirmed_foreign_device_is_allowed_only_for_the_same_firmware(self):  # v1.01
        identity._CONFIRMED.clear()  # v1.01
        try:  # v1.01
            identity.confirm_foreign('com7', 'LICHTMASCHINE', 'ZUGZIELANZEIGER')  # v1.01
            with patch.object(identity, 'query_usb', return_value='ZUGZIELANZEIGER'):  # v1.01
                self.assertEqual(identity.ensure_target('COM7', 'LICHTMASCHINE'), 'ZUGZIELANZEIGER')  # v1.01
                with self.assertRaises(ValueError):  # v1.01: anderer Anschluss
                    identity.ensure_target('COM8', 'LICHTMASCHINE')  # v1.01
            with patch.object(identity, 'query_usb', return_value='PICOSERVO'):  # v1.01
                with self.assertRaises(ValueError):  # v1.01: andere Firmware am selben Anschluss
                    identity.ensure_target('COM7', 'LICHTMASCHINE')  # v1.01
        finally:  # v1.01
            identity._CONFIRMED.clear()  # v1.01

    def test_matching_type_is_allowed(self):  # v1.00
        with patch.object(identity, 'query_usb', return_value='ZUGZIELANZEIGER'):  # v1.00
            self.assertEqual(identity.ensure_target('COM7', 'ZUGZIELANZEIGER'), 'ZUGZIELANZEIGER')  # v1.00

    def test_confirmed_identity_is_not_reported_in_the_window(self):  # v1.01
        report = Mock()  # v1.01
        identity._CONFIRMED.clear()  # v1.01
        try:  # v1.01
            identity.confirm_foreign('COM7', 'LICHTMASCHINE', 'ZUGZIELANZEIGER')  # v1.01
            for expected, actual in (('ZUGZIELANZEIGER', 'ZUGZIELANZEIGER'), ('LICHTMASCHINE', 'ZUGZIELANZEIGER')):  # v1.01: passend und bestätigt anderes Gerät
                with patch.object(identity, 'query_usb', return_value=actual):  # v1.01
                    self.assertEqual(identity.ensure_target('COM7', expected, report=report), actual)  # v1.01
            report.assert_not_called()  # v1.01: keine Meldung 'Gerätekennung bestätigt'
        finally:  # v1.01
            identity._CONFIRMED.clear()  # v1.01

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
