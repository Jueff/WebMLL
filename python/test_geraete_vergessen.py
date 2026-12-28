# Datei-Version: 1.01 (2026-12-28) - test_geraete_vergessen.py
# ----------------------------------------------------------------------------------------------
# Name:           test_geraete_vergessen.py
# Version:        1.01
# Last Update:    2026-12-28
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-28  laufende Uploads meldet headless_process (Issue 65, Schritt 1)
#   1.00  2026-12-27  Neu (Issue 334): gemerkter Chip und bestätigtes anderes Gerät werden beim Abziehen vergessen
# ----------------------------------------------------------------------------------------------
"""Was das Programm sich zu einem Anschluss merkt (bestätigter Chip, esptool-Prüfung, bestätigtes anderes Gerät), gilt nur für das Gerät, das dort steckte.
Ohne Hardware: die Anschlussliste von pyserial ist nachgebildet. Aufruf: python -m pytest test_geraete_vergessen.py"""
import sys
import threading
import unittest
from types import SimpleNamespace
from unittest import mock

from serial.tools import list_ports

from _web import web_serial as WS
from headless import headless_port_events as EV
from headless import headless_ports as HP
from headless import headless_process
from headless import headless_usb_detect as UD
from proggen import M07_COM_Port_New as M07New


def port(device="COM7", vid=0x10C4, pid=0xEA60, serial_number="0001", location="1-1"):
    """Anschluss mit CP210x, wie ihn viele ESP32-Platinen haben"""
    return SimpleNamespace(device=device, vid=vid, pid=pid, serial_number=serial_number, location=location,
                           description="CP210x", manufacturer="Silicon Labs", product="", hwid="USB", interface="")


class Vergessen(unittest.TestCase):
    def setUp(self):
        self.ports = [port(), port("COM8", location="1-2")]
        self.lesefehler = False

        def comports(*args, **kwargs):
            if self.lesefehler:
                raise OSError("Anschlussliste nicht lesbar")
            return list(self.ports)

        for p in (mock.patch.object(list_ports, "comports", side_effect=comports),
                  mock.patch.object(UD, "s3_enabled", return_value=True),
                  mock.patch.object(M07New.M02a, "Get_BoardTyp", return_value="ESP32"),
                  mock.patch.object(M07New, "Device_Dialog_Open", False)):
            p.start()
            self.addCleanup(p.stop)
        self.clear()
        self.addCleanup(self.clear)

    def clear(self):
        UD.VERIFIED.clear()
        WS._CHIP_CHECKED.clear()
        M07New._FOREIGN_CONFIRMED.clear()

    def remember(self, dev="COM7"):
        WS._CHIP_CHECKED.add(dev)
        UD.set_verified_chip(dev, "ESP32S3")
        M07New.Set_Foreign_Confirmed(dev, True)

    def assert_remembered(self, dev="COM7"):
        self.assertEqual(UD.VERIFIED.get(dev), "ESP32S3")
        self.assertIn(dev, WS._CHIP_CHECKED)
        self.assertTrue(M07New.Is_Foreign_Confirmed(dev, before_upload=True))

    def assert_forgotten(self, dev="COM7"):
        self.assertNotIn(dev, UD.VERIFIED)
        self.assertNotIn(dev, WS._CHIP_CHECKED)
        self.assertFalse(M07New.Is_Foreign_Confirmed(dev, before_upload=True))

    def unplug_and_replug(self, **neu):
        old = self.ports.pop(0)
        HP.list_ports()
        self.ports.insert(0, port(**neu) if neu else old)
        HP.list_ports()

    def test_abgezogen_wird_vergessen(self):
        self.remember()
        self.unplug_and_replug()
        self.assert_forgotten()
        self.assertTrue(WS.chip_check_needed("COM7"))                          # eine neue Prüfung ist erlaubt

    def test_anderer_anschluss_verschwindet(self):
        self.remember()
        self.ports.pop(1)
        HP.list_ports()
        self.assert_remembered()

    def test_lesefehler_loescht_nichts(self):
        self.remember()
        self.lesefehler = True
        self.assertEqual(HP.list_ports(), [])
        self.assert_remembered()

    def test_gleicher_name_andere_usb_daten(self):
        for neu in ({"serial_number": "0002"}, {"pid": 0xEA70}, {"location": "1-9"}):
            with self.subTest(neu=neu):
                self.clear()
                self.ports[0] = port()
                self.remember()
                self.ports[0] = port(**neu)                                    # Tausch, den niemand beobachtet hat
                HP.list_ports()
                self.assert_forgotten()

    def test_waehrend_eines_vorgangs_bleibt_alles(self):
        from _web.web_shared_jobs import SHARED_JOBS
        for name, patch in (("Befehl", mock.patch.dict(SHARED_JOBS, {"n": 1})),
                            ("Setup übertragen", mock.patch.dict(SHARED_JOBS, {"transfer": 1})),
                            ("Flash", mock.patch.dict(SHARED_JOBS, {"flash": 1})),
                            ("esptool", headless_process.operation())):
            with self.subTest(name), patch:
                self.clear()
                self.remember()
                self.unplug_and_replug()
                self.assert_remembered()

    def test_offene_geraeteauswahl_vergisst_trotz_befehl(self):
        from _web.web_shared_jobs import SHARED_JOBS
        self.remember()
        with mock.patch.dict(SHARED_JOBS, {"n": 1}), mock.patch.object(M07New, "Device_Dialog_Open", True):   # Auswahl aus einem Befehl heraus: hier wird umgesteckt
            self.unplug_and_replug()
        self.assert_forgotten()

    def test_wlan_adresse_bleibt(self):
        M07New.Set_Foreign_Confirmed("IP:192.168.1.5", True)
        HP.list_ports()
        self.assertTrue(M07New.Is_Foreign_Confirmed("IP:192.168.1.5"))

    def test_nachsehen_liest_nur_wenn_etwas_gemerkt_ist(self):
        HP.recheck()
        self.assertEqual(list_ports.comports.call_count, 0)
        self.remember()
        self.ports.pop(0)
        HP.recheck()
        self.assert_forgotten()

    def test_tausch_waehrend_eines_vorgangs_faellt_am_ende_auf(self):
        from _web.web_shared_jobs import SHARED_JOBS
        self.remember()
        with mock.patch.dict(SHARED_JOBS, {"n": 1}):
            self.ports.pop(0)
            HP.recheck()                                                       # Meldung des Betriebssystems während des Vorgangs
            self.assert_remembered()
        HP.recheck()                                                           # Ende des Vorgangs
        self.assert_forgotten()


class Meldungen(unittest.TestCase):
    """headless_port_events: kein Abfragen in Zeitabständen, der Aufruf kommt durch die Meldung"""

    def test_meldung_ruft_den_empfaenger(self):
        called = threading.Event()
        with mock.patch.dict(EV._state, {"started": False, "callback": None}), \
             mock.patch.object(EV, "_changed", threading.Event()), \
             mock.patch.object(EV, "_start_windows"), mock.patch.object(EV, "_start_linux"), mock.patch.object(EV, "_start_macos"):
            self.assertTrue(EV.start(called.set))
            self.assertFalse(called.wait(0.2))                                 # ohne Meldung kein Aufruf
            EV.notify()
            self.assertTrue(called.wait(5))

    def test_einrichten_fehlgeschlagen(self):
        with mock.patch.dict(EV._state, {"started": False, "callback": None}), mock.patch.object(EV.sys, "platform", "linux"), \
             mock.patch.object(EV, "_start_linux", side_effect=OSError("kein Netlink")), self.assertLogs(EV.logger, "WARNING"):
            self.assertFalse(EV.start(lambda: None))

    def test_uevent_des_kernels(self):
        def uevent(*fields):
            return b"\0".join((b"remove@/devices/x",) + fields) + b"\0"
        self.assertTrue(EV.is_tty_uevent(uevent(b"ACTION=remove", b"SUBSYSTEM=tty", b"DEVNAME=ttyUSB0")))
        self.assertTrue(EV.is_tty_uevent(uevent(b"ACTION=add", b"SUBSYSTEM=tty")))
        self.assertFalse(EV.is_tty_uevent(uevent(b"ACTION=remove", b"SUBSYSTEM=usb")))
        self.assertFalse(EV.is_tty_uevent(uevent(b"ACTION=change", b"SUBSYSTEM=tty")))

    @unittest.skipUnless(sys.platform in ("win32", "linux", "darwin"), "nur Windows, Linux, macOS")
    def test_einrichten_auf_diesem_system(self):
        with mock.patch.dict(EV._state, {"started": False, "callback": None}), mock.patch.object(EV, "_changed", threading.Event()):
            self.assertTrue(EV.start(lambda: None))


if __name__ == "__main__":
    unittest.main()
