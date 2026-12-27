# Datei-Version: 1.00 (2026-12-25) - test_esp32_chip_firmware.py
# ----------------------------------------------------------------------------------------------
# Name:           test_esp32_chip_firmware.py
# Path:           test_esp32_chip_firmware.py
# Version:        1.00
# Last Update:    2026-12-25
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-25  Neu: ESP32 oder ESP32-S3 aus der Antwort ~MLLINFO der Firmware statt über einen Reset mit esptool
# ----------------------------------------------------------------------------------------------
"""Aufruf: python test_esp32_chip_firmware.py

Echte Funktionen und echte Arbeitsmappe (wie test_esp32s3.py); ersetzt sind die Anschlussliste, der geöffnete Anschluss (FakeDevice) und esptool.
Nicht geprüft: echte Hardware, die Geräteauswahl in der Oberfläche."""
import unittest
from unittest import mock

import test_esp32s3 as S3  # setzt MLL_DATA_DIR auf einen eigenen Ordner
from test_geraetesuche_info import FakeDevice
import proggen.M07_COM_Port as M07
import proggen.M07_COM_Port_New as M07New
from _web import web_serial as WS
from _web import web_startpage as SP
from _web import web_device_rules as DS
from headless import headless_esp32_ota as OTA
from headless import headless_usb_detect as UD

CP210X = ("COM77", 0x10C4, "Silicon Labs CP210x USB to UART Bridge (COM77)", 0xEA60)  # USB-Kennung sagt: ESP32
CH343 = ("COM77", 0x1A86, "USB-Enhanced-SERIAL CH343 (COM77)", 0x55D3)  # USB-Kennung sagt: ESP32-S3
USB_S3 = ("COM77", 0x303A, "Serielles USB-Gerät (COM77)", 0x1001)  # gesperrter USB-Stecker des ESP32-S3


def info(platform, typ="LICHTMASCHINE", hw=""):
    return "~MLLINFO type=%s platform=%s%s ver=6.72" % (typ, platform, " hw=" + hw if hw else "")


class ChipAusFirmware(S3.Base):
    def setUp(self):
        self.antwort, self.geoeffnet = None, []
        self.anschluss = CP210X
        self.esptool = mock.Mock(return_value="")
        for patch in (mock.patch.object(M07.portlist, "comports", lambda include_links=False: [S3.port(*self.anschluss)] if self.anschluss else []),
                      mock.patch.object(M07New, "_Open_Serial", self.open), mock.patch.object(M07New, "_Main_Connection", lambda _p: (None, None)),
                      mock.patch.object(OTA, "detect_chip", self.esptool), mock.patch.object(UD, "S3_PROVIDER", None)):
            patch.start()
            self.addCleanup(patch.stop)
        frage = M07New.Query_Info
        kurz = mock.patch.object(M07New, "Query_Info", lambda port, board, with_cfg=True: frage(port, board, 0.2, with_cfg))  # ohne Antwort nicht 1,2 s warten
        kurz.start()
        self.addCleanup(kurz.stop)
        UD.VERIFIED.clear()
        self.addCleanup(UD.VERIFIED.clear)
        self.addCleanup(WS._CHIP_CHECKED.clear)

    def open(self, port, *_a, **_k):
        self.geoeffnet.append(port)
        return FakeDevice(self.antwort)

    def test_antwort_wird_gemerkt(self):
        for platform in ("ESP32", "ESP32S3", "ESP32"):  # auch ein Wechsel des Boards am selben Anschluss
            self.antwort = info(platform)
            M07New.Query_Info("COM77", "esp32", with_cfg=False)
            self.assertEqual(UD.VERIFIED, {"COM77": platform})
            self.assertEqual(UD.chip_for_device("COM77", comports=M07.portlist.comports), platform)

    def test_neue_und_alte_form_gleich(self):
        for chip in ("ESP32", "ESP32S3"):
            ergebnis = []
            for self.antwort in (info(chip), info("PRO", hw=chip)):  # alte Firmware, neue Firmware
                UD.VERIFIED.clear()
                fw = M07New.Query_Info("COM77", "esp32", with_cfg=False)[1]
                ergebnis.append((fw["type"], fw["platform"], fw["ver"], dict(UD.VERIFIED)))
            self.assertEqual(ergebnis, [("LICHTMASCHINE", chip, "6.72", {"COM77": chip})] * 2)

    def test_pro_ohne_bekannten_chip(self):
        self.esptool.return_value = "ESP32S3"
        for hw in ("", "ESP32C6"):
            UD.VERIFIED.clear()
            self.antwort = info("PRO", hw=hw)
            self.assertEqual(M07New.Query_ESP32_Chip("COM77"), "", hw)
            self.assertEqual(UD.VERIFIED, {})
            port = {"dev": "COM77", "usb_group": "Pro", "sets": {"esp32"}, "info": {"type": "LICHTMASCHINE", "platform": "PRO"}}
            self.assertEqual(DS.port_hardware(port, SP.hardware_platform_of), "ESP32")  # die Hardware kommt dann aus der USB-Kennung
            self.assertTrue(WS.verify_esp32_chip("COM77"))  # dann prüft esptool
            self.assertEqual(UD.VERIFIED, {"COM77": "ESP32S3"})

    def test_pico_mit_und_ohne_hw(self):
        for self.antwort in (info("PICO"), info("PICO", hw="RP2040")):  # alte Firmware, neue Firmware
            fw = M07New.Query_Info("COM77", "pico", with_cfg=False)[1]
            self.assertEqual((fw["type"], fw["platform"], fw["ver"]), ("LICHTMASCHINE", "PICO", "6.72"))
            self.assertEqual(SP.hardware_platform_of(fw["type"], fw["platform"]), "PICO")
        self.assertEqual(UD.VERIFIED, {})

    def test_andere_angaben(self):
        for platform in ("PICO", "ZZA", "unknown", ""):
            self.antwort = info(platform, "ZUGZIELANZEIGER")
            self.assertEqual(M07New.Query_ESP32_Chip("COM77"), "", platform)
        self.assertEqual(UD.VERIFIED, {})

    def test_kein_anschluss(self):
        self.antwort = info("ESP32")
        for port in ("", " ", None, "IP:192.168.1.5", "COM78"):
            self.assertEqual(M07New.Query_ESP32_Chip(port), "")
        self.assertEqual(self.geoeffnet, [])

    def test_esptool_nur_ohne_antwort(self):
        self.antwort = info("ESP32S3")
        self.assertTrue(WS.verify_esp32_chip("COM77"))
        self.esptool.assert_not_called()
        self.assertEqual(UD.VERIFIED, {"COM77": "ESP32S3"})
        UD.VERIFIED.clear()
        self.antwort, self.esptool.return_value = None, "ESP32"
        self.assertTrue(WS.verify_esp32_chip("COM77"))
        self.assertEqual(self.esptool.call_count, 1)
        self.assertEqual(UD.VERIFIED, {"COM77": "ESP32"})

    def hochladen(self, board, frage=True):
        zelle = (self.M02.SH_VARS_ROW, self.M25.COMPort_COL)
        vorher = self.P01.Cells(*zelle).Value
        try:
            self.set_board(board)
            self.P01.CellDict[zelle] = 77
            self.M08.Adapt_ESP32_Chip_To_Port(AskFirmware=frage)
            return str(self.P01.Cells(self.M02.SH_VARS_ROW, self.M25.BUILDOP_COL).Value)
        finally:
            self.P01.CellDict[zelle] = vorher

    def test_hochladen_s3_mit_cp210x(self):
        M02 = self.M02
        self.antwort = info("ESP32S3")
        self.assertEqual(self.hochladen(M02.BOARD_ESP32S3), M02.BOARD_ESP32S3)  # nach dem Programmstart, ohne Geräteauswahl
        self.antwort = info("ESP32")  # anderes Board am selben Anschluss
        self.assertEqual(self.hochladen(M02.BOARD_ESP32S3), M02.BOARD_ESP32)
        self.esptool.assert_not_called()

    def test_hochladen_ohne_antwort(self):
        M02 = self.M02
        self.assertEqual(self.hochladen(M02.BOARD_ESP32S3), M02.BOARD_ESP32)  # wie bisher: USB-Kennung
        self.anschluss = CH343
        self.assertEqual(self.hochladen(M02.BOARD_ESP32), M02.BOARD_ESP32S3)
        self.esptool.assert_not_called()

    def test_hochladen_fragt_nicht(self):
        M02 = self.M02
        self.antwort = info("ESP32S3")
        self.hochladen(M02.BOARD_ESP32, frage=False)  # nur Dateien erzeugen
        self.hochladen(M02.BOARD_NANO_NEW)  # kein ESP32 im Blatt
        with mock.patch.object(UD, "S3_PROVIDER", lambda: False):  # ESP32-S3 Unterstützung aus
            self.assertEqual(self.hochladen(M02.BOARD_ESP32), M02.BOARD_ESP32)
        self.anschluss = USB_S3
        self.hochladen(M02.BOARD_ESP32)
        self.assertEqual(self.geoeffnet, [])


if __name__ == "__main__":
    unittest.main()
