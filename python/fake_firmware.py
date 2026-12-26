# Datei-Version: 1.00 (2026-12-26) - fake_firmware.py
# ----------------------------------------------------------------------------------------------
# Name:           fake_firmware.py
# Path:           fake_firmware.py
# Version:        1.00
# Last Update:    2026-12-26
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.00  2026-12-26  Neu: Katalog der Firmware für die Fake-Geräte (fake_geraete.py): alle Geräte aus csv/Lichtmaschinen_prop.json mit ihren Firmwareständen (V0 bis V3),
#                     Bootmeldung, Startmeldung ('#?') und ~MLLINFO; dazu benannte Störungen (keine oder falsche Antworten).
# ----------------------------------------------------------------------------------------------
"""Testwerkzeug (kein Teil eines PR): was die Firmware der von webMLL unterstützten Geräte meldet.

Die Texte stammen aus den Quellen der Firmware (Stand 26.12.2026), sie sind nicht an echten Geräten mitgeschnitten. Quellen je Firmware stehen in fakedevice.md.
Ohne WLAN und OTA."""
import dataclasses
import re

# Firmwarestände (--bootmessage) nach der Form von Bootmeldung und ~MLLINFO: V0 keine Antwort, V1 nur type= und ver=, V2 mit platform=, V3 zusätzlich mit der Hardware (hw=, beim Nano
# AM328(...) in der Startmeldung). Nicht jede Firmware hat jeden Stand.
STAENDE = ("V0", "V1", "V2", "V3")

NANO = ("nano_old", "nano_new", "nano_full")
AVR = NANO + ("uno",)
ESP = ("esp32", "esp32s3", "esp32_no_cfg")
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
    staende["V3"] = Stand(neu, "type=%s platform=MLL512V1 hw=RP2040 ver={ver}" % typ, debug=debug)
    return Firmware(typ, boot, ("pico",), "modul", staende, "V3")


def _sender(typ, name, ver, boot):
    return Firmware(typ, name, NANO, "sender", {"V2": Stand(ver, boot=boot)}, "V2")


_MODUL_ALT = (("V0", "1.0", ""), ("V1", "1.1", "type=%s ver={ver}"), ("V2", "1.1", "type=%s platform=MLL512V1 ver={ver}"))


def _modul_alt(typ):
    return tuple((stand, ver, info % typ if info else "") for stand, ver, info in _MODUL_ALT)


KATALOG = (
    # LichtMaschine auf Nano und Uno (LEDs_AutoProg.ino): kein Studio-Protokoll, nur '#?'
    Firmware(LM, "LichtMaschine Classic", AVR, "lm", {
        "V0": Stand("3.1.0", boot="LEDs_AutoProg Ver 1: Ver_{ver} {datum}\r\n"),          # Sketch ohne LEDS_PER_CHANNEL: '#?' bleibt ohne Antwort
        "V2": Stand(LIB_VERSION, **_lm("AM328", "{ver}")),
        "V3": Stand(LIB_VERSION, **_lm("{chip_hw}", "{ver}")),                              # mit High-Fuse und Bootloader: AM328(DE), AM328(DA:O), AM328(DA:N)
    }, "V2"),
    # LichtMaschine Pro (MLLAdminCommunication.h)
    Firmware(LM, "LichtMaschine Pro", ESP, "lm", {
        "V0": Stand("", **_lm("{chip}", "{lib}")),
        "V2": Stand("6.36", "type=LICHTMASCHINE platform={chip} ver={ver}", **_lm("{chip}", "{lib}")),
        "V3": Stand("6.78", "type=LICHTMASCHINE platform=PRO hw={chip} ver={ver}", **_lm("{chip}", "{lib}")),
    }, "V2"),
    # LichtMaschine Pico Zero und MoLLi
    Firmware(LM, "LichtMaschine Pico", ("pico",), "lm", {
        "V0": Stand("", **_lm("PICO", "{lib}")),
        "V2": Stand("6.36", "type=LICHTMASCHINE platform=PICO ver={ver}", **_lm("PICO", "{lib}")),
        "V3": Stand("6.78", "type=LICHTMASCHINE platform=PICO hw=RP2040 ver={ver}", befehle=("MLLRESET",), **_lm("PICO", "{lib}")),
    }, "V2"),
    # Sound- und Servo-Module mit Pico (Plattform MLL512V1)
    _modul("PICOSERVO", "MobaLedLib Pico 6x-Servo ATTiny", "1.3", _modul_alt("PICOSERVO")),
    _modul("PICOSOUND", "MobaLedLib Pico 6x Sound ATTiny", "1.2", _modul_alt("PICOSOUND")),
    _modul("PICO2X3", "MobaLedLib Pico 3x-Sound 3x-Servo ATTiny", "1.3", _modul_alt("PICO2X3")),
    _modul("PICOSOUNDPRO", "MobaLedLib Pico 6x Sound Pro", "0.5"),
    _modul("PICO2X3PRO", "MobaLedLib Pico 3x-Sound Pro 3x-Servo", "0.5"),
    _modul("PICOCHARLIEPLEXING", "MobaLedLib Pico 48x Charlieplexing", "0.5"),
    Firmware("S88GATEWAY", "S88 Gateway", ("pico",), "s88", {
        "V2": Stand("0.1", "type=S88GATEWAY ver={ver} platform=MLLS88GWV1"),
        "V3": Stand("0.6", "type=S88GATEWAY hw=RP2040 ver={ver} platform=MLLS88GWV1", debug="\r\n=== S88Gateway V{ver} (type S88GATEWAY) ===\r\n", befehle=("S88",)),
    }, "V3"),
    Firmware("ZUGZIELANZEIGER", "Zugzielanzeiger", ("esp32",), "zza", {
        "V2": Stand("1.03", "type=ZUGZIELANZEIGER platform=ZZA ver={ver}"),
    }, "V2"),
    Firmware("SICHERUNGSVERTEILER", "Sicherungsverteiler PRO", NANO, "svp", {
        "V1": Stand("1.00", "type=SICHERUNGSVERTEILER platform=SVP ver={ver}", boot="Nullwerte nicht kalibriert\r\n5V Netzteil angeschlossen\r\n"),
        "V2": Stand("1.00", "type=SICHERUNGSVERTEILER platform=SVP ver={ver}", boot="Nullwerte nicht kalibriert\r\n5V Netzteil angeschlossen\r\n", befehle=("#?",)),
        "V3": Stand("1.01", "type=SICHERUNGSVERTEILER platform=SVP ver={ver} hw={chip_hw}", boot="Nullwerte nicht kalibriert\r\n5V Netzteil angeschlossen\r\n", befehle=("#?",)),
    }, "V2"),
    # Rechter Nano der Hauptplatine: meldet sich nur beim Start und sendet dann Schaltbefehle, liest aber nichts
    _sender("DCC_INTERFACE", "DCC Interface", "1.61", "\nDCC_Rail_Decoder Serial Version {ver}\n"),
    _sender("SX_INTERFACE", "Selectrix Interface", "1.5", "\nSelectrix_Interface {ver}\n"),
    _sender("LNET_INTERFACE", "LocoNet Interface", "1.2", "\nLNet_Decoder Serial Version {ver}\nInit Done\n"),
)

# Kurznamen für fake_start.py --device: (Art, Typ der Firmware)
GERAETE = {
    "lm_nano": ("nano_new", LM), "lm_uno": ("uno", LM), "lm_esp32": ("esp32", LM), "lm_pico": ("pico", LM),
    "picoservo": ("pico", "PICOSERVO"), "picosound": ("pico", "PICOSOUND"), "pico2x3": ("pico", "PICO2X3"),
    "picosoundpro": ("pico", "PICOSOUNDPRO"), "pico2x3pro": ("pico", "PICO2X3PRO"), "picocharlieplexing": ("pico", "PICOCHARLIEPLEXING"),
    "s88gateway": ("pico", "S88GATEWAY"), "zza": ("esp32", "ZUGZIELANZEIGER"), "svp": ("nano_new", "SICHERUNGSVERTEILER"),
    "dcc": ("nano_new", "DCC_INTERFACE"), "selectrix": ("nano_new", "SX_INTERFACE"), "loconet": ("nano_new", "LNET_INTERFACE"),
}


# --bootloader: nur Geräte mit einem ATmega, dessen Bootloader webMLL unterscheidet (Nano). Der Uno hat nur einen
BOOTLOADER = {"old": "nano_old", "new": "nano_new", "full": "nano_full"}
# --variant: Chip der LichtMaschine Pro
CHIP = {"esp32": "esp32", "s3": "esp32s3"}


def hat_bootloader(geraet):
    return GERAETE[geraet][0] in NANO


def hat_chip(geraet):
    return geraet == "lm_esp32"


def alle():
    """Alle Geräte, die LichtMaschinen mit jeder Hardware: {'lm_nano:old': (Art, Typ), 'lm_esp32:s3': ..., 'picosound': (Art, Typ)}."""
    ergebnis = {}
    for name, (art, typ) in GERAETE.items():
        arten = BOOTLOADER if name == "lm_nano" else CHIP if hat_chip(name) else None
        if arten:
            ergebnis.update({"%s:%s" % (name, hw): (a, typ) for hw, a in arten.items()})
        else:
            ergebnis[name] = (art, typ)
    return ergebnis


def hardware(geraet, bootloader=None, chip=None):
    """Art des Geräts nach --bootloader oder --variant (Chip); None, wenn nichts davon angegeben ist. ValueError, wenn das Gerät die Angabe nicht kennt."""
    if bootloader and not hat_bootloader(geraet):
        raise ValueError("--bootloader gibt es nur bei Geräten mit Nano: %s" % ", ".join(g for g in GERAETE if hat_bootloader(g)))
    if chip and not hat_chip(geraet):
        raise ValueError("--variant (Chip) gibt es nur bei lm_esp32")
    return BOOTLOADER[bootloader] if bootloader else CHIP[chip] if chip else None


def finde(typ, art):
    """Firmware typ für die Art art. Ein unbekannter Typ ist nur beim Pico erlaubt (freier Name, meldet type=<typ> platform=PICO); sonst ValueError."""
    passend = [f for f in KATALOG if f.typ == typ]
    for f in passend:
        if art in f.arten:
            return f
    if not passend and art == "pico":
        return Firmware(typ, typ, ("pico",), "modul", {"V2": Stand("6.36", "type=%s platform=PICO ver={ver}" % typ.replace("{", "{{").replace("}", "}}"))}, "V2")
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
    "boot_id_unknown": ("AM328(DA) ohne O oder N (Stand V3, 2048 Byte)", dict.fromkeys(("mllinfo", "startmeldung", "bootmeldung"), _ersetze(r"AM328\(DA:[ON]\)", "AM328(DA)"))),
    "boot_id_wrong": ("meldet den falschen Bootloader (Stand V3)", dict.fromkeys(("mllinfo", "startmeldung", "bootmeldung"), _kennung_falsch)),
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
