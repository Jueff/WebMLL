# Datei-Version: 1.08 (2026-12-27) - fake_geraete.py
# 1.09: Erste Abfrage eines geoeffneten Anschlusses (wie im echten Geraet, siehe M07_COM_Port_New 1.48): Nano antwortet nicht, ESP32/S3 antwortet
#       beschaedigt (die ersten drei Bytes sind Muell). Die Wiederholung (300 ms) bekommt dann die richtige Antwort. Nur mit erste_abfrage=True
#       (fake_start: Vorgabe an); die Tests der Geraeteabfrage ohne Wiederholung laufen ohne.
# 1.08: Nach einem Reset antworten ESP32/S3 und Pico erst nach ANLAUF Sekunden (die Anwendung startet langsamer als der Boot-ROM);
#       in dieser Zeit wird die Eingabe verworfen, keine Antwort und keine Startmeldung (wie bei der echten Hardware).
# 1.07: Alle von webMLL unterstuetzten Geraete: Katalog der Firmware in fake_firmware.py (LichtMaschine, Pico-Module, S88 Gateway, Zugzielanzeiger,
#       Sicherungsverteiler PRO, DCC/Selectrix/LocoNet-Nano) mit Firmwarestaenden (stand: V0 bis V2) und Stoerungen (fehlende oder falsche
#       Bootmeldung, Startmeldung, ~MLLINFO). Neue Art uno. Bootmeldung nach dem Reset (Nano: nach dem Bootloader-Fenster). Startmeldung wie die Firmware:
#       'AM328' statt 'Nano', Datum TT.MM.JJ hh:mm, LEDs je Kanal mit Komma (,20,1). ~MLLRESET (Pico, Stand V2). Pico-Module: ~MLLIDENT, Zeile hoechstens 29 Zeichen.
#       Tiny-UniProg (Uno als ISP) mit einem nachgebildeten ATtiny85 (TinyTarget).
# 1.06: Durchsicht gegen die Firmware (LEDs_AutoProg: MLLAdminCommunication.h 1.04, MLLDynConfig.h 1.08, MLLIdentify.h):
#       - '~'-Zeilen wie MllAdminReceive: genau ein Vergleich je Befehl (kein Trimmen von Leerzeichen), Zeile hoechstens 259 Zeichen sonst
#         '~MLLERR line', '~MLLIDENT' nur mit 1 oder 0 sonst '~MLLERR MLLIDENT', ohne Konfiguration beantwortet jede '~MLLCFG <x>'-Zeile
#         '~MLLERR MLLCFG not supported' (Stub der Firmware, vorher nur INFO), andere Firmware (PICOSERVO usw.) kennt nur ~MLLINFO.
#       - ~MLLCFG wie MllCfgProcessLine: BEGIN bricht eine laufende Uebertragung ab und liest Zahlen wie strtoul (ohne Ziffern 0, also 'size'),
#         DATA prueft zuerst die Laenge (ungerade, mehr als 130 Bytes, ueber die Groesse: 'len'), danach die Hexziffern ('hex'); freier Platz
#         sinkt um die gespeicherte Datei. Der Neustart nach ~MLLCFG END meldet SW_CPU_RESET statt POWERON.
#       - ROM-Protokoll nur bei ESP32/S3 (Pico und Nano antworten auf 0xC0 nicht mehr als ROM), Flash-Grenzen werden geprueft (Fehler 0x06/0x08
#         statt stillem Wachsen des Speichers), Deflate-Fehler 0x0B, zu kurze Rahmen 0x05, DEFL_DATA/END ohne BEGIN 0x06.
#       - FakePort: Konstruktor wie pyserial (Anschluss, Baudrate, Timeout; mit Anschlussname wird sofort geoeffnet), DTR/RTS sind nach dem
#         Oeffnen wie bei pyserial an, Kontextmanager. Schliessen mit 1200 Baud beim Pico = Bootmodus (BOOTSEL): kein Anschluss, bis
#         bootsel_verlassen() (nur im Prozess; ueber com0com ist die Baudrate der Gegenseite nicht sichtbar, siehe fakedevice.md).
#       - TcpBruecke bedient nacheinander mehrere Verbindungen (esptool oeffnet je Aufruf neu). FakeBus.add(fw=...).
# 1.05: Firmwaretyp des Picos (Parameter fw) wird ungeprueft uebernommen. Standard LICHTMASCHINE. Andere Werte antworten
#       '~MLLINFO type=<fw> platform=PICO ver=...' (PICOSERVO: '~MLLINFO type=PICOSERVO ver=...'); ohne Konfiguration und ohne Startmeldung.
# 1.04: Pico mit Firmwaretyp (Parameter fw): LICHTMASCHINE (Standard) oder PICOSERVO (Servo-Software).
# 1.03: LEDs je Kanal in der Startmeldung: 20 1 (Testkonfiguration vom Nutzer, 21 LEDs). ESP32/S3 Konfiguration (~MLLCFG BEGIN/DATA/END/ABORT wie MLLDynConfig.h): Signatur frei waehlbar (Parameter sig, fake_start
#       liest sie aus Configuration/dyn/mllcfg.bin), INFO meldet die gespeicherte Konfiguration (cfg=CRC32, valid), END prueft
#       Laenge, CRC32 und die Signatur im Kopf, danach Neustart (reset). Nicht nachgebildet: MllCfgParseHeader (Summen, Felder).
# 1.02: ESP32: ROM-Bootloader fuer esptool (SLIP-Rahmen: SYNC, READ_REG, SPI_ATTACH, FLASH_BEGIN/DATA/END, 4 MB Flash),
#       TcpBruecke fuer 'socket://127.0.0.1:<Port>' (esptool), damit der Download ohne COM-Paar getestet werden kann.
# 1.01: STK500v1-Programmierbefehle (avrdude): Sign-on, Parameter, LOAD_ADDRESS, UNIVERSAL, PROG_PAGE, READ_PAGE,
#       Flash-Speicher mit 32 KB; Programmiermodus bleibt bis LEAVE_PROGMODE (Bootloader-Fenster verlaengert sich nicht von selbst).
#       Hinweis: avrdude ueber 'net:127.0.0.1:<Port>' scheitert unter Windows (ser_drain 'Falscher Parameter', getestet mit
#       6.0.1 und 6.3.0 aus dem Arduino-Paket), daher kein Test mit dem echten avrdude ohne COM-Paar.
# Testwerkzeug (nur Testordner, nicht fuer einen PR): ein Fake-Geraet an einem nachgebildeten seriellen Anschluss.
# Nachgebildet werden die Antworten, die webMLL beim Verbinden und bei der Identifikation bekommt:
#   Nano/Uno:      STK500 (GET_SYNC, GET_PARAMETER, READ_SIGN) mit Baudrate 57600 (alter Bootloader) oder 115200
#                  (neuer Bootloader, optiboot 108.1 = Full), danach LEDs_AutoProg ('#?' -> Startmeldung).
#   ESP32/S3/Pico: '~MLLCFG INFO' und '~MLLINFO' (MLLAdminCommunication.h); ESP32 meldet beim Reset 'rst:...'.
# Keine LEDs, kein WLAN, kein OTA. Der Anschluss ist ein Objekt FakePort, das die Schnittstelle von pyserial nachbildet
# und mit mock.patch("serial.Serial") in die echten Funktionen von M07 eingesetzt wird.
import hashlib
import struct
import time
import zlib

import fake_firmware as FF
import serial  # pyserial: nur die Ausnahme SerialException und die Konstanten

ANLAUF = 1.5  # v1.08: Sekunden nach einem Reset, bis ESP32/S3 und Pico ihre Anwendung starten (Startmeldung, Antworten); Schaetzwert, nicht gemessen
BOOT_WINDOW = 1.0  # Sekunden, in denen der Nano nach einem Reset den Bootloader anbietet (optiboot wartet etwa 1 s), danach startet die Anwendung

SIG_328P = b"\x1e\x95\x0f"  # ATmega328P
DEVICE_328P = 0x86          # v1.07: devicecode in SET_DEVICE (avrdude.conf: stk500_devcode)
ISP_WAIT = 0.5              # v1.07: Tiny-UniProg: so lange wartet die Firmware auf ein Zeichen, bevor sie sich meldet (Power_On_Func)
FLASH_SIZE = 32768  # Bytes Flash des ATmega328P
ESP_FLASH_SIZE = 4 * 1024 * 1024  # 4 MB Flash (ESP32-Entwicklungsboards)
ESP_MAGIC = {"esp32": 0x00F01D83, "esp32s3": 0x00000009}  # Wert in 0x40001000 (esptool erkennt den Chip daran)
ESP_MAGIC_REG = 0x40001000
# Konfiguration (MLLDynConfig.h): Kopf 52 Bytes, Signatur ab Offset 36 (16 Zeichen), Speicher fuer die Datei (LittleFS)
CFG_HEADER_SIZE = 52
CFG_SIG_OFS = 36
CFG_SIG_LEN = 16
CFG_FREE = 1310720  # Bytes frei im Dateisystem (Annahme, nicht gemessen)
# Zeilenpuffer der Firmware: MLL_CFG_LINE_MAX 260 (inklusive Endezeichen), davon 1 Zeichen '~' schon gelesen -> hoechstens 259 Zeichen dahinter
MLL_ZEILE_MAX = 259
MODUL_ZEILE_MAX = 29   # v1.07: Pico-Module und S88 Gateway: MLL_CFG_LINE_MAX 30 inklusive Endezeichen
SVP_ZEILE_MAX = 23     # v1.07: SV_Identity.h: svLine[24]
ZZA_ZEILE_MAX = 255    # v1.07: ZZA_Identity.h: line[256]
MLL_DATA_MAX = 130  # Bytes je ~MLLCFG DATA (uint8_t Buf[MLL_CFG_LINE_MAX / 2])
MAX_ZEILE = 4096    # Zeile ohne Zeilenende, die so lang wird, verwirft das Fake (der Puffer waechst sonst ohne Grenze)
HEXZIFFERN = "0123456789abcdefABCDEF"
ESP_FEHLER_BEFEHL = 0x05    # Fehlercodes des ROM-Bootloaders (esptool: ESP32ROM.ROM_INVALID_RECV_MSG usw.)
ESP_FEHLER_AUSGEFUEHRT = 0x06
ESP_FEHLER_PRUEFSUMME = 0x07
ESP_FEHLER_SCHREIBEN = 0x08
ESP_FEHLER_DEFLATE = 0x0B


KINDS = {
    # Bootloader-Baudrate, Firmware-Version des Bootloaders (major, minor), Plattform fuer ~MLLINFO, ~MLLCFG INFO vorhanden, Reset beim Oeffnen mit DTR/RTS
    # hw: Hardware, wie die Firmware sie meldet; beim Nano mit High-Fuse (DE = 512 Byte, DA = 2048 Byte) und Bootloader (O = alt, N = neu)
    "nano_old":   dict(nano=True, speed=57600,  boot=(4, 4),   platform=None,     cfg=False, reset_on_open=False, hw="AM328(DA:O)"),
    "nano_new":   dict(nano=True, speed=115200, boot=(6, 0),   platform=None,     cfg=False, reset_on_open=False, hw="AM328(DA:N)"),
    "nano_full":  dict(nano=True, speed=115200, boot=(108, 1), platform=None,     cfg=False, reset_on_open=False, hw="AM328(DE)"),
    "uno":        dict(nano=True, speed=115200, boot=(4, 4),   platform=None,     cfg=False, reset_on_open=False, hw="AM328(DE)"),  # v1.07: Optiboot 4.4, 512 Byte
    "esp32":      dict(nano=False, speed=None, boot=None, platform="ESP32",   cfg=True,  reset_on_open=True, hw="ESP32"),
    "esp32s3":    dict(nano=False, speed=None, boot=None, platform="ESP32S3", cfg=True,  reset_on_open=True, hw="ESP32S3"),
    "esp32_no_cfg": dict(nano=False, speed=None, boot=None, platform="ESP32", cfg=False, reset_on_open=True, hw="ESP32"),
    "pico":       dict(nano=False, speed=None, boot=None, platform="PICO",    cfg=True,  reset_on_open=False, hw="RP2040"),
    "silent":      dict(nano=False, speed=None, boot=None, platform=None,      cfg=False, reset_on_open=False),
}


def _slip_decode(raw):
    """SLIP-Escapes aufloesen: 0xDB 0xDC -> 0xC0, 0xDB 0xDD -> 0xDB."""
    out = bytearray()
    k = 0
    while k < len(raw):
        if raw[k] == 0xDB and k + 1 < len(raw):
            out.append(0xC0 if raw[k + 1] == 0xDC else 0xDB)
            k += 2
        else:
            out.append(raw[k])
            k += 1
    return out


def _slip_encode(data):
    """Gegenstueck zu _slip_decode fuer Antworten."""
    out = bytearray()
    for b in data:
        if b == 0xC0:
            out += b"\xdb\xdc"
        elif b == 0xDB:
            out += b"\xdb\xdd"
        else:
            out.append(b)
    return bytes(out)


def _esp_pruefsumme(payload):
    """Pruefsumme der Datenrahmen des ROM-Bootloaders: XOR aller Bytes, Startwert 0xEF."""
    summe = 0xEF
    for b in payload:
        summe ^= b
    return summe


class TinyTarget:
    """Der ATtiny85 im Sockel des Tiny-UniProg, ueber SPI-Befehle (Datenblatt, Serial Programming Instruction Set) angesprochen."""  # v1.07

    SIG = b"\x1e\x93\x0b"
    FUSE_WRITE = {0xA0: "lfuse", 0xA8: "hfuse", 0xA4: "efuse", 0xE0: "lock"}
    FUSE_READ = {(0x50, 0x00): "lfuse", (0x58, 0x08): "hfuse", (0x50, 0x08): "efuse", (0x58, 0x00): "lock"}

    def __init__(self):
        self.flash = bytearray(b"\xff" * 8192)
        self.eeprom = bytearray(b"\xff" * 512)
        self.fuses = {"lfuse": 0x62, "hfuse": 0xDF, "efuse": 0xFF, "lock": 0xFF}  # Auslieferungszustand

    def spi(self, a, b, c, d):
        """Ein Befehl aus vier Bytes -> das vierte Antwortbyte."""
        addr = (b << 8) | c
        if a == 0xAC:
            if b in self.FUSE_WRITE:
                self.fuses[self.FUSE_WRITE[b]] = d
            elif b & 0xE0 == 0x80:                    # Chip Erase; das EEPROM bleibt, wenn EESAVE (hfuse Bit 3) programmiert ist
                self.flash[:] = b"\xff" * len(self.flash)
                self.fuses["lock"] = 0xFF
                if self.fuses["hfuse"] & 0x08:
                    self.eeprom[:] = b"\xff" * len(self.eeprom)
            return c                                  # der Chip gibt das vorige Byte zurueck
        if a == 0x30:
            return self.SIG[c] if c < 3 else 0xFF
        if (a, b) in self.FUSE_READ:
            return self.fuses[self.FUSE_READ[a, b]]
        if a in (0x20, 0x28):                         # Flash lesen: Wortadresse, niedriges oder hohes Byte
            return self.flash[(addr * 2 + (a == 0x28)) % len(self.flash)]
        if a == 0xA0:
            return self.eeprom[addr % len(self.eeprom)]
        if a == 0xC0:
            self.eeprom[addr % len(self.eeprom)] = d
        return 0

    def write_flash(self, start, data):
        """Seite schreiben: ohne vorheriges Loeschen werden nur Bits von 1 auf 0 gesetzt."""
        for k, wert in enumerate(data):
            self.flash[(start + k) % len(self.flash)] &= wert


class FakeDevice:
    """Der Zustand eines Geraets: was es auf den Anschluss schreibt und welche Eingaben es versteht."""

    def __init__(self, kind, ver=None, clock=time.monotonic, sig=None, fw="LICHTMASCHINE", stand=None, stoerungen=(),
                 mllinfo=None, startmeldung=None, bootmeldung=None, leds="20,1", erste_abfrage=False):
        """kind: Art (KINDS). fw: Typ der Firmware (fake_firmware.KATALOG, beim Pico auch ein freier Name). stand: V0 bis V2 (ohne Angabe V2).
        ver: gemeldete Version (ohne Angabe: die des Standes). stoerungen: Namen aus fake_firmware.STOERUNGEN. mllinfo, startmeldung, bootmeldung: 'none' oder
        die ganze Zeile, die statt der richtigen Meldung kommt. leds: LEDs je Kanal in der Startmeldung."""  # v1.07
        if kind not in KINDS:
            raise ValueError("unbekannte Art: %s" % kind)
        self.firmware = FF.finde(fw, kind) if kind != "silent" else None  # v1.07
        self.stand = stand or (FF.STANDARD if self.firmware else "")
        if self.firmware and self.stand not in self.firmware.staende:
            raise ValueError("%s hat den Stand '%s' nicht (vorhanden: %s)" % (self.firmware.name, self.stand, ", ".join(self.firmware.staende)))
        self.fws = self.firmware.staende[self.stand] if self.firmware else FF.Stand("")
        self.umbau, self.spaet = FF.umbauten(stoerungen, mllinfo, startmeldung, bootmeldung)
        self.isp = bool(self.firmware) and self.firmware.protokoll == "isp"
        if self.isp:
            self.target = TinyTarget()
            self.spaet["bootmeldung"] = ISP_WAIT
        self.boot_text = self.fws.debug if bootmeldung == "debug" else self.fws.boot
        if bootmeldung == "debug" and not self.fws.debug:
            raise ValueError("bootmeldung 'debug' gibt es nur bei den Pico-Modulen und beim S88 Gateway (Stand V2)")
        self.leds = leds
        self.kind = kind
        self.ver = ver or self.fws.ver
        self.clock = clock
        self.fw = fw              # v1.04: Firmwaretyp (type in ~MLLINFO)
        self.sig = sig or "FAKE"  # Signatur der Firmware (MLL_FIRMWARE_SIG); muss zur Signatur im Konfigurationskopf passen
        self.cfg_store = None     # gespeicherte Konfiguration (Bytes), bleibt beim Reset erhalten
        self.cfg_rx = None        # laufende Uebertragung: {"size", "crc", "buf"}
        self.hw = ""
        self.__dict__.update(KINDS[kind])
        if self.fw != "LICHTMASCHINE" or self.stand == "V0":  # v1.04/v1.05: andere Firmware (Servo, eigener Typ) hat keine Konfiguration
            self.cfg = False
        self.wartend = []         # v1.07: verzoegerte Antworten [(Zeitpunkt, Bytes)]
        self.app_laeuft = False   # v1.07: Nano: die Anwendung ist nach dem Bootloader gestartet (die Bootmeldung ist gesendet)
        self.rx = bytearray()    # Bytes, die das Geraet zum PC schickt
        self.inbuf = bytearray()  # Bytes, die der PC geschickt hat und die noch nicht ausgewertet sind
        self.boot_until = 0.0
        self.erste_abfrage = erste_abfrage  # v1.09: die erste Abfrage nach dem Oeffnen des Anschlusses ist beschaedigt bzw. stumm
        self.erste_frage = False
        self.anlauf_bis = 0.0    # v1.08: vor diesem Zeitpunkt startet die Anwendung nicht (ESP32/S3, Pico)
        self.resets = 0
        self.flash = bytearray(b"\xff" * FLASH_SIZE)  # Flash bleibt beim Reset erhalten
        self.addr = 0          # Wortadresse aus LOAD_ADDRESS
        self.prog_active = False  # nach dem ersten GET_SYNC im Bootloader: bleibt bis LEAVE_PROGMODE
        self.esp_flash = bytearray(b"\xff" * ESP_FLASH_SIZE) if kind.startswith("esp32") else bytearray()
        self.esp_rom = False      # ROM-Bootloader (esptool) aktiv: SLIP-Rahmen statt Textzeilen
        self.esp_rx_buf = bytearray()
        self.esp_offset = 0       # Startadresse aus FLASH_BEGIN
        self.esp_blocksize = 0
        self.esp_defl = None      # laufender zlib-Strom (FLASH_DEFL_BEGIN bis FLASH_DEFL_END)
        self.esp_defl_pos = 0
        self.esp_geschrieben = False  # seit dem letzten Reset wurde Flash beschrieben (neue Firmware): fake_start uebernimmt dann die neue Signatur
        self.bootsel = False      # Pico im Bootmodus (Laufwerk RPI-RP2): kein serieller Anschluss
        self.touch_1200 = 0       # Zahl der Beruehrungen mit 1200 Baud (Pico)
        self.reset()  # Einschalten: wie nach einem Reset (der Nano startet mit dem Bootloader)

    @property
    def is_esp(self):
        """ESP32 oder ESP32-S3 (haben den ROM-Bootloader fuer esptool)."""
        return self.kind.startswith("esp32")

    def reset(self, grund="POWERON"):
        """Reset: Eingabe leer, bei Nano Bootloader-Fenster, bei ESP32 die Boot-ROM-Zeile (grund: POWERON oder SW fuer einen Neustart der Firmware)."""
        self.resets += 1
        self.inbuf.clear()
        self.cfg_rx = None
        self.prog_active = False
        self.esp_rom = False
        self.esp_rx_buf.clear()
        self.esp_defl = None
        self.wartend.clear()      # v1.07
        self.app_laeuft = False
        self.anlauf_bis = self.clock() + ANLAUF if (self.resets > 1 and (self.is_esp or self.platform == "PICO")) else 0.0  # v1.08: nicht beim Einschalten (Konstruktor)
        if self.nano:
            self.boot_until = self.clock() + BOOT_WINDOW
        elif self.is_esp:
            if grund == "SW":
                self.rx += b"rst:0xc (SW_CPU_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)\r\n"
            else:
                self.rx += b"rst:0x1 (POWERON),boot:0x13 (SPI_FAST_FLASH_BOOT)\r\n"
        self.takt()

    def takt(self):
        """Was ohne Eingabe geschieht: die Anwendung startet (Bootmeldung; beim Nano erst nach dem Bootloader-Fenster), verzoegerte Antworten werden faellig. Vor jedem Lesen aufrufen."""  # v1.07
        if self.bootsel or self.esp_rom:
            return
        if self.clock() < self.anlauf_bis:
            return  # v1.08: die Anwendung startet noch
        if not self.app_laeuft and not self.in_bootloader():
            self.app_laeuft = True
            if self.firmware:
                self._sende("bootmeldung", self._text(self.boot_text))
        while self.wartend and self.wartend[0][0] <= self.clock():
            self.rx += self.wartend.pop(0)[1]

    def _text(self, vorlage):
        """Vorlage aus fake_firmware mit den Angaben dieses Geraets."""  # v1.07
        return vorlage.format(ver=self.ver, chip=self.platform, chip_hw=self.hw, leds=self.leds, lib=FF.LIB_VERSION, datum=FF.DATUM)

    def _sende(self, meldung, text):
        """Meldung ('mllinfo', 'startmeldung', 'bootmeldung') senden: der richtige Text (samt Zeilenende), veraendert durch die eingestellten Stoerungen."""  # v1.07
        roh = text.encode("utf-8")
        for func in self.umbau[meldung]:
            roh = func(roh)
        if meldung in self.spaet:
            self.wartend.append((self.clock() + self.spaet[meldung], roh))
        else:
            self.rx += roh

    def in_bootloader(self):
        return self.nano and (self.prog_active or self.clock() < self.boot_until)

    def beruehrt_1200(self):
        """Anschluss mit 1200 Baud geoeffnet und geschlossen (arduino-pico): der Pico startet im Bootmodus und hat keinen seriellen Anschluss mehr."""
        if self.kind != "pico":
            return
        self.touch_1200 += 1
        self.bootsel = True
        self.inbuf.clear()
        self.rx.clear()

    def bootsel_verlassen(self):
        """Die UF2-Datei ist auf das Laufwerk RPI-RP2 kopiert: der Pico startet die (neue) Firmware."""
        self.bootsel = False
        self.reset()

    def receive(self, data, baud):
        """Bytes vom PC auswerten. Antworten landen in self.rx. v1.09: die erste Abfrage nach dem Oeffnen (siehe Kopf)."""
        if self.erste_frage:
            self.erste_frage = False
            if b"#?" in data or b"~MLLINFO" in data:
                if self.nano:
                    return                                   # Nano: beim ersten Mal stumm
                start = len(self.rx)
                self._empfang(data, baud)
                if self.is_esp and len(self.rx) >= start + 3:
                    self.rx[start:start + 3] = b"\xff\xfe\xfd"  # ESP32/S3: die erste Antwort kommt beschaedigt
                return
        self._empfang(data, baud)

    def _empfang(self, data, baud):
        """Die Auswertung der Eingabe (ohne v1.09-Sonderfall der ersten Abfrage)."""
        if self.bootsel:
            return  # im Bootmodus gibt es keinen seriellen Anschluss
        self.takt()  # v1.07
        if self.clock() < self.anlauf_bis and not self.esp_rom:
            return  # v1.08: noch im Anlauf nach dem Reset: die Eingabe geht verloren, keine Antwort
        if self.is_esp and (self.esp_rom or b"\xc0" in data):
            self.esp_rom = True  # SLIP-Rahmen (0xC0): esptool spricht mit dem ROM-Bootloader
            self.esp_rx_buf += data
            self._esp_rom()
            return
        self.inbuf += data
        if self.in_bootloader():
            # wie optiboot: jedes empfangene Paket setzt das Zeitfenster neu; erst nach einer Sekunde ohne Verkehr startet die Anwendung
            self.boot_until = self.clock() + BOOT_WINDOW
            if self.speed != baud:
                self.inbuf.clear()  # falsche Geschwindigkeit: der Bootloader liest nur Muell, keine Antwort
                return
            if self.isp and self.inbuf[:1] == b"B" and len(self.inbuf) > 1 and self.inbuf[1] != DEVICE_328P:
                # avrdude programmiert den ATtiny (19200 Baud): der echte Bootloader hoert das nicht. com0com meldet die Baudrate nicht, der devicecode zeigt es
                self.boot_until = 0.0
                self.app_laeuft = True
                self._isp()
                return
            self._stk500()
        else:
            self._anwendung()  # v1.07

    @staticmethod
    def _stk_laenge(buf):
        """Laenge eines STK500v1-Befehls (inklusive Endbyte 0x20), None bei unbekanntem Befehl."""
        cmd = buf[0]
        if cmd in (0x30, 0x31, 0x50, 0x51, 0x75):  # GET_SYNC, GET_SIGN_ON, ENTER/LEAVE_PROGMODE, READ_SIGN
            return 2
        if cmd == 0x41:                            # GET_PARAMETER
            return 3
        if cmd == 0x42:                            # SET_DEVICE (20 Bytes)
            return 22
        if cmd == 0x45:                            # SET_DEVICE_EXT (5 Bytes)
            return 7
        if cmd == 0x55:                            # LOAD_ADDRESS (2 Bytes)
            return 4
        if cmd == 0x56:                            # UNIVERSAL (4 Bytes)
            return 6
        if cmd == 0x64:                            # PROG_PAGE: Groesse (2), Speicherart, Daten
            if len(buf) < 3:
                return None
            return 5 + ((buf[1] << 8) | buf[2])
        if cmd == 0x74:                            # READ_PAGE: Groesse (2), Speicherart
            return 5
        return None

    def _stk500(self):
        out = bytearray()
        buf = self.inbuf
        while buf:
            if buf[0] not in (0x30, 0x31, 0x41, 0x42, 0x45, 0x50, 0x51, 0x55, 0x56, 0x64, 0x74, 0x75):
                out += b"\x11"  # unbekannter Befehl: STK_FAILED
                del buf[:1]
                continue
            need = self._stk_laenge(buf)
            if need is None or len(buf) < need:
                break  # unvollstaendiger Befehl: auf den Rest warten
            frame = bytes(buf[:need])
            del buf[:need]
            if frame[-1] != 0x20:
                out += b"\x11"  # kein Endbyte: STK_FAILED
                continue
            out += self._stk_befehl(frame)
        self.rx += out

    def _stk_befehl(self, f):
        """Ein vollstaendiger Befehl (Rahmen f) -> Antwortbytes."""
        cmd = f[0]
        ok = b"\x14\x10"
        if cmd == 0x30:                                   # GET_SYNC
            return ok
        if cmd == 0x31:                                   # GET_SIGN_ON
            return b"\x14AVR STK\x10"
        if cmd == 0x41:                                   # GET_PARAMETER (0x81 major, 0x82 minor)
            value = {0x81: self.boot[0], 0x82: self.boot[1]}.get(f[1], 0) if self.boot else 0
            return bytes([0x14, value, 0x10])
        if cmd == 0x75:                                   # READ_SIGN
            return b"\x14" + SIG_328P + b"\x10"
        if cmd in (0x42, 0x45):                           # SET_DEVICE / SET_DEVICE_EXT
            return ok
        if cmd == 0x50:                                   # ENTER_PROGMODE
            self.prog_active = True
            return ok
        if cmd == 0x51:                                   # LEAVE_PROGMODE: Anwendung startet
            self.prog_active = False
            self.boot_until = 0.0
            return ok
        if cmd == 0x55:                                   # LOAD_ADDRESS (Wortadresse, niedriges Byte zuerst)
            self.addr = f[1] | (f[2] << 8)
            return ok
        if cmd == 0x56:                                   # UNIVERSAL: Signatur lesen (0x30 .. Index in f[4])
            # Signatur: Befehl 0x30 0x00 <Index> 0x00 (avrdude legt den Index in das dritte Byte nach dem Befehl)
            if f[1] == 0x30 and f[3] < 3:
                return bytes([0x14, SIG_328P[f[3]], 0x10])
            return bytes([0x14, 0x00, 0x10])
        if cmd == 0x64:                                   # PROG_PAGE
            size = (f[1] << 8) | f[2]
            if f[3] != ord("F"):
                return ok                                 # EEPROM wird nicht nachgebildet
            start = self.addr * 2                         # Wortadresse -> Byteadresse
            if start + size > FLASH_SIZE:
                return b"\x11"
            self.flash[start:start + size] = f[4:4 + size]
            return ok
        if cmd == 0x74:                                   # READ_PAGE
            size = (f[1] << 8) | f[2]
            if f[3] != ord("F"):
                return b"\x14" + bytes(size) + b"\x10"
            start = self.addr * 2
            if start + size > FLASH_SIZE:
                return b"\x11"
            return b"\x14" + bytes(self.flash[start:start + size]) + b"\x10"
        return b"\x11"

    def _zeilen(self):
        """Vollstaendige Zeilen (ohne Zeilenende und ohne '\\r') aus der Eingabe holen. Eine Zeile ohne Ende, die MAX_ZEILE ueberschreitet, wird verworfen."""
        while b"\n" in self.inbuf:
            line, _, rest = bytes(self.inbuf).partition(b"\n")
            self.inbuf = bytearray(rest)
            yield line.decode("ascii", errors="replace").rstrip("\r")
        if len(self.inbuf) > MAX_ZEILE:
            self.inbuf.clear()

    def _anwendung(self):
        """Eingabe fuer die laufende Firmware auswerten, je nach Protokoll."""  # v1.07
        protokoll = self.firmware.protokoll if self.firmware else "sender"
        if protokoll == "lm":
            self._lm_zeilen()
        elif protokoll in ("modul", "s88"):
            self._modul_zeichen()
        elif protokoll in ("zza", "svp") and self.fws.info:  # V0 kennt das Studio-Protokoll nicht
            self._crlf_zeilen()
        elif protokoll == "sender" and self.fws.info:  # v1.08: rechter Arduino (Right_Arduino_Serial.h)
            self._rechts_zeilen()
        elif protokoll == "isp":
            self._isp()
        else:
            self.inbuf.clear()    # stummes Geraet und DCC/Selectrix/LocoNet-Nano: lesen nichts

    def _isp(self):
        """Tiny-UniProg (avrisp in 02.Tiny_UniProg.ino): STK500-Befehle an den ATtiny. Fremde Bytes beantwortet die Firmware mit NOSYNC oder UNKNOWN."""  # v1.07
        self.wartend.clear()                                  # nach einem empfangenen Zeichen meldet sich die Firmware nicht mehr
        buf = self.inbuf
        while buf:
            cmd = buf[0]
            if cmd == 0x20:                                   # Endbyte ohne Befehl
                self.rx += b"\x15"
                del buf[:1]
                continue
            if cmd == 0x64 and len(buf) >= 4 and buf[3] not in b"FE":
                self.rx += b"\x11"
                del buf[:4]
                continue
            need = {0x60: 4, 0x61: 3}.get(cmd) or self._stk_laenge(buf) or (3 if cmd == 0x64 else 2)  # unbekannter Befehl: ein Byte und das Endbyte
            if len(buf) < need or (cmd == 0x64 and len(buf) < 4):
                break                                         # auf den Rest warten
            frame = bytes(buf[:need])
            del buf[:need]
            self.rx += self._isp_befehl(frame) if frame[-1] == 0x20 else b"\x15"

    def _isp_befehl(self, f):
        """Ein vollstaendiger Befehl an das Programmiergeraet -> Antwortbytes."""  # v1.07
        cmd, t = f[0], self.target
        if cmd == 0x31:                                       # GET_SIGN_ON
            return b"\x14AVR ISP\x10"
        if cmd == 0x41:                                       # GET_PARAMETER: HWVER, SWMAJ, SWMIN, Programmierart
            return bytes([0x14, {0x80: 2, 0x81: 1, 0x82: 18, 0x93: ord("S")}.get(f[1], 0), 0x10])
        if cmd == 0x56:                                       # UNIVERSAL
            return bytes([0x14, t.spi(*f[1:5]), 0x10])
        if cmd == 0x75:                                       # READ_SIGN
            return b"\x14" + t.SIG + b"\x10"
        if cmd == 0x55:                                       # LOAD_ADDRESS
            self.addr = f[1] | (f[2] << 8)
        elif cmd in (0x64, 0x74):                             # PROG_PAGE, READ_PAGE; die Adresse gilt auch beim EEPROM in Worten
            size, flash, start = (f[1] << 8) | f[2], f[3] == ord("F"), self.addr * 2
            speicher = t.flash if flash else t.eeprom
            if cmd == 0x74:
                return b"\x14" + bytes(speicher[(start + k) % len(speicher)] for k in range(size)) + (b"\x10" if f[3] in b"FE" else b"\x11")
            if flash:
                t.write_flash(start, f[4:4 + size])
            elif size > len(speicher):
                return b"\x14\x11"
            else:
                for k in range(size):
                    speicher[(start + k) % len(speicher)] = f[4 + k]
        elif cmd not in (0x30, 0x42, 0x45, 0x50, 0x51, 0x60, 0x61):
            return b"\x12"                                    # STK_UNKNOWN
        return b"\x14\x10"

    def _modul_zeichen(self):
        """Pico-Module und S88 Gateway: jedes Zeichen einzeln; '~' beginnt eine Zeile bis zum '\\n' (MllAdminReceive mit 30 Zeichen Puffer)."""  # v1.07
        while self.inbuf:
            if self.inbuf[:1] == b"~":
                if not self.fws.info:
                    del self.inbuf[:1]        # Firmware ohne Studio-Protokoll
                    continue
                ende = self.inbuf.find(b"\n")
                if ende < 0:
                    if len(self.inbuf) > MAX_ZEILE:
                        self.inbuf.clear()
                    return                    # auf den Rest der Zeile warten
                text = bytes(self.inbuf[1:ende]).replace(b"\r", b"").decode("ascii", errors="replace")
                del self.inbuf[:ende + 1]
                self._admin_zeile(text)
            else:
                zeichen = chr(self.inbuf[0])
                del self.inbuf[:1]
                if "S88" in self.fws.befehle:
                    self._s88_zeichen(zeichen)

    def _s88_zeichen(self, zeichen):
        """Befehle des S88 Gateway ohne '~' (handleSerialCommands): deshalb ergibt '#?' den Hilfetext."""  # v1.07
        if zeichen in "0123":
            self.rx += ("> Debug level %s\r\n" % zeichen).encode("ascii")
        elif zeichen == "i":                  # printInfo, hier nur Kopf und letzte Zeile
            self.rx += ("\r\n=== S88Gateway V%s (type S88GATEWAY) ===\r\nCommands: 0..3 = debug level, i = info, ? = help\r\n" % self.ver).encode("utf-8")
        elif zeichen == "?":
            self.rx += (b"Debug level: 0 = off, 1 = status every 5 s, 2 = + S88 frames on change, 3 = + every S88 frame / KEY reset\r\n"
                        b"Commands: 0..3 = set level, i = info, ? = help\r\n")

    def _rechts_zeilen(self):
        """Rechter Arduino (Right_Arduino_Serial.h, Poll_Identity): genau die Zeilen '#?' und '~MLLINFO' werden mit der Kennung beantwortet, Zeilenende nur '\\n'; andere Zeilen werden verworfen."""  # v1.08
        while True:
            enden = [e for e in (self.inbuf.find(b"\r"), self.inbuf.find(b"\n")) if e >= 0]
            if not enden:
                if len(self.inbuf) > MAX_ZEILE:
                    self.inbuf.clear()
                return
            zeile = bytes(self.inbuf[:min(enden)]).decode("ascii", errors="replace")
            del self.inbuf[:min(enden) + 1]
            if zeile in ("#?", "~MLLINFO"):
                self.rx += ("~MLLINFO %s\n" % self._text(self.fws.info)).encode("utf-8")

    def _crlf_zeilen(self):
        """Zugzielanzeiger (ZZA_Identity.h) und Sicherungsverteiler PRO (SV_Identity.h): '~' (beim Sicherungsverteiler auch '#') beginnt eine Zeile, '\\r' oder '\\n' beendet sie."""  # v1.07
        svp = self.firmware.protokoll == "svp"
        anfang = b"~#" if svp and "#?" in self.fws.befehle else b"~"
        while self.inbuf:
            if self.inbuf[0] not in anfang:
                del self.inbuf[:1]
                continue
            enden = [e for e in (self.inbuf.find(b"\r"), self.inbuf.find(b"\n")) if e >= 0]
            if not enden:
                if len(self.inbuf) > MAX_ZEILE:
                    self.inbuf.clear()
                return
            kopf, text = chr(self.inbuf[0]), bytes(self.inbuf[1:min(enden)]).decode("ascii", errors="replace")
            del self.inbuf[:min(enden) + 1]
            zu_lang = len(text) > (SVP_ZEILE_MAX if svp else ZZA_ZEILE_MAX)
            if kopf == "#":
                if text == "?" and not zu_lang:
                    self._info_antwort()
            elif zu_lang:
                self._fehler("line" if svp else "COMMAND")
            elif text in ("MLLINFO", "MLLIDENTITY"):
                self._info_antwort(text)
            elif text not in ("MLLIDENT 1", "MLLIDENT 0", "MLLIDENTITY 1", "MLLIDENTITY 0"):
                self._fehler("COMMAND")

    def _esp_rom(self):
        """Rahmen aus dem Puffer holen: zwischen zwei 0xC0 steht ein SLIP-Rahmen."""
        buf = self.esp_rx_buf
        while True:
            i = buf.find(0xC0)
            if i < 0:
                buf.clear()
                return
            j = buf.find(0xC0, i + 1)
            if j < 0:
                del buf[:i]
                return
            raw = bytes(buf[i + 1:j])
            del buf[:j]
            if raw:
                frame = _slip_decode(raw)
                try:
                    self._esp_frame(frame)
                except zlib.error:
                    self._esp_fehler(frame, ESP_FEHLER_DEFLATE)   # kaputter zlib-Strom
                except (struct.error, IndexError, ValueError):
                    self._esp_fehler(frame, ESP_FEHLER_BEFEHL)    # zu kurzer oder fehlerhafter Rahmen: das ROM antwortet mit 'ungueltige Nachricht'

    def _esp_fehler(self, f, code):
        """Fehlerantwort auf den Rahmen f (Befehl in f[1]); ohne erkennbaren Befehl keine Antwort."""
        if len(f) >= 2:
            self._esp_senden(f[1], 0, (1, code), b"")

    def _esp_senden(self, op, value, status, extra):
        """Antwortrahmen des ROM: Richtung 1, Befehl, Groesse, Wert, dann Zusatzbytes und Statusteil."""
        # Statusteil des ROM: 4 Bytes (Status, Fehler, 2 Fuellbytes), auch beim S3 (esptool: ESP32S3ROM erbt STATUS_BYTES_LENGTH = 4 vom ESP32ROM;
        # nur der S3-Stub hat 2)
        body = extra + bytes(status) + b"\x00\x00"
        antwort = bytes([0x01, op]) + struct.pack("<H", len(body)) + struct.pack("<I", value) + body
        # Der ROM-Bootloader antwortet auf SYNC acht Mal (esptool liest alle acht, sonst 'Serial data stream stopped')
        anzahl = 8 if op == 0x08 else 1
        self.rx += (b"\xc0" + _slip_encode(antwort) + b"\xc0") * anzahl

    def _esp_defl_schreiben(self, text):
        """Entpackte Daten an die laufende Flash-Position schreiben. False, wenn sie ueber das Flash-Ende hinausgehen."""
        if self.esp_defl_pos + len(text) > ESP_FLASH_SIZE:
            return False
        self.esp_flash[self.esp_defl_pos:self.esp_defl_pos + len(text)] = text
        self.esp_defl_pos += len(text)
        return True

    def _esp_ende(self, data):
        """FLASH_END und FLASH_DEFL_END: Wert 0 = Anwendung starten (der ROM-Bootloader wird verlassen), sonst bleibt er aktiv."""
        reboot = struct.unpack("<I", data[:4])[0] if len(data) >= 4 else 0
        if reboot == 0:
            self.esp_rom = False

    def _esp_frame(self, f):
        """Eine Anfrage des esptool-Typs (Richtung 0, Befehl, Groesse, Pruefsumme, Daten) beantworten."""
        if len(f) < 8 or f[0] != 0x00:
            return
        op = f[1]
        size = f[2] | (f[3] << 8)
        chk = struct.unpack("<I", bytes(f[4:8]))[0]
        data = bytes(f[8:8 + size])
        value = 0
        status = (0, 0)  # Erfolg
        extra = b""      # zusaetzliche Antwortbytes vor dem Statusteil (MD5)
        if op == 0x08:                                    # SYNC: das ROM sendet einen Wert ungleich 0 (esptool erkennt einen laufenden Stub an 0)
            value = 1
        elif op == 0x0A:                                  # READ_REG: Chip-Erkennung ueber 0x40001000
            addr = struct.unpack("<I", data[:4])[0]
            if addr == ESP_MAGIC_REG:
                value = ESP_MAGIC["esp32s3" if self.kind == "esp32s3" else "esp32"]
        elif op in (0x0D, 0x0B, 0x09, 0x05, 0x06, 0x07):  # SPI_ATTACH, SPI_SET_PARAMS (Flash-Groesse), WRITE_REG, MEM_BEGIN/END/DATA (Speichertest von esptool)
            pass
        elif op in (0x02, 0x10):                          # FLASH_BEGIN / FLASH_DEFL_BEGIN (komprimiert, esptool -z): Groesse, Blockzahl, Blockgroesse, Startadresse
            total, _blocks, blocksize, offset = struct.unpack("<IIII", data[:16])
            if offset + total > ESP_FLASH_SIZE:
                status = (1, ESP_FEHLER_AUSGEFUEHRT)      # ausserhalb des Flash: das ROM lehnt ab (kein stilles Wachsen des Speichers)
            else:
                self.esp_offset = offset
                self.esp_blocksize = blocksize
                self.esp_flash[offset:offset + total] = b"\xff" * total  # der ROM-Bootloader loescht den Bereich
                self.esp_geschrieben = True
                if op == 0x10:                            # die Daten kommen als zlib-Strom
                    self.esp_defl = zlib.decompressobj()
                    self.esp_defl_pos = offset
        elif op == 0x03:                                  # FLASH_DATA: Groesse, Folgenummer, 0, 0, Daten
            size_d, seq = struct.unpack("<II", data[:8])
            payload = data[16:16 + size_d]
            if _esp_pruefsumme(payload) != chk:
                status = (1, ESP_FEHLER_PRUEFSUMME)
            else:
                start = self.esp_offset + seq * self.esp_blocksize
                if start + len(payload) > ESP_FLASH_SIZE:
                    status = (1, ESP_FEHLER_SCHREIBEN)
                else:
                    self.esp_flash[start:start + len(payload)] = payload
        elif op == 0x11:                                  # FLASH_DEFL_DATA: Groesse, Folgenummer, 0, 0, komprimierte Daten
            size_d, _seq = struct.unpack("<II", data[:8])
            payload = data[16:16 + size_d]
            if self.esp_defl is None:
                status = (1, ESP_FEHLER_AUSGEFUEHRT)      # ohne FLASH_DEFL_BEGIN
            elif _esp_pruefsumme(payload) != chk:
                status = (1, ESP_FEHLER_PRUEFSUMME)
            elif not self._esp_defl_schreiben(self.esp_defl.decompress(payload)):
                status = (1, ESP_FEHLER_SCHREIBEN)
        elif op == 0x12:                                  # FLASH_DEFL_END: Wert 0 = Anwendung starten (wie FLASH_END)
            if self.esp_defl is None:
                status = (1, ESP_FEHLER_AUSGEFUEHRT)
            else:
                ok = self._esp_defl_schreiben(self.esp_defl.flush())
                self.esp_defl = None
                if ok:
                    self._esp_ende(data)
                else:
                    status = (1, ESP_FEHLER_SCHREIBEN)
        elif op == 0x13:                                  # SPI_FLASH_MD5: Adresse, Groesse -> 16 Bytes MD5
            addr, size_m = struct.unpack("<II", data[:8])
            if addr + size_m > ESP_FLASH_SIZE:
                status = (1, ESP_FEHLER_AUSGEFUEHRT)
            else:
                extra = hashlib.md5(bytes(self.esp_flash[addr:addr + size_m])).digest()
        elif op == 0x04:                                  # FLASH_END: Wert 0 = Anwendung starten
            self._esp_ende(data)
        elif op == 0x14 and self.kind == "esp32s3":      # GET_SECURITY_INFO (nur S3): Flags, Flash-Crypt, 7 Key-Purposes, Chip-ID 9, API-Version (20 Bytes)
            extra = struct.pack("<IBBBBBBBBII", 0, 0, 0, 0, 0, 0, 0, 0, 0, 9, 0)
        else:
            status = (1, ESP_FEHLER_BEFEHL)               # unbekannter Befehl
        self._esp_senden(op, value, status, extra)

    def _fehler(self, grund):
        """'~MLLERR <Grund>' (MllCommunicationError)."""
        self.rx += ("~MLLERR %s\r\n" % grund).encode("ascii")

    @staticmethod
    def _strtoul(text, basis):
        """Wie strtoul der Firmware: fuehrende Leerzeichen werden uebersprungen, bei Basis 16 ist '0x' erlaubt, gelesen werden die Ziffern der Basis.
        Ohne Ziffer ist der Wert 0. Gibt (Wert, Rest des Textes) zurueck."""
        rest = text.lstrip(" \t")
        if basis == 16 and rest[:2].lower() == "0x":
            rest = rest[2:]
        ziffern = HEXZIFFERN if basis == 16 else HEXZIFFERN[:10]
        n = 0
        while n < len(rest) and rest[n] in ziffern:
            n += 1
        return (int(rest[:n], basis) if n else 0), rest[n:]

    def _frei(self):
        """Freier Platz im Dateisystem: die gespeicherte Konfiguration belegt Platz (waehrend der Uebertragung liegt die alte Datei noch da)."""
        return CFG_FREE - (len(self.cfg_store) if self.cfg_store is not None else 0)

    def _cfg_befehl(self, befehl):
        """INFO, BEGIN <Laenge> <CRC32 hex>, DATA <Position> <Hex>, END, ABORT (MllCfgProcessLine in MLLDynConfig.h, gleiche Reihenfolge der Pruefungen)."""
        if befehl == "INFO":
            crc = "%08x" % (zlib.crc32(self.cfg_store) & 0xFFFFFFFF) if self.cfg_store is not None else "00000000"
            self.rx += ("~MLLCFG INFO proto=2 sig=%s cfg=%s valid=%d free=%d\r\n" % (
                self.sig, crc, 1 if self.cfg_store is not None else 0, self._frei())).encode("ascii")
        elif befehl.startswith("BEGIN "):
            self.cfg_rx = None                            # MllRxAbort(): eine laufende Uebertragung endet, auch wenn BEGIN danach scheitert
            groesse, rest = self._strtoul(befehl[6:], 10)
            crc, _ = self._strtoul(rest, 16)
            if groesse < CFG_HEADER_SIZE:
                return self._fehler("size")
            if groesse + 4096 > self._frei():
                return self._fehler("full")
            self.cfg_rx = {"size": groesse, "crc": crc, "buf": bytearray()}
            self.rx += b"~MLLCFG READY\r\n"
        elif befehl.startswith("DATA "):
            if self.cfg_rx is None:
                return self._fehler("nobegin")
            pos, rest = self._strtoul(befehl[5:], 10)
            if pos != len(self.cfg_rx["buf"]):
                return self._fehler("pos")
            hexe = rest.lstrip(" ")
            n = len(hexe) // 2
            if len(hexe) % 2 or n > MLL_DATA_MAX or pos + n > self.cfg_rx["size"]:
                return self._fehler("len")
            if any(c not in HEXZIFFERN for c in hexe):
                return self._fehler("hex")
            self.cfg_rx["buf"] += bytes.fromhex(hexe)
            self.rx += ("~MLLCFG ACK %d\r\n" % len(self.cfg_rx["buf"])).encode("ascii")
        elif befehl == "END":
            if self.cfg_rx is None:
                return self._fehler("nobegin")
            rx, self.cfg_rx = self.cfg_rx, None
            buf = bytes(rx["buf"])
            sig_im_kopf = buf[CFG_SIG_OFS:CFG_SIG_OFS + CFG_SIG_LEN].decode("ascii", errors="replace")
            if len(buf) != rx["size"] or (zlib.crc32(buf) & 0xFFFFFFFF) != rx["crc"] or sig_im_kopf != self.sig:
                return self._fehler("invalid configuration data")
            self.cfg_store = buf
            self.rx += b"~MLLCFG OK\r\n"
            self.reset("SW")  # die Firmware startet nach OK neu (Software-Neustart)
        elif befehl == "ABORT":
            self.cfg_rx = None
            self.rx += b"~MLLCFG OK\r\n"
        else:
            self._fehler("MLLCFG")

    def _lm_zeilen(self):
        """Zeilen an die LichtMaschine: '#?' und, wenn die Firmware es kennt, das Studio-Protokoll ('~')."""  # v1.07
        for zeile in self._zeilen():
            if zeile.startswith("~"):
                if self.fws.info:
                    self._admin_zeile(zeile[1:])
            elif zeile.strip() == "#?":
                if self.fws.start:
                    self._sende("startmeldung", self._text(self.fws.start) + "\r\n")
            # alle anderen Zeilen gehoeren der LED-Steuerung der Firmware: keine Antwort

    def _admin_zeile(self, text):
        """Eine Zeile hinter dem '~' wie MllAdminReceive (MLLAdminCommunication.h): ein exakter Vergleich je Befehl."""
        lm = self.fw == "LICHTMASCHINE"
        if len(text) > (MLL_ZEILE_MAX if lm else MODUL_ZEILE_MAX):  # v1.07
            return self._fehler("line")
        if text.startswith("MLLCFG ") and lm:         # die Pico-Module kennen ~MLLCFG nicht
            if self.cfg:
                self._cfg_befehl(text[7:])
            else:
                self._fehler("MLLCFG not supported")      # Stub MllCfgProcessLine ohne MLL_DYNAMIC_CONFIG
        elif text.startswith("MLLIDENT "):
            if text[9:] not in ("1", "0"):                # MllIdentProcessLine: nur 1 (Blinken) und 0 (Ende); sonst Fehler, sonst keine Antwort
                self._fehler("MLLIDENT")
        elif text == "MLLINFO":
            self._info_antwort()
        elif text == "MLLRESET" and "MLLRESET" in self.fws.befehle:  # v1.07: nur Pico ab MLLAdminCommunication.h 1.05
            self.rx += b"~MLLRESET OK\r\n"
            self.reset("SW")
        else:
            self._fehler("cmd")

    def _info_antwort(self, kennung="MLLINFO"):
        """Antwort auf ~MLLINFO nach dem Firmwarestand."""
        self._sende("mllinfo", "~%s %s\r\n" % (kennung, self._text(self.fws.info)))  # v1.07


class FakePort:
    """Anschluss mit der Schnittstelle, die webMLL von pyserial benutzt (Attribute vor open() setzbar, DTR-Flanke setzt Nano zurueck)."""

    def __init__(self, bus, port=None, baudrate=9600, bytesize=serial.EIGHTBITS, parity=serial.PARITY_NONE, stopbits=serial.STOPBITS_ONE,
                 timeout=None, xonxoff=False, rtscts=False, write_timeout=None, dsrdtr=False, inter_byte_timeout=None, exclusive=None):
        """Wie serial.Serial(): mit einem Anschlussnamen wird sofort geoeffnet, ohne bleibt der Anschluss zu (Attribute setzen, dann open())."""
        self._bus = bus
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.write_timeout = write_timeout
        self.inter_byte_timeout = inter_byte_timeout
        self.xonxoff = xonxoff
        self.rtscts = rtscts
        self.dsrdtr = dsrdtr
        self.exclusive = exclusive
        self.parity = parity
        self.stopbits = stopbits
        self.bytesize = bytesize
        self._dtr = True   # pyserial: DTR und RTS sind nach dem Oeffnen an, wenn der Aufrufer sie nicht vorher ausschaltet
        self._rts = True
        self.is_open = False
        self._dev = None
        if port is not None:
            self.open()

    @property
    def name(self):
        return self.port

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    @property
    def dtr(self):
        return self._dtr

    @dtr.setter
    def dtr(self, value):
        old, self._dtr = self._dtr, bool(value)
        if self.is_open and self._dev is not None and self._dev.nano and not old and self._dtr:
            self._dev.reset()  # steigende Flanke: Nano-Reset (wie pulse_nano_reset)

    @property
    def rts(self):
        return self._rts

    @rts.setter
    def rts(self, value):
        self._rts = bool(value)

    cts = dsr = ri = cd = False

    def open(self):
        dev = self._bus.devices.get(str(self.port).upper())
        if dev is None:
            raise serial.SerialException("could not open port %s: kein Geraet angeschlossen (Fake)" % self.port)
        if dev.bootsel:
            raise serial.SerialException("could not open port %s: der Pico ist im Bootmodus (RPI-RP2), kein serieller Anschluss (Fake)" % self.port)
        self._dev = dev
        self.is_open = True
        dev.erste_frage = dev.erste_abfrage  # v1.09: die naechste Abfrage ist die erste nach dem Oeffnen
        dev.takt()
        dev.rx.clear()  # v1.07: was das Geraet bei geschlossenem Anschluss gesendet hat, ist verloren
        if dev.reset_on_open and (self._dtr or self._rts):
            dev.reset()  # ESP32: DTR oder RTS an beim Oeffnen startet das Geraet neu
        elif dev.nano and self._dtr:
            dev.reset()

    def close(self):
        if self.is_open and self._dev is not None and self.baudrate == 1200:
            self._dev.beruehrt_1200()  # arduino-pico: Schliessen nach dem Oeffnen mit 1200 Baud setzt den Pico in den Bootmodus
        self.is_open = False
        self._dev = None

    def write(self, data):
        if not self.is_open:
            raise serial.SerialException("Anschluss nicht offen (Fake)")
        self._dev.receive(bytes(data), self.baudrate)
        return len(data)

    def read(self, size=1):
        if not self.is_open:
            raise serial.SerialException("Anschluss nicht offen (Fake)")
        if self._dev is None:
            return b""
        self._dev.takt()  # v1.07
        n = min(size, len(self._dev.rx))
        data = bytes(self._dev.rx[:n])
        del self._dev.rx[:n]
        return data

    def readline(self):
        if self._dev is not None:
            self._dev.takt()  # v1.07
        if self._dev is None or b"\n" not in self._dev.rx:
            return b""  # kein Zeilenende da: wie ein abgelaufener Zeitgrenze (der Aufrufer wiederholt)
        end = self._dev.rx.index(b"\n") + 1
        data = bytes(self._dev.rx[:end])
        del self._dev.rx[:end]
        return data

    @property
    def in_waiting(self):
        if self._dev is None:
            return 0
        self._dev.takt()  # v1.07
        return len(self._dev.rx)

    def reset_input_buffer(self):
        if self._dev is not None:
            self._dev.rx.clear()

    def reset_output_buffer(self):
        pass

    def flush(self):
        pass

    def __repr__(self):
        return "FakePort(%r, baudrate=%r, dtr=%r, rts=%r)" % (self.port, self.baudrate, self._dtr, self._rts)


class TcpBruecke:
    """Verbindet ein Fake-Geraet mit einem TCP-Port auf 127.0.0.1. Die Gegenseite spricht ueber 'socket://127.0.0.1:<Port>'
    (pyserial, funktioniert unter Windows). Ersatz fuer ein COM-Paar, nur fuer Programme, die socket:// verstehen (esptool)."""

    def __init__(self, dev):
        import socket
        import threading
        self.dev = dev
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server.bind(("127.0.0.1", 0))
        self.server.listen(1)
        self.port = self.server.getsockname()[1]
        self.conn = None
        self._ende = False
        self._thread = threading.Thread(target=self._lauf, daemon=True)
        self._thread.start()

    def _lauf(self):
        """Verbindungen nacheinander bedienen (esptool oeffnet je Aufruf neu); das Geraet behaelt seinen Zustand."""
        while not self._ende:
            try:
                self.conn, _ = self.server.accept()
            except OSError:
                return  # Server geschlossen
            try:
                with self.conn:
                    while True:
                        data = self.conn.recv(4096)
                        if not data:
                            break
                        self.dev.receive(data, self.dev.speed or 115200)
                        if self.dev.rx:
                            self.conn.sendall(bytes(self.dev.rx))
                            self.dev.rx.clear()
            except OSError:
                pass  # Verbindung abgebrochen: auf die naechste warten

    def schliessen(self):
        self._ende = True
        for sock in (self.conn, self.server):
            try:
                if sock is not None:
                    sock.close()
            except OSError:
                pass


class FakeBus:
    """Die angeschlossenen Fake-Geraete, Schluessel: Anschlussname in Grossbuchstaben (COM7)."""

    def __init__(self):
        self.devices = {}

    def add(self, port, kind, ver=None, sig=None, fw="LICHTMASCHINE", **kwargs):
        dev = FakeDevice(kind, ver=ver, sig=sig, fw=fw, **kwargs)  # v1.07: stand, stoerungen, mllinfo, startmeldung, bootmeldung, leds
        self.devices[str(port).upper()] = dev
        return dev

    def make_port(self, *args, **kwargs):
        """Ersatz fuer serial.Serial(...): gleiche Argumente wie pyserial."""
        return FakePort(self, *args, **kwargs)
