# Datei-Version: 1.03 (2026-12-31) - fake_firmware.py
# ----------------------------------------------------------------------------------------------
# Name:           fake_firmware.py
# Path:           fake_firmware.py
# Version:        1.03
# Last Update:    2026-12-31
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.03  2026-12-31  Issue 535, 6.7: rechter Arduino DCC 1.63. Zeilen mit '# v1.03'
#   1.02  2026-12-30  LichtMaschine auf Nano und Uno (V2): gibt die Version des rechten Arduino weiter ('WEITERGABE'), auch nach einem Upload mit --learn
#   1.01  2026-12-28  Kennung id= in ~MLLINFO der LichtMaschine Pro (Issue 288)
#   1.00  2026-12-28  Neu: Katalog der Firmware für die Fake-Geräte: alle Geräte aus csv/Lichtmaschinen_prop.json mit ihren Firmwareständen (V0 bis V2), USB-Kennungen, benannte Störungen und das Lesen der Meldungen aus einem hochgeladenen Programm oder einer Konfiguration
# ----------------------------------------------------------------------------------------------
"""Testwerkzeug: was die Firmware der von webMLL unterstützten Geräte meldet.

Die Texte stammen aus den Quellen der Firmware (Stand 26.12.2026), sie sind nicht an echten Geräten mitgeschnitten. Quellen je Firmware stehen in fakedevice.md.
Ohne WLAN und OTA."""
import dataclasses
import re

import headless.headless_dyn_config as DC

# Firmwarestände (--bootmessage) nach der Form von Bootmeldung und ~MLLINFO: V0 keine Antwort, V1 mit type=, platform= und ver=, V2 zusätzlich mit der Hardware (hw=, beim Nano
# AM328(...) in der Startmeldung). Jede Firmware hat alle drei.
STAENDE = ("V0", "V1", "V2")
STANDARD = "V2"

# Bootloader je ATmega-Board: Board -> {Bootloader: Art}. Kennung und Baudrate stehen bei der Art (fake_geraete.KINDS); jede Firmware eines ATmega bekommt daraus --bootloader und hw=
AVR_BOARDS = {
    "nano": {"old": "nano_old", "new": "nano_new", "full": "nano_full"},
    "uno": {"full": "uno"},                                                   # Optiboot mit 512 Byte: AM328(DE)
}
BOOTLOADER = ("old", "new", "full")
NANO = tuple(AVR_BOARDS["nano"].values())
AVR = NANO + tuple(AVR_BOARDS["uno"].values())
ESP = ("esp32", "esp32s3", "esp32_no_cfg")
# RECHTS_STANDARD = "!DCCA1.62"    # v1.03 (entfallen)
RECHTS_STANDARD = "!DCCA1.63"    # Versionsmeldung des rechten Arduino ohne Angabe: DCC 1.63, Taste loslassen 'Automatisch'  # v1.03
GERAETE_ID = "240AC4000001"      # MAC-Adresse in ~MLLINFO (id=, ab MLLAdminCommunication.h 1.09)  # v1.01
LIB_VERSION = "3.6.0"             # MobaLedLib-Version in der Startmeldung
DATUM = "16.12.26 10:00"          # Zeitpunkt der Erzeugung in der Startmeldung (M06_Write_Header: TT.MM.JJ hh:mm)


@dataclasses.dataclass(frozen=True)
class Stand:
    """Ein Firmwarestand. Platzhalter der Texte: {ver} {typ} {chip} {chip_hw} {leds} {lib} {datum} (siehe FakeDevice.texte)."""
    ver: str                      # gemeldete Version (--ver überschreibt sie)
    info: str = ""                # Antwort auf ~MLLINFO ohne die Kennung '~MLLINFO '; leer: die Firmware kennt das Studio-Protokoll nicht
    start: str = ""               # Antwort auf '#?'; leer: keine
    boot: str = ""                # Bootmeldung samt Zeilenenden; leer: das Gerät startet still
    debug: str = ""               # Bootmeldung nur im Debug-Modus (Pico-Module: Taster beim Einschalten gedrückt, S88 Gateway: Debug-Level ab 1)
    befehle: tuple = ()           # Zusätze: 'MLLRESET' (Pico), 'S88' (Befehle 0..3, i, ?), 'WEITERGABE' ('!'-Zeilen des rechten Arduino gehen an den PC)  # v1.02


@dataclasses.dataclass(frozen=True)
class Firmware:
    """Firmware eines Geräts. protokoll: 'lm' (LichtMaschine), 'modul' (Pico-Module), 's88', 'zza', 'svp', 'isp' (Programmiergerät, STK500) oder 'sender' (rechter Arduino: sendet die Startmeldung, antwortet ab V1 auf '#?' und '~MLLINFO')."""
    typ: str
    name: str
    arten: tuple
    protokoll: str
    staende: dict


LM = "LICHTMASCHINE"
_LM_BOOT = "LEDs_AutoProg Ver 3: %s %s {datum}\r\n"
_LM_START = "#?LEDs_AutoProg Ver 3: %s %s {datum},{leds}"


def _lm(typ, ver):
    return {"boot": _LM_BOOT % (typ, ver), "start": _LM_START % (typ, ver)}


def _modul(typ, boot, ohne, alt, neu):
    """Pico-Modul der Plattform MLL512V1. ohne, alt, neu: Version bei V0 (ohne ~MLLINFO), V1 und V2.
    Ohne gedrückten Debug-Taster startet das Modul still, boot gilt nur mit bootmeldung='debug'."""
    debug = boot + " V{ver}\r\ndebug mode: All logs enabled\r\n"
    staende = {"V0": Stand(ohne, debug=debug)}
    staende["V1"] = Stand(alt, "type=%s platform=MLL512V1 ver={ver}" % typ, debug=debug)
    staende["V2"] = Stand(neu, "type=%s platform=MLL512V1 hw={chip_hw} ver={ver}" % typ, debug=debug)
    return Firmware(typ, boot, ("pico",), "modul", staende)


_RECHTS = "type=%s platform=Classic ver={ver}"  # Right_Arduino_Serial.h (ab 1.62 gemeinsame Datei aller drei Sketche): Antwort auf '#?' und '~MLLINFO'


def _sender(typ, name, ver, name_boot, version="", danach=""):
    """Rechter Nano. V0 nennt nur den Namen (alte Firmware, keine Antwort). V1: Startmeldung mit Version und die Antwort auf '#?' und '~MLLINFO' (Right_Arduino_Serial.h).
    V2 ist angenommen: die Kennung des Bootloaders hinter der Version und hw= in der Antwort; die heutige Firmware sendet sie nicht."""
    return Firmware(typ, name, NANO, "sender", {
        "V0": Stand("", boot=name_boot + "\n" + danach),
        "V1": Stand(ver, info=_RECHTS % typ, boot=name_boot + version + "\n" + danach),
        "V2": Stand(ver, info=_RECHTS % typ + " hw={chip_hw}", boot=name_boot + version + " {chip_hw}\n" + danach)})


_SVP_BOOT = "Nullwerte nicht kalibriert\r\n5V Netzteil angeschlossen\r\n"
_ISP_BOOT = ("ArduinoISP Tiny_UniProg by Hardi%s\tDec 16 2026 10:00:00\r\n!!! Reduced SPI Clock !!!\n\r\n"
             "Serial feedback 9600 Baud from ATTiny (PIN 13) => Set S.Debug2 jumper =3 on TiniUniProg\r\nSelftest O.K.\r\n")


KATALOG = (
    # LichtMaschine auf Nano und Uno (LEDs_AutoProg.ino): kein Studio-Protokoll, nur '#?'
    Firmware(LM, "LichtMaschine Classic", AVR, "lm", {
        "V0": Stand("3.1.0", boot="LEDs_AutoProg Ver 1: Ver_{ver} {datum}\r\n"),          # Sketch ohne LEDS_PER_CHANNEL: '#?' bleibt ohne Antwort
        "V1": Stand(LIB_VERSION, **_lm("AM328", "{ver}")),
        "V2": Stand(LIB_VERSION, befehle=("WEITERGABE",), **_lm("{chip_hw}", "{ver}")),     # v1.02 # mit High-Fuse und Bootloader: AM328(DE), AM328(DA:O), AM328(DA:N)
    }),
    # LichtMaschine Pro (MLLAdminCommunication.h)
    Firmware(LM, "LichtMaschine Pro", ESP, "lm", {
        "V0": Stand("", **_lm("{chip}", "{lib}")),
        "V1": Stand("6.36", "type=LICHTMASCHINE platform={chip} ver={ver}", **_lm("{chip}", "{lib}")),
        "V2": Stand("6.78", "type=LICHTMASCHINE platform=PRO hw={chip_hw} ver={ver} id=" + GERAETE_ID, **_lm("{chip}", "{lib}")),
    }),
    # LichtMaschine Pico Zero und MoLLi
    Firmware(LM, "LichtMaschine Pico", ("pico",), "lm", {
        "V0": Stand("", **_lm("PICO", "{lib}")),
        "V1": Stand("6.36", "type=LICHTMASCHINE platform=PICO ver={ver}", **_lm("PICO", "{lib}")),
        "V2": Stand("6.78", "type=LICHTMASCHINE platform=PICO hw={chip_hw} ver={ver}", befehle=("MLLRESET",), **_lm("PICO", "{lib}")),
    }),
    # Sound- und Servo-Module mit Pico (Plattform MLL512V1)
    _modul("PICOSERVO", "MobaLedLib Pico 6x-Servo ATTiny", "1.0", "1.1", "1.3"),
    _modul("PICOSOUND", "MobaLedLib Pico 6x Sound ATTiny", "1.0", "1.1", "1.2"),
    _modul("PICO2X3", "MobaLedLib Pico 3x-Sound 3x-Servo ATTiny", "1.0", "1.1", "1.3"),
    _modul("PICOSOUNDPRO", "MobaLedLib Pico 6x Sound Pro", "0.5", "0.5", "0.5"),
    _modul("PICO2X3PRO", "MobaLedLib Pico 3x-Sound Pro 3x-Servo", "0.5", "0.5", "0.5"),
    _modul("PICOCHARLIEPLEXING", "MobaLedLib Pico 48x Charlieplexing", "0.5", "0.5", "0.5"),
    Firmware("S88GATEWAY", "S88 Gateway", ("pico",), "s88", {
        "V0": Stand("0.1"),
        "V1": Stand("0.1", "type=S88GATEWAY ver={ver} platform=MLLS88GWV1"),
        "V2": Stand("0.6", "type=S88GATEWAY hw={chip_hw} ver={ver} platform=MLLS88GWV1", debug="\r\n=== S88Gateway V{ver} (type S88GATEWAY) ===\r\n", befehle=("S88",)),
    }),
    Firmware("ZUGZIELANZEIGER", "Zugzielanzeiger", ("esp32",), "zza", {
        "V0": Stand("1.03"),
        "V1": Stand("1.03", "type=ZUGZIELANZEIGER platform=ZZA ver={ver}"),
        "V2": Stand("1.03", "type=ZUGZIELANZEIGER platform=ZZA hw={chip_hw} ver={ver}"),        # angenommen: die heutige Firmware sendet hw= nicht
    }),
    Firmware("SICHERUNGSVERTEILER", "Sicherungsverteiler PRO", NANO, "svp", {
        "V0": Stand("1.00", boot=_SVP_BOOT),
        "V1": Stand("1.00", "type=SICHERUNGSVERTEILER platform=SVP ver={ver}", boot=_SVP_BOOT),
        "V2": Stand("1.01", "type=SICHERUNGSVERTEILER platform=SVP ver={ver} hw={chip_hw}", boot=_SVP_BOOT),
    }),
    # Rechter Nano der Hauptplatine: meldet sich beim Start und sendet dann Schaltbefehle (nicht nachgebildet); ab V1 antwortet er auf '#?' und '~MLLINFO'
    # _sender("DCC_INTERFACE", "DCC Interface", "1.62", "\nDCC_Rail_Decoder", " Serial Version {ver}"),  # v1.03 (entfallen)
    _sender("DCC_INTERFACE", "DCC Interface", "1.63", "\nDCC_Rail_Decoder", " Serial Version {ver}"),  # v1.03
    _sender("SX_INTERFACE", "Selectrix Interface", "1.60", "\nSelectrix_Interface", " {ver}"),
    _sender("LNET_INTERFACE", "LocoNet Interface", "1.30", "\nLNet_Decoder", " Serial Version {ver}", "Init Done\n"),
    # Programmiergerät für den ATtiny85 auf dem Uno (02.Tiny_UniProg.ino): spricht nur STK500 mit 19200 Baud, kennt weder '#?' noch ~MLLINFO
    Firmware("TINYUNIPROG", "Tiny-UniProg", tuple(AVR_BOARDS["uno"].values()), "isp", {
        "V0": Stand("", boot=_ISP_BOOT % ""),
        "V1": Stand("1.3", boot=_ISP_BOOT % "   V.{ver}"),
        "V2": Stand("1.3", boot=_ISP_BOOT % "   V.{ver} {chip_hw}"),                         # angenommen wie beim rechten Nano: die heutige Firmware sendet die Kennung nicht
    }),
)


# Befehlsfolge von boot_lock_fuse_bits_get() (avr/boot.h): sts SPMCSR, rN; lpm rM, Z. Nur eine LichtMaschine, die ihr High-Fuse liest, setzt AM328(...) in die Startmeldung (Print_Start_Msg)
_LIEST_FUSE = re.compile(rb"[\x00-\xf0][\x92\x93]\x57\x00.[\x90\x91]", re.DOTALL)
_LM_MELDUNG = re.compile(rb"LEDs_AutoProg(?: Ver \d+: |: no configuration)[\x20-\x7e]*(?=\0)")   # ': no configuration': Programm mit schnellem Update (MLLDynConfig.h), der Text gilt ohne Konfiguration
_LM_LEDS = re.compile(rb"(?<![\x20-\x7e]),\d[\d,]*(?=\0)")
_INFO = re.compile(rb"~MLLINFO (type=[\x20-\x7e]+)")
_VERSION = re.compile(rb"(?<![\x20-\x7e])\d+\.\d+[\w.]*(?=\0)")
_SIGNATUR = re.compile(rb"(?<![\x20-\x7e])(?!0123456789abcdef)[0-9a-f]{16}(?=\0)")               # MLL_FIRMWARE_SIG; ausgenommen ist die Zifferntabelle der C-Bibliothek
_SCHNELL = b"~MLLCFG INFO proto="
_CFG_TEXTE = re.compile(rb"(,[\d,]+)\0([^\0-\x1f]+)\0\Z")


@dataclasses.dataclass(frozen=True)
class Programm:
    """Was ein hochgeladenes Programm meldet. sig: Signatur für ~MLLCFG INFO, leer ohne schnelles Update."""
    firmware: Firmware
    stand: Stand
    sig: str = ""


def _vorlage(roh):
    """Text aus dem Flash als Vorlage: Klammern gelten nicht als Platzhalter."""
    return roh.decode("utf-8", errors="replace").replace("{", "{{").replace("}", "}}")


def _naechster(muster, programm, stellen):
    """Der Treffer, der einer der Stellen am nächsten liegt: in einem Programm von 1 MB passen kurze Muster auch zufällig, zusammengehörige Texte liegen aber beieinander. b"" ohne Treffer."""
    treffer = min(muster.finditer(programm), key=lambda t: min(abs(t.start() - s) for s in stellen), default=None)
    return treffer[0] if treffer else b""


def _lm_stand(text, leds):
    """Boot- und Startmeldung der LichtMaschine. Ohne leds (LEDS_PER_CHANNEL) bleibt '#?' ohne Antwort."""
    return {"boot": text + "\r\n", "start": "#?" + text + leds if leds else ""}


def _lm_programm(programm, art):
    """Programm einer LichtMaschine oder None."""
    stellen = [t.start() for t in _LM_MELDUNG.finditer(programm)]
    if not stellen:
        return None
    text = _vorlage(_LM_MELDUNG.search(programm)[0])
    if art in AVR and _LIEST_FUSE.search(programm):
        text = re.sub(r"^((?:\S+ ){3})AM328(?= )", r"\1{chip_hw}", text)
    info, sig = _INFO.search(programm), _SIGNATUR.search(programm)
    schnell = _SCHNELL in programm and sig
    leds = b",0" if schnell else _naechster(_LM_LEDS, programm, stellen)                            # mllLedsPerChannelTxt ohne Konfiguration
    info_text = _vorlage(info[1].replace(b"id=%s", b"id=" + GERAETE_ID.encode()).replace(b"%s", _naechster(_VERSION, programm, [info.start()]) or b"unknown")) if info else ""
    weiter = ("WEITERGABE",) if art in AVR and re.search(rb"\{chip_hw\}", text.encode()) else ()  # v1.02: AM328(...) und Weitergabe gibt es beide seit den neuen Ständen
    return Programm(finde(LM, art), Stand("", info=info_text, befehle=weiter, **_lm_stand(text, _vorlage(leds))), sig[0].decode("ascii") if schnell else "")


def _rechtes_programm(programm, art):
    """Programm des rechten Arduino oder None."""
    for firmware in KATALOG:
        if firmware.protokoll != "sender" or art not in firmware.arten:
            continue
        # der Name und, was die Firmware danach noch meldet ('Init Done'): die ganzen Texte des Programms, in denen diese Worte vorkommen
        teile = [re.search(rb"[\x20-\x7e\n]*" + re.escape(zeile.encode("ascii")) + rb"[\x20-\x7e\n]*(?=\0)", programm) for zeile in firmware.staende["V0"].boot.split("\n") if zeile]
        if teile[0]:
            info = _INFO.search(programm)
            return Programm(firmware, Stand("", info=_vorlage(info[1]) if info else "", boot="".join(_vorlage(t[0]) for t in teile if t)))
    return None


def aus_programm(programm, art):
    """Programm (Firmware, Stand, Signatur) aus dem hochgeladenen Flash-Inhalt: die Meldungen stehen dort als Texte. None, wenn keine LichtMaschine und kein rechter Arduino zu erkennen ist."""
    programm = bytes(programm).rstrip(b"\xff")
    return _lm_programm(programm, art) or _rechtes_programm(programm, art)


def aus_konfiguration(datei):
    """Boot- und Startmeldung aus der Konfigurationsdatei des schnellen Updates (mllcfg.bin): {'boot', 'start'}. In jedem Format von MLLDynConfig.h stehen LEDS_PER_CHANNEL und START_MSG
    am Ende. None, wenn die Texte fehlen."""
    texte = _CFG_TEXTE.search(datei) if datei.startswith(DC.BLOB_MAGIC) else None
    return _lm_stand(_vorlage(texte[2]), _vorlage(texte[1])) if texte else None


# Kurznamen für fake_start.py --device: (Art, Typ der Firmware)
GERAETE = {
    "lm_nano": ("nano_new", LM), "lm_uno": ("uno", LM), "lm_esp32": ("esp32", LM), "lm_pico": ("pico", LM),
    "picoservo": ("pico", "PICOSERVO"), "picosound": ("pico", "PICOSOUND"), "pico2x3": ("pico", "PICO2X3"),
    "picosoundpro": ("pico", "PICOSOUNDPRO"), "pico2x3pro": ("pico", "PICO2X3PRO"), "picocharlieplexing": ("pico", "PICOCHARLIEPLEXING"),
    "s88gateway": ("pico", "S88GATEWAY"), "zza": ("esp32", "ZUGZIELANZEIGER"), "svp": ("nano_new", "SICHERUNGSVERTEILER"),
    "dcc": ("nano_new", "DCC_INTERFACE"), "selectrix": ("nano_new", "SX_INTERFACE"), "loconet": ("nano_new", "LNET_INTERFACE"),
    "tinyuniprog": ("uno", "TINYUNIPROG"),
}


# --variant: Chip der LichtMaschine Pro
CHIPS = {"lm_esp32": {"esp32": "esp32", "s3": "esp32s3"}}


def bootloader(geraet):
    """Bootloader des Geräts nach seinem Board: {Bootloader: Art}; leer, wenn es keinen ATmega hat."""
    return next((arten for arten in AVR_BOARDS.values() if GERAETE[geraet][0] in arten.values()), {})


def alle():
    """Alle Geräte mit jeder wählbaren Hardware: {'lm_nano:old': (Art, Typ), 'svp:full': ..., 'lm_esp32:s3': ..., 'picosound': (Art, Typ)}."""
    ergebnis = {}
    for name, (art, typ) in GERAETE.items():
        arten = bootloader(name) or CHIPS.get(name, {})
        ergebnis.update({"%s:%s" % (name, hw): (a, typ) for hw, a in arten.items()} if len(arten) > 1 else {name: (art, typ)})
    return ergebnis


def hardware(geraet, boot=None, chip=None):
    """Art des Geräts nach --bootloader oder --variant (Chip); None, wenn nichts davon angegeben ist. ValueError, wenn das Gerät die Angabe nicht kennt."""
    for argument, wert, arten in (("--bootloader", boot, bootloader(geraet)), ("--variant", chip, CHIPS.get(geraet, {}))):
        if wert and wert not in arten:
            raise ValueError("%s %s gibt es bei %s nicht (%s)" % (argument, wert, geraet, "vorhanden: " + ", ".join(arten) if arten else "kein " + argument))
        if wert:
            return arten[wert]
    return None


def finde(typ, art):
    """Firmware typ für die Art art. Ein unbekannter Typ ist nur beim Pico erlaubt (freier Name, meldet type=<typ> platform=PICO); sonst ValueError."""
    passend = [f for f in KATALOG if f.typ == typ]
    for f in passend:
        if art in f.arten:
            return f
    if not passend and art == "pico":
        typ_text = typ.replace("{", "{{").replace("}", "}}")
        return Firmware(typ, typ, ("pico",), "modul", {"V0": Stand("6.36"), "V1": Stand("6.36", "type=%s platform=PICO ver={ver}" % typ_text), "V2": Stand("6.36", "type=%s platform=PICO hw={chip_hw} ver={ver}" % typ_text)})
    if not passend:
        raise ValueError("Firmwaretyp %s ist nicht bekannt; ein freier Name geht nur beim Pico" % typ)
    raise ValueError("Firmwaretyp %s gibt es nur für: %s" % (typ, ", ".join(a for f in passend for a in f.arten)))


# ------------------------------------------------------------------------------------------ USB-Kennung
# Übliche USB-Kennung je Art. Andere Bauformen: --usbid
USB_JE_ART = {"nano_old": "1A86:7523", "nano_new": "1A86:7523", "nano_full": "1A86:7523", "uno": "2341:0043", "esp32": "10C4:EA60", "esp32_no_cfg": "10C4:EA60",
              "esp32s3": "1A86:55D3", "pico": "2E8A:000A"}
# Texte, die pyserial dazu liefert: Kennung -> ((Windows: Beschreibung, Hersteller, Produkt), (Linux: ebenso)). VID und PID stehen im Chip und sind auf beiden Systemen gleich,
# nur die Texte unterscheiden sich. Am Gerät nachgesehen: Pico unter Windows; die übrigen sind die bekannten Texte der Treiber.
USB_TEXTE = {
    "1A86:7523": (("USB-SERIAL CH340", "wch.cn", ""), ("USB Serial", "", "USB Serial")),
    "1A86:55D3": (("USB-Enhanced-SERIAL CH343", "wch.cn", ""), ("USB Single Serial", "", "USB Single Serial")),
    "1A86:55D4": (("USB-Enhanced-SERIAL CH9102", "wch.cn", ""), ("USB Single Serial", "", "USB Single Serial")),
    "0403:6001": (("USB Serial Port", "FTDI", ""), ("FT232R USB UART", "FTDI", "FT232R USB UART")),
    "2341:0043": (("Arduino Uno", "Arduino LLC (www.arduino.cc)", ""), ("ttyACM0", "Arduino (www.arduino.cc)", "")),
    "10C4:EA60": (("Silicon Labs CP210x USB to UART Bridge", "Silicon Labs", ""), ("CP2102 USB to UART Bridge Controller", "Silicon Labs", "CP2102 USB to UART Bridge Controller")),
    "303A:1001": (("Serielles USB-Gerät", "Microsoft", ""), ("USB JTAG/serial debug unit", "Espressif", "USB JTAG/serial debug unit")),
    "2E8A:000A": (("Serielles USB-Gerät", "Microsoft", ""), ("Pico - Board CDC", "Raspberry Pi", "Pico")),
}
USB_UNBEKANNT = (("Serielles USB-Gerät", "Microsoft", ""), ("ttyACM0", "", ""))


def usb_daten(art, usbid=None, linux=False):
    """USB-Daten des Fake für com0com_test_usb.json. usbid: 'VID:PID' statt der üblichen Kennung der Art, 'none' = keine. linux: Texte wie unter Linux. None: das Gerät hat keine Kennung."""
    kennung = (usbid or USB_JE_ART.get(art, "none")).strip().upper()
    if kennung == "NONE":
        return None
    if not re.fullmatch(r"[0-9A-F]{4}:[0-9A-F]{4}", kennung):
        raise ValueError("--usbid braucht VID:PID mit je vier Hexziffern, zum Beispiel 1A86:7523, oder none")
    beschreibung, hersteller, produkt = USB_TEXTE.get(kennung, USB_UNBEKANNT)[1 if linux else 0]
    return {"usbid": kennung, "description": beschreibung, "manufacturer": hersteller, "product": produkt}


# ------------------------------------------------------------------------------------------ Störungen
def _zeile(text):
    """Eigener Text statt der richtigen Meldung, mit deren Zeilenende (der rechte Arduino sendet nur '\\n')."""
    return lambda roh: text.encode("utf-8") + (roh[len(roh.rstrip(b"\r\n")):] or b"\r\n")


def _ersetze(muster, neu):
    """Muster in der richtigen Antwort ersetzen (die Antwort bleibt sonst, wie die Firmware sie sendet)."""
    return lambda roh: re.sub(muster, neu, roh.decode("utf-8")).encode("utf-8")


def _nichts(roh):
    return b""


def _abgeschnitten(roh):
    return roh[:max(1, len(roh) * 2 // 3)]        # ohne Zeilenende: der Rest ging verloren


def _muell(roh):
    return b"\xff\x00\x81\xfe" + roh


def _anderer_chip(roh):
    tausch = {"ESP32S3": "ESP32", "ESP32": "ESP32S3", "RP2040": "ESP32", "PICO": "ESP32"}
    text = roh.decode("utf-8")
    feld = "hw" if " hw=" in text else "platform"
    return re.sub(r"(\b%s=)(\w+)" % feld, lambda m: m.group(1) + tausch.get(m.group(2), "ESP32"), text).encode("utf-8")


def _andere_platine(roh):
    return re.sub(rb"(Ver \d+: )(\S+)", lambda m: m.group(1) + (b"ESP32" if m.group(2).startswith((b"AM328", b"PICO")) else b"AM328"), roh)


def _kennung_falsch(roh):
    return re.sub(rb"AM328\((DE|DA:O|DA:N)\)", lambda m: b"AM328(DA:N)" if m.group(1) == b"DA:O" else b"AM328(DA:O)", roh)


# Name -> (Beschreibung, {Meldung: Umbau der richtigen Antwort}); Meldung: 'mllinfo', 'startmeldung' (Antwort auf '#?') oder 'bootmeldung'
STOERUNGEN = {
    "silent": ("gar keine Meldung und keine Antwort", dict(mllinfo=_nichts, startmeldung=_nichts, bootmeldung=_nichts)),
    "no_boot_message": ("startet still", dict(bootmeldung=_nichts)),
    "wrong_boot_message": ("meldet sich beim Start als fremdes Programm", dict(bootmeldung=_zeile("Testprogramm 1.0 bereit"))),
    "no_start_message": ("'#?' bleibt ohne Antwort", dict(startmeldung=_nichts)),
    "wrong_start_message": ("fremder Text auf '#?'", dict(startmeldung=_zeile("#?Testprogramm Ver 1: 1.0"))),
    "start_message_no_leds": ("die LEDs je Kanal fehlen", dict(startmeldung=_ersetze(r",[\d,]+", ""))),
    "start_message_no_version": ("nur 'LEDs_AutoProg Ver 3:'", dict(startmeldung=_ersetze(r"(Ver \d+:)[^\r\n]*", r"\1"))),
    "start_message_truncated": ("die Zeile bricht ab, ohne Zeilenende", dict(startmeldung=_abgeschnitten)),
    "start_message_other_board": ("Nano und Pico melden ESP32, der ESP32 meldet AM328", dict(startmeldung=_andere_platine)),
    "no_mllinfo": ("~MLLINFO bleibt ohne Antwort", dict(mllinfo=_nichts)),
    "mllinfo_error": ("~MLLINFO ergibt '~MLLERR cmd'", dict(mllinfo=_zeile("~MLLERR cmd"))),
    "mllinfo_empty": ("nur '~MLLINFO ' ohne Angaben", dict(mllinfo=_ersetze(r"^(~\w+ )[^\r\n]*", r"\1"))),
    "mllinfo_no_type": ("type= fehlt", dict(mllinfo=_ersetze(r" type=\S*", ""))),
    "mllinfo_empty_type": ("type= ohne Wert", dict(mllinfo=_ersetze(r"\btype=\S*", "type="))),
    "mllinfo_unknown_type": ("type=UNBEKANNT", dict(mllinfo=_ersetze(r"\btype=\S*", "type=UNBEKANNT"))),
    "mllinfo_no_platform": ("platform= fehlt", dict(mllinfo=_ersetze(r" platform=\S*", ""))),
    "mllinfo_unknown_platform": ("platform=XYZ", dict(mllinfo=_ersetze(r"\bplatform=\S*", "platform=XYZ"))),
    "mllinfo_unknown_chip": ("hw=XYZ", dict(mllinfo=_ersetze(r"\bhw=\S*", "hw=XYZ"))),
    "mllinfo_other_chip": ("meldet einen anderen Chip (hw=, sonst platform=)", dict(mllinfo=_anderer_chip)),
    "mllinfo_no_version": ("ver= fehlt", dict(mllinfo=_ersetze(r" ver=\S*", ""))),
    "mllinfo_truncated": ("die Zeile bricht ab, ohne Zeilenende", dict(mllinfo=_abgeschnitten)),
    "mllinfo_garbage": ("ungültige Zeichen vor der Antwort", dict(mllinfo=_muell)),
    "mllinfo_late": ("die Antwort kommt erst nach 3 s", dict(mllinfo=None)),
    "boot_id_unknown": ("AM328(DA) ohne O oder N (Stand V2, 2048 Byte)", dict.fromkeys(("mllinfo", "startmeldung", "bootmeldung"), _ersetze(r"AM328\(DA:[ON]\)", "AM328(DA)"))),
    "boot_id_wrong": ("meldet den falschen Bootloader (Stand V2)", dict.fromkeys(("mllinfo", "startmeldung", "bootmeldung"), _kennung_falsch)),
}
VERZOEGERUNG = {"mllinfo_late": ("mllinfo", 3.0)}  # Störung -> (Meldung, Sekunden)


def umbauten(stoerungen=(), mllinfo=None, startmeldung=None, bootmeldung=None):
    """({Meldung: [Funktionen]}, {Meldung: Sekunden}) aus den Störungen und den eigenen Texten. Eigener Text: 'none' = nichts senden, 'debug' (nur bootmeldung) = keine Änderung, das Gerät nimmt den Text des Debug-Modus, sonst wird er als ganze Zeile gesendet."""
    umbau, spaet = {"mllinfo": [], "startmeldung": [], "bootmeldung": []}, {}
    for name in stoerungen:
        if name not in STOERUNGEN:
            raise ValueError("unbekannte Störung: %s" % name)
        for meldung, func in STOERUNGEN[name][1].items():
            if func is not None:
                umbau[meldung].append(func)
        if name in VERZOEGERUNG:
            meldung, sekunden = VERZOEGERUNG[name]
            spaet[meldung] = sekunden
    for meldung, text in (("mllinfo", mllinfo), ("startmeldung", startmeldung), ("bootmeldung", None if bootmeldung == "debug" else bootmeldung)):
        if text is not None:
            umbau[meldung].append(_nichts if text == "none" else _zeile(text))
    return umbau, spaet
