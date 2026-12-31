# Datei-Version: 1.03 (2026-12-31) - fake_geraete.py
# ----------------------------------------------------------------------------------------------
# Name:           fake_geraete.py
# Path:           fake_geraete.py
# Version:        1.03
# Last Update:    2026-12-31
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.03  2026-12-31  Issue 539 (N10.1, N10.2): CRC, Kopf und Parameter der Konfiguration werden eigenständig wie in MLLDynConfig.h geprüft, beim Empfang und beim Laden. Ohne ladbare Konfiguration meldet die LichtMaschine 'no configuration,0'; standardmäßig ist eine gültige vorhanden. '~' beginnt wie in der Firmware überall eine Zeile, nach 1 s ohne Zeichen '~MLLERR line'
#   1.02  2026-12-30  LichtMaschine: Farbtest ('#?', '#L', '#X'), DCC-Befehle ('@'), Eingänge (Rückmeldung 0xD0), Weitergabe der Version des rechten Arduino (Break) und Protokoll der empfangenen Zeilen. FakePort: nur einmal zu öffnen, Abziehen, hängendes Schreiben, Reset des ESP32 über RTS. Der Pico verschwindet beim Neustart kurz vom USB
#   1.01  2026-12-29  ESP32/S3: Flash enthält die Partitionstabelle des Standardschemas (partitions=False: leerer Flash); esptool kann das Flash lesen (READ_FLASH)
#   1.00  2026-12-28  Neu: Fake-Geräte (Nano, Uno, ESP32, ESP32-S3, Pico) an einem nachgebildeten seriellen Anschluss, mit Bootloader (STK500, ROM und Stub des ESP32), Anwendung, schnellem Update und Lernen aus dem Upload
# ----------------------------------------------------------------------------------------------
"""Testwerkzeug: ein Fake-Gerät an einem nachgebildeten seriellen Anschluss, siehe fakedevice.md. Was die Firmware meldet, steht in fake_firmware.py.

Nachgebildet werden die Antworten, die webMLL beim Verbinden, bei der Identifikation und beim Hochladen bekommt:
  Nano/Uno:      STK500 (Verbinden, Lesen, Schreiben) mit 57600 (alter Bootloader) oder 115200 Baud (neuer Bootloader, Optiboot 108.1 = Full), danach die Anwendung.
  Tiny-UniProg:  Uno als Programmiergerät (STK500, 19200 Baud) mit einem ATtiny85 (TinyTarget).
  ESP32/S3:      ROM-Bootloader und Stub von esptool (SLIP), '~MLLINFO', '~MLLCFG'; nach einem Reset 'rst:...'.
  Pico:          '~MLLINFO', '~MLLCFG', '~MLLRESET'; Öffnen und Schließen mit 1200 Baud = Bootmodus.
Vorlage sind MLLAdminCommunication.h, MLLDynConfig.h und MLLIdentify.h (Reihenfolge der Prüfungen, Zeilenpuffer). Von den LEDs gibt es nur die Werte aus '#L' (FakeDevice.farben). Nicht nachgebildet: WLAN und OTA.
CRC, Kopf- und Parameterprüfung der Konfiguration sind absichtlich nicht aus headless_dyn_config.py übernommen: bei Änderungen an MLLDynConfig.h hier nachziehen.

FakePort bildet die Schnittstelle von pyserial nach und wird in den Tests mit mock.patch("serial.Serial") eingesetzt. TcpBruecke ersetzt ein COM-Paar für Programme, die 'socket://'
verstehen (esptool); avrdude scheitert unter Windows an 'net:127.0.0.1' (ser_drain, 6.0.1 und 6.3.0) und braucht com0com."""
import dataclasses
import hashlib
import struct
import time
import zlib

import fake_firmware as FF
import headless.headless_dyn_config as DC
import serial  # pyserial: nur die Ausnahme SerialException und die Konstanten

ANLAUF = 1.5  # Sekunden nach einem Reset, bis ESP32/S3 und Pico ihre Anwendung starten (Startmeldung, Antworten); Schaetzwert, nicht gemessen
BOOT_WINDOW = 1.0  # Sekunden, in denen der Nano nach einem Reset den Bootloader anbietet (optiboot wartet etwa 1 s), danach startet die Anwendung

SIG_328P = b"\x1e\x95\x0f"  # ATmega328P
DEVICE_328P = 0x86          # devicecode in SET_DEVICE (avrdude.conf: stk500_devcode)
ISP_WAIT = 0.5              # Tiny-UniProg: so lange wartet die Firmware auf ein Zeichen, bevor sie sich meldet (Power_On_Func)
FLASH_SIZE = 32768  # Bytes Flash des ATmega328P
ESP_FLASH_SIZE = 4 * 1024 * 1024  # 4 MB Flash (ESP32-Entwicklungsboards)
ESP_MAGIC = {"esp32": 0x00F01D83, "esp32s3": 0x00000009}  # Wert in 0x40001000 (esptool erkennt den Chip daran)
ESP_MAGIC_REG = 0x40001000
ESP_PTABLE_OFFSET = 0x8000  # Partitionstabelle im Flash des ESP32 (esptool read_flash 0x8000 0xC00)
# Standardschema (PartitionScheme=default, Datei default.csv des ESP32-Boardpakets): Name, Typ, Subtyp, Start, Groesse. Fuer 4 MB Flash.
ESP_PARTITIONEN = (
    ("nvs", 1, 0x02, 0x9000, 0x5000),
    ("otadata", 1, 0x00, 0xE000, 0x2000),
    ("app0", 0, 0x10, 0x10000, 0x140000),
    ("app1", 0, 0x11, 0x150000, 0x140000),
    ("spiffs", 1, 0x82, 0x290000, 0x160000),
    ("coredump", 1, 0x03, 0x3F0000, 0x10000),
)


def esp_partitionstabelle():
    """Partitionstabelle wie der ESP32 sie nach dem Standardschema hat: Eintraege ab 0x8000, MD5-Eintrag dahinter, Rest 0xFF (0xC00 Bytes)."""
    tabelle = bytearray(b"\xff" * 0xC00)
    for i, (name, kind, subtyp, start, size) in enumerate(ESP_PARTITIONEN):
        tabelle[i * 32:(i + 1) * 32] = struct.pack("<HBBII16sI", 0x50AA, kind, subtyp, start, size, name.encode().ljust(16, b"\0"), 0)
    ende = len(ESP_PARTITIONEN) * 32
    tabelle[ende:ende + 32] = b"\xeb\xeb" + b"\xff" * 14 + hashlib.md5(bytes(tabelle[:ende])).digest()
    return bytes(tabelle)


PICO_NEUSTART = 0.3  # Sekunden von der Antwort bis zum Neustart des Pico (~MLLRESET, ~MLLCFG END), danach ist der USB-Anschluss weg  # v1.02
PICO_USB_PAUSE = 1.0  # Sekunden, die der Anschluss fehlt (Schätzwert)  # v1.02
DCC_LAENGE, INPUT_LAENGE, VERSION_LAENGE, STATE_LAENGE = 11, 2, 9, 8  # Zeichen der Zeilen '@', '?', '!', '$' (ExpLen in Proc_Received_Char)  # v1.02
CFG_FREE = 1310720  # Bytes frei im Dateisystem (Annahme, nicht gemessen)
# Zeilenpuffer der Firmware: MLL_CFG_LINE_MAX 260 (inklusive Endezeichen), davon 1 Zeichen '~' schon gelesen -> hoechstens 259 Zeichen dahinter
MLL_ZEILE_MAX = 259
MODUL_ZEILE_MAX = 29   # Pico-Module und S88 Gateway: MLL_CFG_LINE_MAX 30 inklusive Endezeichen
SVP_ZEILE_MAX = 23     # SV_Identity.h: svLine[24]
ZZA_ZEILE_MAX = 255    # ZZA_Identity.h: line[256]
RECHTS_ZEILE_MAX = 9   # Right_Arduino_Serial.h: Line[10] mit dem Anfangszeichen
# Geraete, die nur ihre Kennung beantworten. anfang: diese Zeichen beginnen einen Befehl, alles davor wird ueberlesen; neustart: auch mitten in einer Zeile beginnt damit
# ein neuer Befehl; laenge: Zeichen hinter dem Anfangszeichen; zu_lang, unbekannt: Grund in '~MLLERR' (None: keine Antwort); kennungen: Befehle, die die Kennung liefern
# ('#?' immer, wenn '#' einen Befehl beginnt); still: gueltige Befehle ohne Antwort; ende: Zeilenende der Antwort
_IDENT_BEFEHLE = ("MLLIDENT 1", "MLLIDENT 0", "MLLIDENTITY 1", "MLLIDENTITY 0")
KENNUNG_REGELN = {
    "zza":    dict(anfang="~",  neustart=False, laenge=ZZA_ZEILE_MAX, zu_lang="COMMAND", unbekannt="COMMAND", kennungen=("MLLINFO", "MLLIDENTITY"), still=_IDENT_BEFEHLE, ende="\r\n"),
    "svp":    dict(anfang="~#", neustart=False, laenge=SVP_ZEILE_MAX, zu_lang="line",    unbekannt="COMMAND", kennungen=("MLLINFO", "MLLIDENTITY"), still=_IDENT_BEFEHLE, ende="\r\n"),
    "sender": dict(anfang="~#", neustart=True,  laenge=RECHTS_ZEILE_MAX, zu_lang=None,   unbekannt=None,      kennungen=("MLLINFO",),               still=(),             ende="\n"),
}
# Eigene Werte wie in MLLDynConfig.h, bewusst nicht aus headless_dyn_config.py: sonst prüfte das Fake den Sender mit dessen eigenem Code  # v1.03
CFG_VERSION = 11      # MLL_CFG_VERSION  # v1.03
CFG_KOPF = 52         # MLL_CFG_HEADER_SIZE: "MLLC", Version, frei, RAM, 6 Längen, CRC32 der Nutzdaten, Signatur  # v1.03
CFG_CRC_OFS = 32      # MLL_CFG_CRC_OFS  # v1.03
CFG_SIG_OFS = 36      # MLL_CFG_SIG_OFS  # v1.03
STANDARD_SIG = "FAKEFAKEFAKEFAKE"  # wie MLL_FIRMWARE_SIG genau 16 Zeichen  # v1.03
OHNE_KONFIGURATION = "LEDs_AutoProg: no configuration"  # mllStartMsgTxt ohne Konfiguration  # v1.03
ADMIN_ZEITGRENZE = 1.0  # Sekunden ohne Zeichen, nach denen MllAdminReceive eine '~'-Zeile verwirft  # v1.03
MLL_DATA_MAX = 130  # Bytes je ~MLLCFG DATA (uint8_t Buf[MLL_CFG_LINE_MAX / 2])
MAX_ZEILE = 4096    # Zeile ohne Zeilenende, die so lang wird, verwirft das Fake (der Puffer waechst sonst ohne Grenze)
HEXZIFFERN = "0123456789abcdefABCDEF"
ESP_FEHLER_BEFEHL = 0x05    # Fehlercodes des ROM-Bootloaders (esptool: ESP32ROM.ROM_INVALID_RECV_MSG usw.)
ESP_FEHLER_AUSGEFUEHRT = 0x06
ESP_FEHLER_PRUEFSUMME = 0x07
ESP_FEHLER_SCHREIBEN = 0x08
ESP_FEHLER_DEFLATE = 0x0B

# STK500v1: Laenge je Befehl mit dem Endbyte 0x20; bei PROG_PAGE (0x64) kommen die Daten dazu
STK_LAENGE = {
    0x30: 2, 0x31: 2, 0x50: 2, 0x51: 2, 0x75: 2,   # GET_SYNC, GET_SIGN_ON, ENTER_PROGMODE, LEAVE_PROGMODE, READ_SIGN
    0x41: 3, 0x42: 22, 0x45: 7,                    # GET_PARAMETER, SET_DEVICE (20 Bytes), SET_DEVICE_EXT (5 Bytes)
    0x55: 4, 0x56: 6, 0x64: 5, 0x74: 5,            # LOAD_ADDRESS (2 Bytes), UNIVERSAL (4 Bytes), PROG_PAGE und READ_PAGE (Groesse und Speicherart)
}


KINDS = {
    # Bootloader-Baudrate, Firmware-Version des Bootloaders (major, minor), Plattform fuer ~MLLINFO, ~MLLCFG INFO vorhanden, Reset beim Oeffnen mit DTR/RTS
    # hw: Hardware, wie die Firmware sie meldet; beim Nano mit High-Fuse (DE = 512 Byte, DA = 2048 Byte) und Bootloader (O = alt, N = neu)
    "nano_old":   dict(nano=True, speed=57600,  boot=(4, 4),   platform=None,     cfg=False, reset_on_open=False, hw="AM328(DA:O)"),
    "nano_new":   dict(nano=True, speed=115200, boot=(6, 0),   platform=None,     cfg=False, reset_on_open=False, hw="AM328(DA:N)"),
    "nano_full":  dict(nano=True, speed=115200, boot=(108, 1), platform=None,     cfg=False, reset_on_open=False, hw="AM328(DE)"),
    "uno":        dict(nano=True, speed=115200, boot=(4, 4),   platform=None,     cfg=False, reset_on_open=False, hw="AM328(DE)"),  # Optiboot 4.4, 512 Byte
    "esp32":      dict(nano=False, speed=None, boot=None, platform="ESP32",   cfg=True,  reset_on_open=True, hw="ESP32"),
    "esp32s3":    dict(nano=False, speed=None, boot=None, platform="ESP32S3", cfg=True,  reset_on_open=True, hw="ESP32S3"),
    "esp32_no_cfg": dict(nano=False, speed=None, boot=None, platform="ESP32", cfg=False, reset_on_open=True, hw="ESP32"),
    "pico":       dict(nano=False, speed=None, boot=None, platform="PICO",    cfg=True,  reset_on_open=False, hw="RP2040"),
    "silent":      dict(nano=False, speed=None, boot=None, platform=None,      cfg=False, reset_on_open=False),
}


def _slip_decode(raw):
    """SLIP-Escapes aufloesen: 0xDB 0xDC -> 0xC0, 0xDB 0xDD -> 0xDB."""
    return raw.replace(b"\xdb\xdc", b"\xc0").replace(b"\xdb\xdd", b"\xdb")


def _slip_encode(data):
    """Gegenstueck zu _slip_decode fuer Antworten."""
    return data.replace(b"\xdb", b"\xdb\xdd").replace(b"\xc0", b"\xdb\xdc")


def signatur(datei):
    """Signatur im Kopf einer Konfigurationsdatei (mllcfg.bin); None, wenn der Kopf nicht vollstaendig ist."""
    return DC.BLOB_HEADER.unpack_from(datei)[-1].decode("ascii", errors="replace") if len(datei) >= DC.BLOB_HEADER.size else None


def cfg_kopf_ok(datei, sig):  # v1.03
    """MllCfgParseHeader: Länge, Kennung, Version, Signatur (16 Zeichen) und Summe der Längen."""
    if len(datei) < CFG_KOPF or datei[:4] != b"MLLC" or datei[4] != CFG_VERSION:
        return False
    if len(sig) != 16 or datei[CFG_SIG_OFS:CFG_KOPF] != sig.encode("ascii", errors="replace"):
        return False
    return sum(struct.unpack_from("<6I", datei, 8)) + CFG_KOPF == len(datei)


def cfg_parameter_ok(p):  # v1.03
    """MllParseParams: die Grenzen des Parameter-Abschnitts in der Reihenfolge der Firmware."""
    ende = len(p)
    if ende < 7:
        return False
    num, _start, total, n = struct.unpack_from("<HHHB", p)
    pos = 7
    if n > 16 or total > 1778 or ende < pos + 2 * n + 1:
        return False
    summe = sum(struct.unpack_from("<%dH" % n, p, pos))
    pos += 2 * n
    if summe > 0xFFFF:
        return False
    leds = max(num, summe)
    anzahl = p[pos]
    pos += 1
    if anzahl > 16 or ende < pos + 6 * anzahl + 2:
        return False
    for _ in range(anzahl):
        _pin, _kanal, erste, laenge = struct.unpack_from("<BBHH", p, pos)
        pos += 6
        if erste + laenge > leds:
            return False
    if ende < pos + 1:
        return False
    anzahl = p[pos]
    pos += 1
    if anzahl > 8 or ende < pos + 4 * anzahl + 2:
        return False
    for _ in range(anzahl):
        nr = p[pos + 1]
        pos += 4
        if not 1 <= nr <= 3:
            return False
    if ende < pos + 2:
        return False
    anzahl = struct.unpack_from("<H", p, pos)[0]
    pos += 2
    if anzahl > 64 or ende < pos + 2 * anzahl + 2:
        return False
    pos += 2 * anzahl
    for _ in range(2):                            # zwei Texte, mit 0 abgeschlossen
        null = p.find(b"\0", pos)
        if null < 0:
            return False
        pos = null + 1
    return True


def cfg_ladbar(datei, sig):  # v1.03
    """MllDynLoad nach dem Neustart: Kopf, CRC32 der Nutzdaten und Parameter."""
    if not cfg_kopf_ok(datei, sig) or zlib.crc32(datei[CFG_KOPF:]) != struct.unpack_from("<I", datei, CFG_CRC_OFS)[0]:
        return False
    return cfg_parameter_ok(datei[CFG_KOPF + sum(struct.unpack_from("<5I", datei, 8)):])


def _esp_pruefsumme(payload):
    """Pruefsumme der Datenrahmen des ROM-Bootloaders: XOR aller Bytes, Startwert 0xEF."""
    summe = 0xEF
    for b in payload:
        summe ^= b
    return summe


class TinyTarget:
    """Der ATtiny85 im Sockel des Tiny-UniProg, ueber SPI-Befehle (Datenblatt, Serial Programming Instruction Set) angesprochen."""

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

    def __init__(self, kind, ver=None, clock=time.monotonic, sig=None, fw=FF.LM, stand=None, stoerungen=(),
                 mllinfo=None, startmeldung=None, bootmeldung=None, leds="20,1", learn=False, partitions=True, commversion=FF.RECHTS_STANDARD, eingaenge=(), konfiguriert=True):  # v1.02  # v1.03
        """kind: Art (KINDS). fw: Typ der Firmware (fake_firmware.KATALOG, beim Pico auch ein freier Name). stand: V0 bis V2 (ohne Angabe V2).
        ver: gemeldete Version (ohne Angabe: die des Standes). stoerungen: Namen aus fake_firmware.STOERUNGEN. mllinfo, startmeldung, bootmeldung: 'none' oder
        die ganze Zeile, die statt der richtigen Meldung kommt. leds: LEDs je Kanal in der Startmeldung.
        partitions: ESP32/S3 with the default partition table (OTA layout); False: flash stays empty (0xFF), like a new chip.
        commversion: Versionsmeldung des rechten Arduino ('!DCC 1.62'), die die LichtMaschine nach einem Break weitergibt (ohne Angabe DCC 1.62, 'Automatisch'); None oder 'none': keiner meldet sich.
        eingaenge: Zustände der Eingänge für die Rückmeldung an den PC (SEND_INPUTS); leer: die Firmware sendet keine.
        learn: nach einem Upload meldet sich das Geraet wie das hochgeladene Programm und die uebertragene Konfiguration.
        konfiguriert: ESP32/S3/Pico mit schnellem Update haben schon eine gueltige Konfiguration; False: leeres Geraet ('no configuration')."""  # v1.03
        if kind not in KINDS:
            raise ValueError("unbekannte Art: %s" % kind)
        self.firmware = FF.finde(fw, kind) if kind != "silent" else None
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
        self.commversion = None if commversion == "none" else commversion  # v1.02
        self.eingaenge = [bool(e) for e in eingaenge]  # v1.02
        self.farben = {}                          # LED-Nummer -> (r, g, b) aus '#L'; schwarze LEDs fehlen  # v1.02
        self.farbmodus = False                    # Farbtest: nach '#' bis '#X'  # v1.02
        self.dcc = []                             # empfangene DCC-Befehle (Adresse, Richtung, Ausgang)  # v1.02
        self.eingang = bytearray()                # alles, was der PC an die Anwendung gesendet hat  # v1.02
        self.abgezogen = False                    # v1.02
        self.belegt = False                       # ein fremdes Programm hat den Anschluss offen  # v1.02
        self.schreibt_nicht = False               # der Treiber nimmt keine Daten an: write() und flush() hängen  # v1.02
        self.anschluss_nr = 0                     # zählt bei jedem Verschwinden; ältere FakePort sind damit ungültig  # v1.02
        self.offen_von = None                     # der FakePort, der den Anschluss offen hat  # v1.02
        self.usb_weg_ab = None                    # Pico: Zeitpunkt, an dem der Anschluss verschwindet  # v1.02
        self.usb_da_ab = 0.0                      # v1.02
        self.learn = learn
        self.kind = kind
        self.ver = ver or self.fws.ver
        self.clock = clock
        self.fw = fw              # Firmwaretyp (type in ~MLLINFO)
        self.sig = sig or STANDARD_SIG  # v1.03 # Signatur der Firmware (MLL_FIRMWARE_SIG); muss zur Signatur im Konfigurationskopf passen
        self.cfg_store = None     # gespeicherte Konfiguration (Bytes), bleibt beim Reset erhalten
        self.cfg_rx = None        # laufende Uebertragung: {"size", "crc", "buf"}
        self.hw = ""
        self.__dict__.update(KINDS[kind])
        if self.fw != FF.LM or self.stand == "V0":  # andere Firmware (Servo, eigener Typ) hat keine Konfiguration
            self.cfg = False
        if learn and (self.isp or not (self.nano or self.is_esp or self.cfg)):
            raise ValueError("--learn gibt es nicht bei: %s%s" % (self.firmware.name if self.firmware else kind, " mit Stand V0" if kind == "pico" and fw == FF.LM else ""))
        self.basis = self.fws     # Stand ohne Konfiguration (gewaehlt oder aus dem Programm gelernt)
        self.vorgabe = None       # Konfiguration, die schon beim Start da ist: ihre Texte sind die des Standes, --learn liest sie nicht  # v1.03
        if self.cfg and konfiguriert:  # v1.03
            params = DC.pack_params(dict(leds_per_channel="," + leds, start_msg="LEDs_AutoProg"))  # v1.03
            self.vorgabe = self.cfg_store = DC.pack_blob(b"", b"", b"", b"", b"", 0, self.sig, params)  # v1.03
        self.vor = bytearray()    # Zeichen vor einem '~' ohne Zeilenende: sie gehoeren zur naechsten Zeile  # v1.03
        self.letzter_empfang = 0.0  # v1.03
        self.wartend = []         # verzoegerte Antworten [(Zeitpunkt, Bytes)]
        self.app_laeuft = False   # Nano: die Anwendung ist nach dem Bootloader gestartet (die Bootmeldung ist gesendet)
        self.rx = bytearray()    # Bytes, die das Geraet zum PC schickt
        self.inbuf = bytearray()  # Bytes, die der PC geschickt hat und die noch nicht ausgewertet sind
        self.boot_until = 0.0
        self.anlauf_bis = 0.0    # vor diesem Zeitpunkt startet die Anwendung nicht (ESP32/S3, Pico)
        self.resets = 0
        self.flash = bytearray(b"\xff" * FLASH_SIZE)  # Flash bleibt beim Reset erhalten
        self.programm = None      # Flash-Inhalt des letzten Uploads, sonst leer (0xFF): Reste eines frueheren, laengeren Programms zaehlen nicht mit
        self.programm_neu = False  # seit dem Start der Anwendung wurde Flash beschrieben
        self.melden = lambda text: None  # Hinweise fuer die Ausgabe (fake_start)
        self.addr = 0          # Wortadresse aus LOAD_ADDRESS
        self.prog_active = False  # nach dem ersten GET_SYNC im Bootloader: bleibt bis LEAVE_PROGMODE
        self.esp_flash = bytearray(b"\xff" * ESP_FLASH_SIZE) if self.is_esp else bytearray()
        if self.is_esp and partitions:  # default partition table, as on an ESP32 flashed with PlatformIO
            self.esp_flash[ESP_PTABLE_OFFSET:ESP_PTABLE_OFFSET + 0xC00] = esp_partitionstabelle()
        self.esp_rom = False      # ROM-Bootloader (esptool) aktiv: SLIP-Rahmen statt Textzeilen
        self.esp_stub = False     # der von esptool geladene Stub laeuft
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
        return self.kind in FF.ESP

    def reset(self, grund="POWERON"):
        """Reset: Eingabe leer, bei Nano Bootloader-Fenster, bei ESP32 die Boot-ROM-Zeile (grund: POWERON oder SW fuer einen Neustart der Firmware)."""
        self.resets += 1
        self.inbuf.clear()
        self.vor = bytearray()  # v1.03
        self.cfg_rx = None
        self.prog_active = False
        self.esp_rom = False
        self.esp_rx_buf.clear()
        self.esp_defl = None
        self.wartend.clear()
        self.app_laeuft = False
        self.farbmodus = False                    # v1.02
        self.farben.clear()                       # v1.02
        if grund == "SW" and self.kind == "pico":  # v1.02
            self.usb_weg_ab = self.clock() + PICO_NEUSTART  # v1.02
        self.anlauf_bis = self.clock() + ANLAUF if self.resets > 1 and self.platform else 0.0  # nur ESP32/S3 und Pico (platform), nicht beim Einschalten (Konstruktor)
        if self.nano:
            self.boot_until = self.clock() + BOOT_WINDOW
        elif self.is_esp:
            if grund == "SW":
                self.rx += b"rst:0xc (SW_CPU_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)\r\n"
            else:
                self.rx += b"rst:0x1 (POWERON),boot:0x13 (SPI_FAST_FLASH_BOOT)\r\n"
        self.takt()

    def takt(self):
        """Was ohne Eingabe geschieht: die Anwendung startet (Bootmeldung; beim Nano erst nach dem Bootloader-Fenster), verzoegerte Antworten werden faellig. Vor jedem Lesen aufrufen."""
        if self.usb_weg_ab is not None and self.clock() >= self.usb_weg_ab:  # v1.02
            self.usb_da_ab, self.usb_weg_ab = self.usb_weg_ab + PICO_USB_PAUSE, None  # v1.02
            self.anschluss_nr += 1                # v1.02
            self.rx.clear()                       # v1.02
        if self.bootsel or self.esp_rom:
            return
        if self.clock() < self.anlauf_bis:
            return  # die Anwendung startet noch
        if not self.app_laeuft and not self.in_bootloader():
            self.app_laeuft = True
            if self.learn:
                self._programm_lernen()
            self._konfiguration_lernen()  # v1.03: auch ohne --learn: ohne Konfiguration meldet die Firmware etwas anderes
            if self.firmware:
                self._sende("bootmeldung", self._text(self.boot_text))
        if (self.inbuf[:1] == b"~" and self.firmware and self.firmware.protokoll == "lm" and self.app_laeuft and not self.farbmodus  # v1.03
                and self.clock() - self.letzter_empfang >= ADMIN_ZEITGRENZE):  # v1.03
            self.inbuf.clear()  # v1.03
            self._fehler("line")  # v1.03
        while self.wartend and self.wartend[0][0] <= self.clock():
            self.rx += self.wartend.pop(0)[1]

    def angeschlossen(self):  # v1.02
        """False, solange das Gerät abgezogen ist oder der Pico neu startet."""
        self.takt()
        return not self.abgezogen and self.clock() >= self.usb_da_ab

    def abziehen(self):  # v1.02
        """USB-Kabel ziehen: offene Anschlüsse werden ungültig."""
        self.abgezogen = True
        self.anschluss_nr += 1
        self.inbuf.clear()
        self.rx.clear()

    def anstecken(self):  # v1.02
        """USB-Kabel wieder stecken: das Gerät startet neu."""
        self.abgezogen = False
        self.reset()

    def setze_eingaenge(self, werte):  # v1.02
        """Zustände der Eingänge ändern; die laufende LichtMaschine meldet eine Änderung von selbst (nicht im Farbtest)."""
        neu = [bool(w) for w in werte]
        geaendert, self.eingaenge = neu != self.eingaenge, neu
        self.takt()
        if geaendert and self.app_laeuft and not self.farbmodus and self.firmware and self.firmware.protokoll == "lm":
            self._eingaenge_senden()

    def _eingaenge_senden(self):  # v1.02
        """Send_Inputs: 0xD0, Länge, je sieben Eingänge ein Byte (erster Eingang im höchsten Bit), Prüfsumme."""
        if not self.eingaenge:
            return
        werte = [sum(1 << (6 - j) for j, an in enumerate(self.eingaenge[k:k + 7]) if an) for k in range(0, len(self.eingaenge), 7)]
        laenge = len(werte) + 1
        summe = ~(laenge ^ 0xD0) & 0xFF
        for wert in werte:
            summe ^= wert
        self.rx += bytes([0xD0, laenge, *werte, summe])

    def brk(self):  # v1.02
        """Break auf der Sendeleitung: der rechte Arduino meldet seine Version, die LichtMaschine gibt sie wie eine Eingabe weiter."""
        self.takt()
        if self.commversion and self.app_laeuft and not self.in_bootloader() and "WEITERGABE" in self.fws.befehle:
            self.inbuf += self.commversion.encode("ascii") + b"\n"
            self._lm_zeilen()

    def zeilen(self):  # v1.02
        """Zeilen, die der PC an die Anwendung gesendet hat (ohne Zeilenende)."""
        return [z.rstrip("\r") for z in self.eingang.decode("ascii", errors="replace").split("\n")[:-1]]

    def _schreiben(self, flash, start, daten):
        """Bytes des Uploads ins Flash schreiben und fuer --learn als neues Programm merken."""
        if self.programm is None:
            self.programm = bytearray(b"\xff" * len(flash))
        flash[start:start + len(daten)] = self.programm[start:start + len(daten)] = daten
        self.programm_neu = True

    def _programm_lernen(self):
        """Nach einem Upload meldet sich das Geraet ab jetzt wie das hochgeladene Programm, unabhaengig vom gewaehlten Stand."""
        if not self.programm_neu:
            return
        self.programm_neu = False
        gelernt = FF.aus_programm(self.programm, self.kind)
        if not gelernt:
            return self.melden("Upload: keine bekannte Startmeldung im Programm gefunden, das Fake meldet sich wie bisher")
        self.firmware, self.fws, self.basis = gelernt.firmware, gelernt.stand, gelernt.stand
        self.fw, self.boot_text = self.firmware.typ, self.fws.boot
        self.cfg = bool(gelernt.sig)
        if gelernt.sig != self.sig:
            self.sig, self.cfg_store = gelernt.sig, None  # eine Konfiguration mit anderer Signatur laedt die Firmware nicht (MllCfgParseHeader)
        self.melden("Upload: das Fake meldet sich jetzt mit '%s'%s%s" % (self._text(self.boot_text).strip(), ", %s" % self._text(self.fws.info) if self.fws.info else "",
                                                                         ", Signatur %s" % self.sig if self.sig else ""))

    @property
    def cfg_gueltig(self):  # v1.03
        """mllDyn.valid: die gespeicherte Konfiguration laesst sich laden."""
        return self.cfg and self.cfg_store is not None and cfg_ladbar(self.cfg_store, self.sig)

    def _konfiguration_lernen(self):
        """Mit schnellem Update stehen Startmeldung und LEDs je Kanal in der Konfiguration. Ohne ladbare Konfiguration meldet die Firmware 'no configuration' und 0 LEDs.  # v1.03
        Die uebertragenen Texte uebernimmt das Fake nur mit --learn."""
        if not self.cfg:
            return
        stand = self.basis  # v1.03
        if not self.cfg_gueltig:  # v1.03
            stand = dataclasses.replace(stand, boot=OHNE_KONFIGURATION + "\r\n", start="#?" + OHNE_KONFIGURATION + ",0")  # v1.03
        elif self.learn and self.cfg_store != self.vorgabe:  # v1.03
            texte = FF.aus_konfiguration(self.cfg_store)  # v1.03
            stand = dataclasses.replace(stand, **texte) if texte else stand  # v1.03
        if stand != self.fws:
            self.fws, self.boot_text = stand, stand.boot
            self.melden("Konfiguration: das Fake meldet sich jetzt mit '%s'" % self._text(self.boot_text).strip())

    def _text(self, vorlage):
        """Vorlage aus fake_firmware mit den Angaben dieses Geraets."""
        return vorlage.format(ver=self.ver, chip=self.platform, chip_hw=self.hw, leds=self.leds, lib=FF.LIB_VERSION, datum=FF.DATUM)

    def _sende(self, meldung, text):
        """Meldung ('mllinfo', 'startmeldung', 'bootmeldung') senden: der richtige Text (samt Zeilenende), veraendert durch die eingestellten Stoerungen."""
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

    def nimm(self, anzahl=None):
        """Bis zu anzahl Bytes abholen, die das Geraet gesendet hat (None: alle)."""
        daten = bytes(self.rx[:anzahl])
        del self.rx[:anzahl]
        return daten

    def receive(self, data, baud):
        """Bytes vom PC auswerten. Antworten landen in self.rx."""
        if self.bootsel:
            return  # im Bootmodus gibt es keinen seriellen Anschluss
        self.takt()
        self.letzter_empfang = self.clock()  # v1.03
        if self.is_esp and (self.esp_rom or b"\xc0" in data):
            self.esp_rom = True  # SLIP-Rahmen (0xC0): esptool spricht mit dem ROM-Bootloader; er ist sofort nach dem Reset da, vor dem Anlauf der Anwendung
            self.esp_rx_buf += data
            self._esp_rom()
            return
        if self.clock() < self.anlauf_bis:
            return  # noch im Anlauf nach dem Reset: die Eingabe geht verloren, keine Antwort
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
            self.eingang += data                  # v1.02
            self._anwendung()

    @staticmethod
    def _stk_laenge(buf):
        """Laenge des STK500v1-Befehls am Anfang von buf (inklusive Endbyte 0x20). None: unbekannter Befehl oder PROG_PAGE, deren Groesse noch fehlt."""
        if buf[0] == 0x64:
            return STK_LAENGE[0x64] + ((buf[1] << 8) | buf[2]) if len(buf) >= 3 else None
        return STK_LAENGE.get(buf[0])

    def _stk500(self):
        out = bytearray()
        buf = self.inbuf
        while buf:
            if buf[0] not in STK_LAENGE:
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
            self.programm = None                          # das erste Schreiben beginnt ein neues Programm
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
            self._schreiben(self.flash, start, f[4:4 + size])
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

    def _zeile(self, enden=b"\n"):
        """Naechste vollstaendige Zeile der Eingabe ohne Zeilenende (eines der Zeichen in enden). None: auf den Rest warten; ohne Ende hoechstens MAX_ZEILE Bytes, dann wird sie verworfen."""
        ende = min((k for k in (self.inbuf.find(z) for z in enden) if k >= 0), default=None)
        if ende is None:
            if len(self.inbuf) > MAX_ZEILE:
                self.inbuf.clear()
            return None
        zeile = bytes(self.inbuf[:ende]).decode("ascii", errors="replace")
        del self.inbuf[:ende + 1]
        return zeile

    def _anwendung(self):
        """Eingabe fuer die laufende Firmware auswerten, je nach Protokoll."""
        protokoll = self.firmware.protokoll if self.firmware else ""
        if protokoll == "lm":
            self._lm_zeilen()
        elif protokoll in ("modul", "s88"):
            self._modul_zeichen()
        elif protokoll in KENNUNG_REGELN and self.fws.info:  # V0 kennt das Studio-Protokoll nicht
            self._kennung_zeilen(KENNUNG_REGELN[protokoll])
        elif protokoll == "isp":
            self._isp()
        else:
            self.inbuf.clear()    # stummes Geraet und V0: beantwortet nichts

    def _isp(self):
        """Tiny-UniProg (avrisp in 02.Tiny_UniProg.ino): STK500-Befehle an den ATtiny. Fremde Bytes beantwortet die Firmware mit NOSYNC oder UNKNOWN."""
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
        """Ein vollstaendiger Befehl an das Programmiergeraet -> Antwortbytes."""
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
        """Pico-Module und S88 Gateway: jedes Zeichen einzeln; '~' beginnt eine Zeile bis zum '\\n' (MllAdminReceive mit 30 Zeichen Puffer)."""
        while self.inbuf:
            if self.inbuf[:1] == b"~":
                if not self.fws.info:
                    del self.inbuf[:1]        # Firmware ohne Studio-Protokoll
                    continue
                zeile = self._zeile()
                if zeile is None:
                    return
                self._admin_zeile(zeile[1:].replace("\r", ""))
            else:
                zeichen = chr(self.inbuf[0])
                del self.inbuf[:1]
                if "S88" in self.fws.befehle:
                    self._s88_zeichen(zeichen)

    def _s88_zeichen(self, zeichen):
        """Befehle des S88 Gateway ohne '~' (handleSerialCommands): deshalb ergibt '#?' den Hilfetext."""
        if zeichen in "0123":
            self.rx += ("> Debug level %s\r\n" % zeichen).encode("ascii")
        elif zeichen == "i":                  # printInfo, hier nur Kopf und letzte Zeile
            self.rx += (self._text(self.fws.debug) + "Commands: 0..3 = debug level, i = info, ? = help\r\n").encode("utf-8")
        elif zeichen == "?":
            self.rx += (b"Debug level: 0 = off, 1 = status every 5 s, 2 = + S88 frames on change, 3 = + every S88 frame / KEY reset\r\n"
                        b"Commands: 0..3 = set level, i = info, ? = help\r\n")

    def _kennung_zeilen(self, regel):
        """Geraete, die nur ihre Kennung beantworten (KENNUNG_REGELN): Zugzielanzeiger (ZZA_Identity.h), Sicherungsverteiler PRO (SV_Identity.h) und rechter Arduino
        (Right_Arduino_Serial.h). '\\r' oder '\\n' beendet eine Zeile."""
        while True:
            while self.inbuf and chr(self.inbuf[0]) not in regel["anfang"]:
                del self.inbuf[:1]
            zeile = self._zeile(b"\r\n")
            if zeile is None:
                return
            if regel["neustart"]:
                zeile = zeile[max(zeile.rfind(z) for z in regel["anfang"]):]
            kopf, text = zeile[0], zeile[1:]
            zu_lang = len(text) > regel["laenge"]
            if kopf == "#":
                if text == "?":
                    self._info_antwort(ende=regel["ende"])
            elif not zu_lang and text in regel["kennungen"]:
                self._info_antwort(text, regel["ende"])
            elif zu_lang or text not in regel["still"]:
                grund = regel["zu_lang" if zu_lang else "unbekannt"]
                if grund:
                    self._fehler(grund)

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
        body = extra + bytes(status) + (b"" if self.esp_stub else b"\x00\x00")
        antwort = bytes([0x01, op]) + struct.pack("<H", len(body)) + struct.pack("<I", value) + body
        # Der ROM-Bootloader antwortet auf SYNC acht Mal (esptool liest alle acht, sonst 'Serial data stream stopped')
        anzahl = 8 if op == 0x08 else 1
        self.rx += (b"\xc0" + _slip_encode(antwort) + b"\xc0") * anzahl

    def _esp_schreiben(self, start, daten):
        """Bytes des Uploads ins Flash des ESP32 schreiben. False, wenn sie ueber das Flash-Ende hinausgehen."""
        if start + len(daten) > ESP_FLASH_SIZE:
            return False
        self._schreiben(self.esp_flash, start, daten)
        return True

    def _esp_defl_schreiben(self, text):
        """Entpackte Daten an die laufende Flash-Position schreiben. False, wenn sie ueber das Flash-Ende hinausgehen."""
        if not self._esp_schreiben(self.esp_defl_pos, text):
            return False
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
            return  # auch die Bestaetigungen von esptool zu READ_FLASH (Rahmen mit 4 Bytes): die Daten liegen schon im Puffer
        op = f[1]
        size = f[2] | (f[3] << 8)
        chk = struct.unpack("<I", bytes(f[4:8]))[0]
        data = bytes(f[8:8 + size])
        value = 0
        status = (0, 0)  # Erfolg
        extra = b""      # zusaetzliche Antwortbytes vor dem Statusteil (MD5)
        folge = b""      # Datenrahmen nach der Antwort (READ_FLASH)
        if op == 0x08:                                    # SYNC: das ROM sendet einen Wert ungleich 0 (esptool erkennt einen laufenden Stub an 0)
            value = 1
            self.esp_stub = False                         # wieder das ROM
            self.programm = None                          # das erste Schreiben beginnt ein neues Programm
        elif op == 0x0A:                                  # READ_REG: Chip-Erkennung ueber 0x40001000
            addr = struct.unpack("<I", data[:4])[0]
            if addr == ESP_MAGIC_REG:
                value = ESP_MAGIC["esp32s3" if self.kind == "esp32s3" else "esp32"]
        elif op in (0x0D, 0x0B, 0x09, 0x05, 0x06, 0x07, 0x0F):  # CHANGE_BAUDRATE, SPI_ATTACH, SPI_SET_PARAMS (Flash-Groesse), WRITE_REG, MEM_BEGIN/END/DATA (Speichertest von esptool)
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
            elif not self._esp_schreiben(self.esp_offset + seq * self.esp_blocksize, payload):
                status = (1, ESP_FEHLER_SCHREIBEN)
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
        elif op == 0xD2:                                  # READ_FLASH (nur der Stub, wie beim ESP32): Adresse, Laenge, Sektorgroesse, Fenster
            offset, length, sektor, _fenster = struct.unpack("<IIII", data[:16])
            if not self.esp_stub:
                status = (1, ESP_FEHLER_BEFEHL)           # das ROM kennt READ_FLASH nicht
            elif sektor == 0 or offset + length > ESP_FLASH_SIZE:
                status = (1, ESP_FEHLER_AUSGEFUEHRT)
            else:
                inhalt = bytes(self.esp_flash[offset:offset + length])
                # Nach der Antwort: Datenrahmen zu je einem Sektor, dann der MD5 als 16-Byte-Rahmen (esptool wartet auf beides)
                rahmen = [inhalt[i:i + sektor] for i in range(0, len(inhalt), sektor)]
                folge = b"".join(b"\xc0" + _slip_encode(r) + b"\xc0" for r in rahmen)
                folge += b"\xc0" + _slip_encode(hashlib.md5(inhalt).digest()) + b"\xc0"
        elif op == 0x14 and self.kind == "esp32s3":      # GET_SECURITY_INFO (nur S3): Flags, Flash-Crypt, 7 Key-Purposes, Chip-ID 9, API-Version (20 Bytes)
            extra = struct.pack("<IBBBBBBBBII", 0, 0, 0, 0, 0, 0, 0, 0, 0, 9, 0)
        else:
            status = (1, ESP_FEHLER_BEFEHL)               # unbekannter Befehl
        self._esp_senden(op, value, status, extra)
        self.rx += folge
        if op == 0x06 and len(data) >= 4 and struct.unpack("<I", data[:4])[0] == 0:  # MEM_END mit Start: der geladene Stub meldet sich (esptool wartet darauf)
            self.rx += b"\xc0OHAI\xc0"
            self.esp_stub = True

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
            gueltig = self.cfg_gueltig  # v1.03
            crc = "%08x" % zlib.crc32(self.cfg_store) if gueltig else "00000000"  # v1.03: mllDyn.id gibt es nur fuer eine geladene Datei
            self.rx += ("~MLLCFG INFO proto=2 sig=%s cfg=%s valid=%d free=%d\r\n" % (
                self.sig, crc, 1 if gueltig else 0, self._frei())).encode("ascii")
        elif befehl.startswith("BEGIN "):
            self.cfg_rx = None                            # MllRxAbort(): eine laufende Uebertragung endet, auch wenn BEGIN danach scheitert
            groesse, rest = self._strtoul(befehl[6:], 10)
            crc, _ = self._strtoul(rest, 16)
            if groesse < CFG_KOPF:  # v1.03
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
            if len(buf) != rx["size"] or zlib.crc32(buf) != rx["crc"] or not cfg_kopf_ok(buf, self.sig):  # v1.03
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
        """Zeilen an die LichtMaschine: Farbtest ('#'), Studio-Protokoll ('~', wenn die Firmware es kennt) und Befehle an die Eingänge ('@', '?', '!')."""  # v1.02
        while True:  # v1.03
            tilde, ende = self.inbuf.find(b"~"), self.inbuf.find(b"\n")  # v1.03
            # im Farbtest (auch nach '#' in derselben Zeile) liest die Firmware selbst, ohne MllAdminReceive  # v1.03
            admin = not self.farbmodus and tilde >= 0 and (ende < 0 or tilde < ende) and b"#" not in self.inbuf[:tilde]  # v1.03
            if admin and tilde:  # v1.03
                self.vor += self.inbuf[:tilde]  # v1.03
                del self.inbuf[:tilde]  # v1.03
            if (zeile := self._zeile()) is None:  # v1.03
                return  # v1.03
            if admin:  # v1.03
                if self.fws.info:
                    self._admin_zeile(zeile[1:].replace("\r", ""))  # v1.03
                continue  # v1.03
            zeile = self.vor.decode("ascii", errors="replace") + zeile  # v1.03
            self.vor = bytearray()  # v1.03
            zeile = zeile.rstrip("\r").replace("\0", "")  # v1.02: ein Break kommt auch als Nullbyte an
            if self.farbmodus or "#" in zeile:  # v1.02  # v1.03
                self._farb_zeile(zeile.rsplit("#", 1)[-1])  # v1.02
            else:  # v1.02
                self._eingabe_zeile(zeile)  # v1.02

    def _farb_zeile(self, befehl):  # v1.02
        """Eine Zeile im Farbtest (Receive_LED_Color_per_RS232): '?' Startmeldung, 'L' Farbe, 'X' Ende, sonst Fehlermeldung und Ende."""
        if not self.fws.start:
            return                                # Sketch ohne LEDS_PER_CHANNEL (V0): bleibt wie bisher stumm
        self.farbmodus = True
        if befehl.startswith("?"):
            self._sende("startmeldung", self._text(self.fws.start) + "\r\n")
        elif befehl.startswith("X"):
            self.farbmodus = False
        elif befehl.startswith("L"):
            werte, rest = [], befehl[1:]
            while len(werte) < 5:                 # Read_Numbers: Hexzahlen bis zum ersten anderen Zeichen
                wert, neu = self._strtoul(rest, 16)
                if neu == rest.lstrip(" \t"):
                    break
                werte.append(wert)
                rest = neu
            if len(werte) != 5:
                self.rx += ("#Wrong Cnt:'%s':%d\r\n" % (befehl, len(werte))).encode("ascii", errors="replace")
                return
            erste, r, g, b, anzahl = werte
            leds = 0 if self.cfg and not self.cfg_gueltig else sum(int(t) for t in self.leds.split(",") if t.strip().isdigit())  # NUM_LEDS  # v1.03
            for nr in range(erste, min(leds, erste + anzahl)):
                if r or g or b:
                    self.farben[nr] = (r & 0xFF, g & 0xFF, b & 0xFF)
                else:
                    self.farben.pop(nr, None)
        else:
            self.rx += ("#Unknown cmd:'%s'\r\n" % befehl).encode("ascii", errors="replace")
            self.farbmodus = False

    def _eingabe_zeile(self, zeile):  # v1.02
        """Proc_Received_Char: '@' DCC-Befehl, '?' Eingänge abfragen, '!' Version weitergeben, '$' Signal. Nur Zeilen mit der richtigen Länge werden ausgewertet."""
        start = max(zeile.rfind(z) for z in "@$?!")
        if start < 0:
            return
        zeile = zeile[start:]                     # ein neues Anfangszeichen verwirft die angefangene Zeile
        erwartet = {"@": DCC_LAENGE, "?": INPUT_LAENGE, "!": VERSION_LAENGE, "$": STATE_LAENGE}[zeile[0]]
        if len(zeile) > erwartet:
            self.rx += b" Length Error\r\n"
        elif len(zeile) < erwartet:
            return
        elif zeile[0] == "@":
            zahlen = zeile[1:].split()
            if len(zahlen) == 3 and all(z.isdigit() for z in zahlen):
                self.dcc.append(tuple(int(z) for z in zahlen))
                self.melden("DCC: Adresse %d, Richtung %d, Ausgang %d" % self.dcc[-1])
        elif zeile[0] == "?":
            self._eingaenge_senden()
        elif zeile[0] == "!" and "WEITERGABE" in self.fws.befehle:
            self.rx += (zeile + "\r\n").encode("ascii", errors="replace")

    def _admin_zeile(self, text):
        """Eine Zeile hinter dem '~' wie MllAdminReceive (MLLAdminCommunication.h): ein exakter Vergleich je Befehl."""
        lm = self.fw == FF.LM
        if len(text) > (MLL_ZEILE_MAX if lm else MODUL_ZEILE_MAX):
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
        elif text == "MLLRESET" and "MLLRESET" in self.fws.befehle:  # nur Pico ab MLLAdminCommunication.h 1.05
            self.rx += b"~MLLRESET OK\r\n"
            self.reset("SW")
        else:
            self._fehler("cmd")

    def _info_antwort(self, kennung="MLLINFO", ende="\r\n"):
        """Antwort auf ~MLLINFO nach dem Firmwarestand."""
        self._sende("mllinfo", "~%s %s%s" % (kennung, self._text(self.fws.info), ende))  # ende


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
        self._break = False                       # v1.02
        self._nr = 0                              # anschluss_nr des Geräts beim Öffnen  # v1.02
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
        en_low = self._en_low()                   # v1.02
        old, self._dtr = self._dtr, bool(value)
        if self.is_open and self._dev is not None and self._dev.nano and not old and self._dtr:
            self._dev.reset()  # steigende Flanke: Nano-Reset (wie pulse_nano_reset)
        self._esp_reset(en_low)                   # v1.02

    @property
    def rts(self):
        return self._rts

    @rts.setter
    def rts(self, value):
        en_low = self._en_low()                   # v1.02
        self._rts = bool(value)
        self._esp_reset(en_low)                   # v1.02

    def _en_low(self):  # v1.02
        """Auto-Reset-Schaltung des ESP32: RTS an ohne DTR hält den Chip im Reset."""
        return self._rts and not self._dtr

    def _esp_reset(self, vorher):  # v1.02
        """Der ESP32 startet, wenn der Reset losgelassen wird (wie pulse_esp32_reset)."""
        if vorher and not self._en_low() and self.is_open and self._dev is not None and self._dev.reset_on_open:
            self._dev.reset()

    @property
    def break_condition(self):  # v1.02
        return self._break

    @break_condition.setter
    def break_condition(self, value):  # v1.02
        ende, self._break = self._break and not value, bool(value)
        if ende and self.is_open:
            self._pruefe()
            self._dev.brk()

    def send_break(self, duration=0.25):  # v1.02
        self.break_condition = True
        self.break_condition = False

    def _pruefe(self):  # v1.02
        """Wie pyserial: SerialException, wenn der Anschluss zu oder das Gerät inzwischen weg ist."""
        if not self.is_open:
            raise serial.SerialException("Anschluss nicht offen (Fake)")
        if not self._dev.angeschlossen() or self._nr != self._dev.anschluss_nr:
            raise serial.SerialException("ClearCommError failed (PermissionError): das Gerät an %s ist weg (Fake)" % self.port)

    def _haengt(self, dev):  # v1.02
        while dev.schreibt_nicht and self.is_open:
            time.sleep(0.01)

    cts = dsr = ri = cd = False

    def open(self):
        dev = self._bus.devices.get(str(self.port).upper())
        if dev is None or not dev.angeschlossen():  # v1.02
            raise serial.SerialException("could not open port %s: kein Geraet angeschlossen (Fake)" % self.port)
        andere = dev.offen_von                    # v1.02
        if dev.belegt or (andere is not None and andere is not self and andere.is_open and andere._nr == dev.anschluss_nr):  # v1.02
            raise serial.SerialException("could not open port %r: PermissionError(13, 'Zugriff verweigert') (Fake)" % self.port)  # v1.02
        if dev.bootsel:
            raise serial.SerialException("could not open port %s: der Pico ist im Bootmodus (RPI-RP2), kein serieller Anschluss (Fake)" % self.port)
        self._dev = dev
        self.is_open = True
        dev.offen_von, self._nr = self, dev.anschluss_nr  # v1.02
        dev.takt()
        dev.rx.clear()  # was das Geraet bei geschlossenem Anschluss gesendet hat, ist verloren
        if dev.reset_on_open and (self._dtr or self._rts):
            dev.reset()  # ESP32: DTR oder RTS an beim Oeffnen startet das Geraet neu
        elif dev.nano and self._dtr:
            dev.reset()

    def close(self):
        if self.is_open and self._dev is not None and self.baudrate == 1200:
            self._dev.beruehrt_1200()  # arduino-pico: Schliessen nach dem Oeffnen mit 1200 Baud setzt den Pico in den Bootmodus
        if self._dev is not None and self._dev.offen_von is self:  # v1.02
            self._dev.offen_von = None            # v1.02
        self.is_open = False
        self._dev = None

    def write(self, data):
        self._pruefe()                            # v1.02
        dev = self._dev                           # v1.02
        if dev.schreibt_nicht:                    # v1.02
            if self.write_timeout is not None:    # v1.02
                time.sleep(self.write_timeout)    # v1.02
                raise serial.SerialTimeoutException("Write timeout")  # v1.02
            self._haengt(dev)                     # v1.02
            self._pruefe()                        # v1.02
        self._dev.receive(bytes(data), self.baudrate)
        return len(data)

    def read(self, size=1):
        self._pruefe()                            # v1.02
        return self._dev.nimm(size)

    def readline(self):
        if self._dev is None:
            return b""
        self._pruefe()                            # v1.02
        return self._dev.nimm(self._dev.rx.find(b"\n") + 1)  # ohne Zeilenende leer, wie nach einer abgelaufenen Zeitgrenze (der Aufrufer wiederholt)

    @property
    def in_waiting(self):
        if self._dev is None:
            return 0
        self._pruefe()                            # v1.02
        return len(self._dev.rx)

    def reset_input_buffer(self):
        if self._dev is not None:
            self._pruefe()                        # v1.02
            self._dev.rx.clear()

    def reset_output_buffer(self):
        pass

    def flush(self):
        if self._dev is not None:                 # v1.02
            self._haengt(self._dev)               # v1.02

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
                            self.conn.sendall(self.dev.nimm())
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

    def add(self, port, kind, **kwargs):
        """kwargs: wie bei FakeDevice (ver, sig, fw, stand, stoerungen, mllinfo, startmeldung, bootmeldung, leds, commversion, eingaenge)."""  # v1.02
        dev = FakeDevice(kind, **kwargs)
        self.devices[str(port).upper()] = dev
        return dev

    def anschluesse(self):  # v1.02
        """Namen der Anschlüsse, die es gerade gibt (für eine gefälschte Portliste)."""
        return [name for name, dev in self.devices.items() if dev.angeschlossen()]

    def make_port(self, *args, **kwargs):
        """Ersatz fuer serial.Serial(...): gleiche Argumente wie pyserial."""
        return FakePort(self, *args, **kwargs)
