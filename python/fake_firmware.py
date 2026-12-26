# Datei-Version: 1.00 (2026-12-26) - fake_firmware.py
# ----------------------------------------------------------------------------------------------
# Name:           fake_firmware.py
# Path:           fake_firmware.py
# Version:        1.00
# Last Update:    2026-12-26
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-26  Neu: Katalog der Firmware für die Fake-Geräte (fake_geraete.py): alle Geräte aus csv/Lichtmaschinen_prop.json mit ihren Firmwareständen (ohne, alt, bisher, neu),
#                     Bootmeldung, Startmeldung ('#?') und ~MLLINFO; dazu benannte Störungen (keine oder falsche Antworten).
# ----------------------------------------------------------------------------------------------
"""Testwerkzeug (kein Teil eines PR): was die Firmware der von webMLL unterstützten Geräte meldet.

Die Texte stammen aus den Quellen der Firmware (Stand 26.12.2026), sie sind nicht an echten Geräten mitgeschnitten. Quellen je Firmware stehen in fakedevice.md.
Ohne WLAN und OTA."""
import dataclasses
import re

# Firmwarestände, von der ältesten zur neuesten Form. Nicht jede Firmware hat jeden Stand.
STAENDE = ("ohne", "alt", "bisher", "neu")

NANO = ("nano_old", "nano_new", "nano_full")
AVR = NANO + ("uno",)
ESP = ("esp32", "esp32s3", "esp32_ohne_cfg")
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
    befehle: tuple = ()           # Zusätze: 'MLLRESET' (Pico), 'S88' (Befehle 0..3, i, ?), '#?' (Sicherungsverteiler: '#?' antwortet wie ~MLLINFO)


@dataclasses.dataclass(frozen=True)
class Firmware:
    """Firmware eines Geräts. protokoll: 'lm' (LichtMaschine), 'modul' (Pico-Module), 's88', 'zza', 'svp' oder 'sender' (sendet nur, liest nichts)."""
    typ: str
    name: str
    arten: tuple
    protokoll: str
    staende: dict
    standard: str                 # Stand ohne Angabe: der heute ausgelieferte


LM = "LICHTMASCHINE"
_LM_BOOT = "LEDs_AutoProg Ver 3: %s %s {datum}\r\n"
_LM_START = "#?LEDs_AutoProg Ver 3: %s %s {datum},{leds}"


def _lm(typ, ver):
    return {"boot": _LM_BOOT % (typ, ver), "start": _LM_START % (typ, ver)}


def _modul(typ, boot, neu, alt=()):
    """Pico-Modul der Plattform MLL512V1. alt: Stände vor der Meldung des Chips. Ohne gedrückten Debug-Taster startet das Modul still, boot gilt nur mit bootmeldung='debug'."""
    debug = boot + " V{ver}\r\ndebug mode: All logs enabled\r\n"
    staende = {name: Stand(ver, info, debug=debug) for name, ver, info in alt}
    staende["neu"] = Stand(neu, "type=%s platform=MLL512V1 hw=RP2040 ver={ver}" % typ, debug=debug)
    return Firmware(typ, boot, ("pico",), "modul", staende, "neu")


def _sender(typ, name, ver, boot):
    return Firmware(typ, name, NANO, "sender", {"bisher": Stand(ver, boot=boot)}, "bisher")


_MODUL_ALT = (("ohne", "1.0", ""), ("alt", "1.1", "type=%s ver={ver}"), ("bisher", "1.1", "type=%s platform=MLL512V1 ver={ver}"))


def _modul_alt(typ):
    return tuple((stand, ver, info % typ if info else "") for stand, ver, info in _MODUL_ALT)


KATALOG = (
    # LichtMaschine auf Nano und Uno (LEDs_AutoProg.ino): kein Studio-Protokoll, nur '#?'
    Firmware(LM, "LichtMaschine Classic", AVR, "lm", {
        "ohne": Stand("3.1.0", boot="LEDs_AutoProg Ver 1: Ver_{ver} {datum}\r\n"),          # Sketch ohne LEDS_PER_CHANNEL: '#?' bleibt ohne Antwort
        "bisher": Stand(LIB_VERSION, **_lm("AM328", "{ver}")),
        "neu": Stand(LIB_VERSION, **_lm("{chip_hw}", "{ver}")),                              # mit High-Fuse und Bootloader: AM328(DE), AM328(DA:O), AM328(DA:N)
    }, "bisher"),
    # LichtMaschine Pro (MLLAdminCommunication.h)
    Firmware(LM, "LichtMaschine Pro", ESP, "lm", {
        "ohne": Stand("", **_lm("{chip}", "{lib}")),
        "bisher": Stand("6.36", "type=LICHTMASCHINE platform={chip} ver={ver}", **_lm("{chip}", "{lib}")),
        "neu": Stand("6.78", "type=LICHTMASCHINE platform=PRO hw={chip} ver={ver}", **_lm("{chip}", "{lib}")),
    }, "bisher"),
    # LichtMaschine Pico Zero und MoLLi
    Firmware(LM, "LichtMaschine Pico", ("pico",), "lm", {
        "ohne": Stand("", **_lm("PICO", "{lib}")),
        "bisher": Stand("6.36", "type=LICHTMASCHINE platform=PICO ver={ver}", **_lm("PICO", "{lib}")),
        "neu": Stand("6.78", "type=LICHTMASCHINE platform=PICO hw=RP2040 ver={ver}", befehle=("MLLRESET",), **_lm("PICO", "{lib}")),
    }, "bisher"),
    # Sound- und Servo-Module mit Pico (Plattform MLL512V1)
    _modul("PICOSERVO", "MobaLedLib Pico 6x-Servo ATTiny", "1.3", _modul_alt("PICOSERVO")),
    _modul("PICOSOUND", "MobaLedLib Pico 6x Sound ATTiny", "1.2", _modul_alt("PICOSOUND")),
    _modul("PICO2X3", "MobaLedLib Pico 3x-Sound 3x-Servo ATTiny", "1.3", _modul_alt("PICO2X3")),
    _modul("PICOSOUNDPRO", "MobaLedLib Pico 6x Sound Pro", "0.5"),
    _modul("PICO2X3PRO", "MobaLedLib Pico 3x-Sound Pro 3x-Servo", "0.5"),
    _modul("PICOCHARLIEPLEXING", "MobaLedLib Pico 48x Charlieplexing", "0.5"),
    Firmware("S88GATEWAY", "S88 Gateway", ("pico",), "s88", {
        "bisher": Stand("0.1", "type=S88GATEWAY ver={ver} platform=MLLS88GWV1"),
        "neu": Stand("0.6", "type=S88GATEWAY hw=RP2040 ver={ver} platform=MLLS88GWV1", debug="\r\n=== S88Gateway V{ver} (type S88GATEWAY) ===\r\n", befehle=("S88",)),
    }, "neu"),
    Firmware("ZUGZIELANZEIGER", "Zugzielanzeiger", ("esp32",), "zza", {
        "bisher": Stand("1.03", "type=ZUGZIELANZEIGER platform=ZZA ver={ver}"),
    }, "bisher"),
    Firmware("SICHERUNGSVERTEILER", "Sicherungsverteiler PRO", NANO, "svp", {
        "alt": Stand("1.00", "type=SICHERUNGSVERTEILER platform=SVP ver={ver}", boot="Nullwerte nicht kalibriert\r\n5V Netzteil angeschlossen\r\n"),
        "bisher": Stand("1.00", "type=SICHERUNGSVERTEILER platform=SVP ver={ver}", boot="Nullwerte nicht kalibriert\r\n5V Netzteil angeschlossen\r\n", befehle=("#?",)),
        "neu": Stand("1.01", "type=SICHERUNGSVERTEILER platform=SVP ver={ver} hw={chip_hw}", boot="Nullwerte nicht kalibriert\r\n5V Netzteil angeschlossen\r\n", befehle=("#?",)),
    }, "bisher"),
    # Rechter Nano der Hauptplatine: meldet sich nur beim Start und sendet dann Schaltbefehle, liest aber nichts
    _sender("DCC_INTERFACE", "DCC Interface", "1.61", "\nDCC_Rail_Decoder Serial Version {ver}\n"),
    _sender("SX_INTERFACE", "Selectrix Interface", "1.5", "\nSelectrix_Interface {ver}\n"),
    _sender("LNET_INTERFACE", "LocoNet Interface", "1.2", "\nLNet_Decoder Serial Version {ver}\nInit Done\n"),
)

# Kurznamen für fake_start.py --geraet: (Art, Typ der Firmware)
GERAETE = {
    "lm_nano_alt": ("nano_old", LM), "lm_nano_neu": ("nano_new", LM), "lm_nano_full": ("nano_full", LM), "lm_uno": ("uno", LM),
    "lm_esp32": ("esp32", LM), "lm_esp32s3": ("esp32s3", LM), "lm_pico": ("pico", LM),
    "picoservo": ("pico", "PICOSERVO"), "picosound": ("pico", "PICOSOUND"), "pico2x3": ("pico", "PICO2X3"),
    "picosoundpro": ("pico", "PICOSOUNDPRO"), "pico2x3pro": ("pico", "PICO2X3PRO"), "picocharlieplexing": ("pico", "PICOCHARLIEPLEXING"),
    "s88gateway": ("pico", "S88GATEWAY"), "zugzielanzeiger": ("esp32", "ZUGZIELANZEIGER"), "sicherungsverteiler": ("nano_new", "SICHERUNGSVERTEILER"),
    "dcc": ("nano_new", "DCC_INTERFACE"), "selectrix": ("nano_new", "SX_INTERFACE"), "loconet": ("nano_new", "LNET_INTERFACE"),
}


def finde(typ, art):
    """Firmware typ für die Art art. Ein unbekannter Typ ist nur beim Pico erlaubt (freier Name, meldet type=<typ> platform=PICO); sonst ValueError."""
    passend = [f for f in KATALOG if f.typ == typ]
    for f in passend:
        if art in f.arten:
            return f
    if not passend and art == "pico":
        return Firmware(typ, typ, ("pico",), "modul", {"bisher": Stand("6.36", "type=%s platform=PICO ver={ver}" % typ.replace("{", "{{").replace("}", "}}"))}, "bisher")
    if not passend:
        raise ValueError("Firmwaretyp %s ist nicht bekannt; ein freier Name geht nur beim Pico" % typ)
    raise ValueError("Firmwaretyp %s gibt es nur für: %s" % (typ, ", ".join(a for f in passend for a in f.arten)))


# ------------------------------------------------------------------------------------------ Störungen
def _zeile(text):
    return lambda roh: (text + "\r\n").encode("utf-8")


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
    "stumm": ("gar keine Meldung und keine Antwort", dict(mllinfo=_nichts, startmeldung=_nichts, bootmeldung=_nichts)),
    "keine_bootmeldung": ("startet still", dict(bootmeldung=_nichts)),
    "falsche_bootmeldung": ("meldet sich beim Start als fremdes Programm", dict(bootmeldung=_zeile("Testprogramm 1.0 bereit"))),
    "keine_startmeldung": ("'#?' bleibt ohne Antwort", dict(startmeldung=_nichts)),
    "falsche_startmeldung": ("fremder Text auf '#?'", dict(startmeldung=_zeile("#?Testprogramm Ver 1: 1.0"))),
    "startmeldung_ohne_leds": ("die LEDs je Kanal fehlen", dict(startmeldung=_ersetze(r",[\d,]+", ""))),
    "startmeldung_ohne_version": ("nur 'LEDs_AutoProg Ver 3:'", dict(startmeldung=_ersetze(r"(Ver \d+:)[^\r\n]*", r"\1"))),
    "startmeldung_abgeschnitten": ("die Zeile bricht ab, ohne Zeilenende", dict(startmeldung=_abgeschnitten)),
    "startmeldung_andere_platine": ("Nano und Pico melden ESP32, der ESP32 meldet AM328", dict(startmeldung=_andere_platine)),
    "keine_mllinfo": ("~MLLINFO bleibt ohne Antwort", dict(mllinfo=_nichts)),
    "mllinfo_fehler": ("~MLLINFO ergibt '~MLLERR cmd'", dict(mllinfo=_zeile("~MLLERR cmd"))),
    "mllinfo_leer": ("nur '~MLLINFO ' ohne Angaben", dict(mllinfo=_ersetze(r"^(~\w+ )[^\r\n]*", r"\1"))),
    "mllinfo_ohne_typ": ("type= fehlt", dict(mllinfo=_ersetze(r" type=\S*", ""))),
    "mllinfo_typ_leer": ("type= ohne Wert", dict(mllinfo=_ersetze(r"\btype=\S*", "type="))),
    "mllinfo_unbekannter_typ": ("type=UNBEKANNT", dict(mllinfo=_ersetze(r"\btype=\S*", "type=UNBEKANNT"))),
    "mllinfo_ohne_plattform": ("platform= fehlt", dict(mllinfo=_ersetze(r" platform=\S*", ""))),
    "mllinfo_unbekannte_plattform": ("platform=XYZ", dict(mllinfo=_ersetze(r"\bplatform=\S*", "platform=XYZ"))),
    "mllinfo_unbekannter_chip": ("hw=XYZ", dict(mllinfo=_ersetze(r"\bhw=\S*", "hw=XYZ"))),
    "mllinfo_anderer_chip": ("meldet einen anderen Chip (hw=, sonst platform=)", dict(mllinfo=_anderer_chip)),
    "mllinfo_ohne_version": ("ver= fehlt", dict(mllinfo=_ersetze(r" ver=\S*", ""))),
    "mllinfo_abgeschnitten": ("die Zeile bricht ab, ohne Zeilenende", dict(mllinfo=_abgeschnitten)),
    "mllinfo_muell": ("ungültige Zeichen vor der Antwort", dict(mllinfo=_muell)),
    "mllinfo_spaet": ("die Antwort kommt erst nach 3 s", dict(mllinfo=None)),
    "bootkennung_unbekannt": ("AM328(DA) ohne O oder N (Stand neu, 2048 Byte)", dict.fromkeys(("mllinfo", "startmeldung", "bootmeldung"), _ersetze(r"AM328\(DA:[ON]\)", "AM328(DA)"))),
    "bootkennung_falsch": ("meldet den falschen Bootloader (Stand neu)", dict.fromkeys(("mllinfo", "startmeldung", "bootmeldung"), _kennung_falsch)),
}
VERZOEGERUNG = {"mllinfo_spaet": ("mllinfo", 3.0)}  # Störung -> (Meldung, Sekunden)


def umbauten(stoerungen=(), mllinfo=None, startmeldung=None, bootmeldung=None):
    """({Meldung: [Funktionen]}, {Meldung: Sekunden}) aus den Störungen und den eigenen Texten. Eigener Text: 'keine' = nichts senden, 'debug' (nur bootmeldung) = keine Änderung, das Gerät nimmt den Text des Debug-Modus, sonst wird er als ganze Zeile gesendet."""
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
            umbau[meldung].append(_nichts if text == "keine" else _zeile(text))
    return umbau, spaet
