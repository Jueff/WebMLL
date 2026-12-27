# Datei-Version: 1.09 (2026-12-26) - fake_start.py
# 1.09: --device (alle von webMLL unterstuetzten Geraete), --bootmessage (V0 bis V2), --bootloader (nur ATmega), --variant (nur lm_esp32: Chip), --fault (mehrfach), --mllinfo, --start-text,
#       --boot-text, --usbid, --linux (USB-Daten in com0com_test_usb.json), --leds und --list. --ver ohne Vorgabe: die Version des Standes. Art uno. Die Art steht jetzt fuer jedes Geraet in com0com_test_arten.json
#       (webMLL erkennt daran auch ESP32 und Uno). Bootmeldungen erscheinen in der Ausgabe. Hoert am anderen Ende niemand zu, blockiert com0com das Schreiben
#       (gemessen mit COM58/COM59): die Meldung wird nach 0,5 s verworfen.
#   python fake_start.py --list
#   python fake_start.py --device picosound --port COM40 --bootmessage=V1
#   python fake_start.py --device lm_esp32 --port COM40 --fault no_mllinfo
# 1.08: Die Art des Nano-Fake (nano_old, nano_new, nano_full) steht im Datenordner in com0com_test_arten.json (Anschluss der Gegenseite
#       -> Art). webMLL liest sie: die Bootloader-Abfrage laeuft wie bisher, die Baudrate meldet es nach der Art (57600 alt, sonst 115200).
# 1.06: Durchsicht von Design und Umsetzung:
#       - Die Schleife, die den Anschluss bedient, endet bei einem Fehler mit Meldung und Traceback (vorher starb der Thread still, das
#         Fake blieb als stummer Prozess stehen). Ein Anschluss, der sich nicht oeffnen laesst, meldet das im Klartext.
#       - Die Signatur aus Configuration/dyn/mllcfg.bin wird nur uebernommen, wenn seit dem letzten Reset wirklich Flash beschrieben wurde
#         (sig_nach_flash). Vorher geschah das bei jeder RTS-Flanke, auch beim blossen Oeffnen durch webMLL: dann passte die Firmware immer
#         und der Weg 'Firmware weicht ab, Programm wird hochgeladen' liess sich nicht pruefen. Neue Signatur zum Testen: --sig oder neu starten.
#       - Ein DTR-Reset (Gegenseite oeffnet den Anschluss) wirkt nur bei Nano und ESP32/S3 (Geraete mit Auto-Reset), nicht beim Pico.
#       - Das ROM-Protokoll (0xC0) gilt nur bei ESP32/S3 (vorher auch beim Pico: ein 0xC0 im Text schaltete ihn auf SLIP).
#       - com0com meldet die Baudrate der Gegenseite nicht (gemessen: sie bleibt 115200). Das Fake prueft sie deshalb nicht: der Bootloader
#         des Nano antwortet auf jede Baudrate (vorher antwortete nano_old ueber com0com nie, nano_new auch bei falscher Baudrate).
#       - --guru nur bei ESP32-Arten. Beim Beenden (Strg+C, Strg+Pause, SIGTERM) wird der eigene Eintrag in com0com_test_namen.json entfernt.
# 1.05: --fw ungeprueft: der Wert wird als type in ~MLLINFO gemeldet (Standard LICHTMASCHINE). Servo-Software: --fw PICOSERVO.
# 1.04: Der Pico bekommt den Namen 'Raspberry Pi Pico (com0com, nur Test)' im Partnerport (Erkennung wie ein echter Pico).
#   python fake_start.py --type pico --port COM40                 (LichtMaschine, Standard)
#   python fake_start.py --type pico --port COM40 --fw PICOSERVO  (Servo-Software)
#   python fake_start.py --type pico --port COM40 --fw MEINGERAET (beliebiger Typ)
# 1.03: Ohne --sig liest das Fake die Signatur bei jedem RTS-Reset (Hochladen, Hard Reset) neu aus Configuration/dyn/mllcfg.bin.
#       Aendert sich die Signatur, wird die gespeicherte Konfiguration geloescht (wie nach dem Neu-Hochladen mit Dateisystem-Reset).
#       Vorher hatte das Fake die Signatur des Starts behalten: nach einem neuen Hochladen passte sie nicht mehr.
# 1.02: ESP32: RTS-Flanke der Gegenseite (com0com: RTS -> CTS) setzt das ROM-Protokoll zurueck. Nach dem Hochladen
#       (esptool Hard Reset ueber RTS) blieb das Fake sonst im SLIP-Modus und antwortete nicht auf ~MLLCFG INFO.
# 1.01 (2026-12-16) - fake_start.py
# 1.01: --sig: Signatur der Firmware fuer ~MLLCFG INFO. Ohne Angabe wird sie aus Configuration/dyn/mllcfg.bin gelesen (Offset 36, 16 Zeichen),
#       weil die Firmware dieselbe Signatur im Konfigurationskopf verlangt.
# Testwerkzeug (nur Testordner, nicht fuer einen PR): startet ein Fake-Geraet an einem COM-Port (z. B. COM40 eines
# com0com-Paares). Das Gegenstueck (z. B. avrdude oder webMLL) spricht auf dem anderen Ende des Paares (COM41).
# Beenden mit Strg+C.
#   python fake_start.py --type nano_new --port COM40
#   python fake_start.py --type esp32 --port COM40 --ver 6.36
import argparse
import os
import signal
import sys
import threading
import time
import traceback

import serial

import fake_firmware as FF
import fake_geraete as FG


def hexdump(richtung, data):
    """Hexdump wie im Debugger: je Zeile 16 Bytes als Hex, dahinter die ASCII-Zeichen (nicht druckbar: Punkt)."""
    zeilen = []
    for start in range(0, len(data), 16):
        teil = bytes(data[start:start + 16])
        hexteil = " ".join("%02x" % b for b in teil)
        ascii_teil = "".join(chr(b) if 32 <= b < 127 else "." for b in teil)
        zeilen.append("%s %04x  %-47s  %s" % (richtung, start, hexteil, ascii_teil))
    return "\n".join(zeilen)


# v1.02: Absturzmeldung eines ESP32 (Guru Meditation, danach Reset mit der Boot-ROM-Zeile) wie auf dem UART
ABSTURZ_TEXT = (b"\r\nGuru Meditation Error: Core 1 panic'ed (LoadProhibited). Exception was unhandled.\r\n"
                b"Core 1 register dump:\r\n"
                b"PC      : 0x400d1234  PS      : 0x00060330  A0      : 0x800d5678  A1      : 0x3ffb1f70\r\n"
                b"Backtrace: 0x400d1234:0x3ffb1f50 0x400d5678:0x3ffb1f70\r\n"
                b"\r\nrst:0xc (SW_CPU_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)\r\n")

NAMEN_JE_ART = {  # v1.01: Beschreibung des Partnerports fuer webMLL (Erkennung wie bei einem echten Geraet)
    "nano": "USB-SERIAL CH340 (com0com, nur Test)",
    "uno": "Arduino Uno (com0com, nur Test)",  # v1.09
    "esp32": "CP2102 USB to UART (com0com, nur Test)",
    "pico": "Raspberry Pi Pico (com0com, nur Test)",  # v1.04
}


def _art_gruppe(art):
    """nano_old, nano_new, nano_full -> 'nano'; esp32, esp32s3, esp32_no_cfg -> 'esp32'; pico -> 'pico'; uno -> 'uno'; sonst None (kein Eintrag)."""
    if art.startswith("nano"):
        return "nano"
    if art.startswith("esp32"):
        return "esp32"
    if art in ("pico", "uno"):  # v1.04  # v1.09
        return art
    return None


def _partner_port(port):
    """Der Partner im com0com-Paar: CNCA<n> (COM40) gehoert zu CNCB<n> (COM41). Liefert None, wenn kein Paar gefunden wird."""
    import json
    import re
    import subprocess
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
    for e in eintraege:
        m = re.search(r"CNC([AB])(\d+)\s*\((COM\d+)\)", str(e.get("Name", "")))
        if m and m.group(3).upper() == port.upper():
            seite = "B" if m.group(1) == "A" else "A"
            for f in eintraege:
                m2 = re.search(r"CNC%s%s\s*\((COM\d+)\)" % (seite, m.group(2)), str(f.get("Name", "")))
                if m2:
                    return m2.group(1).upper()
    return None


def _namen_datei():
    """Datei com0com_test_namen.json im Datenordner von webMLL (userdata.data_dir: MLL_DATA_DIR, sonst der Standardordner)."""
    import userdata
    return os.path.join(userdata.data_dir(), "com0com_test_namen.json")


def _eintragen(name, partner, wert):
    """Eintrag des Partnerports in der Datei name (JSON, Anschluss -> Wert) im Datenordner setzen oder (wert None) entfernen. Andere Eintraege bleiben. True bei Erfolg."""
    import json
    if not partner:
        return False
    datei = os.path.join(os.path.dirname(_namen_datei()), name)
    daten = {}
    if os.path.isfile(datei):
        try:
            with open(datei, encoding="utf-8") as f:
                daten = json.load(f)
        except Exception:  # noqa: BLE001
            daten = {}
    if not isinstance(daten, dict):
        daten = {}
    if wert is None:
        if partner not in daten:
            return True
        del daten[partner]
    else:
        daten[partner] = wert
    tmp = datei + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:  # ohne BOM
        json.dump(daten, f, ensure_ascii=False)
    os.replace(tmp, datei)
    return True


def _partner_eintragen(partner, name, art, usb):
    """Das Fake fuer webMLL eintragen: Art, USB-Daten (FF.usb_daten oder None) und Name; mit lauter None wieder entfernen. Der Name zuletzt: er schaltet die Testanschluesse ein."""
    return _eintragen("com0com_test_arten.json", partner, art) and _eintragen("com0com_test_usb.json", partner, usb) and _eintragen("com0com_test_namen.json", partner, name)


def _offen_eintragen(port, an):
    """Fake-Anschluss (die Seite, an der das Fake laeuft) in com0com_fake_offen.json im Datenordner merken oder wieder entfernen.
    webMLL zeigt diese Anschluesse in der Geraeteauswahl als gesperrt. Andere Eintraege bleiben. Gibt True bei Erfolg."""
    import json
    datei = os.path.join(os.path.dirname(_namen_datei()), "com0com_fake_offen.json")
    liste = []
    if os.path.isfile(datei):
        try:
            with open(datei, encoding="utf-8") as f:
                liste = [str(x).upper() for x in json.load(f)]
        except Exception:  # noqa: BLE001
            liste = []
    port = str(port).upper()
    if an and port not in liste:
        liste.append(port)
    if not an:
        liste = [x for x in liste if x != port]
    tmp = datei + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:  # ohne BOM
        json.dump(sorted(set(liste)), f)
    os.replace(tmp, datei)
    return True


CFG_BLOB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Configuration", "dyn", "mllcfg.bin")


def _sig_aus_blob(pfad=CFG_BLOB):
    """Signatur aus dem Konfigurationskopf (Offset 36, 16 Zeichen), None wenn die Datei fehlt oder zu kurz ist."""
    try:
        with open(pfad, "rb") as f:
            kopf = f.read(FG.CFG_SIG_OFS + FG.CFG_SIG_LEN)
    except OSError:
        return None
    if len(kopf) < FG.CFG_SIG_OFS + FG.CFG_SIG_LEN:
        return None
    return kopf[FG.CFG_SIG_OFS:].decode("ascii", errors="replace")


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


def liste():
    """Uebersicht fuer --list: Geraete mit ihren Firmwarestaenden (* = ohne Angabe) und die Stoerungen."""  # v1.09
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
    parser = argparse.ArgumentParser(description="Fake-Geraet an einem COM-Port starten")
    parser.add_argument("--type", dest="art", default=None, choices=sorted(FG.KINDS),
                        help="Art des Geraets (Standard: nach --device, sonst nano_new)")
    parser.add_argument("--device", dest="geraet", default=None, choices=sorted(FF.GERAETE), help="Geraet: setzt --type und --fw (siehe --list)")  # v1.09
    parser.add_argument("--list", dest="liste", action="store_true", help="Geraete, Firmwarestaende und Stoerungen anzeigen")  # v1.09
    parser.add_argument("--bootmessage", dest="stand", default=None, choices=FF.STAENDE, type=str.upper,
                        help="Form von Bootmeldung und ~MLLINFO: V0 keine Antwort, V1 mit type, platform und ver, V2 auch mit hw= (Standard V2)")  # v1.09
    parser.add_argument("--bootloader", default=None, choices=FF.BOOTLOADER, help="Nur Geraete mit ATmega: alter (57600), neuer (115200) oder Full-Bootloader (Standard new; Uno nur full)")  # v1.09
    parser.add_argument("--variant", default=None, choices=list(FF.CHIPS["lm_esp32"]), help="Nur lm_esp32: Chip (Standard esp32)")  # v1.09
    parser.add_argument("--usbid", default=None, metavar="VID:PID", help="USB-Kennung statt der ueblichen des Geraets, z. B. 0403:6001; none = keine")  # v1.09
    parser.add_argument("--linux", action="store_true", help="USB-Texte (Beschreibung, Hersteller, Produkt) wie unter Linux statt wie unter Windows")  # v1.09
    parser.add_argument("--fault", dest="stoerung", action="append", default=[], choices=sorted(FF.STOERUNGEN), metavar="NAME",
                        help="Fehlverhalten, mehrfach moeglich (siehe --list)")  # v1.09
    parser.add_argument("--mllinfo", metavar="TEXT", default=None, help="Antwort auf ~MLLINFO: 'none' oder die ganze Zeile")  # v1.09
    parser.add_argument("--start-text", dest="startmeldung", metavar="TEXT", default=None, help="Antwort auf '#?': 'none' oder die ganze Zeile (mit '#?' am Anfang)")  # v1.09
    parser.add_argument("--boot-text", dest="bootmeldung", metavar="TEXT", default=None, help="Meldung nach dem Reset: 'none', 'debug' (Pico-Module, S88 Gateway) oder die ganze Zeile")  # v1.09
    parser.add_argument("--leds", default="20,1", help="LEDs je Kanal in der Startmeldung, z. B. 20,1")  # v1.09
    parser.add_argument("--erste-abfrage", action=argparse.BooleanOptionalAction, default=True, help="die erste Abfrage nach dem Oeffnen ist stumm (Nano) bzw. beschaedigt (ESP32/S3), wie im echten Geraet")  # v1.10
    parser.add_argument("--port", default=None, help="COM-Port des Fake, z. B. COM40")
    parser.add_argument("--ver", default=None, help="Version, die das Fake meldet (Standard: die des Firmwarestandes)")
    parser.add_argument("--boot-window", type=float, default=None,
                        help="Sekunden des Bootloader-Fensters nach dem Start (Standard %s)" % FG.BOOT_WINDOW)
    parser.add_argument("--boot", action="store_true",
                        help="Bootloader-Pakete als Hex protokollieren (ohne diesen Schalter keine Hex-Ausgabe)")
    parser.add_argument("--fw", default=None,
                        help="Typ der Firmware (type in ~MLLINFO), beim Pico auch ein freier Name. Standard LICHTMASCHINE; Servo-Software: PICOSERVO")  # v1.04/v1.05
    parser.add_argument("--sig", default=None,
                        help="Signatur der Firmware (16 Zeichen). Standard: aus Configuration/dyn/mllcfg.bin, sonst FAKE")
    parser.add_argument("--guru", dest="absturz", action="store_true",
                        help="ESP32: nach der ersten Antwort auf ~MLLINFO/~MLLCFG eine Absturzmeldung (Guru Meditation) senden und danach stumm bleiben")
    args = parser.parse_args(argv)
    if args.liste:  # v1.09
        print(liste(), flush=True)
        return 0
    if not args.port:
        parser.error("--port fehlt")
    art_g, fw_g = FF.GERAETE.get(args.geraet, ("nano_new", FF.LM))  # v1.09: --type und --fw gehen vor
    try:
        art_v = FF.hardware(args.geraet or "lm_nano", args.bootloader, args.variant)
    except ValueError as e:
        parser.error("%s" % e)
    if art_v and args.art:
        parser.error("--type schliesst --bootloader und --variant aus")
    args.art = args.art or art_v or art_g
    args.fw = args.fw or fw_g

    try:  # v1.09
        usb = FF.usb_daten(args.art, args.usbid, args.linux)
    except ValueError as e:
        parser.error("%s" % e)
    if args.boot_window is not None:
        FG.BOOT_WINDOW = args.boot_window
    sig = args.sig or _sig_aus_blob()
    if sig and len(sig) != FG.CFG_SIG_LEN:
        parser.error("--sig braucht genau %d Zeichen" % FG.CFG_SIG_LEN)
    if args.absturz and not args.art.startswith("esp32"):  # v1.06
        parser.error("--guru gilt nur fuer ESP32-Arten (esp32, esp32s3, esp32_no_cfg)")
    try:
        dev = FG.FakeDevice(args.art, ver=args.ver, sig=sig, fw=args.fw, stand=args.stand, stoerungen=args.stoerung, mllinfo=args.mllinfo,
                            startmeldung=args.startmeldung, bootmeldung=args.bootmeldung, leds=args.leds, erste_abfrage=args.erste_abfrage)  # v1.09  # v1.10
    except ValueError as e:
        parser.error("%s" % e)
    gruppe = _art_gruppe(args.art)  # v1.06: vor der Schleife, die ihn braucht
    if dev.cfg:  # v1.09
        print("Signatur der Firmware: %s (%s)" % (dev.sig, "--sig" if args.sig else "aus mllcfg.bin" if sig else "Standard FAKE"), flush=True)
    try:
        seite = serial.Serial(args.port, 115200, timeout=0.05, write_timeout=0.5)  # v1.09: write_timeout, siehe senden()
    except serial.SerialException as e:  # v1.06: Klartext statt Traceback (Port belegt, nicht vorhanden)
        print("Anschluss %s laesst sich nicht oeffnen: %s" % (args.port, e), file=sys.stderr, flush=True)
        return 1
    print("Fake '%s' (%s%s) auf %s, Version %s%s (Strg+C beendet)" % (args.art, dev.fw, ", Stand %s" % dev.stand if dev.stand else "", args.port, dev.ver or "-",
                                                                  ", Stoerung: %s" % ", ".join(args.stoerung) if args.stoerung else ""), flush=True)  # v1.04: Firmwaretyp
    if dev.nano:
        print("Hinweis: com0com meldet die Baudrate der Gegenseite nicht, das Fake prueft sie nicht (Bootloader %d Baud)." % dev.speed, flush=True)

    abgestuerzt = [False]  # v1.02: --absturz: nach der Absturzmeldung antwortet das Fake nicht mehr
    letzte = bytearray()  # v1.03: die letzten Bytes des Empfangs (webMLL sendet den Befehl Zeichen fuer Zeichen)
    beenden = threading.Event()  # v1.06: die Schleife ist zu Ende (Fehler); das Hauptprogramm beendet sich dann

    def senden(daten):
        """Zur Gegenseite schreiben. Ist ihr Anschluss zu, wartet com0com: nach der Zeitgrenze sind die Daten verloren, wie bei einem Geraet, dem niemand zuhoert."""  # v1.09
        try:
            seite.write(daten)
        except serial.SerialTimeoutException:
            print("   (niemand hat den Anschluss der Gegenseite offen: %d Bytes verworfen)" % len(daten), flush=True)

    def schleife():
        letzter_dsr = False
        letzter_cts = False
        boot_antwort = True  # die Boot-ROM-Zeile 'rst:...' beim Start gehoert zu den Boot-Meldungen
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
                sig_neu = sig_nach_flash(dev, args.sig)  # v1.06: nur nach beschriebenem Flash
                if sig_neu:
                    print("Signatur der Firmware jetzt %s (aus mllcfg.bin), gespeicherte Konfiguration geloescht" % sig_neu, flush=True)
                print("RTS-Reset erkannt: ROM-Bootloader verlassen, Anwendung startet", flush=True)
                dev.reset()
                boot_antwort = True
            letzter_cts = cts
            # pyserial read(n) wartet auf n Bytes oder den Timeout: nur lesen, was schon da ist (sonst 50 ms je Paket)
            wartend = seite.in_waiting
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
                # die Baudrate der Gegenseite ist ueber com0com nicht zu sehen: der Bootloader nimmt die eigene (v1.06)
                dev.receive(data, dev.speed or seite.baudrate)
                letzte.extend(data); del letzte[:-64]  # v1.03
                boot_antwort = boot
            if not dev.rx:  # v1.09: Bootmeldung der Anwendung nach dem Bootloader, verzoegerte Antworten
                dev.takt()
                if dev.rx:
                    boot_antwort = False
            if dev.rx:
                if args.boot or not boot_antwort:
                    print(hexdump("->", bytes(dev.rx)), flush=True)
                senden(bytes(dev.rx))
                dev.rx.clear()
                # v1.02: --absturz: die Verbindung ist mit der Antwort auf ~MLLINFO/~MLLCFG hergestellt, danach der Absturz
                if args.absturz and gruppe == "esp32" and not abgestuerzt[0] and (b"~MLLINFO" in letzte or b"~MLLCFG" in letzte):  # v1.03
                    abgestuerzt[0] = True
                    time.sleep(0.2)
                    senden(ABSTURZ_TEXT)
                    print("Guru-Meldung gesendet (--guru): das Geraet antwortet nicht mehr", flush=True)

    fehler = []  # v1.06: gefuellt, wenn die Schleife mit einem Fehler endet (Rueckgabewert 1)

    def pumpe():
        try:
            schleife()
        except Exception as e:  # noqa: BLE001
            fehler.append(e)
            print("FEHLER im Fake, es beendet sich:", flush=True)  # v1.06: nicht mehr still als Zombie weiterlaufen
            traceback.print_exc()
        finally:
            beenden.set()

    # Beschreibung des Partnerports eintragen, damit webMLL das Fake als Nano, ESP32 oder Pico erkennt
    partner = None
    eingetragen = False
    if gruppe or usb:
        partner = _partner_port(args.port)
        if partner:
            name = NAMEN_JE_ART.get(gruppe) or "%s (com0com, nur Test)" % usb["description"]
            eingetragen = _partner_eintragen(partner, name, args.art, usb)  # v1.08: mit der Art (alt/neu/Full)  # v1.09: fuer jedes Geraet, mit USB-Kennung
            print("webMLL-Anschluss %s: Name '%s', %s eingetragen (%s)" % (
                partner, name, "USB %s '%s'" % (usb["usbid"], usb["description"]) if usb else "keine USB-Kennung", os.path.dirname(_namen_datei())), flush=True)
        else:
            print("Kein com0com-Partner zu %s gefunden: kein Name eingetragen" % args.port, flush=True)
    _offen_eintragen(args.port, True)  # v1.07: die eigene Seite ist belegt (webMLL zeigt sie als gesperrt)

    def _beenden_signal(signum, frame):
        raise KeyboardInterrupt  # v1.06: wie Strg+C, damit der Name wieder entfernt wird

    for signame in ("SIGTERM", "SIGBREAK"):
        if hasattr(signal, signame):
            try:
                signal.signal(getattr(signal, signame), _beenden_signal)
            except ValueError:  # nicht im Hauptthread
                pass

    dev.rx.clear()  # v1.09: sonst kaeme die Bootmeldung zweimal (Einschalten in FakeDevice und dieser Reset)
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
        faden.join(2)  # v1.09: erst schliessen, wenn die Schleife zu Ende ist (sonst meldete sie beim Beenden manchmal faelschlich einen Fehler)
        seite.close()
        _offen_eintragen(args.port, False)  # v1.07: der Anschluss ist wieder frei
        if eingetragen:
            _partner_eintragen(partner, None, None, None)  # eigenen Eintrag wieder entfernen
            print("Name fuer %s entfernt" % partner, flush=True)
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
