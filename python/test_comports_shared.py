# Datei-Version: 1.01 (2026-12-28) - test_comports_shared.py
# ----------------------------------------------------------------------------------------------
# Name:           test_comports_shared.py
# Path:           test_comports_shared.py
# Version:        1.01
# Last Update:    2026-12-28
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-28  Prüft serial_transport.list_com_ports (die gemeinsame Stelle, Sperre _COMPORTS_LOCK) statt der frueheren list_comports-Funktion; ohne Hardware, mit einer Ersatz-Quelle als sys.modules-Eintrag
#   1.00  2026-12-26  Neu: prueft die gemeinsame Aufzaehlung der Anschluesse (eine Aufzaehlung zur Zeit) ohne Hardware
# ----------------------------------------------------------------------------------------------
"""Gemeinsame Aufzählung der seriellen Anschlüsse (serial_transport.list_com_ports).

Prüft mit der echten Funktion und einer Ersatz-Quelle, die zählt, wie viele Aufrufe gleichzeitig laufen."""

import sys
import threading
import time
import types
import unittest
from unittest import mock

import serial_transport as T


class FakeSource:
    """wie list_ports.comports: zählt Aufrufe und gleichzeitige Aufrufe"""

    def __init__(self, ports=("COM3",), delay=0.0):
        self.ports = list(ports)
        self.delay = delay
        self.calls = 0
        self.active = 0
        self.max_active = 0
        self.kwargs = []
        self._lock = threading.Lock()

    def __call__(self, include_links=False):
        with self._lock:
            self.calls += 1
            self.active += 1
            self.max_active = max(self.max_active, self.active)
            self.kwargs.append(include_links)
        try:
            if self.delay:
                time.sleep(self.delay)
            return list(self.ports)
        finally:
            with self._lock:
                self.active -= 1


def ersatz_modul(source):
    """sys.modules['serial.tools.list_ports'] ersetzt, damit list_com_ports die Ersatz-Quelle nimmt"""
    modul = types.ModuleType("serial.tools.list_ports")
    modul.comports = source
    return mock.patch.dict(sys.modules, {"serial.tools.list_ports": modul})


class ListComportsTests(unittest.TestCase):

    def setUp(self):
        # keine echten com0com-Testports in diesen Tests
        patcher = mock.patch.object(T, "com0com_extra", lambda known: [])
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_returns_source_result_without_links(self):
        src = FakeSource(["COM3", "COM7"])
        with ersatz_modul(src):
            self.assertEqual(T.list_com_ports(), ["COM3", "COM7"])
        self.assertEqual(src.kwargs, [False])

    def test_result_is_a_copy(self):
        src = FakeSource(["COM3"])
        with ersatz_modul(src):
            res = T.list_com_ports()
            res.append("X")
            self.assertEqual(T.list_com_ports(), ["COM3"])

    def test_every_call_is_fresh(self):
        src = FakeSource(["COM3"])
        with ersatz_modul(src):
            T.list_com_ports()
            src.ports = ["COM3", "COM9"]
            self.assertEqual(T.list_com_ports(), ["COM3", "COM9"])
        self.assertEqual(src.calls, 2)

    def test_concurrent_callers_never_enumerate_in_parallel(self):
        src = FakeSource(["COM3"], delay=0.05)
        with ersatz_modul(src):
            threads = [threading.Thread(target=T.list_com_ports) for _ in range(8)]
            for t in threads:
                t.start()
            for t in threads:
                t.join(10)
        self.assertEqual(src.calls, 8)
        self.assertEqual(src.max_active, 1)

    def test_port_access_lock_does_not_block_or_change_the_result(self):
        src = FakeSource(["COM3"])
        taken, release = threading.Event(), threading.Event()

        def hold_port_lock():
            with T.PORT_ACCESS_LOCK:
                taken.set()
                release.wait(5)

        t = threading.Thread(target=hold_port_lock, daemon=True)
        t.start()
        taken.wait(2)
        try:
            src.ports = ["COM3", "COM9"]
            with ersatz_modul(src):
                self.assertEqual(T.list_com_ports(), ["COM3", "COM9"])
        finally:
            release.set()
            t.join(2)

    def test_exception_of_source_is_passed_and_lock_is_released(self):
        def broken(include_links=False):
            raise OSError("kaputt")
        with ersatz_modul(broken):
            with self.assertRaises(OSError):
                T.list_com_ports()
        src = FakeSource(["COM3"])
        with ersatz_modul(src):
            self.assertEqual(T.list_com_ports(), ["COM3"])
        got = []

        def probe():
            ok = T._COMPORTS_LOCK.acquire(blocking=False)
            got.append(ok)
            if ok:
                T._COMPORTS_LOCK.release()

        t = threading.Thread(target=probe)
        t.start()
        t.join(2)
        self.assertEqual(got, [True])

    def test_timeout_enumerates_without_lock(self):
        src = FakeSource(["COM3"])
        taken, release = threading.Event(), threading.Event()

        def hold_enum_lock():
            with T._COMPORTS_LOCK:
                taken.set()
                release.wait(5)

        t = threading.Thread(target=hold_enum_lock, daemon=True)
        t.start()
        taken.wait(2)
        try:
            with mock.patch.object(T, "COMPORTS_TIMEOUT", 0.05), ersatz_modul(src):
                self.assertEqual(T.list_com_ports(), ["COM3"])
        finally:
            release.set()
            t.join(2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
