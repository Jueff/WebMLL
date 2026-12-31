# Datei-Version: 1.02 (2026-12-31) - fake_start.py
# ----------------------------------------------------------------------------------------------
# Name:           fake_start.py
# Path:           fake_start.py
# Version:        1.02
# Last Update:    2026-12-31
# Author:         Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.02  2026-12-31  Issue 539: --no-config (ESP32/S3/Pico ohne gespeicherte Konfiguration); Standardsignatur mit 16 Zeichen
#   1.01  2026-12-30  --commversion (Version des rechten Arduino, ohne Angabe DCC 1.62) und --inputs; ein Break der Gegenseite wird erkannt
#   1.00  2026-12-28  Neu: startet ein Fake-Gerät an einem COM-Port eines com0com-Paares und trägt es für webMLL ein
# ----------------------------------------------------------------------------------------------
"""Testwerkzeug: startet ein Fake-Gerät an einem COM-Port (z. B. COM40 eines com0com-Paares). Das Gegenstück (webMLL, avrdude oder esptool) öffnet das andere Ende (COM41).
Beenden mit Strg+C. Anleitung: fakedevice.md.

  python fake_start.py --list
  python fake_start.py --device lm_nano --port COM40 --bootloader old --bootmessage=V0 --learn
  python fake_start.py --device lm_esp32 --port COM40 --fault no_mllinfo

com0com meldet die Baudrate der Gegenseite nicht: das Fake prüft sie nicht. Hört am anderen Ende niemand zu, blockiert com0com das Schreiben: die Meldung wird nach 0,5 s verworfen."""
import argparse
import json
import os
import re
import signal
import subprocess
import sys
import threading
import time
import traceback

import serial

import fake_firmware as FF
import fake_geraete as FG
import headless.headless_dyn_config as DC
import recover
import serial_transport as ST
import userdata


def hexdump(richtung, data):
    """Hexdump wie im Debugger: je Zeile 16 Bytes als Hex, dahinter die ASCII-Zeichen (nicht druckbar: Punkt)."""
    zeilen = []
    for start in range(0, len(data), 16):
        teil = bytes(data[start:start + 16])
        hexteil = " ".join("%02x" % b for b in teil)
        ascii_teil = "".join(chr(b) if 32 <= b < 127 else "." for b in teil)
        zeilen.append("%s %04x  %-47s  %s" % (richtung, start, hexteil, ascii_teil))
    return "\n".join(zeilen)


# Absturzmeldung eines ESP32 (Guru Meditation, danach Reset mit der Boot-ROM-Zeile) wie auf dem UART
ABSTURZ_TEXT = (b"\r\nGuru Meditation Error: Core 1 panic'ed (LoadProhibited). Exception was unhandled.\r\n"
                b"Core 1 register dump:\r\n"
                b"PC      : 0x400d1234  PS      : 0x00060330  A0      : 0x800d5678  A1      : 0x3ffb1f70\r\n"
                b"Backtrace: 0x400d1234:0x3ffb1f50 0x400d5678:0x3ffb1f70\r\n"
                b"\r\nrst:0xc (SW_CPU_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)\r\n")


def _partner_port(port):
    """Der Partner im com0com-Paar: CNCA<n> (COM40) gehoert zu CNCB<n> (COM41). Liefert None, wenn kein Paar gefunden wird."""
    befehl = ("[Console]::OutputEncoding = [Text.Encoding]::UTF8; "
              "Get-CimInstance Win32_SerialPort | Select-Object DeviceID, Name | ConvertTo-Json -Compress")
    try:
        lauf = subprocess.run(["powershell", "-NoProfile", "-Command", befehl],
                              capture_output=True, timeout=20)
        ausgabe = (lauf.stdout or b"").decode("utf-8", errors="replace")  # Windows-Ausgabe: Umlaute nicht cp1252-kompatibel
        eintraege = json.loads(ausgabe) if ausgabe.strip() else []
    except Exception as e:  # noqa: BLE001
        print("Partnerport nicht ermittelt: %s" % e, flush=True)
        return None
    if isinstance(eintraege, dict):
        eintraege = [eintraege]
    treffer = [re.search(r"CNC([AB])(\d+)\s*\((COM\d+)\)", str(e.get("Name", ""))) for e in eintraege]
    ports = {(m.group(1), m.group(2)): m.group(3).upper() for m in treffer if m}  # (Seite, Nummer des Paars) -> Anschluss
    return next((ports.get(("B" if seite == "A" else "A", nummer)) for (seite, nummer), p in ports.items() if p == port.upper()), None)


def _eintragen(name, port, wert):
    """Den Eintrag des Anschlusses port in der Datei name (serial_transport.TEST_...) im Datenordner von webMLL setzen oder (wert None) entfernen. Andere Eintraege bleiben.
    TEST_OFFEN ist eine Liste: dort zaehlt nur, ob der Anschluss vorkommt."""
    port, typ = str(port).upper(), list if name == ST.TEST_OFFEN else dict
    alt = ST.lies_testdatei(name, typ)
    neu = {k: alt[k] if typ is dict else True for k in alt if k != port}
    if wert is not None:
        neu[port] = wert
    neu = sorted(neu) if typ is list else neu
    if neu == alt:
        return
    recover.write_json_atomic(os.path.join(userdata.data_dir(), name), neu)


def _partner_eintragen(partner, name, art, usb):
    """Das Fake fuer webMLL eintragen: Art, USB-Daten (FF.usb_daten oder None) und Name; mit lauter None wieder entfernen. Der Name zuletzt: er schaltet die Testanschluesse ein."""
    for datei, wert in ((ST.TEST_ARTEN, art), (ST.TEST_USB, usb), (ST.TEST_NAMEN, name)):
        _eintragen(datei, partner, wert)


CFG_BLOB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Configuration", "dyn", "mllcfg.bin")


def _sig_aus_blob(pfad=CFG_BLOB):
    """Signatur aus der zuletzt erzeugten Konfigurationsdatei, None wenn sie fehlt oder zu kurz ist."""
    try:
        with open(pfad, "rb") as f:
            return FG.signatur(f.read())
    except OSError:
        return None


def sig_nach_flash(dev, sig_fest, laden=None):
    """Nach dem Hochladen (seit dem letzten Reset wurde Flash beschrieben) laeuft die neue Firmware: ihre Signatur steht in mllcfg.bin.
    Ohne --sig (sig_fest leer) uebernimmt das Fake sie; die gespeicherte Konfiguration ist dann weg (Dateisystem der neuen Firmware).
    Ohne beschriebenen Flash aendert sich nichts. Gibt die neue Signatur zurueck, sonst None."""
    if not dev.esp_geschrieben:
        return None
    dev.esp_geschrieben = False
    if sig_fest:
        return None
    sig_neu = (laden or _sig_aus_blob)()
    if sig_neu and sig_neu != dev.sig:
        dev.sig = sig_neu
        dev.cfg_store = None
        return sig_neu
    return None


CE_BREAK = 0x10  # ClearCommError: auf der Empfangsleitung lag ein Break  # v1.01


def leitung(seite):  # v1.01
    """(Break gemeldet, Zahl der wartenden Bytes). pyserial verwirft die Fehlerbits in in_waiting, unter Windows deshalb ClearCommError selbst aufrufen."""
    if sys.platform != "win32" or not hasattr(seite, "_port_handle"):
        return False, seite.in_waiting
    import ctypes
    from serial import win32
    flags, stand = win32.DWORD(), win32.COMSTAT()
    if not win32.ClearCommError(seite._port_handle, ctypes.byref(flags), ctypes.byref(stand)):
        raise serial.SerialException("ClearCommError fehlgeschlagen")
    return bool(flags.value & CE_BREAK), stand.cbInQue


def liste():
    """Uebersicht fuer --list: Geraete mit ihren Firmwarestaenden (* = ohne Angabe) und die Stoerungen."""
    zeilen = ["Geräte (--device), USB-Kennung (--usbid), --bootmessage (* = ohne Angabe, dahinter die Version) und weitere Argumente:"]
    for name, (art, typ) in FF.GERAETE.items():
        f = FF.finde(typ, art)
        staende = ", ".join("%s%s%s" % (n, "*" if n == FF.STANDARD else "", " (%s)" % s.ver if s.ver else "") for n, s in f.staende.items())
        argument, arten = ("--bootloader", FF.bootloader(name)) if FF.bootloader(name) else ("--variant", FF.CHIPS.get(name, {}))
        dazu = "%s %s" % (argument, ", ".join(n + ("*" if a == art else "") for n, a in arten.items())) if arten else ""
        zeilen.append(("  %-19s %-42s %-10s %-44s %s" % (name, f.name, FF.USB_JE_ART[art], staende, dazu)).rstrip())
    zeilen.append("Beispiel: --device lm_nano --bootloader old --bootmessage=V2")
    zeilen.append("Störungen (--fault, mehrfach möglich):")
    zeilen.extend("  %-30s %s" % (name, text) for name, (text, _) in FF.STOERUNGEN.items())
    return "\n".join(zeilen)


def main(argv=None):
    # Regel: alle Argumente (Namen, Werte, Platzhalter) sind englisch  # v1.01
    parser = argparse.ArgumentParser(description="Fake-Geraet an einem COM-Port starten")
    parser.add_argument("--type", dest="art", default=None, choices=sorted(FG.KINDS),
                        help="Art des Geraets (Standard: nach --device, sonst nano_new)")
    parser.add_argument("--device", dest="geraet", default=None, choices=sorted(FF.GERAETE), help="Geraet: setzt --type und --fw (siehe --list)")
    parser.add_argument("--list", dest="liste", action="store_true", help="Geraete, Firmwarestaende und Stoerungen anzeigen")
    parser.add_argument("--bootmessage", dest="stand", default=None, choices=FF.STAENDE, type=str.upper,
                        help="Form von Bootmeldung und ~MLLINFO: V0 keine Antwort, V1 mit type, platform und ver, V2 auch mit hw= (Standard V2)")
    parser.add_argument("--bootloader", default=None, choices=FF.BOOTLOADER, help="Nur Geraete mit ATmega: alter (57600), neuer (115200) oder Full-Bootloader (Standard new; Uno nur full)")
    parser.add_argument("--variant", default=None, choices=list(FF.CHIPS["lm_esp32"]), help="Nur lm_esp32: Chip (Standard esp32)")
    parser.add_argument("--usbid", default=None, metavar="VID:PID", help="USB-Kennung statt der ueblichen des Geraets, z. B. 0403:6001; none = keine")
    parser.add_argument("--linux", action="store_true", help="USB-Texte (Beschreibung, Hersteller, Produkt) wie unter Linux statt wie unter Windows")
    parser.add_argument("--fault", dest="stoerung", action="append", default=[], choices=sorted(FF.STOERUNGEN), metavar="NAME",
                        help="Fehlverhalten, mehrfach moeglich (siehe --list)")
    parser.add_argument("--mllinfo", metavar="TEXT", default=None, help="Antwort auf ~MLLINFO: 'none' oder die ganze Zeile")
    parser.add_argument("--start-text", dest="startmeldung", metavar="TEXT", default=None, help="Antwort auf '#?': 'none' oder die ganze Zeile (mit '#?' am Anfang)")
    parser.add_argument("--boot-text", dest="bootmeldung", metavar="TEXT", default=None, help="Meldung nach dem Reset: 'none', 'debug' (Pico-Module, S88 Gateway) oder die ganze Zeile")
    parser.add_argument("--leds", default="20,1", help="LEDs je Kanal in der Startmeldung, z. B. 20,1")
    parser.add_argument("--commversion", metavar="MESSAGE", default=FF.RECHTS_STANDARD,  # v1.01
                        help="Versionsmeldung des rechten Arduino, die die LichtMaschine (Nano/Uno, V2) nach einem Break weitergibt, z. B. !DCCO1.62, '!SX  1.60', '!LN  1.30'; none = keine (Standard %(default)s)")
    parser.add_argument("--inputs", metavar="BITS", default="", help="Zustände der Eingänge für die Rückmeldung an den PC, z. B. 10000011 (ohne Angabe keine Rückmeldung)")  # v1.01
    parser.add_argument("--learn", action="store_true", help="Sich nach einem Upload wie das hochgeladene Programm und die uebertragene Konfiguration melden (Pico: nur Konfiguration)")
    parser.add_argument("--port", default=None, help="COM-Port des Fake, z. B. COM40")
    parser.add_argument("--ver", default=None, help="Version, die das Fake meldet (Standard: die des Firmwarestandes)")
    parser.add_argument("--boot-window", type=float, default=None,
                        help="Sekunden des Bootloader-Fensters nach dem Start (Standard %s)" % FG.BOOT_WINDOW)
    parser.add_argument("--boot", action="store_true",
                        help="Bootloader-Pakete als Hex protokollieren (ohne diesen Schalter keine Hex-Ausgabe)")
    parser.add_argument("--fw", default=None,
                        help="Typ der Firmware (type in ~MLLINFO), beim Pico auch ein freier Name. Standard LICHTMASCHINE; Servo-Software: PICOSERVO")
    parser.add_argument("--sig", default=None,
                        help="Signatur der Firmware (16 Zeichen). Standard: aus Configuration/dyn/mllcfg.bin, sonst %s" % FG.STANDARD_SIG)  # v1.02
    parser.add_argument("--no-config", action="store_true", help="ESP32/S3/Pico: keine Konfiguration gespeichert, das Fake meldet 'no configuration'")  # v1.02
    parser.add_argument("--guru", dest="absturz", action="store_true",
                        help="ESP32: nach der ersten Antwort auf ~MLLINFO/~MLLCFG eine Absturzmeldung (Guru Meditation) senden und danach stumm bleiben")
    args = parser.parse_args(argv)
    if args.liste:
        print(liste(), flush=True)
        return 0
    if not args.port:
        parser.error("--port fehlt")
    art_g, fw_g = FF.GERAETE.get(args.geraet, ("nano_new", FF.LM))  # --type und --fw gehen vor
    try:
        art_v = FF.hardware(args.geraet or "lm_nano", args.bootloader, args.variant)
    except ValueError as e:
        parser.error("%s" % e)
    if art_v and args.art:
        parser.error("--type schliesst --bootloader und --variant aus")
    args.art = args.art or art_v or art_g
    args.fw = args.fw or fw_g

    try:
        usb = FF.usb_daten(args.art, args.usbid, args.linux)
    except ValueError as e:
        parser.error("%s" % e)
    if args.boot_window is not None:
        FG.BOOT_WINDOW = args.boot_window
    if set(args.inputs) - {"0", "1"}:  # v1.01
        parser.error("--inputs braucht eine Folge aus 0 und 1")  # v1.01
    sig = args.sig or _sig_aus_blob()
    if sig and len(sig) != DC.SIG_LEN:
        parser.error("--sig braucht genau %d Zeichen" % DC.SIG_LEN)
    if args.absturz and args.art not in FF.ESP:
        parser.error("--guru gilt nur fuer ESP32-Arten (esp32, esp32s3, esp32_no_cfg)")
    try:
        dev = FG.FakeDevice(args.art, ver=args.ver, sig=sig, fw=args.fw, stand=args.stand, stoerungen=args.stoerung, mllinfo=args.mllinfo,
                            startmeldung=args.startmeldung, bootmeldung=args.bootmeldung, leds=args.leds, learn=args.learn,
                            commversion=args.commversion, eingaenge=[b == "1" for b in args.inputs], konfiguriert=not args.no_config)  # v1.01  # v1.02
    except ValueError as e:
        parser.error("%s" % e)
    dev.melden = lambda text: print(text, flush=True)
    if dev.cfg:
        print("Signatur der Firmware: %s (%s)" % (dev.sig, "--sig" if args.sig else "aus mllcfg.bin" if sig else "Standard"), flush=True)  # v1.02
    try:
        seite = serial.Serial(args.port, 115200, timeout=0.05, write_timeout=0.5)  # write_timeout, siehe senden()
    except serial.SerialException as e:  # Klartext statt Traceback (Port belegt, nicht vorhanden)
        print("Anschluss %s laesst sich nicht oeffnen: %s" % (args.port, e), file=sys.stderr, flush=True)
        return 1
    print("Fake '%s' (%s%s) auf %s, Version %s%s (Strg+C beendet)" % (args.art, dev.fw, ", Stand %s" % dev.stand if dev.stand else "", args.port, dev.ver or "-",
                                                                  ", Stoerung: %s" % ", ".join(args.stoerung) if args.stoerung else ""), flush=True)  # Firmwaretyp
    if dev.nano:
        print("Hinweis: com0com meldet die Baudrate der Gegenseite nicht, das Fake prueft sie nicht (Bootloader %d Baud)." % dev.speed, flush=True)

    abgestuerzt = [False]  # --guru: nach der Absturzmeldung antwortet das Fake nicht mehr
    letzte = bytearray()  # die letzten Bytes des Empfangs (webMLL sendet den Befehl Zeichen fuer Zeichen)
    beenden = threading.Event()  # die Schleife ist zu Ende (Fehler); das Hauptprogramm beendet sich dann

    def senden(daten):
        """Zur Gegenseite schreiben. Ist ihr Anschluss zu, wartet com0com: nach der Zeitgrenze sind die Daten verloren, wie bei einem Geraet, dem niemand zuhoert."""
        try:
            seite.write(daten)
        except serial.SerialTimeoutException:
            print("   (niemand hat den Anschluss der Gegenseite offen: %d Bytes verworfen)" % len(daten), flush=True)

    def schleife():
        letzter_dsr = False
        letzter_cts = False
        boot_antwort = True  # die Boot-ROM-Zeile 'rst:...' beim Start gehoert zu den Boot-Meldungen
        im_break = False  # v1.01
        while not beenden.is_set():
            # DTR der Gegenseite (COM41) erscheint hier als DSR: steigende Flanke = Reset wie beim echten Nano (Bootloader-Fenster).
            # Nur Geraete mit Auto-Reset (Nano, ESP32/S3) reagieren, der Pico nicht.
            dsr = bool(seite.dsr)
            if dsr and not letzter_dsr and (dev.nano or dev.reset_on_open):
                print("DTR-Reset erkannt%s" % (": Bootloader-Fenster" if dev.nano else ""), flush=True)
                dev.reset()
                boot_antwort = True  # die Boot-ROM-Zeile nach dem Reset ist eine Boot-Meldung
            letzter_dsr = dsr
            # RTS der Gegenseite erscheint hier als CTS (com0com): esptool setzt damit den ESP32 zurueck (Hard Reset nach dem Hochladen).
            # Nur nach esptool-Verkehr (ROM-Bootloader aktiv oder Flash beschrieben); das blosse Oeffnen durch webMLL setzt nichts zurueck.
            cts = bool(seite.cts)
            if cts != letzter_cts and not dev.nano and (dev.esp_rom or dev.esp_geschrieben):
                sig_neu = sig_nach_flash(dev, args.sig or args.learn)  # nur nach beschriebenem Flash  # mit --learn steht sie im Programm (FakeDevice)
                if sig_neu:
                    print("Signatur der Firmware jetzt %s (aus mllcfg.bin), gespeicherte Konfiguration geloescht" % sig_neu, flush=True)
                print("RTS-Reset erkannt: ROM-Bootloader verlassen, Anwendung startet", flush=True)
                dev.reset()
                boot_antwort = True
            letzter_cts = cts
            # pyserial read(n) wartet auf n Bytes oder den Timeout: nur lesen, was schon da ist (sonst 50 ms je Paket)
            gebrochen, wartend = leitung(seite)  # v1.01
            if gebrochen and not im_break:  # v1.01
                print("Break erkannt", flush=True)  # v1.01
                dev.brk()  # v1.01
                boot_antwort = False  # v1.01
            im_break = gebrochen  # v1.01
            data = seite.read(wartend if wartend else 1)
            if data and abgestuerzt[0]:
                continue  # nach dem Absturz antwortet das Geraet nicht mehr
            if data:
                # Bootloader: Nano im STK500-Fenster, ESP32 im ROM-Bootloader (SLIP-Rahmen 0xC0 oder schon aktiv)
                boot = dev.in_bootloader() or dev.esp_rom or (dev.is_esp and b"\xc0" in data)
                if boot:
                    time.sleep(0.005)  # Pause je Bootloader-Paket: simuliert das Schreiben ins Flash
                # Bootloader-Pakete nur mit --boot ausgeben, den Rest der Kommunikation immer
                if args.boot or not boot:
                    print(hexdump("<-", data), flush=True)
                # die Baudrate der Gegenseite ist ueber com0com nicht zu sehen: der Bootloader nimmt die eigene
                dev.receive(data, dev.speed or seite.baudrate)
                letzte.extend(data); del letzte[:-64]
                boot_antwort = boot
            if not dev.rx:  # Bootmeldung der Anwendung nach dem Bootloader, verzoegerte Antworten
                dev.takt()
                if dev.rx:
                    boot_antwort = False
            if dev.rx:
                antwort = dev.nimm()
                if args.boot or not boot_antwort:
                    print(hexdump("->", antwort), flush=True)
                senden(antwort)
                # --guru: die Verbindung ist mit der Antwort auf ~MLLINFO/~MLLCFG hergestellt, danach der Absturz
                if args.absturz and not abgestuerzt[0] and (b"~MLLINFO" in letzte or b"~MLLCFG" in letzte):
                    abgestuerzt[0] = True
                    time.sleep(0.2)
                    senden(ABSTURZ_TEXT)
                    print("Guru-Meldung gesendet (--guru): das Geraet antwortet nicht mehr", flush=True)

    fehler = []  # gefuellt, wenn die Schleife mit einem Fehler endet (Rueckgabewert 1)

    def pumpe():
        try:
            schleife()
        except Exception as e:  # noqa: BLE001
            fehler.append(e)
            print("FEHLER im Fake, es beendet sich:", flush=True)  # nicht mehr still als Zombie weiterlaufen
            traceback.print_exc()
        finally:
            beenden.set()

    # Beschreibung des Partnerports eintragen, damit webMLL das Fake als Nano, ESP32 oder Pico erkennt
    partner = None
    if usb or FF.usb_daten(args.art):  # alle ausser dem stummen Geraet ohne --usbid
        partner = _partner_port(args.port)
        if partner:
            name = "%s (com0com, nur Test)" % (usb or FF.usb_daten(args.art))["description"]
            _partner_eintragen(partner, name, args.art, usb)  # mit der Art (alt/neu/Full)  # fuer jedes Geraet, mit USB-Kennung
            print("webMLL-Anschluss %s: Name '%s', %s eingetragen (%s)" % (
                partner, name, "USB %s '%s'" % (usb["usbid"], usb["description"]) if usb else "keine USB-Kennung", userdata.data_dir()), flush=True)
        else:
            print("Kein com0com-Partner zu %s gefunden: kein Name eingetragen" % args.port, flush=True)
    _eintragen(ST.TEST_OFFEN, args.port, True)  # die eigene Seite ist belegt (webMLL zeigt sie als gesperrt)

    def _beenden_signal(signum, frame):
        raise KeyboardInterrupt  # wie Strg+C, damit der Name wieder entfernt wird

    for signame in ("SIGTERM", "SIGBREAK"):
        if hasattr(signal, signame):
            try:
                signal.signal(getattr(signal, signame), _beenden_signal)
            except ValueError:  # nicht im Hauptthread
                pass

    dev.rx.clear()  # sonst kaeme die Bootmeldung zweimal (Einschalten in FakeDevice und dieser Reset)
    dev.reset()  # Bootloader-Fenster frisch oeffnen, wie nach einem Reset
    faden = threading.Thread(target=pumpe, daemon=True)
    faden.start()
    try:
        while not beenden.wait(0.5):
            pass
    except KeyboardInterrupt:
        print("beendet", flush=True)
    finally:
        beenden.set()
        faden.join(2)  # erst schliessen, wenn die Schleife zu Ende ist (sonst meldete sie beim Beenden manchmal faelschlich einen Fehler)
        seite.close()
        _eintragen(ST.TEST_OFFEN, args.port, None)  # der Anschluss ist wieder frei
        if partner:
            _partner_eintragen(partner, None, None, None)  # eigenen Eintrag wieder entfernen
            print("Name fuer %s entfernt" % partner, flush=True)
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
