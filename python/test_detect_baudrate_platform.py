# Datei-Version: 1.00 (2026-12-27) - test_detect_baudrate_platform.py
# ----------------------------------------------------------------------------------------------
# Name:           test_detect_baudrate_platform.py
# Path:           test_detect_baudrate_platform.py
# Version:        1.00
# Last Update:    2026-12-27
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-27  Neu: Issue 329, die Bootloader-Erkennung des Nano benutzt unter Windows, Linux und macOS die angefragte Baudrate (M07_COM_Port 1.33)
# ----------------------------------------------------------------------------------------------
"""Aufruf: python -m pytest test_detect_baudrate_platform.py   (keine Hardware nötig)

Die Plattform wird über platform.system() nachgebildet (ExcelAPI.checkplatform fragt dort), der Nano durch eine Ersatz-Schnittstelle,
deren Bootloader nur bei seiner Baudrate antwortet."""
import os
import platform
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import proggen.M07_COM_Port as M07  # noqa: E402
import mlpyproggen.Prog_Generator as PG  # noqa: E402

PLATFORMS = ("Windows", "Linux", "Darwin")
SIGNATURE = b"\x1e\x95\x0f"


class FakeNano:
    """Ersatz-Schnittstelle: antwortet nur, wenn sie mit der Baudrate des Bootloaders geöffnet wurde"""

    def __init__(self, bootloader_baud, log):
        self.bootloader_baud, self.log = bootloader_baud, log
        self.is_open, self.in_waiting, self.answer = False, 0, b""

    def open(self):
        self.is_open = True
        self.log["opened"].append(self.baudrate)

    def close(self):
        self.is_open = False

    def reset_input_buffer(self):
        self.answer = b""

    def write(self, data):
        if data == M07.Cmnd_STK_GET_SYNC + M07.Sync_CRC_EOP:
            self.log["sync"].append(self.baudrate)
        if self.baudrate != self.bootloader_baud:
            self.answer = b""
        elif data[:1] == M07.STK_READ_SIGN[:1]:
            self.answer = M07.Resp_STK_INSYNC + SIGNATURE + M07.Resp_STK_OK
        elif data[:1] == M07.Cmnd_STK_GET_PARAMETER[:1]:
            self.answer = M07.Resp_STK_INSYNC + b"\x04" + M07.Resp_STK_OK
        else:
            self.answer = M07.Resp_STK_INSYNC + M07.Resp_STK_OK
        return len(data)

    def read(self, size=1):
        answer, self.answer = self.answer, b""
        return answer


class DetectBaudratePlatformTests(unittest.TestCase):
    def _call(self, system, bootloader_baud, func, detection=True):
        log = {"opened": [], "sync": []}

        class Module:
            PARITY_NONE, STOPBITS_ONE, EIGHTBITS = "N", 1, 8

            @staticmethod
            def Serial():
                return FakeNano(bootloader_baud, log)

        old = PG.global_controller
        PG.global_controller = mock.Mock(spec=["arduino"], arduino=None)
        try:
            with mock.patch.object(platform, "system", lambda: system), \
                    mock.patch.object(M07, "serial", Module), \
                    mock.patch.object(M07, "Detect_Bootloader_Enabled", lambda: detection), \
                    mock.patch.object(M07.M07New, "Bootloader_From_Startmessage", lambda port: None), \
                    mock.patch.dict(M07.BOOTLOADER_CACHE, clear=True), \
                    mock.patch.object(M07.time, "sleep", lambda s: None):
                return func(), log
        finally:
            PG.global_controller = old

    def test_bootloader_is_asked_with_the_requested_baudrate(self):
        for system in PLATFORMS:
            for baud in M07.SYNC_BAUDRATES:
                with self.subTest(system=system, baud=baud):
                    result, log = self._call(system, baud, lambda: M07._DetectArduino_once("COM7", baud))
                    self.assertEqual(result, (1, SIGNATURE))
                    self.assertEqual((log["opened"], log["sync"]), ([baud], [baud]))

    def test_old_and_new_bootloader_are_detected(self):
        for system in PLATFORMS:
            for bootloader in (57600, 115200):
                for start in (57600, 115200):
                    with self.subTest(system=system, bootloader=bootloader, start=start):
                        result, log = self._call(system, bootloader, lambda: M07.Get_Arduino_Baudrate("COM7", start, 0, ""))
                        self.assertEqual(result, bootloader)
                        self.assertEqual(log["sync"][-1], bootloader)

    def test_no_answer_is_not_detected(self):
        for system in PLATFORMS:
            with self.subTest(system=system):
                result, log = self._call(system, None, lambda: M07.Get_Arduino_Baudrate("COM7", 115200, 0, ""))
                self.assertEqual(result, 0)
                self.assertEqual(set(log["opened"]), {57600, 115200})

    def test_blinking_and_disabled_detection_keep_baudrate_without_sync(self):
        for system in PLATFORMS:
            for baud, detection in ((50, True), (115200, False)):
                with self.subTest(system=system, baud=baud, detection=detection):
                    result, log = self._call(system, None, lambda: M07._DetectArduino_once("COM7", baud), detection)
                    self.assertEqual(result, (1, None))
                    self.assertEqual((log["opened"], log["sync"]), ([baud], []))


if __name__ == "__main__":
    unittest.main()
