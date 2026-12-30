# Datei-Version: 1.01 (2026-12-29) - test_com0com_ports.py
# ----------------------------------------------------------------------------------------------
# Name:           test_com0com_ports.py
# Path:           test_com0com_ports.py
# Version:        1.01
# Last Update:    2026-12-29
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.01  2026-12-29  Die Tests in NanoFakeArt fragen kein echtes Gerät mehr (COM6, COM41). Zeilen mit '# v1.01'
#   1.00  2026-12-28  Neu: com0com-Anschlüsse der Fakes in der Anschlussliste (serial_transport.list_com_ports); echte Geräte bleiben unverändert
# ----------------------------------------------------------------------------------------------
"""pyserial zählt die com0com-Anschlüsse nicht auf, sie kommen aus der Registry (SERIALCOMM) und nur mit com0com_test_namen.json. Der Test mit der echten Registry läuft nur
unter Windows mit installiertem com0com. Dass kein anderer Code pyserial direkt fragt, prüft test_headless_ports.py."""
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from serial.tools.list_ports_common import ListPortInfo  # noqa: E402

import proggen.M07_COM_Port as M07  # noqa: E402
import serial_transport as ST  # noqa: E402

SERIALCOMM_BEISPIEL = {
    r"\Device\Serial0": "COM6",
    r"\Device\Silabser0": "COM3",
    r"\Device\com0com10": "COM40",
    r"\Device\com0com20": "COM41",
}


def registry(serialcomm):
    """Statt der echten Registry diese Anschluesse."""
    return mock.patch.object(ST, "com0com_registry", return_value=serialcomm)


class DatenordnerTest(unittest.TestCase):
    """Eigener Datenordner mit com0com_test_namen.json (die Ergaenzung ist nur an, wenn die Datei Eintraege hat)."""

    def setUp(self):
        self.neuer_ordner()
        self.schreibe(ST.TEST_NAMEN, {"COM43": "Raspberry Pi Pico (com0com, nur Test)"})

    def neuer_ordner(self):
        """Ab jetzt gilt ein leerer Datenordner."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        umgebung = mock.patch.dict(os.environ, {"MLL_DATA_DIR": tmp.name})
        umgebung.start()
        self.addCleanup(umgebung.stop)

    @staticmethod
    def schreibe(name, daten):
        with open(os.path.join(os.environ["MLL_DATA_DIR"], name), "w", encoding="utf-8") as f:
            json.dump(daten, f)


class Com0comZusatz(DatenordnerTest):

    def test_ohne_namensdatei_keine_zusaetze(self):
        self.neuer_ordner()
        with registry(SERIALCOMM_BEISPIEL):
            self.assertEqual(ST.com0com_extra([]), [])

    def test_nur_com0com_eintraege_werden_ergaenzt(self):
        with registry(SERIALCOMM_BEISPIEL):
            zusatz = ST.com0com_extra([])
        self.assertEqual([p.device for p in zusatz], ["COM40", "COM41"])

    def test_vorhandene_ports_werden_nicht_doppelt_aufgenommen(self):
        bekannt = [ListPortInfo("COM40", skip_link_detection=True)]
        with registry(SERIALCOMM_BEISPIEL):
            zusatz = ST.com0com_extra(bekannt)
        self.assertEqual([p.device for p in zusatz], ["COM41"])

    def test_beschreibung_und_kennung(self):
        with registry({r"\Device\com0com10": "COM40"}):
            (info,) = ST.com0com_extra([])
        self.assertEqual(info.description, "com0com (virtuell)")  # ohne MLL_DATA_DIR-Datei com0com_test_namen.json
        self.assertEqual(info.hwid, "com0com")
        self.assertIsNone(info.vid)  # keine USB-Kennung: nur mit 'Unbekannte Ports anzeigen'

    def test_ohne_registry_keine_zusaetze(self):
        with registry({}):
            self.assertEqual(ST.com0com_extra([]), [])

    def test_linux_liest_keine_registry(self):
        if os.name == "nt":
            self.skipTest("nur unter Linux/macOS")
        self.assertEqual(ST.com0com_registry(), {})


@unittest.skipUnless(sys.platform == "win32", "Registry SERIALCOMM gibt es nur unter Windows")
class Com0comRegistry(DatenordnerTest):

    def test_echte_registry_zeigt_com0com_ports(self):
        werte = ST.com0com_registry()
        com0com = [v for k, v in werte.items() if "com0com" in k.lower()]
        if not com0com:
            self.skipTest("kein com0com-Paar in der Registry")
        zusatz = [p.device for p in ST.com0com_extra([])]
        self.assertEqual(sorted(zusatz), sorted(com0com))


class NanoFakeArt(DatenordnerTest):
    """com0com_test_arten.json: die Art eines Nano-Fake bestimmt die Baudrate, ohne den Bootloader abzufragen."""

    def setUp(self):  # v1.01
        """Get_Arduino_Baudrate fragt vor DetectArduino die Startmeldung ab und öffnet dafür den Anschluss: ein Nano, der wirklich dort steckt, würde antworten."""  # v1.01
        super().setUp()  # v1.01
        startmeldung = mock.patch.object(M07.M07New, "Bootloader_From_Startmessage", return_value=None)  # v1.01
        startmeldung.start()  # v1.01
        self.addCleanup(startmeldung.stop)  # v1.01

    def _arten(self, arten, serialcomm=SERIALCOMM_BEISPIEL):
        self.schreibe(ST.TEST_ARTEN, arten)
        self.schreibe(ST.TEST_NAMEN, {"COM41": "CH340 (com0com, nur Test)"})
        return registry(serialcomm)

    def test_art_nur_fuer_fake_anschluss(self):
        with self._arten({"COM41": "nano_old", "COM9": "nano_old"}):
            self.assertEqual(ST.testfake_art("com41"), "nano_old")
            self.assertIsNone(ST.testfake_art("COM9"))       # kein com0com-Port der Registry
            self.assertIsNone(ST.testfake_art("COM6"))

    def test_ohne_datei_keine_art(self):
        self.neuer_ordner()
        with registry(SERIALCOMM_BEISPIEL):
            self.assertIsNone(ST.testfake_art("COM41"))

    def test_baudrate_je_art_bootloader_wird_trotzdem_abgefragt(self):
        # Die Abfrage antwortet wie ein Fake (auf jede Baudrate): sie wird gestartet, die Baudrate kommt aus der Art
        abfragen = []

        def antwort(port, baud, *args, **kwargs):
            abfragen.append(baud)
            return 1, 0x1E9516

        for art, baud in (("nano_old", 57600), ("nano_new", 115200), ("nano_full", 115200)):
            abfragen.clear()
            with self._arten({"COM41": art}), mock.patch.object(ST, "testfake_art", return_value=art), \
                    mock.patch.object(M07, "DetectArduino", side_effect=antwort):
                self.assertEqual(M07.Get_Arduino_Baudrate("COM41", 115200, 0, ""), baud, art)
            self.assertTrue(abfragen, art)  # die Bootloader-Abfrage lief

    def test_fake_ohne_antwort_bleibt_null(self):
        with mock.patch.object(ST, "testfake_art", return_value="nano_old"), \
                mock.patch.object(M07, "DetectArduino", return_value=(0, 0)):
            self.assertEqual(M07.Get_Arduino_Baudrate("COM41", 115200, 0, "", False), 0)

    def test_nano_fake_ist_nano_fuer_den_upload_check(self):
        info = ListPortInfo("COM41", skip_link_detection=True)
        info.hwid = "com0com"
        with mock.patch.object(ST, "testfake_art", return_value="nano_old"):
            self.assertEqual(M07.Classify_Port(info), "Nano")
        for art, typ in (("uno", "Nano"), ("esp32", "ESP32"), ("esp32s3", "ESP32"), ("esp32_no_cfg", "ESP32"), ("pico", "Pico"), ("silent", "")):
            with mock.patch.object(ST, "testfake_art", return_value=art):
                self.assertEqual(M07.Classify_Port(info), typ, art)
        with mock.patch.object(ST, "testfake_art", return_value=None):
            self.assertEqual(M07.Classify_Port(info), "")

    def test_baudrate_des_uno(self):
        with mock.patch.object(ST, "testfake_art", return_value="uno"), mock.patch.object(M07, "DetectArduino", return_value=(1, 0x1E950F)):
            self.assertEqual(M07.Get_Arduino_Baudrate("COM41", 57600, 0, ""), 115200)

    def test_echter_anschluss_wird_wie_vorher_abgefragt(self):
        with mock.patch.object(ST, "testfake_art", return_value=None), \
                mock.patch.object(M07, "DetectArduino", return_value=(0, 0)):
            self.assertEqual(M07.Get_Arduino_Baudrate("COM6", 115200, 0, "", False), 0)


class EchteGeraeteUnveraendert(DatenordnerTest):
    """Ein Eintrag in com0com_test_namen.json darf nie ein echtes Geraet treffen: nur Ports, die in der Registry zu com0com gehoeren, gelten als Fake."""

    def _fake(self, namen, serialcomm):
        self.schreibe(ST.TEST_NAMEN, namen)
        with registry(serialcomm):
            return ST.testfake_ports()

    def test_nur_com0com_ports_der_registry_sind_fake(self):
        fake = self._fake({"COM41": "x", "COM9": "y"}, SERIALCOMM_BEISPIEL)
        self.assertEqual(fake, {"COM41"})                       # COM9 steht in der Datei, ist aber kein com0com-Port

    def test_ohne_namensdatei_gibt_es_keine_fakes(self):
        self.neuer_ordner()
        with registry(SERIALCOMM_BEISPIEL):
            self.assertEqual(ST.testfake_ports(), set())

    def test_ohne_com0com_in_der_registry_gibt_es_keine_fakes(self):
        self.assertEqual(self._fake({"COM43": "x"}, {r"\Device\Serial0": "COM6"}), set())

    def test_list_port_names_ergaenzt_keinen_echten_port(self):
        import headless.headless_dyn_config as DC
        import serial.tools.list_ports as lp
        echte = {str(p.device).upper() for p in lp.comports()}
        stale = "COM98"
        self.assertNotIn(stale, echte)
        self._fake({stale: "Raspberry Pi Pico"}, {r"\Device\Serial0": "COM6"})
        with registry({r"\Device\Serial0": "COM6"}):
            namen = {str(d).upper() for d, *_ in DC.list_port_names()}
        self.assertNotIn(stale, namen)                           # veralteter Eintrag: kein Phantomanschluss

    def test_erase_filesystem_laeuft_fuer_echte_ports_weiter(self):
        import headless.headless_esp32_ota as OTA
        meldungen = []

        class WeiterGegangen(Exception):
            pass
        self._fake({"COM9": "Raspberry Pi Pico"}, {r"\Device\Serial0": "COM6"})     # COM9 ist kein com0com-Port
        with registry({r"\Device\Serial0": "COM6"}), \
                mock.patch.object(OTA, "_esptool_tools", side_effect=WeiterGegangen):
            with self.assertRaises(WeiterGegangen):             # nicht uebersprungen: der echte Ablauf beginnt
                OTA.erase_filesystem("COM9", meldungen.append)
        self.assertEqual(meldungen, [])

    def test_erase_filesystem_ueberspringt_nur_echte_fakes(self):
        import headless.headless_esp32_ota as OTA
        meldungen = []
        self._fake({"COM41": "x"}, SERIALCOMM_BEISPIEL)
        with registry(SERIALCOMM_BEISPIEL):
            self.assertFalse(OTA.erase_filesystem("COM41", meldungen.append))
        self.assertTrue(any("Fake" in m for m in meldungen))

    def test_classify_port_echter_geraete(self):
        pico = ListPortInfo("COM7", skip_link_detection=True)
        pico.hwid = "USB VID:PID=2E8A:000A SER=E6635C469F96462E"
        pico.vid, pico.pid, pico.description = 0x2E8A, 0x000A, "Serielles USB-Gerät (COM7)"
        self.assertEqual(M07.Classify_Port(pico), "Pico")
        nano = ListPortInfo("COM16", skip_link_detection=True)
        nano.hwid = "USB VID:PID=1A86:7523"
        nano.vid, nano.pid, nano.description = 0x1A86, 0x7523, "USB-SERIAL CH340 (COM16)"
        self.assertEqual(M07.Classify_Port(nano), "Nano")


class EineQuelleDerAnschlussliste(DatenordnerTest):
    """Alle Anschluesse kommen aus serial_transport.list_com_ports; kein anderer Produktionscode fragt pyserial direkt ab."""

    def test_ohne_namensdatei_genau_pyserial(self):
        import serial.tools.list_ports as lp
        self.neuer_ordner()
        self.assertEqual([p.device for p in ST.list_com_ports()], [p.device for p in lp.comports()])

    def test_ohne_com0com_wird_der_datenordner_nicht_angefasst(self):
        import userdata
        with registry({r"\\Device\\Serial0": "COM6"}), \
                mock.patch.object(userdata, "data_dir", side_effect=AssertionError("data_dir darf nicht aufgerufen werden")):
            self.assertEqual(ST.com0com_extra([]), [])
            self.assertEqual(ST.testfake_ports(), set())
            ST.list_com_ports()

    def test_fehler_in_den_zusaetzen_stoert_die_echte_liste_nicht(self):
        import serial.tools.list_ports as lp
        with mock.patch.object(ST, "com0com_extra", side_effect=RuntimeError("kaputt")):
            self.assertEqual([p.device for p in ST.list_com_ports()], [p.device for p in lp.comports()])
        with mock.patch.object(ST, "com0com_registry", side_effect=RuntimeError("kaputt")):
            self.assertEqual(ST.testfake_ports(), set())         # der Upload-Ablauf bekommt nie einen Fehler

    def test_gesperrte_fake_anschluesse(self):
        self.schreibe(ST.TEST_OFFEN, ["COM40", "COM9"])         # COM9 ist kein com0com-Port
        with registry(SERIALCOMM_BEISPIEL):
            self.assertEqual(ST.com0com_fake_ports(), {"COM40"})
        with registry({r"\Device\Serial0": "COM6"}):
            self.assertEqual(ST.com0com_fake_ports(), set())    # ohne com0com: nichts gesperrt
        self.neuer_ordner()
        with registry(SERIALCOMM_BEISPIEL):
            self.assertEqual(ST.com0com_fake_ports(), set())    # ohne Datei: nichts gesperrt

    def test_fake_nach_name_und_anschluss(self):
        """ist_testfake nimmt den Namen und den Anschluss von pyserial."""
        self.schreibe(ST.TEST_NAMEN, {"COM41": "x", "COM9": "y"})
        with registry(SERIALCOMM_BEISPIEL):
            self.assertEqual([ST.ist_testfake(p) for p in ("COM41", " com41", "COM9", "COM6", "")], [True, True, False, False, False])
            self.assertTrue(all(ST.ist_testfake(p) for p in ST.com0com_extra([])))
        self.assertFalse(ST.ist_testfake(ListPortInfo("COM41", skip_link_detection=True)))


if __name__ == "__main__":
    unittest.main()
