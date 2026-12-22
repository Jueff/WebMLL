# Datei-Version: 1.00 (2026-12-19)
# Name: test_zugziel_wlan_integration.py | Version: 1.00 | Author: moosbewohner
# Path: test_zugziel_wlan_integration.py | Last Update: 2026-12-19
# Licence: LGPL V2.1
# History: 1.00 2026-12-19 ZZA-Konfiguration über echten lokalen TCP-Transport und Schutz gegen RX-flush.
"""Lokaler Protokoll-Gegenpart, keine ESP32-Ausführung und keine Hardwareverbindung."""  # v1.00
import hashlib  # v1.00
import hmac  # v1.00
from pathlib import Path  # v1.00
import re  # v1.00
import socket  # v1.00
import threading  # v1.00
import unittest  # v1.00
from unittest.mock import patch  # v1.00
from headless import headless_zugziel_device as device  # v1.00
from headless.headless_dyn_config import TcpLink  # v1.00
from _web.web_serial import TcpPort  # v1.00
from test_zugziel_device import BoardSerial, project  # v1.00


class WlanIntegrationTests(unittest.TestCase):  # v1.00
    def test_fragmented_tcp_transfer_beyond_data_960(self):  # v1.00
        source = project()  # v1.00
        source['table'] = [list(source['table'][0]) for _ in range(60)]  # v1.00
        peer = BoardSerial(source)  # v1.00
        errors, offsets = [], []  # v1.00
        server = socket.socket()  # v1.00
        server.bind(('127.0.0.1', 0))  # v1.00
        server.listen(1)  # v1.00
        server.settimeout(10)  # v1.00
        port = server.getsockname()[1]  # v1.00

        def serve():  # v1.00
            try:  # v1.00
                connection, _ = server.accept()  # v1.00
                with connection:  # v1.00
                    connection.settimeout(10)  # v1.00
                    connection.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)  # v1.00
                    nonce = b'0123456789abcdef0123456789abcdef'  # v1.00
                    connection.sendall(nonce+b'\n')  # v1.00
                    stream = connection.makefile('rb')  # v1.00
                    with stream:  # v1.00
                        expected = hmac.digest(b'test-only', nonce, 'sha256').hex().encode()  # v1.00
                        if not hmac.compare_digest(stream.readline().strip(), expected):  # v1.00
                            raise AssertionError('Testanmeldung fehlgeschlagen')  # v1.00
                        connection.sendall(b'OK\n')  # v1.00
                        while True:  # v1.00
                            line = stream.readline()  # v1.00
                            if not line:break  # v1.00
                            if line.startswith(b'~ZZADATA '):offsets.append(int(line.split()[1]))  # v1.00
                            peer.write(line)  # v1.00
                            response, peer.pending = peer.pending, b''  # v1.00
                            connection.sendall(response[:3])  # v1.00
                            connection.sendall(response[3:])  # v1.00
            except BaseException as error:  # v1.00
                errors.append(error)  # v1.00

        thread = threading.Thread(target=serve, daemon=True)  # v1.00
        thread.start()  # v1.00
        try:  # v1.00
            with patch('_web.web_serial.TcpPort', side_effect=lambda host, ignored_port, **kwargs: TcpPort(host, port, **kwargs)):  # v1.00
                link = TcpLink('127.0.0.1', 'test-only', timeout=5)  # v1.00
                try:  # v1.00
                    board = device.Device(link)  # v1.00
                    digest = board.upload(source)  # v1.00
                    restored = board.readback()  # v1.00
                    self.assertEqual(digest, hashlib.sha256(device.build_package(source)).hexdigest())  # v1.00
                    self.assertEqual(device.build_package(restored), device.build_package(source))  # v1.00
                finally:link.close()  # v1.00
            thread.join(10)  # v1.00
            self.assertFalse(thread.is_alive())  # v1.00
            self.assertFalse(errors, errors)  # v1.00
            self.assertGreater(max(offsets), 960)  # v1.00
            self.assertEqual(offsets, list(range(0, len(device.build_package(source)), 96)))  # v1.00
        finally:server.close()  # v1.00

    def test_zza_never_flushes_a_network_or_generic_stream(self):  # v1.00
        root = Path(__file__).parent/'zugzielanzeiger/firmware/src'  # v1.00
        calls = []  # v1.00
        for path in root.glob('ZZA*'):  # v1.00
            code = re.sub(r'/\*.*?\*/|//[^\n]*', '', path.read_text(encoding='utf-8'), flags=re.S)  # v1.00
            calls.extend((path.name, match) for match in re.findall(r'\b(\w+)\s*\.\s*flush\s*\(', code))  # v1.00
        self.assertIn(('ZZA_Runtime.h', 'zzaReceiving'), calls)  # v1.00
        self.assertTrue(all(name in ('Serial', 'zzaReceiving') for _, name in calls), calls)  # v1.00


if __name__ == '__main__':unittest.main()  # v1.00
