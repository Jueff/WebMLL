# Datei-Version: 1.08 (2026-12-26) - test_com0com_ports.py
# 1.08: Typ eines Fake-Anschlusses nach seiner Art, auch ESP32 und Uno.
# 1.07: Art eines Nano-Fake (com0com_test_arten.json): die Baudrate kommt aus der Art (57600 alt, 115200 neu), die Bootloader-Abfrage laeuft.
# 1.06: Gesperrte Fake-Anschluesse (com0com_fake_offen.json): nur Ports, die in der Registry zu com0com gehoeren.
# 1.05: Ein Fehler in den com0com-Zusaetzen stoert weder die Anschlussliste noch den Upload.
# 1.04: Ohne com0com in der Registry wird der Datenordner nie angefasst (keine Nebenwirkung fuer Anwender ohne com0com).
# 1.03: Die Anschlussliste hat eine Quelle (serial_transport.list_com_ports, 1.05); Test, dass kein anderer Produktionscode pyserial direkt abfragt.
# 1.02: Echte Geraete unveraendert: Fake-Erkennung nur fuer com0com-Ports der Registry (veralteter Eintrag trifft keinen echten Port), ohne Namensdatei alles wie vorher.
# 1.01: Testdatenordner mit com0com_test_namen.json (Ergaenzung nur mit Eintraegen), Test ohne Datei.
# Tests fuer die com0com-Ports in der Anschlussliste (M07_COM_Port 1.27, v6.37): pyserial zaehlt sie nicht auf,
# sie kommen aus der Registry (SERIALCOMM). Der Registry-Test laeuft nur unter Windows mit installiertem com0com.
import os
import sys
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


class DatenordnerTest(unittest.TestCase):
    """Eigener Datenordner mit com0com_test_namen.json (die Ergaenzung ist nur an, wenn die Datei Eintraege hat)."""

    def setUp(self):
        import tempfile
        import json
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        with open(os.path.join(tmp.name, "com0com_test_namen.json"), "w", encoding="utf-8") as f:
            json.dump({"COM43": "Raspberry Pi Pico (com0com, nur Test)"}, f)
        alt = os.environ.get("MLL_DATA_DIR")
        os.environ["MLL_DATA_DIR"] = tmp.name
        self.addCleanup(lambda: os.environ.__setitem__("MLL_DATA_DIR", alt) if alt is not None else os.environ.pop("MLL_DATA_DIR", None))


class Com0comZusatz(DatenordnerTest):

    def test_ohne_namensdatei_keine_zusaetze(self):
        import tempfile
        with tempfile.TemporaryDirectory() as leer:
            os.environ["MLL_DATA_DIR"] = leer
            with mock.patch.object(ST, "com0com_registry", return_value=SERIALCOMM_BEISPIEL):
                self.assertEqual(ST.com0com_extra([]), [])

    def test_nur_com0com_eintraege_werden_ergaenzt(self):
        with mock.patch.object(ST, "com0com_registry", return_value=SERIALCOMM_BEISPIEL):
            zusatz = ST.com0com_extra([])
        self.assertEqual([p.device for p in zusatz], ["COM40", "COM41"])

    def test_vorhandene_ports_werden_nicht_doppelt_aufgenommen(self):
        bekannt = [ListPortInfo("COM40", skip_link_detection=True)]
        with mock.patch.object(ST, "com0com_registry", return_value=SERIALCOMM_BEISPIEL):
            zusatz = ST.com0com_extra(bekannt)
        self.assertEqual([p.device for p in zusatz], ["COM41"])

    def test_beschreibung_und_kennung(self):
        with mock.patch.object(ST, "com0com_registry", return_value={r"\Device\com0com10": "COM40"}):
            (info,) = ST.com0com_extra([])
        self.assertEqual(info.description, "com0com (virtuell)")  # ohne MLL_DATA_DIR-Datei com0com_test_namen.json
        self.assertEqual(info.hwid, "com0com")
        self.assertIsNone(info.vid)  # keine USB-Kennung: nur mit 'Unbekannte Ports anzeigen'

    def test_ohne_registry_keine_zusaetze(self):
        with mock.patch.object(ST, "com0com_registry", return_value={}):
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

    def _arten(self, arten, serialcomm=SERIALCOMM_BEISPIEL):
        import json
        with open(os.path.join(os.environ["MLL_DATA_DIR"], "com0com_test_arten.json"), "w", encoding="utf-8") as f:
            json.dump(arten, f)
        with open(os.path.join(os.environ["MLL_DATA_DIR"], "com0com_test_namen.json"), "w", encoding="utf-8") as f:
            json.dump({"COM41": "CH340 (com0com, nur Test)"}, f)
        return mock.patch.object(ST, "com0com_registry", return_value=serialcomm)

    def test_art_nur_fuer_fake_anschluss(self):
        with self._arten({"COM41": "nano_old", "COM9": "nano_old"}):
            self.assertEqual(ST.testfake_art("com41"), "nano_old")
            self.assertIsNone(ST.testfake_art("COM9"))       # kein com0com-Port der Registry
            self.assertIsNone(ST.testfake_art("COM6"))

    def test_ohne_datei_keine_art(self):
        import tempfile
        with tempfile.TemporaryDirectory() as leer:
            os.environ["MLL_DATA_DIR"] = leer
            with mock.patch.object(ST, "com0com_registry", return_value=SERIALCOMM_BEISPIEL):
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
                mock.patch.object(M07, "DetectArduino", return_value=(0, 0)), \
                mock.patch.object(M07, "Detect_Bootloader_Enabled", return_value=False):
            self.assertEqual(M07.Get_Arduino_Baudrate("COM41", 115200, 0, "", False), 0)

    def test_nano_fake_ist_nano_fuer_den_upload_check(self):
        info = ListPortInfo("COM41", skip_link_detection=True)
        info.hwid = "com0com"
        with mock.patch.object(ST, "testfake_art", return_value="nano_old"):
            self.assertEqual(M07.Classify_Port(info), "Nano")
        for art, typ in (("uno", "Nano"), ("esp32", "ESP32"), ("esp32s3", "ESP32"), ("esp32_ohne_cfg", "ESP32"), ("pico", "Pico"), ("stumm", "")):
            with mock.patch.object(ST, "testfake_art", return_value=art):
                self.assertEqual(M07.Classify_Port(info), typ, art)
        with mock.patch.object(ST, "testfake_art", return_value=None):
            self.assertEqual(M07.Classify_Port(info), "")

    def test_echter_anschluss_wird_wie_vorher_abgefragt(self):
        with mock.patch.object(ST, "testfake_art", return_value=None), \
                mock.patch.object(M07, "DetectArduino", return_value=(0, 0)), \
                mock.patch.object(M07, "Detect_Bootloader_Enabled", return_value=False):
            self.assertEqual(M07.Get_Arduino_Baudrate("COM6", 115200, 0, "", False), 0)


class EchteGeraeteUnveraendert(DatenordnerTest):
    """Ein Eintrag in com0com_test_namen.json darf nie ein echtes Geraet treffen: nur Ports, die in der Registry zu com0com gehoeren, gelten als Fake."""

    def _fake(self, namen, serialcomm):
        import json
        with open(os.path.join(os.environ["MLL_DATA_DIR"], "com0com_test_namen.json"), "w", encoding="utf-8") as f:
            json.dump(namen, f)
        with mock.patch.object(ST, "com0com_registry", return_value=serialcomm):
            return ST.testfake_ports()

    def test_nur_com0com_ports_der_registry_sind_fake(self):
        fake = self._fake({"COM41": "x", "COM9": "y"}, SERIALCOMM_BEISPIEL)
        self.assertEqual(fake, {"COM41"})                       # COM9 steht in der Datei, ist aber kein com0com-Port

    def test_ohne_namensdatei_gibt_es_keine_fakes(self):
        import tempfile
        with tempfile.TemporaryDirectory() as leer:
            os.environ["MLL_DATA_DIR"] = leer
            with mock.patch.object(ST, "com0com_registry", return_value=SERIALCOMM_BEISPIEL):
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
        with mock.patch.object(ST, "com0com_registry", return_value={r"\Device\Serial0": "COM6"}):
            namen = {str(d).upper() for d, *_ in DC.list_port_names()}
        self.assertNotIn(stale, namen)                           # veralteter Eintrag: kein Phantomanschluss

    def test_erase_filesystem_laeuft_fuer_echte_ports_weiter(self):
        import headless.headless_esp32_ota as OTA
        meldungen = []

        class WeiterGegangen(Exception):
            pass
        self._fake({"COM9": "Raspberry Pi Pico"}, {r"\Device\Serial0": "COM6"})     # COM9 ist kein com0com-Port
        with mock.patch.object(ST, "com0com_registry", return_value={r"\Device\Serial0": "COM6"}), \
                mock.patch.object(OTA, "_esptool_tools", side_effect=WeiterGegangen):
            with self.assertRaises(WeiterGegangen):             # nicht uebersprungen: der echte Ablauf beginnt
                OTA.erase_filesystem("COM9", meldungen.append)
        self.assertEqual(meldungen, [])

    def test_erase_filesystem_ueberspringt_nur_echte_fakes(self):
        import headless.headless_esp32_ota as OTA
        meldungen = []
        self._fake({"COM41": "x"}, SERIALCOMM_BEISPIEL)
        with mock.patch.object(ST, "com0com_registry", return_value=SERIALCOMM_BEISPIEL):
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


class EineQuelleDerAnschlussliste(unittest.TestCase):
    """Alle Anschluesse kommen aus serial_transport.list_com_ports; kein anderer Produktionscode fragt pyserial direkt ab."""

    def test_ohne_namensdatei_genau_pyserial(self):
        import tempfile
        import serial.tools.list_ports as lp
        alt = os.environ.get("MLL_DATA_DIR")
        with tempfile.TemporaryDirectory() as leer:
            os.environ["MLL_DATA_DIR"] = leer
            try:
                self.assertEqual([p.device for p in ST.list_com_ports()], [p.device for p in lp.comports()])
            finally:
                if alt is None:
                    os.environ.pop("MLL_DATA_DIR", None)
                else:
                    os.environ["MLL_DATA_DIR"] = alt

    def test_ohne_com0com_wird_der_datenordner_nicht_angefasst(self):
        import userdata
        with mock.patch.object(ST, "com0com_registry", return_value={r"\\Device\\Serial0": "COM6"}), \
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
        import json
        import userdata
        datei = os.path.join(userdata.data_dir(), "com0com_fake_offen.json")
        with open(datei, "w", encoding="utf-8") as f:
            json.dump(["COM40", "COM9"], f)                     # COM9 ist kein com0com-Port
        try:
            with mock.patch.object(ST, "com0com_registry", return_value={r"\\Device\\com0com10": "COM40", r"\\Device\\Serial0": "COM6"}):
                self.assertEqual(ST.com0com_fake_ports(), {"COM40"})
            with mock.patch.object(ST, "com0com_registry", return_value={r"\\Device\\Serial0": "COM6"}):
                self.assertEqual(ST.com0com_fake_ports(), set())    # ohne com0com: nichts gesperrt
        finally:
            os.remove(datei)
        self.assertEqual(ST.com0com_fake_ports(), set())        # ohne Datei: nichts gesperrt

    def test_kein_produktionscode_fragt_pyserial_direkt_ab(self):
        import re
        wurzel = os.path.dirname(os.path.abspath(__file__))
        ausgenommen = {"serial_transport.py", "pi_check.py"}        # pi_check.py: eigenstaendiges Diagnoseskript fuer den Raspberry Pi
        treffer = []
        for ordner, unter, dateien in os.walk(wurzel):
            unter[:] = [u for u in unter if u not in ("venv_web", "__pycache__", ".git", ".pytest_cache") and not u.startswith("mll_testdaten")]
            for name in dateien:
                if not name.endswith(".py") or name.startswith("test_") or name in ausgenommen:
                    continue
                pfad = os.path.join(ordner, name)
                with open(pfad, encoding="utf-8", errors="replace") as f:
                    for nr, zeile in enumerate(f, 1):
                        if re.search(r"\.comports\(|portlist\.comports|list_ports\.comports", zeile) and not zeile.lstrip().startswith("#"):
                            treffer.append("%s:%d" % (os.path.relpath(pfad, wurzel), nr))
        self.assertEqual(treffer, [], "Anschlussliste nur ueber serial_transport.list_com_ports")


if __name__ == "__main__":
    unittest.main()
