# Datei-Version: 1.00 (2026-12-25) - test_startmeldung_fuse.py
# Author:         Jürgen Winkler
"""Startmeldung des Nano mit High-Fuse: 'LEDs_AutoProg Ver 3: AM328(DE) ...'. Geprüft werden die Auswertungen im Programm, ohne Hardware."""
import os
import unittest
from unittest import mock

import proggen.M02_Public as M02
import proggen.M07_COM_Port as M07
import proggen.M07_COM_Port_New as M07New
import serial_transport as ST

TAIL = " 3.6.0 23.12.26 10:18,20,0,0,0"


class StartmeldungFuse(unittest.TestCase):
    def test_fuse(self):
        for text, wert in (("DE", 0xDE), ("DA", 0xDA), ("D9", 0xD9)):
            info = M07New._Parse_Nano("LEDs_AutoProg Ver 3: AM328(%s)" % text + TAIL)
            self.assertEqual((info["board"], info["hfuse"], info["ver"], info["date"]), ("AM328", wert, "3.6.0", "23.12.26 10:18"))

    def test_aeltere_firmware(self):
        info = M07New._Parse_Nano("LEDs_AutoProg Ver 3: AM328" + TAIL)
        self.assertEqual((info["board"], info["hfuse"], info["ver"]), ("AM328", None, "3.6.0"))
        self.assertIsNone(M07New._Parse_Nano(None))

    def test_kennung_alt_neu(self):
        for text, wert in (("DA:O", "O"), ("DA:N", "N"), ("DA", "")):
            info = M07New._Parse_Nano("LEDs_AutoProg Ver 3: AM328(%s)" % text + TAIL)
            self.assertEqual((info["board"], info["hfuse"], info["boot"], info["ver"]), ("AM328", 0xDA, wert, "3.6.0"))

    def test_geraetetyp_und_led_zahlen(self):
        for typ in ("AM328(DE)", "AM328(DA:O)", "AM328(DA:N)"):
            text = "LEDs_AutoProg Ver 3: " + typ + TAIL
            self.assertEqual(ST.connected_type_from_startmessage(text), ST.BOARD_NANO)
            self.assertEqual(text.split(",")[1:], ["20", "0", "0", "0"])  # so liest web_serial die LEDs je Kanal


class BootloaderOhneReset(unittest.TestCase):
    """Die echten Funktionen; ersetzt sind nur die Antwort des Geräts auf '#?' und das Ansprechen des Bootloaders (DetectArduino)."""

    def abfrage(self, startmeldung, func, bootloader=(0, ""), an=True, info=None):
        """func aufrufen; bootloader = (Baudrate, Firmware), mit der der Bootloader nach einem Reset antwortet; info = Antwortzeile ~MLLINFO statt der Startmeldung. Ergebnis (Rückgabe, Anzahl der Resets)"""
        resets = []

        def detect(port, baud, *_a, **_k):
            resets.append(baud)
            if baud != bootloader[0]:
                return 0, None
            M07._LAST_INFO["firmware"] = bootloader[1]
            return 1, None

        M07.BOOTLOADER_CACHE.clear()
        with mock.patch.object(M07New, "_Nano_Ask", return_value=(startmeldung, M07New._Kv(info, "~MLLINFO ") if info else None)), mock.patch.object(M07, "DetectArduino", detect), \
                mock.patch.object(M07, "Detect_Bootloader_Enabled", return_value=an), mock.patch.object(M07, "REOPEN_PAUSE_WIN", 0):
            return func(), len(resets)

    @staticmethod
    def meldung(typ):
        return "LEDs_AutoProg Ver 3: " + typ + TAIL

    def test_fuse_werte(self):
        for wert in (0xDE, 0xD6):
            self.assertEqual(M07New.Bootloader_From_Fuse(wert), (115200, "108.1"))
        self.assertEqual(M07New.Bootloader_From_Fuse(0xDA, "O"), (57600, ""))
        self.assertEqual(M07New.Bootloader_From_Fuse(0xDA, "N"), (115200, ""))
        self.assertIsNone(M07New.Bootloader_From_Fuse(0xDA))
        for wert in (None, 0xD8, 0xDC, 0xDF, 0xDB):  # alle anderen Größen, Start ohne Bootloader
            self.assertIsNone(M07New.Bootloader_From_Fuse(wert, "N"))

    FAELLE = (("AM328(DE)", 115200, "108.1", M02.BOARD_NANO_FULL), ("AM328(DA:O)", 57600, "", M02.BOARD_NANO_OLD), ("AM328(DA:N)", 115200, "", M02.BOARD_NANO_NEW))

    def test_kennung_ohne_reset(self):
        for typ, baud, firmware, board in self.FAELLE:
            self.assertEqual(self.abfrage(self.meldung(typ), lambda: M07New.Query_Nano_Bootloader("COM77")), (board, 0), typ)
            # Hochladen direkt, ohne Geräteauswahl
            self.assertEqual(self.abfrage(self.meldung(typ), lambda: M07.Get_Arduino_Baudrate("COM77", 0, 0, "")), (baud, 0), typ)
            self.assertEqual(M07.Get_Last_Detect_Info(), (firmware, 0), typ)

    def test_nach_gescheitertem_hochladen(self):
        with mock.patch.object(M07New, "_STARTMESSAGE_TRUSTED", True):
            M07New.Distrust_Startmessage()
            board, resets = self.abfrage(self.meldung("AM328(DA:N)"), lambda: M07New.Query_Nano_Bootloader("COM77"), (57600, "1.16"))
        self.assertEqual(board, M02.BOARD_NANO_OLD)
        self.assertGreater(resets, 0)

    def test_rueckfall_auf_die_abfrage(self):
        for text in (self.meldung("AM328(DA)"), self.meldung("AM328"), self.meldung("AM328(XY)"), self.meldung("ESP32(DE)"), "Anderes Programm", None):
            for antwort, erwartet in (((57600, "1.16"), M02.BOARD_NANO_OLD), ((115200, "4.4"), M02.BOARD_NANO_NEW), ((115200, "108.1"), M02.BOARD_NANO_FULL)):
                board, resets = self.abfrage(text, lambda: M07New.Query_Nano_Bootloader("COM77"), antwort)
                self.assertEqual(board, erwartet, text)
                self.assertGreater(resets, 0, text)

    INFO = "~MLLINFO type=SICHERUNGSVERTEILER platform=SVP ver=1.01"

    def test_sicherungsverteiler_ohne_reset(self):
        for typ, baud, _firmware, board in self.FAELLE:
            info = self.INFO + " hw=" + typ
            self.assertEqual(self.abfrage(None, lambda: M07New.Query_Nano_Bootloader("COM77"), info=info), (board, 0), info)
            self.assertEqual(self.abfrage(None, lambda: M07.Get_Arduino_Baudrate("COM77", 0, 0, ""), info=info), (baud, 0), info)

    def test_sicherungsverteiler_rueckfall(self):
        for boot in ("", " hw=", " hw=AM328", " hw=AM328()", " hw=AM328(DA)", " hw=AM328(XY)", " hw=AM328(DA:X)", " hw=AM328(D8:N)", " hw=ESP32(DE)", " boot=DE"):  # ältere Firmware, nicht eindeutig oder ungültig
            for antwort, erwartet in (((57600, "1.16"), M02.BOARD_NANO_OLD), ((115200, "4.4"), M02.BOARD_NANO_NEW)):
                board, resets = self.abfrage(None, lambda: M07New.Query_Nano_Bootloader("COM77"), antwort, info=self.INFO + boot)
                self.assertEqual(board, erwartet, boot)
                self.assertGreater(resets, 0, boot)

    def test_sicherungsverteiler_gescheitertes_hochladen(self):
        import proggen.M08_ARDUINO as M08
        for zeile, erwartet in (("avrdude: stk500_getsync() attempt 10 of 10: not in sync: resp=0x00", 1), ("avrdude: ser_open(): can't open device", 0)):
            with mock.patch.object(M08, "Create_PIO_Source_cmd", return_value="pio"), mock.patch.object(M08, "PG") as pg, mock.patch.object(M08, "F00"), \
                    mock.patch.object(M08, "Update_Compile_Time"), mock.patch.object(M08, "Stop_Compile_Time_Display"), mock.patch.object(M08, "_Last_Output"), \
                    mock.patch.object(M08, "Output_Lines", return_value=[zeile]), mock.patch.object(M08, "Failure_Stage", return_value="upload"), \
                    mock.patch.object(M08.M09, "Get_Language_Str", side_effect=lambda text, *_a: text), \
                    mock.patch.object(M08, "Show_Upload_Failed") as meldung, mock.patch.object(M07New, "Distrust_Startmessage") as distrust:
                pg.dialog_parent.start_ARDUINO_program_cmd.return_value = "Fehler"
                self.assertFalse(M08.Compile_and_Upload_Source_Project("Test", "", {}, (), "COM77", M02.BOARD_NANO_NEW))
            self.assertEqual((distrust.call_count, meldung.call_count), (erwartet, 1), zeile)

    def test_einstellung_aus(self):
        with mock.patch.object(M07New, "Bootloader_From_Startmessage") as frage:
            _baud, resets = self.abfrage(self.meldung("AM328(DE)"), lambda: M07.Get_Arduino_Baudrate("COM77", 115200, 0, ""), (115200, ""), an=False)
        self.assertFalse(frage.called)
        self.assertEqual(resets, 1)

    def test_aktive_verbindung(self):
        with mock.patch.object(M07New, "_Main_Connection", return_value=(object(), object())):
            for typ, _baud, _firmware, board in self.FAELLE:
                self.assertEqual(self.abfrage(self.meldung(typ), lambda: M07New.Query_Nano_Bootloader("COM77")), (board, 0), typ)
            self.assertEqual(self.abfrage(self.meldung("AM328(DA)"), lambda: M07New.Query_Nano_Bootloader("COM77"), (57600, "")), (None, 0))


class ZusatzInDerGeraeteauswahl(unittest.TestCase):
    """Spalte Typ: alt, neu oder full steht gleich nach der Gerätesuche da. Echter Dialog (test_hardware_dialog.make_form), ersetzt ist nur die Antwort des Geräts."""

    INFO = BootloaderOhneReset.INFO

    def dialog(self, startmeldung, info=None, an=True, key=None):
        import threading
        import test_hardware_dialog as T
        from headless import headless_sicherungsverteiler as H
        from _web import web_device_rules as DS, web_startpage as SP
        for patch in (mock.patch.object(M07New, "Ident_Send_Keepalive", lambda _p: None), mock.patch.object(M07New, "_Ident_Send_Cmd", lambda *_a: None),
                      mock.patch.object(M07New, "_Ident_Board", lambda: None), mock.patch.object(T.FakeM07, "SERVO_PORTS", {}, create=True),
                      mock.patch.object(T.FakeM07, "Detect_Bootloader_Enabled", staticmethod(lambda: an), create=True), mock.patch.object(M07, "Detect_Bootloader_Enabled", return_value=an),
                      mock.patch.object(M07New, "_Nano_Ask", return_value=(startmeldung, M07New._Kv(info, "~MLLINFO ") if info else None))):
            patch.start()
            self.addCleanup(patch.stop)
        T.FakeM07.ports = [T.port("COM3", 0x1A86)]
        form = T.make_form("AM328")
        type(form)._info_one.__globals__["M02"] = M02  # eigene Kopie des Moduls, siehe make_form: hier mit den echten Board-Optionen
        if key:
            form._spec = DS.build_spec(H.PLATFORM, SP.load_devices(SP._own_base_dir()), allow_identity_change=True, extra_identities=(H.TYPE,))
        form._boot, form._boot_busy, form._info, form._info_busy, form._info_lock = {}, set(), {}, {"COM3"}, threading.Lock()
        form._info_refresh = lambda *_a, **_k: None
        form._info_one("COM3", "nano")
        form._compute_new()
        return form, form._rows[0]

    def test_lichtmaschine(self):
        for typ, zusatz, board in (("AM328(DE)", " full", M02.BOARD_NANO_FULL), ("AM328(DA:O)", " alt", M02.BOARD_NANO_OLD), ("AM328(DA:N)", " neu", M02.BOARD_NANO_NEW)):
            form, zeile = self.dialog(BootloaderOhneReset.meldung(typ))
            self.assertTrue(zeile["shown"].endswith(zusatz), (typ, zeile["shown"]))
            self.assertEqual(form._boot, {"COM3": board})
            self.assertFalse(form._needs_bootloader(zeile))  # bei OK keine weitere Abfrage

    def test_sicherungsverteiler(self):
        for boot, zusatz in (("DE", " full"), ("DA:O", " alt"), ("DA:N", " neu")):
            _form, zeile = self.dialog(None, self.INFO + " hw=AM328(" + boot + ")", key=True)
            self.assertEqual(zeile["shown"], "Sicherungsverteiler" + zusatz)

    def test_ohne_kennung(self):
        for typ in ("AM328", "AM328(DA)"):
            form, zeile = self.dialog(BootloaderOhneReset.meldung(typ))
            self.assertFalse(zeile["shown"].endswith((" alt", " neu", " full")), zeile["shown"])
            self.assertTrue(form._needs_bootloader(zeile))  # wie bisher: Abfrage bei OK
        form, _zeile = self.dialog(BootloaderOhneReset.meldung("AM328(DE)"), an=False)  # in den Einstellungen ausgeschaltet
        self.assertEqual(form._boot, {})

    def test_nach_gescheitertem_hochladen(self):
        with mock.patch.object(M07New, "_STARTMESSAGE_TRUSTED", False):
            form, zeile = self.dialog(BootloaderOhneReset.meldung("AM328(DE)"))
        self.assertEqual(form._boot, {})
        self.assertTrue(form._needs_bootloader(zeile))

    def test_abgestecktes_geraet(self):
        form, _zeile = self.dialog(BootloaderOhneReset.meldung("AM328(DE)"))
        del form._info_refresh  # danach gilt die echte Methode
        form._info_thread, form._info_queue = None, []
        form._info_refresh([], set())
        self.assertEqual((form._boot, form._info), ({}, {}))


class LedListe(unittest.TestCase):
    """Excel (UserForm_ServoPos.ParseNumbersFromString) und der alte Farbtest trennen die Antwort auf '#?' am Komma: hinter dem ersten Komma stehen nur die LEDs je Kanal."""

    KENNUNGEN = ("AM328", "AM328(DE)", "AM328(DA:O)", "AM328(DA:N)")

    def test_farbtest_liest_dieselben_leds(self):
        from _web import web_serial as WS
        klasse = next(k for k in vars(WS).values() if isinstance(k, type) and "determine_ARDUINO_Properties_from_Startmessage" in vars(k))
        for kennung in self.KENNUNGEN:
            con = mock.MagicMock()
            klasse.determine_ARDUINO_Properties_from_Startmessage(con, "#?LEDs_AutoProg Ver 3: %s 3.6.0 25.12.26 11:39,20,1,300\r\n" % kennung)
            self.assertEqual((con.max_ledcnt_list, con.ARDUINO_version), (["20", "1", "300"], 3), kennung)
            con.set_maxLEDcnt.assert_called_with(321)

    def test_firmware_haengt_die_liste_unveraendert_an(self):
        ordner = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(ordner, "LEDs_AutoProg", "LEDs_AutoProg.ino"), encoding="utf-8", errors="replace") as f:
            ino = f.read()
        antwort = ino[ino.index("Print_Start_Msg(port);"):][:900]
        self.assertIn("port.println(LEDS_PER_CHANNEL);", antwort)
        self.assertIn("port.println(F(LEDS_PER_CHANNEL));", antwort)
        meldung = ino[ino.index("void Print_Start_Msg(Print &Out)"):ino.index("#endif // START_MSG")]
        self.assertNotIn("','", meldung)   # ein Komma im Zusatz würde als LED-Zahl gelesen
        with open(os.path.join(ordner, "proggen", "M06_Write_Header.py"), encoding="utf-8") as f:
            self.assertIn("""'#define LEDS_PER_CHANNEL ",' + str(LEDs_per_ChannelList)""", f.read())


if __name__ == "__main__":
    unittest.main()
