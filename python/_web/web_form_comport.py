# Datei-Version: 1.65 (2026-12-22) - web_form_comport.py
# ----------------------------------------------------------------------------------------------
# Name:           web_form_comport.py
# Path:           _web/web_form_comport.py
# Version:        1.65
# Last Update:    2026-12-22
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.65  2026-12-22  Testwerkzeug: Anschluesse laufender Fakes (com0com_fake_offen.json) stehen gesperrt in der Liste. Zeilen mit '# v1.65'
#   1.64  2026-12-22  type SICHERUNGSVERTEILER wird als 'Sicherungsverteiler' angezeigt (OTHER_TYPE_NAMES). Zeilen mit '# v1.64'
#   1.63  2026-12-21  Geräteauswahl: eine generische Regel (web_device_rules) statt Sonderfällen. SelectDevice(key, storedPort, allowIdentityChange, allowDeviceKeyChange) steuert sie; SelectPicoDevice ruft sie auf. Die Gruppe des key steht zuerst (Geräte, deren Regel-Sets (detectionRules) passen und deren Identität (~MLLINFO) stimmt oder nicht ermittelt werden kann), andere MobaLedLib Geräte stehen bei gleicher Hardware dabei (wählbar mit allowIdentityChange, OK fragt nach, der Text nennt das gesuchte Gerät). 'Unbekannte Ports anzeigen' gilt in allen Auswahlen: Geräte anderer Hardware stehen in ihrer Gruppe (bei der LichtMaschine wählbar, OK fragt nach dem Gerät), Anschlüsse ohne Regel in 'Unbekannt' (ohne Abfrage). Der gespeicherte Anschluss ist von der Regelprüfung ausgenommen. Ein bestätigter Identitätswechsel wird gemerkt (Set_Foreign_Confirmed). Nano: nur '#?' (Query_Nano_Device), die klassische Antwort oder ~MLLINFO; Blinken mit ~MLLIDENT nach der Hardware des Geräts (auch in der Firmware-Auswahl des Pico), sonst mit 50 Baud ohne Reset; Bootloader-Abfrage (Reset!) erst bei OK und für jedes ATMEGA-Gerät; das Bild folgt dem gewählten Gerät. Zeilen mit '# v1.63'
#   1.62  2026-12-20  Typ-Spalte der Geräteauswahl 160 px statt 90 px, damit Typen wie ESP32-S3 oder ZUGZIELANZEIGER ohne Umbruch in die Zeile passen. Zeilen mit '# v1.62'
#   1.61  2026-12-17  Geräteauswahl der LichtMaschine: Der Typ des Blatts wird zuerst gesucht. Geräte anderer Typen (Classic, Pro, Pico) und unbekannte Anschlüsse erscheinen nur mit 'Unbekannte Ports anzeigen'; bei OK fragt ein Dialog, welche LichtMaschine es sein soll (nur die, die die USB-Kennung laut devices.detect zulässt, Namen wie im Menü der Hardware Optionen). Abbrechen lässt die Liste offen; OK stellt den Typ um und speichert das Gerät im Blatt. Gemeinsamer Dialograhmen ask_dialog. Zeilen mit '# v1.61'
#   1.60  2026-12-16  Chip-Prüfung (esptool) über die gemeinsame Funktion web_serial.verify_esp32_chip (unter der Anschluss-Sperre, einmal je Anschluss; dieselbe Prüfung macht das Verbinden, wenn die Info ausbleibt): kein PermissionError mehr, wenn gleichzeitig ein Befehl an den Anschluss geht. Zeilen mit '# v1.60'
#   1.59  2026-12-15  LichtMaschine Pro mit ESP32-S3: bei OK stellt _apply_esp32_chip die Build-Optionen nach dem Chip des gewaehlten Anschlusses ein (USB-Kennung, headless_usb_detect.chip_for_port); der Anwender waehlt weiter nur LichtMaschine Pro; die Spalte Typ der Geraeteauswahl zeigt ESP32-S3 statt ESP32: nach platform=ESP32S3 in ~MLLINFO (Firmware), sonst nach der USB-Kennung 303A (_port_chips); bei einem Wechsel des Anschlusses prueft esptool den Chip einmal (_verify_esp32_chip); hat die Firmware schon auf ~MLLINFO geantwortet (platform=ESP32 oder ESP32S3), entfaellt esptool, es bleibt der Fallback ohne Antwort. Zeilen mit '# v1.59'
#   1.58  2026-12-15  Geraeteauswahl der Lichtmaschine: der gespeicherte Anschluss steht nur noch als Zeile 'offline' in der Liste, wenn kein waehlbares Geraet angeschlossen ist (sonst verwirrt ein nicht angestecktes Geraet). Zeilen mit '# v6.32'
#   1.57  2026-11-30  Schreibweise LichtMaschine statt Lichtmaschine in allen Texten und Ausgaben (webmobaledlib 5.74). Zeilen mit '# v5.74'
#   1.56  2026-11-28  Geraeteauswahl der Lichtmaschine: zusaetzlich zur Plattform muss der Anschluss zu einem Regel-Set passen, auf das eine Lichtmaschine mit dem Haupttyp des
#                     Blattes verweist (devices.detect; zum Beispiel beim Uno nur das Set Uno, bei Classic AM328). Der gespeicherte Anschluss bleibt immer in der Liste.
#                     Neu: _port_sets, _detect_sets. Zeilen mit '# v1.56'
#   1.55  2026-11-28  Geraeteauswahl der Lichtmaschine: Bild der Lichtmaschine des Blattes (devices.image, web_form_options.sheet_device_key/device_image; bei Uno vorher das
#                     Bild der Classic); anderes MobaLedLib Geraet gewaehlt: Bild seiner Plattform. Ohne Bild leere Flaeche, kein Rueckfall auf das Bild des Aufrufers.
#                     Bildflaeche immer gleich gross (w-48 x 9rem), Bild eingepasst. Pico mit WLAN wie bisher. Zeilen mit '# v1.55'
#   1.54  2026-11-27  Lichtmaschine Pico: andere MobaLedLib Geraete sind waehlbar (Gruppe heisst nur noch 'Andere MobaLedLib Geraete'); OK fragt dann nach (Sicherheitsabfrage
#                     'Anderes MobaLedLib Gerät verwenden?', Vorgabe Nein, Nein laesst den Dialog offen). Sie werden nie von selbst gewaehlt (neu angesteckt, Vorauswahl).
#                     Neu: _needs_confirm, confirm_other. Zeilen mit '# v1.54'
#   1.53  2026-11-27  Lichtmaschine Pico: die Gruppe 'Andere MobaLedLib Geraete - nicht als Lichtmaschine waehlbar' (Servo-, Sound-Module ... laut ~MLLINFO) erscheint wieder
#                     unter den Pico-Geraeten; ihre Zeilen bleiben nicht waehlbar. Bei Classic und Pro fehlt sie weiter. Zeilen mit '# v1.53'
#   1.52  2026-11-27  Die USB-Kennung bestimmt den Typ nicht sicher (Uno und Nano, Original und Clone haben dieselben Chips): die Geraeteauswahl der Lichtmaschine zeigt nur noch Geraete
#                     des Haupttyps, der in den Hardware Optionen eingestellt ist (Classic, Uno, Pro, Pico). Die Gruppen anderer Typen und 'Andere MobaLedLib Geraete' entfallen, ein Klick
#                     stellt den Typ des Blattes nicht mehr um; ein unbekannter Anschluss gilt bei OK als Geraet des eingestellten Typs (keine Typabfrage). Uno: keine Bootloader-Abfrage,
#                     Anzeige 'Uno'. Die Firmware-Auswahl (_fw_mode) bleibt unveraendert. Die schwache Nano-Erkennung (USB Serial Port, tty) und die Erkennung eines Pico-Geraets
#                     kommen aus den Regeln detectionRules (csv/Lichtmaschinen_prop.json, headless_usb_detect). Zeilen mit '# v1.52'
#   1.51  2026-11-26  Die Gruppe 'Andere MobaLedLib Geraete' bestimmt wieder der type (v1.50, isCentral, entfaellt). Das Bild der Geraeteauswahl kommt, wenn vorhanden, aus der Liste platforms in csv/Lichtmaschinen_prop.json (Plattform des gewaehlten Geraets laut ~MLLINFO); sonst wie bisher. Zeilen mit '# v1.51'
#   1.50  2026-11-26  (entfallen, siehe 1.51) Die Gruppe 'Andere MobaLedLib Geraete - nicht als Lichtmaschine waehlbar' bestimmt isCentral der gemeldeten Plattform (csv/Lichtmaschinen_prop.json, M07_COM_Port_New 1.26) statt allein den type. Zeilen mit '# v1.50'
#   1.49  2026-11-26  Firmware-Auswahl: ein gefundenes Geraet mit derselben Plattform wie die gewaehlte Firmware (platform aus ~MLLINFO) wird bevorzugt vorgewaehlt, solange der Anwender nicht selbst gewaehlt hat (SelectPicoDevice(platform=...)). Zeilen mit '# v1.49'
#   1.48  2026-11-26  Firmware-Auswahl: das Kontrollkaestchen Unbekannte Ports anzeigen ist wie in der normalen Geraeteauswahl zunaechst aus (v1.46 hatte es eingeschaltet). Zeilen mit '# v1.48'
#   1.47  2026-11-26  Der Platzhalter COM? (kein Geraet eingetragen) steht nicht mehr als Zeile in der Liste und ist nie gewaehlt; OK ohne gewaehltes Geraet aendert das Blatt nicht (wirkt wie Abbrechen). Zeilen mit '# v1.47'
#   1.46  2026-11-26  Firmware-Auswahl: das Kontrollkaestchen Unbekannte Ports anzeigen ist aktiv (auch Geraete, die keinem Typ zugeordnet werden koennen); bei der Gruppe Andere MobaLedLib Geraete entfaellt das Bild rechts. Zeilen mit '# v1.46'
#   1.45  2026-11-26  Geraeteauswahl fuer die Firmware-Installation des Pico (SelectPicoDevice, _fw_mode): nur Pico-Geraete (USB-Kennung 2E8A) werden gelistet, auch solche mit unbekannter Firmware und andere MobaLedLib Geraete (Servo-Module) sind waehlbar; das Blatt (Zentralentyp, Build Optionen, Anschluss) bleibt unveraendert. Zeilen mit '# v1.45'
#   1.44  2026-11-26  Pico: hinter der USB Kennung steht die Seriennummer ('Serielles USB-Geraet (COM5) E6616...'). Zeilen mit '# v1.44'
#   1.43  2026-11-26  Nano: der Bootloader (alt/neu/Full) des gewaehlten Geraets wird im Hintergrund ermittelt (Query_Nano_Bootloader), steht im Typ ('Nano neu') und wird bei OK in die Geraeteoptionen eingetragen. Zeilen mit '# v1.43'
#   1.42  2026-11-26  Geraeteauswahl: Pfeil rauf/runter waehlt das vorige/naechste Geraet der Liste (ui.keyboard). Zeilen mit '# v1.42'
#   1.41  2026-11-26  type PICOSOUND wird als 'Sound', PICO2X3 als '2x3', PICOSERVO als 'Servo' angezeigt (OTHER_TYPE_NAMES). Zeilen mit '# v1.41'
#   1.40  2026-11-26  Ein Geraet mit type in '~MLLINFO' (ausser LICHTMASCHINE) gehoert zu 'Andere MobaLedLib Geraete'; ein unbekannter type-String wird als Typ angezeigt. Zeilen mit '# v1.40'
#   1.39  2026-11-25  Von einem anderen Programm belegter Anschluss: Typ 'blockiert', bei Auswahl die Meldung 'Das Gerät wird von einem anderen Programm benutzt' (vorhandener Text); blockierte Anschluesse werden weiter geprueft. Zeilen mit '# v1.39'
#   1.38  2026-11-25  Meldung 'Kein COM Port erkannt' erscheint nicht mehr, wenn angeschlossene Geraete in der Liste stehen; ein offline gespeicherter Anschluss wird nur gewaehlt, wenn kein Geraet angeschlossen ist. Zeilen mit '# v1.38'
#   1.37  2026-11-25  Kennzeichen Device_Dialog_Open (M07_COM_Port_New) waehrend der Dialog offen ist. Zeilen mit '# v1.37'
#   1.36  2026-11-25  Jede Typ-/Versionsabfrage steht mit Ergebnis und Dauer im Protokoll (vorher nur ueber 100 ms). Zeilen mit '# v1.36'
#   1.35  2026-11-25  Hinweis 'OK, wenn die LEDs am richtigen Gerät schnell blinken.' entfaellt im Dialog (Text der Board-Ansicht leer). Zeilen mit '# v1.35'
#   1.34  2026-11-25  Typ- und Versionserkennung laeuft bei jedem Oeffnen des Dialogs neu (auch die gemerkten Servo-Module in M07.SERVO_PORTS werden verworfen). Zeilen mit '# v1.34'
#   1.33  2026-11-25  Versionsabfrage fuer Nano/Uno (Gruppe Classic) mit '#?' (Query_Nano_Info); Typ 'Nano' erst nach positiver Antwort, davor 'unbekannt'. Zeilen mit '# v1.33'
#   1.32  2026-11-25  Typ der ESP32/Pico-Zeilen ist zuerst 'unbekannt' und wird nur bei positiver Antwort der Firmware gesetzt (ESP32 / Pico). Zeilen mit '# v1.32'
#   1.31  2026-11-25  Typ wird erst nach dem letzten erfolglosen Versuch 'unbekannt' (vorher gleich nach der ersten Abfrage); erster Wiederholungsversuch nach 3 s. Zeilen mit '# v1.31'
#   1.30  2026-11-25  Dialog oeffnet sofort nach der USB-Erkennung; Typ und Version werden im Hintergrund nachgeladen (eine Warteschlange, gewaehlte Zeile zuerst). Abfragen dauern ueber 100 ms: Eintrag im Protokoll. Zeilen mit '# v1.30'
#   1.29  2026-11-25  Servo-Module werden auch abgefragt, wenn sie beim erneuten Oeffnen des Dialogs schon als Servo bekannt sind (Version fehlte). Zeilen mit '# v1.29'
#   1.28  2026-11-25  Pico ohne Firmware-Antwort bleibt in der Gruppe Pico; nur der Typ in der Zeile heisst 'unbekannt'. Zeilen mit '# v1.28'
#   1.27  2026-11-25  Pico ohne Firmware-Antwort wird als 'unbekannt' gefuehrt (nicht als Pico). Zeilen mit '# v1.27'
#   1.26  2026-11-25  Blauer Hinweistext (Version) in der Zeile entfernt; die Version steht in der Spalte Version. Zeilen mit '# v1.26'
#   1.25  2026-11-25  Geraeteliste: Abfrage von ~MLLINFO wird nach 10 s wiederholt (hoechstens 3 Versuche, z. B. wenn das Geraet gerade rebootet hat); Spalten als CSS-Raster, damit Kopfzeile und Zeilen untereinander ausgerichtet sind. Zeilen mit '# v1.25'
#   1.24  2026-11-25  Letzte Spalte heisst 'USB Kennung' (Bezeichnung des Anschlusses, z. B. 'Silicon Labs CP210x USB to UART Bridge (COM3)'). Zeilen mit '# v1.24'
#   1.23  2026-11-25  Spalte USB-ID entfernt. Zeilen mit '# v1.23'
#   1.22  2026-11-25  Hinweis je Geraet: nur die Version (V5.28), wie beim Servo-Modul. Zeilen mit '# v1.22'
#   1.21  2026-11-25  Hinweis je Geraet: statt Firmware-Signatur und Konfigurationsstatus die webMLL-Version, mit der die Firmware gebaut wurde ('gebaut mit webMLL 5.28'). Zeilen mit '# v1.21'
#   1.20  2026-11-25  Geraeteliste: feste Spalten Typ, Port, USB-ID (VID:PID), Version (aus ~MLLINFO) und Bezeichnung, untereinander ausgerichtet. Firmware-Text als Hinweis an der Version. Zeilen mit '# v1.20'
#   1.19  2026-11-25  PicoServo-Tiny (Servo-Modul) wird erkannt: antwortet er auf '~MLLINFO' mit 'type=PICOSERVO ver=...', steht er in der Geraeteliste in der Gruppe
#                     'Servo-Module (nicht waehlbar)' mit Version; er ist nicht als Lichtmaschine waehlbar (kein Auswahl, kein Blinken, kein Typwechsel). Zeilen mit '# v1.19'
#   1.18  2026-11-25  Geraeteliste: ESP32 und Pico werden nach der Erkennung im Hintergrund per '~MLLCFG INFO' abgefragt; die Firmware-Signatur und der Konfigurationsstatus
#                     werden in der Zeile des Geraets nachgetragen (ohne die Liste neu aufzubauen). Antwort fehlt: 'keine Firmware-Antwort' (je Anschluss nur eine Abfrage).
#                     Zeilen mit '# v1.18'
#   1.17  2026-11-25  Korrektur zu 1.16: Name des Anschlusses steht wieder in der Liste; entfallen ist nur die Statuszeile ueber der Liste (Name des gewaehlten Anschlusses).
#                     Fehlermeldungen (z. B. 'Kein COM Port erkannt') erscheinen weiter. Zeilen mit '# v1.17'
#   1.16  2026-11-25  Geräteauswahl: einleitender Satz ('Es wird der COM Port überprüft ...') und Name des Anschlusses (z. B. 'Silicon Labs CP210x ...') entfallen,
#                     Liste doppelt so hoch (520 px), Typabfrage mit OK links und Abbrechen rechts (mll-default/mll-cancel). Zeilen mit '# v1.16'
#   1.15  2026-11-25  Weitere Texte: 'OK, wenn die LEDs am richtigen Gerät schnell blinken.', 'Kein Gerät gefunden. Bitte das Gerät per USB anschließen.' Zeilen mit '# v1.15'
#   1.14  2026-11-25  Texte des Dialogs der Lichtmaschine: 'an dem die Lichtmaschine angeschlossen ist', 'Gefundene Geräte', Hinweis zur Liste (statt Pfeiltasten);
#                     roter Hinweis 'Tipp: Der ausgewählte Arduino blinkt schnell' entfernt. Zeilen mit '# v1.14'
#   1.13  2026-11-25  Protokoll und Board-Variante wieder aus dem Dialog entfernt: sie stehen jetzt auf der Hauptseite (Optionen, Reiter Lichtmaschine); der Dialog ist nur noch die Auswahlliste
#   1.12  2026-11-25  (v1.13 entfallen) Board-Variante (Nano alt/neu/Full, Uno) im unteren Bereich des Dialogs (kommt aus dem Reiter Lichtmaschine der Optionen); find_image() auf Modulebene
#   1.11  2026-11-25  Dialog der Lichtmaschine neu (Zeilen mit '# v1.11'): Liste aller gefundenen Boards gruppiert nach Classic / Pro / Pico mit Typ und Anschluss; das im Blatt
#                     eingestellte Board steht immer drin (offline, wenn es nicht am USB haengt); 'Unbekannte Ports' (Vorgabe aus) fuegt die Gruppe 'unbekannt' hinzu, beim OK
#                     wird der Typ abgefragt; Bild rechts folgt der Auswahl.
#                     Die anderen Dialoge (rechter Arduino, ISP, WLAN) bleiben unveraendert.
#   1.02  2026-10-15  Web-Ersatz fuer Select_COM_Port_Userform (Original, nicht erfasst)
#   1.09  2026-11-22  Issue 37: nach dem Wechsel des Boards ueber 'Andere Typen' werden Bild, Beschreibungstext und roter Hinweis des Dialogs neu gesetzt
#   1.08  2026-11-19  Bilddatei unabhaengig von Gross- und Kleinschreibung suchen (LED_Image heisst LED_image.png: unter Linux und auf dem Pi fehlte das Bild; Issue 27, Juergen)
#   1.07  2026-11-14  'Andere Typen' anklickbar: Rueckfrage, Typwechsel (zuletzt benutzte Variante), Anschluss waehlen; Abbrechen stellt den alten Typ wieder her
#   1.06  2026-11-14  Zeile 'Andere Typen: COM3(ESP32), COM5(Pico)' wie in Excel
#   1.03  2026-10-21  Update_SpinButton: ohne offenen Dialog den Zeitgeber der blinkenden LEDs beenden (stand 10 Minuten lang auf COM6 und blockierte esptool)
#   1.04  2026-10-26  Unbekannte Ports anzeigen ist unter Linux und macOS nur noch an, wenn kein bekannter Anschluss (zum Beispiel ttyUSB0) gefunden wird
#   1.05  2026-10-28  neu angeschlossenes Geraet wird gewaehlt (0 = keine Vorgabe, Anschluss am Ende der Liste); Protokollzeile bei Aenderung der Anschlussliste
#   1.10  2026-11-23  Identify (Juergen Winkler): ESP32/Pico: beim Wechsel des Anschlusses '~MLLIDENT 0' an den alten und '~MLLIDENT 1' an den neuen Anschluss, '~MLLIDENT 0' beim Schliessen
#                     des Dialogs und wenn kein Anschluss mehr da ist (_old_comport). Zeilen mit '# v1.10'
# ----------------------------------------------------------------------------------------------
"""Web-Ersatz fuer proggen/Select_COM_Port_Userform.py (Auswahl des Arduino/Pico-Ports).

WebSelectComPort erbt von CSelect_COM_Port_UserForm und ersetzt ShowDialog, Update_SpinButton und
Show_Status. Wichtig ist das Zusammenspiel mit M07: Waehrend der Dialog offen ist, ruft ein Zeitgeber
(__Blink_Arduino_LED) jede Sekunde Update_SpinButton() und Show_Status() auf, um die Liste der Ports und
die Statusmeldung zu aktualisieren und die LEDs des gewaehlten Arduinos blinken zu lassen. Diese
Aufrufe kommen aus einem Hintergrund-Thread und werden hier per call_soon_threadsafe in den Browser
uebertragen.

Die Hinweistexte werden aus dem Quelltext des Originals gelesen (ast).
"""
from __future__ import annotations

import ast
import inspect
import logging
import os
import sys
import textwrap
import threading  # v1.30

from _web import web_dialogs as wd
import serial_transport as ST  # Testordner: eine Quelle der Anschlussliste (list_com_ports)
try:  # v1.54
    from _web.web_i18n import tr as _wtr  # v1.54: Uebersetzer der Oberflaeche (Katalog csv/Web_Languages.csv) fuer neue Texte
except ImportError:                                   # aeltere Installation ohne web_i18n.py  # v1.54
    def _wtr(text, **values):  # v1.54
        return text.format(**values) if values else text  # v1.54

logger = logging.getLogger(__name__)

OTHER_TYPE_NAMES = {"PICOSERVO": "Servo", "PICOSOUND": "Sound", "PICO2X3": "2x3", "LICHTMASCHINE": "LichtMaschine", "SICHERUNGSVERTEILER": "Sicherungsverteiler"}  # v1.41  # v1.64: type aus '~MLLINFO' -> Anzeige in der Spalte Typ; unbekannte type-Strings werden unveraendert angezeigt

def _possible_devices(cp):  # v1.61: LichtMaschinen (key, Name, Haupttyp) laut devices.detect (Schluessel wie Spalte 'LichtMaschinen' der Liste der USB Geraete, web_usb_list._row); Name und Reihenfolge wie im Menue der Hardware Optionen (web_form_options.device_groups); leer = unbekannt
    from headless import headless_usb_detect as UD
    from _web import web_form_options as WO
    weak = not UD.devices_for_port(cp)  # wie web_usb_list: nur ohne normalen Treffer die schwachen Filter
    keys = set(UD.devices_for_port(cp, weak=weak))
    return [d for d in WO.device_list() if d[0] in keys]  # v1.61


def harvest_hints(Base) -> dict:
    """Hint_Label_text-Zuweisungen (Linux/Mac, Windows, WLAN) und Text des Kontrollkaestchens."""
    out = {"hints": [], "unknown": None}
    src = textwrap.dedent(inspect.getsource(Base.ShowDialog))
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Attribute) \
                and node.targets[0].attr == "Hint_Label_text":
            call = node.value
            if isinstance(call, ast.Call) and call.args and isinstance(call.args[0], ast.Constant):
                out["hints"].append(call.args[0].value)
        if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "Checkbutton":
            for kw in node.keywords:
                if kw.arg == "text" and isinstance(kw.value, ast.Call) and kw.value.args \
                        and isinstance(kw.value.args[0], ast.Constant):
                    out["unknown"] = kw.value.args[0].value
    out["hints"].sort(key=lambda s: 0)           # Reihenfolge des Quelltextes beibehalten
    return out


def split_buttons(buttons: str) -> list[tuple[int, str]]:
    """'H Hallo; A Abbruch; O Ok' -> [(1, 'Hallo'), (2, 'Abbruch'), (3, 'Ok')]; leere Eintraege entfallen."""
    res = []
    for i, b in enumerate(buttons.split(";"), start=1):
        b = b.strip()
        if len(b) >= 3 and b[1] == " ":
            res.append((i, b[2:]))
    return res


def find_image(picture: str) -> str:  # v1.12: Web-Pfad der Bilddatei (ohne Beachtung der Gross-/Kleinschreibung), "" wenn es sie nicht gibt
    try:
        folder = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), "images")
        wanted = (picture + ".png").lower()
        found = next((f for f in os.listdir(folder) if f.lower() == wanted), None)
    except OSError:
        found = None
    return "/mll_images/" + found if found else ""


# ------------------------------------------------------------------ Dialog (Event-Loop)
async def _comport_async(form, spec):
    from nicegui import ui
    with wd._bridge["client"]:
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[900px] max-w-full"):
            with ui.row().classes("no-wrap w-full items-start"):
                with ui.column().classes("grow gap-2"):
                    ui.label(spec["title"]).classes("text-h6")
                    # ui.label(spec["text"]).style("white-space: pre-line")  # v1.09 (entfallen)
                    text_lbl = ui.label(spec["text"]).style("white-space: pre-line")  # v1.09: Referenz fuer den Boardwechsel
                    status = ui.label("").classes("text-grey-8").style("white-space: pre-line")
                    error = ui.label("").classes("text-red-8 text-bold").style("white-space: pre-line")
                    error.set_visibility(False)
                    sel = chk = avail = other_box = None  # v1.07
                    if spec["show_port"]:
                        sel = ui.select(spec["ports"], value=spec["port"], label="COM Port").props("outlined dense").classes("w-80")
                        chk = ui.checkbox(spec["unknown_text"], value=spec["show_unknown"])
                        avail = ui.label(spec["avail"]).classes("text-caption").style("white-space: pre-line")
                        other_box = ui.row().classes("items-center gap-1 text-caption")  # v1.07: Andere Typen, anklickbar
                        ui.label(spec["hint"]).style("white-space: pre-line")
                with ui.column().classes("items-end gap-2").style("min-width: 200px"):
                    # if spec["red_hint"]:  # v1.09 (entfallen)
                    #     ui.label(spec["red_hint"]).classes("text-red-8").style("white-space: pre-line")  # v1.09 (entfallen)
                    # if spec["image"]:  # v1.09 (entfallen)
                    #     ui.image(spec["image"]).classes("w-48")  # v1.09 (entfallen)
                    red_lbl = ui.label(spec["red_hint"] or "").classes("text-red-8").style("white-space: pre-line")  # v1.09: immer anlegen, damit der Boardwechsel sie aendern kann
                    red_lbl.set_visibility(bool(spec["red_hint"]))  # v1.09
                    img = ui.image(spec["image"] or "").classes("w-48")  # v1.09
                    img.set_visibility(bool(spec["image"]))  # v1.09
            with ui.row().classes("justify-end w-full"):
                for n, text in spec["buttons"]:
                    ui.button(text, on_click=lambda n=n: dlg.submit(n)).props("" if n == 3 else "outline").classes(
                        "mll-default" if n == 3 else ("mll-cancel" if n == 2 else ""))

            if sel is not None:
                def on_sel(e):
                    form._sel_index = spec_ports()[0].index(e.value) if e.value in spec_ports()[0] else form._sel_index
                sel.on_value_change(on_sel)
                chk.on_value_change(lambda e: setattr(form, "_show_unknown", bool(e.value)))

            def spec_ports():
                return (list(sel.options) if sel is not None else [],)

            async def on_pick(dev, typ):  # v1.07: Klick auf einen Anschluss anderen Typs: nachfragen, Typ wechseln, Anschluss waehlen
                with wd._bridge["client"]:
                    with ui.dialog().props("persistent") as d, ui.card():
                        ui.label(spec["switch_text"].replace("%1", typ).replace("%2", dev)).style("white-space: pre-line")
                        with ui.row().classes("justify-end w-full"):
                            ui.button(spec["no_text"], on_click=lambda: d.submit(False)).props("outline")
                            ui.button(spec["yes_text"], on_click=lambda: d.submit(True))
                    yes = await d
                    wd.safe_delete(d)
                if yes and form._switch_type(typ):
                    ports_, port_, avail_ = form._compute(dev)
                    sel.set_options(ports_, value=dev if dev in ports_ else (port_ if port_ in ports_ else None))
                    avail.set_text(avail_)
                    render_other()
                    if spec.get("main_col"):  # v1.09: Issue 37: Bild, Text und roter Hinweis zum neuen Board
                        try:  # v1.09
                            view = form._board_view()  # v1.09
                            text_lbl.set_text(view["text"])  # v1.09
                            red_lbl.set_text(view["red_hint"])  # v1.09
                            red_lbl.set_visibility(bool(view["red_hint"]))  # v1.09
                            img.set_source(view["image"])  # v1.09
                            img.set_visibility(bool(view["image"]))  # v1.09
                        except Exception:                                   # noqa: BLE001  # v1.09
                            logger.exception("Port-Auswahl: Anzeige nach dem Boardwechsel nicht aktualisiert")  # v1.09

            def render_other():  # v1.07
                if other_box is None:
                    return
                other_box.clear()
                items = getattr(form, "_other", [])
                if not items:
                    return
                with other_box:
                    ui.label(spec["other_text"])
                    for dev, typ in items:
                        ui.button("%s(%s)" % (dev, typ), on_click=lambda dev=dev, typ=typ: on_pick(dev, typ)).props("flat dense no-caps size=sm color=primary")

            render_other()
            form._ui = {"loop": wd._bridge["loop"], "status": status, "error": error, "select": sel, "avail": avail, "render_other": render_other}
            form.isInitialised = True
        res = await dlg
        form.isInitialised = False
        form._ui = None
        wd.safe_delete(dlg)
    return res


# ------------------------------------------------------------------ neuer Dialog der Lichtmaschine (v1.11)
async def _comport_async_new(form, spec):  # v1.11
    from nicegui import ui
    with wd._bridge["client"]:
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[900px] max-w-full"):
            ui.label(spec["title"]).classes("text-h6")
            # ---- oberer Bereich: Liste der Boards links, Bild rechts
            with ui.row().classes("no-wrap w-full items-start"):
                with ui.column().classes("grow gap-2"):
                    text_lbl = ui.label(spec["text"]).style("white-space: pre-line")
                    text_lbl.set_visibility(bool(spec["text"]))  # v1.16: ohne Text keine leere Zeile
                    status = ui.label("").classes("text-grey-8").style("white-space: pre-line")
                    status.set_visibility(False)  # v1.17: keine Statuszeile (Name des Anschlusses steht in der Liste)
                    error = ui.label("").classes("text-red-8 text-bold").style("white-space: pre-line")
                    error.set_visibility(False)
                    with ui.row().classes("w-full items-center justify-between"):
                        ui.label(spec["list_title"]).classes("text-subtitle2")
                        chk = ui.checkbox(spec["unknown_text"], value=False)  # v1.48 (v1.46: in der Firmware-Auswahl aktiv)
                        # chk.set_visibility(bool(form._fw_mode))  # v1.63: nur die Firmware-Auswahl des Pico zeigt unbekannte Anschluesse  # v1.63 (entfallen: das Kontrollkaestchen gilt in allen Auswahlen)
                    # list_box = ui.column().classes("w-full gap-0 border rounded").style("max-height: 260px; overflow-y: auto")  # v1.16 (entfallen)
                    list_box = ui.column().classes("w-full gap-0 border rounded").style("max-height: 520px; overflow-y: auto")  # v1.16: Liste doppelt so hoch
                    if spec["hint"]:
                        ui.label(spec["hint"]).classes("text-caption").style("white-space: pre-line")
                with ui.column().classes("items-end gap-2").style("min-width: 200px"):
                    red_lbl = ui.label(spec["red_hint"] or "").classes("text-red-8").style("white-space: pre-line")
                    red_lbl.set_visibility(bool(spec["red_hint"]))
                    # img = ui.image(spec["image"] or "").classes("w-48")  # v1.55 (entfallen)
                    # img.set_visibility(bool(spec["image"]))  # v1.55 (entfallen)
                    with ui.element("div").classes("w-48 shrink-0").style("height: 9rem"):  # v1.55: Bildflaeche immer gleich gross; ohne Bild bleibt sie leer
                        img = ui.image(spec["image"] or "").props("fit=contain").classes("w-full h-full")  # v1.55: Bild eingepasst
                        img.set_visibility(bool(spec["image"]))  # v1.55

            sig = [None]
            selected_el = [None]  # v1.42: Zeile der Auswahl (zum Scrollen bei Pfeiltasten)
            nav_on = [True]  # v1.42: Pfeiltasten wirken nur, solange kein weiterer Dialog (Typabfrage) offen ist

            def render_list():
                rows, sel = form._rows, form._sel_dev
                s = (tuple((r["typ"], r.get("shown"), r["dev"], r["offline"], form._info_text(r["dev"]), form._info_version(r["dev"])) for r in rows), sel)  # v1.18: Firmware-Info ist Teil des Standes
                if s == sig[0]:
                    return
                sig[0] = s
                selected_el[0] = None  # v1.42
                list_box.clear()
                with list_box:
                    if not rows:
                        ui.label(spec["none_text"]).classes("text-grey-7 q-pa-sm")
                        return
                    grid = "display:grid;grid-template-columns:24px 160px 80px 90px minmax(0,1fr);column-gap:8px;align-items:center;width:100%"  # v1.25: feste Spalten  # v1.62: Typ 160 px statt 90 px
                    with ui.element("div").classes("px-2 text-caption text-grey-7").style(grid):
                        ui.label("")
                        ui.label(spec["col_type"])
                        ui.label(spec["col_port"])
                        ui.label(spec["col_version"])
                        ui.label(spec["col_name"])
                    last = None
                    for r in rows:
                        if r["typ"] != last:
                            last = r["typ"]
                            ui.label(spec["groups"].get(last, last)).classes("w-full px-2 py-1 text-bold bg-grey-2")
                        selected = r["dev"] == sel
                        row = ui.element("div").classes("px-2 py-1 cursor-pointer" + (" bg-blue-1" if selected else "")).style(grid)
                        row.on("click", lambda dev=r["dev"]: on_select(dev))
                        if selected:  # v1.42
                            selected_el[0] = row
                        with row:
                            ui.icon("block" if not form._is_selectable(r) else ("radio_button_checked" if selected else "radio_button_unchecked")).classes("text-grey-6" if not form._is_selectable(r) else "text-primary")  # v1.19  # v1.45
                            ui.label(r.get("shown") or spec["types"].get(r["typ"], r["typ"]))  # v1.28: 'unbekannt' bei Pico ohne Firmware-Antwort
                            ui.label(r["dev"]).classes("text-bold")
                            ui.label(form._info_version(r["dev"]))             # v1.20: Version aus ~MLLINFO
                            with ui.row().classes("items-center no-wrap gap-2 min-w-0"):
                                if r["offline"]:
                                    ui.badge(spec["offline_text"]).props("color=grey-7")
                                else:
                                    ui.label(r["desc"]).classes("text-caption text-grey-7")  # v1.17: USB Kennung (Name des Anschlusses)
                                    if r.get("block_hint"):  # v1.59: gesperrte Zeile (ESP32-S3 am USB-Stecker): der andere Stecker gilt
                                        ui.label(r["block_hint"]).classes("text-caption text-negative")  # v1.59

            def refresh_view():  # Bild, Text und roter Hinweis zum aktuellen Board
                try:
                    view = form._board_view()
                    text_lbl.set_text(view["text"])
                    text_lbl.set_visibility(bool(view["text"]))  # v1.16
                    red_lbl.set_text(view["red_hint"])
                    red_lbl.set_visibility(bool(view["red_hint"]))
                    img.set_source(view["image"])
                    img.set_visibility(bool(view["image"]))
                except Exception:                                           # noqa: BLE001
                    logger.exception("Port-Auswahl: Anzeige nach dem Boardwechsel nicht aktualisiert")

            def on_select(dev):
                row = form._row(dev)
                if row and not form._is_selectable(row):                    # v1.19: Servo-Module sind nicht als Lichtmaschine waehlbar  # v1.45: in der Firmware-Auswahl schon
                    render_list()
                    return
                form._sel_dev = dev
                form._sel_user = True  # v1.49: eigene Wahl des Anwenders
                # if row and row["typ"] in form._GROUPS and row["typ"] != form._sheet_group():  # v1.52 (entfallen: der Typ wird in den Hardware Optionen gewaehlt, die Liste zeigt nur passende Geraete)
                #     if form._apply_group(row["typ"]):  # v1.52 (entfallen)
                #         refresh_view()  # v1.52 (entfallen)
                refresh_view()  # v1.46: das Bild folgt dem gewaehlten Geraet  # v1.51: auch ausserhalb der Firmware-Auswahl (Bild der Plattform)
                form._compute_new()                                         # Ident und Blinken folgen sofort der Auswahl
                render_list()
                form._update_blocked_status()                               # v1.39

            def on_unknown(e):
                form._show_unknown = bool(e.value)
                form._compute_new()
                render_list()

            async def ask_dialog(build, card_class=""):  # v1.61: gemeinsamer Rahmen der Abfragen (persistent, Pfeiltasten aus); build(d) baut den Inhalt, d.submit(Wert) liefert den Wert
                nav_on[0] = False  # v1.42
                with wd._bridge["client"]:
                    with ui.dialog().props("persistent") as d, ui.card().classes(card_class):
                        build(d)
                    result = await d
                    wd.safe_delete(d)
                nav_on[0] = True  # v1.42
                return result

            async def ask_type(dev, default="Classic", options=None):  # v1.61: Typ eines Anschlusses abfragen (Vorgabe: der erkannte Typ); None = Abbruch
                def build(d):
                    ui.label(spec["ask_text"].replace("%1", dev)).style("white-space: pre-line")
                    opts = list(options or [])  # v1.61: nur die angebotenen LichtMaschinen (key, Name, Haupttyp)
                    dflt = next((k for k, _n, m in opts if m == default), opts[0][0] if opts else None)  # v1.61: Vorgabe: erster Eintrag des erkannten Haupttyps
                    radio = ui.radio({k: n for k, n, _m in opts}, value=dflt)  # v1.61
                    with ui.row().classes("justify-end w-full"):
                        ui.button("OK", on_click=lambda: d.submit(radio.value)).classes("mll-default")  # v1.16: OK links (Enter)
                        ui.button(spec["no_text"], on_click=lambda: d.submit(None)).props("outline").classes("mll-cancel")  # v1.16: Abbrechen rechts (Esc), wie in allen Dialogen
                return await ask_dialog(build)  # v1.61

            async def confirm_other(row):  # v1.54: Sicherheitsabfrage fuer ein anderes MobaLedLib Geraet als Lichtmaschine; True = trotzdem verwenden
                typ_ = row.get("shown") or spec["types"].get(row["typ"], row["typ"])  # v1.54
                def build(d):  # v1.61: Inhalt; der Rahmen kommt von ask_dialog
                    ui.label(spec["confirm_title"]).classes("text-h6")  # v1.54
                    with ui.row().classes("items-start no-wrap gap-3"):  # v1.54
                        ui.icon("warning").classes("text-orange-8 text-h4")  # v1.54
                        ui.label(spec["confirm_text"].replace("%1", row["dev"]).replace("%2", typ_)).style("white-space: pre-line")  # v1.54
                    with ui.row().classes("justify-end w-full"):  # v1.54
                        ui.button(spec["yes_text"], on_click=lambda: d.submit(True)).props("outline")  # v1.54: Ja nicht als Vorgabe (Enter)
                        ui.button(spec["no_text_confirm"], on_click=lambda: d.submit(False)).classes("mll-default mll-cancel")  # v1.54: Nein ist die Vorgabe (Enter und Esc)
                return bool(await ask_dialog(build, "max-w-[560px]"))  # v1.54  # v1.61

            async def on_ok():
                if not form._sel_dev:  # v1.47: kein Geraet gewaehlt: wie Abbrechen, das Blatt bleibt unveraendert
                    dlg.submit(2)  # v1.47
                    return  # v1.47
                row = form._row(form._sel_dev)
                if row and row["typ"] == "unbekannt" and not form._fw_mode:  # v1.45: bei der Firmware-Auswahl ist ein unbekanntes Geraet erlaubt (kein Typ, kein Blatt)
                    # typ = await ask_type(row["dev"])  # v1.52 (entfallen: keine Typabfrage, es gilt der Typ des Blattes)
                    # if typ is None:  # v1.52 (entfallen)
                    #     return                                              # Dialog bleibt offen  # v1.52 (entfallen)
                    # if form._apply_group(typ):  # v1.52 (entfallen)
                    #     refresh_view()  # v1.52 (entfallen)
                    # row["typ"] = typ  # v1.52 (entfallen)
                    row["typ"] = form._sheet_group()  # v1.52: ein unbekannter Anschluss gilt als Geraet des eingestellten Typs
                # elif row and row["typ"] in form._GROUPS and row["typ"] != form._sheet_group():  # v1.52 (entfallen: die Liste enthaelt keine anderen Typen mehr)
                #     form._apply_group(row["typ"])                           # Vorauswahl einer anderen Gruppe ohne Klick  # v1.52 (entfallen)
                confirmed_ = False  # v1.63
                if form._needs_confirm(row):  # v1.54: anderes MobaLedLib Geraet als Lichtmaschine: Sicherheitsabfrage, Nein laesst den Dialog offen
                    if not await confirm_other(row):  # v1.54
                        return  # v1.54
                    confirmed_ = True  # v1.63
                if not form._sheetless():  # v1.63: die Typpruefung vor dem Hochladen fragt nicht noch einmal, wenn der Anwender das Geraet bestaetigt hat
                    import proggen.M07_COM_Port_New as _M07C  # v1.63
                    _M07C.Set_Foreign_Confirmed(row["dev"], confirmed_)  # v1.63
                if form._is_other_type(row):  # v1.61: Geraet eines anderen Typs: als welcher Typ soll es verwendet werden? Abbrechen: zurueck zur Geraeteauswahl, nichts wird geaendert
                    opts_ = form._type_options(row["dev"])  # v1.61
                    key_ = await ask_type(row["dev"], row["typ"], opts_)  # v1.61
                    if key_ is None:  # v1.61
                        return  # v1.61
                    main_ = next(m for k, _n, m in opts_ if k == key_)  # v1.61
                    if not form._apply_device(key_, main_):  # v1.61: Produkt im Blatt speichern, Haupttyp umstellen (erst nach der Bestaetigung)
                        return  # v1.61: Umstellung fehlgeschlagen: Dialog bleibt offen
                    row["typ"] = form._MAIN_GROUP[main_]  # v1.61: Uno gehoert zur Gruppe Classic
                # if not form._fw_mode:  # v1.45  # v1.63 (entfallen)
                if form._needs_bootloader(row):  # v1.63: erst jetzt, nachdem der Anwender das Geraet gewaehlt und bestaetigt hat (die Abfrage setzt den Nano zurueck)
                    # ui.notify(_wtr("Der Bootloader wird geprüft ..."), type="info", timeout=8000)  # v1.63  # v1.63 (entfallen: kein Fenster, das Ergebnis steht im Protokoll)
                    import asyncio  # v1.63
                    await asyncio.get_running_loop().run_in_executor(None, form._check_bootloader, form._sel_dev)  # v1.63
                if not form._sheetless():  # v1.63
                    form._apply_nano_bootloader()  # v1.43: Bootloader des gewaehlten Nano in die Geraeteoptionen eintragen
                    if form._needs_chip_check(row):  # v1.59: Wechsel des Anschlusses: esptool liest den Chip einmal (ESP32 oder ESP32-S3)
                        ui.notify(_wtr("Der CPU Type wird geprüft ..."), type="info", timeout=8000)  # v1.59
                        import asyncio  # v1.59
                        await asyncio.get_running_loop().run_in_executor(None, form._verify_esp32_chip, form._sel_dev)  # v1.59
                    form._apply_esp32_chip()  # v1.59: ESP32 oder ESP32-S3 (beides LichtMaschine Pro) nach dem Chip des Anschlusses
                form.chosen_board = str(form._boot.get(form._sel_dev, "") or "") if form._spec is not None else ""  # v1.63: Bootloader des gewählten Nano (alt, neu, Full)
                form.chosen_kind = str(((form._info.get(form._sel_dev) or (0, None))[1] or {}).get("kind", "")) if form._spec is not None else ""  # v1.63: own, nano oder leer
                dlg.submit(3)

            chk.on_value_change(on_unknown)

            def on_key(e):  # v1.42: Pfeil rauf/runter waehlt das vorige/naechste Geraet der Liste (Servo-Module und andere nicht waehlbare Zeilen werden uebersprungen)
                if not nav_on[0] or not e.action.keydown:
                    return
                step = -1 if e.key.arrow_up else (1 if e.key.arrow_down else 0)
                if not step:
                    return
                devs_ = [r["dev"] for r in form._rows if form._is_selectable(r)]  # v1.45
                if not devs_:
                    return
                cur = form._sel_dev
                i = devs_.index(cur) if cur in devs_ else (-1 if step > 0 else len(devs_))
                new = devs_[max(0, min(len(devs_) - 1, i + step))]
                if new != cur:
                    on_select(new)
                el = selected_el[0]
                if el is not None:
                    try:
                        el.run_method("scrollIntoView", {"block": "nearest"})
                    except Exception:                                   # noqa: BLE001
                        logger.debug("Auswahl nicht in den sichtbaren Bereich geschoben", exc_info=True)

            ui.keyboard(on_key=on_key, ignore=["select", "textarea"])  # v1.42: Teil des Dialogs, wird mit ihm geloescht
            with ui.row().classes("justify-end w-full"):
                for n, text in spec["buttons"]:
                    if n == 3:
                        ui.button(text, on_click=on_ok).classes("mll-default")
                    else:
                        ui.button(text, on_click=lambda n=n: dlg.submit(n)).props("outline").classes("mll-cancel" if n == 2 else "")

            render_list()
            form._ui = {"loop": wd._bridge["loop"], "status": status, "error": error, "select": None, "render_list": render_list}
            form.isInitialised = True
        res = await dlg
        form.isInitialised = False
        form._ui = None
        wd.safe_delete(dlg)
    return res


# ------------------------------------------------------------------ Klasse
def make_class(Base):
    ns = sys.modules[Base.__module__].__dict__
    M07, M09, M30, M02, M25, P01 = (ns[n] for n in ("M07", "M09", "M30", "M02", "M25", "P01"))
    vbCritical, vbCr, InStr = ns["vbCritical"], ns["vbCr"], ns["InStr"]
    info = harvest_hints(Base)
    here = os.path.dirname(os.path.dirname(os.path.realpath(sys.modules[Base.__module__].__file__)))

    class WebSelectComPort(Base):
        _ui = None
        _sel_index = -1
        _old_spin = -1
        _show_unknown = False
        _old_comport = None  # Vorherig gewaehlter COM Port fuer Ident_Stop/Ident_Start beim Wechsel  # v1.10

        def _initial_show_unknown(self, windows):  # v1.04
            """Vorgabe fuer "Unbekannte Ports anzeigen": Windows aus; Linux und macOS nur dann an, wenn kein bekannter Anschluss gefunden wird (sonst standen unter Linux
            immer alle Anschluesse in der Liste und der letzte wurde vorgeschlagen, zum Beispiel ttyS31 statt ttyUSB0)"""
            if windows:  # v1.04
                return False  # v1.04
            try:  # v1.04
                known, _names = M07.EnumComPorts(False, [], PrintDebug=False)  # v1.04
                return len(known) == 0  # v1.04
            except Exception:                                              # noqa: BLE001  # v1.04
                logger.debug("Anschluesse konnten nicht gelesen werden", exc_info=True)  # v1.04
                return True  # v1.04

        # ------------------------------------------------------------ Typwechsel (v1.07)
        _VARIANTS = {}                                                      # Typ -> zuletzt benutzte Build-Optionen (ohne WLAN-Varianten), gilt bis zum Neustart

        def _read_buildopt(self):  # v1.07
            v = P01.Cells(M02.SH_VARS_ROW, M25.BUILDOP_COL).Value
            return "" if v is None else str(v)

        def _write_buildopt(self, text):  # v1.07
            P01.CellDict[M02.SH_VARS_ROW, M25.BUILDOP_COL] = text

        def _remember_variant(self, buildopt):  # v1.07
            if "WLAN" in buildopt:
                return
            if "rp2040" in buildopt:
                typ = "Pico"
            elif "esp32" in buildopt:
                typ = "ESP32"
            else:
                for b in (M02.BOARD_NANO_OLD, M02.BOARD_NANO_FULL, M02.BOARD_NANO_NEW, M02.BOARD_UNO_NORM):
                    if b in buildopt:
                        WebSelectComPort._VARIANTS["Nano"] = b               # nur der Board-Teil, weitere Optionen bleiben beim Wechsel erhalten
                        break
                return
            WebSelectComPort._VARIANTS[typ] = buildopt.replace(M02.AUTODETECT_STR, "").strip()

        def _find_image(self, picture):  # v1.09: Bilddatei ohne Beachtung der Gross-/Kleinschreibung suchen (wie in ShowDialog)
            try:  # v1.09
                wanted = (picture + ".png").lower()  # v1.09
                found = next((f for f in os.listdir(os.path.join(here, "images")) if f.lower() == wanted), None)  # v1.09
            except OSError:  # v1.09
                found = None  # v1.09
            return "/mll_images/" + found if found else ""  # v1.09

        def _board_view(self):  # v1.09: Bild, Beschreibungstext und roter Hinweis fuer das aktuell eingestellte Board (wie M07_COM_Port_New.Show_USB_Port_Dialog)
            if self._spec is not None and not self._fw_mode:  # v1.63: Text der Aufrufers, kein Bild der LichtMaschine  # v1.63: aus der SelectSpec (SelectDevice)
                return {"text": self._spec.text, "red_hint": "", "image": self._row_image(self._row(self._sel_dev) if self._sel_dev else None)}  # v1.63  # v1.63  # v1.63: das Bild folgt dem gewaehlten Geraet
            if self._fw_mode:  # v1.45: Firmware-Auswahl: immer das Bild des Pico, kein Einfluss des Blatts
                row_ = self._row(self._sel_dev) if self._sel_dev else None  # v1.46
                other = row_ is not None and row_["typ"] == "Servo"  # v1.46: Andere MobaLedLib Geraete: kein Bild
                image = self._platform_image(self._sel_dev) or ("" if other else self._find_image("PICO_Image"))  # v1.51: Bild der Plattform (platforms), sonst wie bisher
                return {"text": M09.Get_Language_Str("Bitte das Gerät wählen, das die neue Firmware bekommt."), "red_hint": "", "image": image}  # v1.45
            import proggen.M02a_Public as M02a  # v1.09
            import proggen.M08_ARDUINO as M08  # v1.09
            is_arduino = True  # v1.09
            if M02a.Get_BoardTyp() == M02.HT_ESP32:  # v1.09
                picture, is_arduino = "ESP32_Image", False  # v1.09
                M08.SetArduName()  # v1.09
            elif M02a.Get_BoardTyp() == M02.HT_PICO:  # v1.09
                picture, is_arduino = "PICO_Image", False  # v1.09
                M08.SetArduName()  # v1.09
            elif InStr(P01.Cells(M02.SH_VARS_ROW, M25.BUILDOP_COL), "WLAN") > 0:  # v1.09
                picture, is_arduino = "PICOWL_Image", False  # v1.09
                M08.SetArduName("PICOWL")  # v1.09
            else:  # v1.09
                picture = "LED_Image"  # v1.09
                M08.SetArduName("LED")  # v1.09
            # text = M09.Get_Language_Str("Es wird der COM Port überprüft bzw. ausgewählt, an den der #1# angeschlossen ist.").replace("#1#", M08.GetArduName())  # v1.09  # v1.14 (entfallen)
            # text = M09.Get_Language_Str("Es wird der COM Port überprüft bzw. ausgewählt, an dem die Lichtmaschine angeschlossen ist.")  # v1.14: Lichtmaschine statt 'LED Arduino'  # v1.16 (entfallen)
            text = ""  # v1.16: der einleitende Satz wird nicht mehr angezeigt
            red_hint = ""  # v1.09
            if is_arduino:  # v1.09
                # text = text + vbCr + vbCr + M09.Get_Language_Str("OK, wenn die LEDs am richtigen Arduino schnell blinken.")  # v1.09  # v1.15 (entfallen)
                # text = text + vbCr + vbCr + M09.Get_Language_Str("OK, wenn die LEDs am richtigen Gerät schnell blinken.")  # v1.09  # v1.15: Gerät statt Arduino  # v1.16 (entfallen)
                # text = M09.Get_Language_Str("OK, wenn die LEDs am richtigen Gerät schnell blinken.")  # v1.09  # v1.15  # v1.16: ohne den einleitenden Satz  # v1.35 (entfallen)
                text = ""  # v1.35: kein Hinweistext mehr ueber der Geraeteliste
                # red_hint = M09.Get_Language_Str("Tipp: Der ausgewählte Arduino blinkt schnell")  # v1.09  # v1.14 (entfallen: Hinweis ganz entfernt)
            # return {"text": text, "red_hint": red_hint, "image": self._platform_image(self._sel_dev) or self._find_image(picture)}  # v1.09  # v1.51: Bild der Plattform des gewaehlten Geraets, wenn vorhanden  # v1.55 (entfallen)
            if picture == "PICOWL_Image":  # v1.55: Pico mit WLAN (alter Dialog): wie bisher
                return {"text": text, "red_hint": red_hint, "image": self._platform_image(self._sel_dev) or self._find_image(picture)}  # v1.09  # v1.51
            row_ = self._row(self._sel_dev) if self._sel_dev else None  # v1.55
            # if row_ is not None and row_["typ"] == "Servo":  # v1.55  # v1.63 (entfallen)
            #     return {"text": text, "red_hint": red_hint, "image": self._platform_image(self._sel_dev)}  # v1.55  # v1.63 (entfallen)
            return {"text": text, "red_hint": red_hint, "image": self._row_image(row_)}  # v1.55: Bild der Lichtmaschine des Blattes (wie Hardware Optionen); '' = leere Flaeche  # v1.63: folgt dem gewaehlten Geraet

        def _row_image(self, row):  # v1.63: Bild zum gewaehlten Geraet der Liste ('' = leere Flaeche)
            from _web import web_device_rules as DS
            spec = self._select_spec()
            if row is None or row["typ"] == spec.group:  # das gesuchte Geraet: sein Bild (devices.image bzw. das Geraet des Blatts)
                if self._spec is None:
                    return self._sheet_device_image()
                from _web import web_form_options as WO
                from _web import web_startpage as SP
                name = SP.platform_image(spec.key)
                return ("/mll_images/" + name) if name else WO.device_image(spec.key)
            image = self._platform_image(row["dev"])  # anderes MobaLedLib Geraet: Bild seiner Plattform (platforms, devices)
            if image:
                return image
            info = (self._info.get(row["dev"]) or (0, None))[1]
            if row["typ"] in DS.GROUP_HW or DS.LICHTMASCHINE in DS.port_identity(info, ""):  # eine LichtMaschine anderer Hardware oder Identitaet: die erste LichtMaschine dieser Hardware
                try:
                    from _web import web_form_options as WO
                    from _web import web_startpage as SP
                    hw = str(row.get("hw") or DS.GROUP_HW.get(row["typ"], "")).upper()
                    key = next((m["key"] for m in SP.load_machines(SP._own_base_dir()) if str(m.get("platform", "")).upper() == hw), "")
                    return WO.device_image(key) if key else ""
                except Exception:                                  # noqa: BLE001
                    logger.debug("Bild der LichtMaschine nicht ermittelt", exc_info=True)
            return ""

        def _sheet_device_image(self):  # v1.55: Bild der Lichtmaschine des Blattes (devices.image laut web_form_options), '' wenn keines
            try:  # v1.55
                import proggen.M02a_Public as M02a  # v1.55
                from _web import web_form_options as WO  # v1.55
                stored = (getattr(P01.ActiveSheet, "esp32_options", None) or {}).get("device")  # v1.55
                key = WO.sheet_device_key(M02a.Get_BoardTyp(), self._read_buildopt(), stored, M02)  # v1.55
                return WO.device_image(key)  # v1.55
            except Exception:                                      # noqa: BLE001  # v1.55
                logger.debug("Bild der LichtMaschine nicht ermittelt", exc_info=True)  # v1.55  # v1.63
                return ""  # v1.55

        def _switch_type(self, typ, board=None):  # v1.07  # v1.61: board: Build-Option (sonst Variante des Typs)
            """Zentralentyp wechseln (linker Arduino): zuletzt benutzte Variante des Typs, sonst die Standardvariante. True, wenn gewechselt wurde."""
            try:
                import proggen.M28_Diverse as M28
                cur = self._read_buildopt()
                self._remember_variant(cur)
                default = {"Nano": M02.BOARD_NANO_NEW, "ESP32": M02.BOARD_ESP32, "Pico": M02.BOARD_PICO}.get(typ)
                if default is None:
                    return False
                new = board or WebSelectComPort._VARIANTS.get(typ) or default  # v1.61
                if typ == "Nano":
                    if M28.Get_Old_Board(True) == "":
                        self._write_buildopt(new)
                    else:
                        M28.Change_Board_Typ(True, new)
                else:
                    self._write_buildopt(new)                               # ESP32 und Pico: die Build-Optionen ersetzen (Autodetect gibt es dort nicht)
                try:
                    import mlpyproggen.Prog_Generator as PG
                    if PG.global_controller.is_connection_open():
                        PG.global_controller.disconnect()                   # wie beim Wechsel in den Optionen
                except Exception:                                           # noqa: BLE001
                    logger.debug("Trennen beim Typwechsel fehlgeschlagen", exc_info=True)
                logger.info("Port-Auswahl: Zentralentyp von %r auf %s gewechselt (%r)", cur, typ, self._read_buildopt())
                return True
            except Exception:                                               # noqa: BLE001
                logger.exception("Typwechsel in der Port-Auswahl fehlgeschlagen")
                return False

        # ------------------------------------------------------------ neuer Dialog (v1.11)
        _GROUPS = ("Classic", "Pro", "Pico", "Servo")                       # Reihenfolge der Gruppen; danach 'unbekannt'  # v1.19: Servo-Module (nicht waehlbar)
        _MAIN_GROUP = {"Classic": "Classic", "Uno": "Classic", "Pro": "Pro", "Pico": "Pico"}  # v1.61: Haupttyp (web_form_options.main_type_of) -> Gruppe der Liste
        _GROUP_TYPE = {"Classic": "Nano", "Pro": "ESP32", "Pico": "Pico"}   # v1.61: Gruppe -> Typ fuer _switch_type (Haupttypen der LichtMaschine, ohne Servo-Module)
        _new_layout = False
        _fw_mode = False  # v1.45: Geraeteauswahl fuer die Firmware-Installation des Pico (siehe SelectPicoDevice)
        chosen_kind = ""  # v1.63: Art des gewählten Geräts laut Abfrage: own (das gesuchte Gerät), nano (Nano mit LichtMaschinen-Firmware), leer (nicht erkannt)
        _spec = None  # v1.63: Argumente der Geraeteauswahl (web_device_rules.SelectSpec); None: das Blatt bestimmt sie (LichtMaschine)
        chosen_board = ""  # v1.63: Board-Option des gewählten Nano laut Bootloader-Abfrage ('' wenn unbekannt)

        def _sheetless(self):  # v1.63: True, wenn der Dialog das Blatt weder liest noch ändert (SelectDevice: Firmware-Installation des Pico, Geräte ohne Blatt)
            return self._fw_mode or self._spec is not None  # v1.63  # v1.63

        def _own_identities(self):  # v1.63: Namen, mit denen sich das gesuchte Geraet auf ~MLLINFO meldet, wenn es keine LichtMaschine ist (zum Beispiel ZUGZIELANZEIGER); sonst leer
            spec = self._spec
            return set() if spec is None or spec.is_lichtmaschine else set(spec.identities)

        def _select_spec(self):  # v1.63: Argumente der Geraeteauswahl: SelectDevice setzt sie, sonst bestimmt das Blatt das gesuchte Geraet (LichtMaschine, Hardware und Regel-Sets des Haupttyps)
            from _web import web_device_rules as DS
            if self._spec is not None:
                self._spec.stored_port = self._stored_port
                return self._spec
            if self._fw_mode:  # ohne SelectDevice (zum Beispiel in Tests): dieselben Argumente wie SelectPicoDevice
                from _web import web_startpage as SP
                return DS.build_spec("Pico", SP.load_devices(SP._own_base_dir()), stored_port=self._stored_port, allow_identity_change=True, allow_key_change=False, confirm_identity_change=False)
            group = self._sheet_group()
            key = ""
            try:
                import proggen.M02a_Public as M02a
                from _web import web_form_options as WO
                stored = (getattr(P01.ActiveSheet, "esp32_options", None) or {}).get("device")
                key = WO.sheet_device_key(M02a.Get_BoardTyp(), self._read_buildopt(), stored, M02)
            except Exception:                                      # noqa: BLE001
                logger.debug("Geraet des Blatts nicht ermittelt", exc_info=True)
            name = ""
            try:
                from _web import web_startpage as SP
                name = next((d["name"] for d in SP.load_devices(SP._own_base_dir()) if d["key"] == key), "")
            except Exception:                                      # noqa: BLE001
                logger.debug("Name des Geraets nicht ermittelt", exc_info=True)
            return DS.SelectSpec(key=key or group, hardware=DS.GROUP_HW.get(group, "AM328"), group=group, sets=frozenset(self._detect_sets()),
                                 allow_identity_change=True, allow_key_change=True, stored_port=self._stored_port, name=name or "LichtMaschine")

        def _query_wanted(self, r):  # v1.63: wird zu diesem Anschluss eine Verbindung aufgebaut, um Typ und Version zu erfragen? Nie bei Anschluessen ohne Regel (Gruppe unbekannt)
            return not r["offline"] and (r["typ"] in ("Pro", "Pico", "Servo", "Classic") or r["typ"] == self._select_spec().group)

        def _query_board(self, typ):  # v1.63: Art der Abfrage (nano, esp32, pico) zur Gruppe einer Zeile
            board = {"Pro": "esp32", "Classic": "nano"}.get(typ)
            if board:
                return board
            spec = self._select_spec()
            return {"AM328": "nano", "ESP32": "esp32"}.get(spec.hardware, "pico") if typ == spec.group else "pico"

        def _key_groups(self):  # v1.63: Name der Gruppe eines anderen Geraets als LichtMaschine (zum Beispiel ZZA), aus devices
            group = self._select_spec().group
            if group in self._GROUP_TYPE:
                return {}
            from _web import web_startpage as SP
            return {group: SP.platform_name(group) or group}

        def _ident_board(self, row):  # v1.63: Board, mit dem ~MLLIDENT an das gewaehlte Geraet gesendet wird (nach seiner Hardware, nicht nach dem Blatt): Pico 'pico', ESP32 'esp32', ATMEGA nur mit Antwort auf ~MLLINFO 'nano_ident' (sonst Blinken mit 50 Baud); None: kein ~MLLIDENT
            hw = str(row.get("hw") or "").upper() if row is not None else ""
            if hw == "PICO":
                return "pico"
            if hw == "ESP32":
                return "esp32"
            if hw == "AM328" and self._answered_mllinfo(row["dev"]):  # v1.63: ein ATMEGA-Geraet, das auf ~MLLINFO geantwortet hat, kennt das Studio-Protokoll
                return "nano_ident"
            return None

        def _answered_mllinfo(self, dev):  # v1.63: hat das Geraet auf ~MLLINFO geantwortet (type aus der Antwort)? Die klassische Startmeldung der LichtMaschine (kind nano) zaehlt nicht
            ent = self._info.get(dev) if dev else None
            info = ent[1] if ent is not None else None
            return bool(info) and info.get("kind") != "nano" and bool(info.get("type"))

        def _is_own(self, dev):  # v1.63: das Geraet hat sich mit ~MLLINFO als eigenes Geraet des Suchtyps gemeldet (SelectSpec.identities)
            ent = self._info.get(dev)
            return ent is not None and ent[1] is not None and ent[1].get("kind") == "own"

        _fw_platform = ""  # v1.49: Plattform der gewaehlten Firmware (leer: keine Vorliebe)
        _sel_user = False  # v1.49: der Anwender hat selbst ein Geraet gewaehlt (dann bleibt es)
        _info_lock = threading.Lock()  # v1.30: schuetzt Warteschlange und Abfrageliste
        _info_thread = None  # v1.30: Hintergrund-Thread der Typ- und Versionsabfrage
        _rows = []
        _port_sets = {}  # v1.56: Anschluss -> passende Regel-Sets (aus _scan)
        _port_types = {}  # v1.61: Anschluss -> Typen laut USB-Kennung (aus _scan)
        _sel_dev = None
        _prev_devs = None
        _stored_port = ""

        @staticmethod
        def _norm_port(p):  # v1.11: gespeicherter Anschluss aus dem Blatt; alte Zahlen, ' ' und '999' gelten als 'keiner'
            s = "" if p is None else str(p).strip()
            return "" if s in ("", "999") or s.upper() in ("COM?", "NO DEVICE") or s.lstrip("-").isdigit() else s  # v1.47: COM? ist kein Geraet

        def _platform_image(self, dev):  # v1.51: Bild aus der Liste platforms (csv/Lichtmaschinen_prop.json) zur Plattform des Geraets laut ~MLLINFO; '' wenn es keines gibt
            plat = self._device_platform(dev) if dev else ""
            if not plat:
                return ""
            try:
                from _web import web_startpage as SP
                name = SP.platform_image(plat)
            except Exception:                                      # noqa: BLE001
                logger.debug("Bild der Plattform nicht ermittelt", exc_info=True)
                name = None
            return ("/mll_images/" + name) if name else ""

        def _device_platform(self, dev):  # v1.49: Plattform laut ~MLLINFO (leer, solange die Abfrage nicht geantwortet hat)
            ent = self._info.get(dev)
            info = ent[1] if ent is not None else None
            return str((info or {}).get("platform") or "")

        def _is_selectable(self, r):  # v1.45: Servo-Module (andere MobaLedLib Geraete) sind als Lichtmaschine nicht waehlbar, als Ziel der Firmware-Installation schon
            if not r.get("sel", True):  # v1.63: gesperrt laut Regel der Geraeteauswahl
                return False  # v1.63
            # return self._fw_mode or r["typ"] != "Servo"  # v1.54 (entfallen)
            if not self._fw_mode and str(getattr(self, "_port_chips", {}).get(r["dev"], "")) == "ESP32S3_USB":  # v1.59: ESP32-S3 am USB-Stecker ist gesperrt (der Treiber verliert Daten), der UART-Stecker gilt
                return False  # v1.59
            # return self._fw_mode or r["typ"] != "Servo" or self._sheet_group() == "Pico"  # v1.54: bei der Lichtmaschine Pico waehlbar (OK fragt nach, needs_confirm)  # v1.63 (entfallen)
            return True  # v1.63

        def _needs_confirm(self, r):  # v1.54: OK mit einem anderen MobaLedLib Geraet als Lichtmaschine: Sicherheitsabfrage
            # return bool(r) and not self._fw_mode and r["typ"] == "Servo"  # v1.63 (entfallen)
            return bool(r) and bool(r.get("confirm"))  # v1.63: Identitaetswechsel laut Regel der Geraeteauswahl

        def _type_options(self, dev):  # v1.61: nur die LichtMaschinen, die die USB-Kennung zulaesst; unbekannt: alle Haupttypen
            from _web import web_form_options as WO  # v1.61
            from _web import web_device_rules as DS  # v1.63
            hw = str((self._row(dev) or {}).get("hw", ""))  # v1.63: Angeboten werden die Geraete, die die Hardware des Anschlusses nutzen
            # return list(self._port_types.get(dev) or [d for d in WO.device_list() if d[2] in self._MAIN_GROUP])  # v1.61  # v1.63 (entfallen)
            return [d for d in (self._port_types.get(dev) or WO.device_list()) if d[2] in self._MAIN_GROUP and (not hw or DS.GROUP_HW.get(d[2]) == hw)]  # v1.61  # v1.63

        def _is_other_type(self, r):  # v1.61: Geraet eines anderen Typs (Classic, Pro, Pico) als das Blatt; bei OK wird der Typ abgefragt
            # return bool(r) and not self._fw_mode and r["typ"] in self._GROUP_TYPE and r["typ"] != self._sheet_group()  # v1.63 (entfallen)
            # return bool(r) and not self._sheetless() and r["typ"] in self._GROUP_TYPE and r["typ"] != self._sheet_group()  # v1.63  # v1.63 (entfallen)
            return bool(r) and bool(r.get("rekey"))  # v1.63: Geraet anderer Hardware (allowDeviceKeyChange): OK fragt nach dem Geraet

        def _not_auto(self, r):  # v1.61: Geraete, bei denen OK eine Abfrage verlangt, nie von selbst waehlen
            return self._needs_confirm(r) or self._is_other_type(r)

        def _sheet_group(self):  # v1.11: Gruppe des im Blatt eingestellten Boards
            if self._spec is not None:  # v1.63: unabhängig vom Blatt  # v1.63: die Hardware des gesuchten Geraets (Nano: Classic)
                from _web import web_device_rules as DS  # v1.63
                return DS.HW_GROUP.get(self._spec.hardware, "Classic")  # v1.63
            if self._fw_mode:  # v1.45: kein Blatt: alle gelisteten Geraete sind Pico-Geraete
                return "Pico"  # v1.45
            import proggen.M02a_Public as M02a
            bt = M02a.Get_BoardTyp()
            return "Pro" if bt == M02.HT_ESP32 else ("Pico" if bt == M02.HT_PICO else "Classic")

        def _sheet_is_uno(self):  # v1.52: Haupttyp Uno (Gruppe Classic, aber kein Nano: keine Bootloader-Abfrage, Anzeige 'Uno')
            # if self._fw_mode or self._sheet_group() != "Classic":  # v1.52  # v1.63 (entfallen)
            if self._sheetless() or self._sheet_group() != "Classic":  # v1.52  # v1.63
                return False  # v1.52
            return M02.BOARD_UNO_NORM in self._read_buildopt()  # v1.52

        def _row(self, dev):  # v1.11
            return next((r for r in self._rows if r["dev"] == dev), None)

        def _apply_device(self, key, main):  # v1.61: LichtMaschine (key) im Blatt speichern; bei anderem Haupttyp die Build Optionen umstellen (Uno, Nano, ESP32, Pico)
            import proggen.M02a_Public as M02a  # v1.61
            from _web import web_form_options as WO  # v1.61
            if WO.main_type_of(M02a.Get_BoardTyp(), self._read_buildopt(), M02) == main:  # v1.61: gleicher Haupttyp (zum Beispiel Classic -> Mini): Board und Port bleiben
                WO.store_sheet_device(P01.ActiveSheet, key)  # v1.61: wie das Menue der Hardware Optionen
                return True  # v1.61
            ok = self._switch_type(self._GROUP_TYPE[self._MAIN_GROUP[main]], M02.BOARD_UNO_NORM if main == "Uno" else None)  # v1.61
            if ok:  # v1.61: erst nach erfolgreicher Umstellung speichern
                WO.store_sheet_device(P01.ActiveSheet, key)  # v1.61
            return ok  # v1.61

        def _apply_group(self, group):  # v1.11: Board des Blattes auf die Gruppe umstellen (Abbrechen macht es ueber _orig_buildopt rueckgaengig)
            # if self._fw_mode or group == self._sheet_group():  # v1.45: die Firmware-Auswahl aendert das Blatt nie  # v1.63 (entfallen)
            if self._sheetless() or group == self._sheet_group():  # v1.45: die Firmware-Auswahl aendert das Blatt nie  # v1.63
                return False
            # return self._switch_type({"Classic": "Nano", "Pro": "ESP32", "Pico": "Pico"}[group])  # v1.61 (entfallen)
            return self._switch_type(self._GROUP_TYPE[group])  # v1.61

        def _classify_group(self, comport):  # v1.11
            t = M07.Classify_Port(comport)
            if not t:
                # d = str(getattr(comport, "description", "") or "")  # v1.52 (entfallen)
                # if "USB Serial Port" in d or "tty" in d:                    # wie die Nano-Erkennung im Excel-Programm  # v1.52 (entfallen)
                #     t = "Nano"  # v1.52 (entfallen)
                from headless import headless_usb_detect as UD  # v1.52: schwache Regeln aus detectionRules (USB Serial Port, tty: wie die Nano-Erkennung im Excel-Programm)
                t = UD.legacy_type(UD.platform_for_port(comport, weak=True))  # v1.52
            return {"Nano": "Classic", "ESP32": "Pro", "Pico": "Pico", "Servo": "Servo"}.get(t, "unbekannt")  # v1.19

        def _scan(self):  # v1.11: alle Anschluesse [(Gruppe, Anschluss, Beschreibung, USB-ID)]
            import re
            from headless import headless_usb_detect as UD  # v1.52
            res = []
            sets_ = {}  # v1.56: Anschluss -> passende Regel-Sets (klein, mit schwachen Regeln)
            chips_ = {}  # v1.59: Anschluss -> Chip der LichtMaschine Pro (ESP32, ESP32S3, ESP32S3_USB; leer = unbekannt)
            types_ = {}  # v1.61: Anschluss -> Typen laut USB-Kennung
            try:
                for cp in ST.list_com_ports():  # Testordner: eine Quelle der Anschlussliste
                    if os.name != "nt" and re.match(r"^/dev/ttyS\d+$", str(cp.device)) and str(cp.hwid).strip().lower() in ("n/a", ""):
                        continue                                            # Linux: Platzhalter ohne Geraet
                    usb = ("%04X:%04X" % (cp.vid, cp.pid)) if cp.vid is not None and cp.pid is not None else ""  # v1.20: USB-ID wie VID:PID
                    grp = self._classify_group(cp)
                    pico_usb = "PICO" in UD.platforms_for_port(cp)  # v1.52: Pico-Geraet nach den Regeln detectionRules (vorher fest: USB-Hersteller 2E8A)
                    # if self._fw_mode and not (grp in ("Pico", "Servo", "unbekannt") or cp.vid == 0x2E8A):  # v1.45: Firmware-Auswahl: Pico-Geraete, andere MobaLedLib Geraete und (mit dem Kontrollkaestchen) unbekannte Anschluesse; kein Nano, kein ESP32  # v1.46  # v1.52 (entfallen)
                    # if self._fw_mode and not (grp in ("Pico", "Servo", "unbekannt") or pico_usb):  # v1.45  # v1.46  # v1.52  # v1.63 (entfallen: die Regel der Geraeteauswahl entscheidet)
                    #     continue  # v1.45  # v1.63 (entfallen)
                    desc = str(cp.description or "").strip()
                    sn = str(getattr(cp, "serial_number", "") or "").strip()  # v1.44: Pico: Seriennummer hinter der Bezeichnung
                    # if (grp in ("Pico", "Servo") or cp.vid == 0x2E8A) and sn and sn not in desc:  # v1.44: jedes Pico-Geraet (USB-Hersteller 2E8A), auch Servo/Sound/2x3  # v1.52 (entfallen)
                    if (grp in ("Pico", "Servo") or pico_usb) and sn and sn not in desc:  # v1.44: jedes Pico-Geraet, auch Servo/Sound/2x3  # v1.52
                        desc = "%s %s" % (desc, sn)
                    res.append((grp, str(cp.device), desc, usb))
                    types_[str(cp.device)] = _possible_devices(cp)  # v1.61
                    sets_[str(cp.device)] = {s.lower() for s in UD.rule_sets_for_port(cp, weak=True)}  # v1.56
                    chips_[str(cp.device)] = UD.apply_verified(cp.device, UD.chip_for_port(cp))  # v1.59: mit der esptool-Pruefung
            except Exception:                                               # noqa: BLE001
                logger.debug("Anschluesse konnten nicht gelesen werden", exc_info=True)
            self._port_sets = sets_  # v1.56
            self._port_chips = chips_  # v1.59
            self._port_types = types_  # v1.61
            return res

        def _detect_sets(self):  # v1.56: Regel-Sets (devices.detect) der Lichtmaschinen mit dem Haupttyp des Blattes, zum Beispiel {'uno'} oder {'am328'}; leer = keine Einschraenkung
            try:  # v1.56
                from _web import web_form_options as WO  # v1.56
                main = "Uno" if self._sheet_is_uno() else {"Classic": "Classic", "Pro": "Pro", "Pico": "Pico"}.get(self._sheet_group())  # v1.56
                from headless import headless_usb_detect as UD  # v1.56
                existing = {k.lower() for k in UD.load_rules()}  # v1.56: nur Verweise auf vorhandene Sets; fehlt das Set (zum Beispiel UNO noch nicht angelegt), keine Einschraenkung
                return (WO.detect_sets_for_main(main) & existing) if main else set()  # v1.56
            except Exception:                                      # noqa: BLE001  # v1.56
                logger.debug("Regel-Sets des Blattes nicht ermittelt", exc_info=True)  # v1.56
                return set()  # v1.56

        def _compute_new(self):  # v1.11, v1.30: Liste aufbauen, Auswahl bestimmen, Ident (M07.CheckCOMPort) nachfuehren. Hier wird kein Anschluss geoeffnet
            import re
            import proggen.M07_COM_Port_New as _M07B  # v1.39
            sheet = self._sheet_group()
            uno = self._sheet_is_uno()  # v1.52
            stored = self._stored_port
            found = self._scan()
            all_devs = {d for _t, d, _n, _u in found}
            # wanted_sets = set() if self._sheetless() else self._detect_sets()  # v1.56  # v1.63  # v1.63 (entfallen: die Regel-Sets stehen in der SelectSpec)
            rows = []
            from headless import headless_usb_detect as _UDshow  # v1.59
            # show_unknown = self._show_unknown and self._fw_mode  # v1.63  # v1.63 (entfallen)
            show_unknown = self._show_unknown  # v1.63: Unbekannte Ports anzeigen gilt in allen Auswahlen
            from _web import web_device_rules as _DS  # v1.63
            spec_ = self._select_spec()  # v1.63
            try:  # v1.63
                from _web import web_startpage as _SPh  # v1.63
                _hw_of = _SPh.hardware_platform_of  # v1.63
            except Exception:                                      # noqa: BLE001  # v1.63
                _hw_of = None  # v1.63
            fake_belegt = ST.com0com_fake_ports()  # v1.65: Testwerkzeug: Anschluesse, an denen ein Fake laeuft
            for typ, dev, desc, usb in found:
                ent = self._info.get(dev)
                if dev in fake_belegt:  # v1.65: gesperrt und nicht waehlbar, unabhaengig von 'Unbekannte Ports anzeigen'
                    rows.append({"typ": "unbekannt", "shown": "gesperrt (Fake läuft)", "dev": dev, "desc": desc, "usb": usb, "offline": False, "block_hint": "", "sel": False, "confirm": False, "rekey": False, "hw": ""})  # v1.65
                    continue  # v1.65
                    # continue  # v1.63  # v1.63 (entfallen)
                    # if ent[1].get("kind") == "own" and typ in ("Classic", "unbekannt"):  # v1.63 (entfallen)
                        # typ = str(ent[1].get("platform") or "Classic")  # v1.63: eigenes Geraet: Gruppe = Plattform aus ~MLLINFO (Name aus platforms)  # v1.63 (entfallen)
                    # elif ent[1].get("kind") in ("nano", "servo", "other"):  # v1.63 (entfallen)
                        # typ = "Servo"  # v1.63: LichtMaschine (Nano) und andere MobaLedLib Geraete: Gruppe 'Andere MobaLedLib Geraete' (gesperrt)  # v1.63 (entfallen)
                    # typ = "unbekannt"  # v1.63: Nano ohne Antwort: Gruppe 'Unbekannt' (nur mit 'Unbekannte Ports anzeigen')  # v1.63 (entfallen)
                    # typ = sheet                                             # der im Blatt eingetragene Anschluss gilt als Board des Blattes  # v1.63 (entfallen)
                # if typ == "unbekannt" and not self._show_unknown:  # v1.63 (entfallen)
                    # continue  # v1.63 (entfallen)
                # if not self._fw_mode and typ != "unbekannt" and typ != sheet:  # v1.52: nur Geraete des eingestellten Haupttyps (keine Gruppen anderer Typen, keine anderen MobaLedLib Geraete)  # v1.53 (entfallen)
                # if not self._fw_mode and typ != "unbekannt" and typ != sheet and not (typ == "Servo" and sheet == "Pico"):  # v1.52  # v1.53  # v1.61 (entfallen)
                #     continue  # v1.52  # v1.61 (entfallen)
                # v1.61: Der Typ des Blatts zuerst. Geräte anderer Typen erscheinen nur mit 'Unbekannte Ports anzeigen' (bei OK fragt _is_other_type den Typ)
                # if not self._fw_mode and typ != "unbekannt" and typ != sheet and not (typ == "Servo" and sheet == "Pico") and not self._show_unknown:  # v1.61  # v1.63 (entfallen)
                    # continue  # v1.61  # v1.63 (entfallen)
                # if wanted_sets and typ == sheet and dev != stored and dev in self._port_sets and not (self._port_sets[dev] & wanted_sets):  # v1.56: Regeln der Lichtmaschine des Blattes (devices.detect), zum Beispiel beim Uno nur das Set Uno  # v1.63 (entfallen)
                    # continue  # v1.56  # v1.63 (entfallen)
                ev = _DS.evaluate_port(spec_, {"dev": dev, "usb_group": typ, "sets": self._port_sets.get(dev, set()), "info": (ent[1] if ent is not None else None)}, show_unknown, hardware_of=_hw_of)  # v1.63: die eine Regel der Geraeteauswahl (web_device_rules)
                if not ev["visible"]:  # v1.63
                    continue  # v1.63
                typ = ev["typ"]  # v1.63: Gruppe: Geraet des key, andere MobaLedLib Geraete, Hardware, unbekannt
                shown = None
                if typ in ("Pro", "Pico", "Classic") or typ == spec_.group:  # v1.63: auch die Gruppe eines anderen Geraets (zum Beispiel ZZA)  # v1.32/v1.33: Typ ist 'unbekannt', bis die Abfrage ihn bestaetigt (Plattform bzw. Antwort auf '#?')
                    info_ = ent[1] if ent is not None else None
                    shown = "blockiert" if dev in _M07B.BLOCKED_PORTS else "unbekannt"  # v1.39: ein anderes Programm belegt den Anschluss
                    if info_ is not None:
                        if info_.get("kind") == "nano":
                            shown = "Nano" + self._boot_suffix(dev)  # v1.43: mit Bootloader (alt/neu/Full)
                        elif info_.get("kind") == "own":  # v1.63: das gesuchte Gerät hat auf ~MLLINFO geantwortet
                            shown = str(OTHER_TYPE_NAMES.get(info_.get("type"), info_.get("type", ""))) + self._boot_suffix(dev)  # v1.63
                        else:
                            # shown = {"ESP32": "ESP32", "PICO": "Pico"}.get(info_.get("platform"), "ESP32" if typ == "Pro" else "Pico")  # v1.59 (entfallen)
                            shown = {"ESP32": "ESP32", "ESP32S3": "ESP32-S3", "PICO": "Pico"}.get(info_.get("platform"), "ESP32" if typ == "Pro" else "Pico")  # v1.59: ESP32S3 meldet die Firmware seit MLLAdminCommunication.h 1.01
                            if shown == "ESP32-S3" and not _UDshow.s3_enabled():  # v1.59: ohne die Einstellung ESP32-S3 Unterstuetzung steht dort ESP32
                                shown = "ESP32"  # v1.59
                            if shown == "ESP32" and str(getattr(self, "_port_chips", {}).get(dev, "")) == "ESP32S3_USB":  # v1.59: Firmware ohne Chipangabe: der native USB-Anschluss (303A) gehoert zu einem ESP32-S3, den klassischen ESP32 gibt es dort nicht
                                shown = "ESP32-S3"  # v1.59
                if typ == "Pro" and not self._fw_mode and str(getattr(self, "_port_chips", {}).get(dev, "")) == "ESP32S3_USB":  # v1.59: gesperrt (nicht waehlbar)
                    shown = "ESP32-S3 (gesperrt)"  # v1.59
                if self._is_own(dev):  # v1.63: eigenes Geraet (~MLLINFO): Typ aus der Antwort
                    shown = str(OTHER_TYPE_NAMES.get(ent[1].get("type"), ent[1].get("type", ""))) + self._boot_suffix(dev)  # v1.63
                if typ == "Classic" and self._boot.get(dev) and (ent is None or ent[1] is None):  # v1.43: der Bootloader hat geantwortet: es ist ein Nano
                    shown = "Nano" + self._boot_suffix(dev)
                if typ == "Servo" and ent is not None and ent[1] is not None and ent[1].get("kind") == "nano":  # v1.63: LichtMaschine (Nano): Typ wie vom Gerät gemeldet
                    # shown = "Nano" + self._boot_suffix(dev)  # v1.63 (entfallen)
                    mtyp_ = ent[1].get("type") or "LICHTMASCHINE"  # v1.63: der Typ, den das Gerät auf ~MLLINFO meldet (ohne Antwort: LichtMaschine)
                    shown = OTHER_TYPE_NAMES.get(mtyp_, mtyp_)  # v1.63/v1.66: Typ wie vom Gerät gemeldet, ohne Bootloader-Zusatz
                if typ == "Servo" and ent is not None and ent[1] is not None and ent[1].get("kind") in ("servo", "other"):  # v1.40/v1.41: der type-String des Geraets ist der Typ (bekannte Namen uebersetzt)
                    shown = OTHER_TYPE_NAMES.get(ent[1].get("type"), ent[1].get("type")) or None
                if typ == "Classic" and uno and shown not in ("blockiert", "unbekannt"):  # v1.52: Haupttyp Uno: nicht 'Nano'
                    shown = "Uno"  # v1.52
                block_hint = _wtr("Bitte den anderen USB-Stecker des Boards verwenden.") if (typ == "Pro" and not self._fw_mode and str(getattr(self, "_port_chips", {}).get(dev, "")) == "ESP32S3_USB") else ""  # v1.59: Hinweis in der gesperrten Zeile
                # if ev["reason"] == "hardware" and not ev["sel"] and spec_.hardware == "AM328":  # v1.63  # v1.63  # v1.63 (entfallen)
                rows.append({"typ": typ, "shown": shown, "dev": dev, "desc": desc, "usb": usb, "offline": False, "block_hint": block_hint, "sel": ev["sel"], "confirm": ev["confirm"], "rekey": ev["rekey"], "hw": ev["hardware"]})  # v1.59  # v1.63
            # if stored and stored not in all_devs and not self._fw_mode:  # v1.45: Firmware-Auswahl: kein abwesendes Geraet in der Liste  # v1.63 (entfallen)
            if stored and stored not in all_devs and not self._sheetless() and not any(self._is_selectable(r) for r in rows):  # v1.45: Firmware-Auswahl: kein abwesendes Geraet in der Liste  # v1.63: auch nicht, wenn ein anderes waehlbares Geraet angeschlossen ist  # v1.63: auch nicht in der ATMEGA-Auswahl
                rows.append({"typ": spec_.group, "dev": stored, "desc": "", "usb": "", "offline": True, "sel": True})   # das Board des Blattes steht immer in der Liste  # v1.63

            def key(r):
                m = re.search(r"(\d+)$", r["dev"])
                g = -1 if r["typ"] == spec_.group else (self._GROUPS.index(r["typ"]) if r["typ"] in self._GROUPS else len(self._GROUPS))  # v1.63: eigene Geraete zuerst  # v1.63: die Gruppe des key zuerst
                return (g, int(m.group(1)) if m else 0, r["dev"])
            rows.sort(key=key)
            devs = [r["dev"] for r in rows]
            online = [r for r in rows if not r["offline"] and self._is_selectable(r)]   # v1.19: Servo-Module sind nicht als Lichtmaschine waehlbar  # v1.45
            selectable = [r["dev"] for r in rows if self._is_selectable(r)]  # v1.45
            sel = self._sel_dev
            if sel not in selectable:
                # new = [d for d in selectable if self._prev_devs is not None and d not in self._prev_devs and not self._row_offline(rows, d)]  # v1.54 (entfallen)
                auto = [r["dev"] for r in rows if self._is_selectable(r) and not self._not_auto(r)]  # v1.54: andere MobaLedLib Geraete nie von selbst waehlen  # v1.61: auch Geraete anderer Typen nicht
                new = [d for d in auto if self._prev_devs is not None and d not in self._prev_devs and not self._row_offline(rows, d)]  # v1.54
                if new:
                    sel = new[0]                                            # neu angeschlossenes Geraet wird gewaehlt
                elif stored in [r["dev"] for r in online]:               # v1.38: der gespeicherte Anschluss nur, wenn er auch angeschlossen ist
                    sel = stored
                else:
                    # pref = [r for r in online if r["typ"] == sheet] or online  # v1.54 (entfallen)
                    pref = [r for r in online if r["typ"] == sheet] or [r for r in online if not self._not_auto(r)]  # v1.54: ein anderes MobaLedLib Geraet nur durch Klick  # v1.61: Geraete anderer Typen auch nur durch Klick
                    sel = pref[0]["dev"] if pref else (stored if stored in selectable else None)   # v1.38: nur ohne angeschlossenes Geraet bleibt der gespeicherte (offline) gewaehlt
            if self._fw_mode and self._fw_platform and not self._sel_user:  # v1.49: ein Geraet derselben Plattform wie die Firmware bevorzugen (die Abfrage liefert die Plattform erst nach und nach)
                want = self._fw_platform.strip().lower()
                match = [r["dev"] for r in rows if self._is_selectable(r) and not r["offline"] and self._device_platform(r["dev"]).lower() == want]
                if match and sel not in match:
                    sel = match[0]
            self._prev_devs = devs
            self._rows, self._sel_dev = rows, sel
            ns["LocalComPorts"] = devs
            ns["PortNames"] = [r["desc"] or r["dev"] for r in rows]
            self._info_refresh(rows, all_devs, sel)                         # v1.30: Abfrage im Hintergrund, die gewaehlte Zeile zuerst
            if not rows or sel is None:                                     # v1.19: auch wenn nur Servo-Module da sind: nichts zum Waehlen
                M07.CheckCOMPort = "999"
                if self._old_comport is not None:
                    import proggen.M07_COM_Port_New as M07New
                    M07New._Ident_Post(self._old_comport, M07New.Ident_Board_For(self._old_comport), "~MLLIDENT 0")  # v1.30: nicht blockierend  # v1.63
                    self._old_comport = None
                    M07New.Ident_Set_Device(None, None)  # v1.63
                return
            idx = devs.index(sel)
            cur = rows[idx]
            M07.CheckCOMPort_Txt = ns["PortNames"][idx]
            M07.CheckCOMPort = "999" if cur["offline"] else cur["dev"]       # offline: nichts blinken lassen
            self.Com_Port_No = idx
            self._sel_index = idx
            new_comport = None if cur["offline"] else cur["dev"]
            old_comport = self._old_comport
            import proggen.M07_COM_Port_New as M07New  # v1.63
            old_board = M07New.Ident_Board_For(old_comport) if old_comport is not None else None  # v1.63: vor dem Umstellen
            # ident = new_comport is not None and self._is_own(new_comport)  # v1.63  # v1.63 (entfallen: nicht nur das gesuchte Geraet)
            # ident = cur.get("hw") == "AM328" and self._answered_mllinfo(new_comport)  # v1.63  # v1.63 (entfallen: auch Pico und ESP32 nach ihrer Hardware)
            # M07New.Ident_Set_Device(new_comport if ident else None, "nano_ident" if ident else None)  # v1.63  # v1.63 (entfallen)
            ident_board = self._ident_board(cur) if new_comport is not None else None  # v1.63
            M07New.Ident_Set_Device(new_comport if ident_board else None, ident_board)  # v1.63  # v1.63
            if new_comport != old_comport:
                if old_comport is not None:
                    M07New._Ident_Post(old_comport, old_board, "~MLLIDENT 0")   # v1.30: nicht blockierend  # v1.63
                if new_comport is not None:
                    M07New.Ident_Send_Keepalive(new_comport)                # v1.30: nicht blockierend
                self._old_comport = new_comport
            old_ = ns["OldL_ComPorts"]
            if not M30.isInitialised(old_) or list(old_) != devs:
                logger.info("Anschluesse: %s (Blatt: %s, unbekannte Ports anzeigen: %s, gewaehlt: %s)",
                            ["%s:%s%s" % (r["typ"], r["dev"], "(offline)" if r["offline"] else "") for r in rows], sheet, self._show_unknown, sel)
            ns["OldL_ComPorts"] = devs

        @staticmethod
        def _row_offline(rows, dev):  # v1.11
            return any(r["dev"] == dev and r["offline"] for r in rows)

        # ------------------------------------------------------------ Firmware-Info der ESP32/Pico (v1.18)
        def _info_refresh(self, rows, all_devs, sel=None):  # v1.18, v1.30: ESP32/Pico/Servo im Hintergrund abfragen: eine Warteschlange, die gewaehlte Zeile zuerst. Ohne Antwort nach 10 s erneut, hoechstens 3 Versuche
            import time
            import proggen.M07_COM_Port_New as _M07B  # v1.39
            for dev in [d for d in self._info if d not in all_devs]:  # abgesteckte Geraete vergessen
                self._info.pop(dev, None)
                _M07B.OTHER_TYPES.pop(dev, None)
                M07.SERVO_PORTS.pop(dev, None)                               # v1.19
            now = time.monotonic()
            todo = []
            for r in rows:
                dev = r["dev"]
                if not self._query_wanted(r) or dev in self._info_busy:  # v1.63: die Gruppe des key wird abgefragt, 'unbekannt' (keine Regel) nie  # v1.29: Servo-Module auch abfragen
                    continue
                ent = self._info.get(dev)
                if ent is not None:                                         # v1.25
                    info = ent[1]
                    complete = info is not None and (info.get("kind") in ("servo", "other") or info.get("ver"))
                    if complete or (ent[2] >= 3 and dev not in _M07B.BLOCKED_PORTS) or now - ent[0] < (3 if ent[2] < 2 else 10):  # v1.31: erster Wiederholungsversuch nach 3 s
                        continue
                todo.append((dev, self._query_board(r["typ"])))  # v1.63  # v1.33: Classic = Nano/Uno
            with self._info_lock:
                for dev, board in todo:
                    self._info_busy.add(dev)
                    if dev == sel:
                        self._info_queue.insert(0, (dev, board))
                    else:
                        self._info_queue.append((dev, board))
                # row_ = next((r for r in rows if r["dev"] == sel), None)  # v1.43  # v1.63 (entfallen: die Bootloader-Abfrage setzt den Nano zurueck und laeuft erst bei OK, siehe _check_bootloader)
                # if row_ is not None and row_["typ"] == "Classic" and not row_["offline"] and sel not in self._boot and sel not in self._boot_busy and not self._sheet_is_uno():  # v1.52  # v1.63 (entfallen)
                #     self._boot_busy.add(sel)  # v1.63 (entfallen)
                #     pos_ = 0  # v1.63 (entfallen)
                #     for i_, x_ in enumerate(self._info_queue):  # v1.63 (entfallen)
                #         if x_[0] == sel and x_[1] != "boot":  # v1.63 (entfallen)
                #             pos_ = i_ + 1  # v1.63 (entfallen)
                #     self._info_queue.insert(pos_, (sel, "boot"))  # v1.63 (entfallen)
                if sel is not None and sel in self._info_busy:              # gewaehlte Zeile nach vorn
                    ent = next((x for x in self._info_queue if x[0] == sel and x[1] != "boot"), None)
                    if ent is not None:
                        self._info_queue.remove(ent)
                        self._info_queue.insert(0, ent)
                if self._info_thread is None and self._info_queue:
                    self._info_thread = threading.Thread(target=self._info_loop, args=(self._info_queue,), name="MLLInfo", daemon=True)
                    self._info_thread.start()

        def _info_loop(self, queue):  # v1.30: ein Hintergrund-Thread fragt die Warteschlange nacheinander ab; endet, wenn sie leer ist oder der Dialog neu geoeffnet wurde
            while True:
                with self._info_lock:
                    if not queue or self._info_queue is not queue:
                        if self._info_queue is queue:
                            self._info_thread = None
                        return
                    dev, board = queue.pop(0)
                if board == "boot":                                          # v1.43
                    self._boot_one(dev)
                else:
                    self._info_one(dev, board)

        def _info_one(self, dev, board):  # v1.30: Typ und Version eines Anschlusses in EINER Sitzung (Query_Info). Dauer ueber 100 ms wird protokolliert
            import time
            t0 = time.monotonic()
            cfg = None
            fw = None
            nano = None  # v1.33
            try:
                import proggen.M07_COM_Port_New as M07New
                if board == "nano":                                         # v1.33: klassischer Arduino: '#?' (LEDs_AutoProg)
                    # if self._own_identities():  # v1.63  # v1.63 (entfallen: ein Nano bekommt nur '#?')
                    #     cfg, fw = M07New.Query_Info(dev, board, with_cfg=False)  # v1.63  # v1.63 (entfallen)
                    # if not (fw and str(fw.get("type", "")).upper() in self._own_identities()):  # v1.63 (entfallen)
                    #     nano = M07New.Query_Nano_Info(dev)  # v1.63  # v1.63 (entfallen)
                    nano, fw = M07New.Query_Nano_Device(dev)  # v1.63: nur '#?': die klassische Antwort (LichtMaschine) oder eine Zeile ~MLLINFO (Studio-Protokoll)
                else:
                    cfg, fw = M07New.Query_Info(dev, board, with_cfg=False)  # v1.63: die Geraetesuche braucht ~MLLCFG INFO nicht
            except Exception:                                               # noqa: BLE001
                logger.debug("Firmware-Abfrage an %s fehlgeschlagen", dev, exc_info=True)
            info = None
            if nano:                                                        # v1.33: Version der MobaLedLib-Bibliothek und Datum aus der Startmeldung
                info = {"kind": "nano", "ver": nano.get("ver", ""), "board": nano.get("board", ""), "date": nano.get("date", "")}
                if fw and fw.get("type"):  # v1.63: der Typ, den das Gerät auf ~MLLINFO meldet (LICHTMASCHINE, S88GATEWAY ...)
                    info["type"] = str(fw["type"]).upper()  # v1.63
                    info["platform"] = fw.get("platform", "")  # v1.63
            elif fw and str(fw.get("type", "")).upper() in self._own_identities():  # v1.63  # v1.63: Identitaet des gesuchten Geraets: das gesuchte Gerät: weder LichtMaschine noch "Anderes MobaLedLib Gerät"
                M07.SERVO_PORTS.pop(dev, None)  # v1.63: Query_Info hat es als anderes Gerät vermerkt
                import proggen.M07_COM_Port_New as _M07O  # v1.63
                _M07O.OTHER_TYPES.pop(dev, None)  # v1.63
                info = {"kind": "own", "type": str(fw["type"]).upper(), "ver": fw.get("ver", ""), "platform": fw.get("platform", "")}  # v1.63
            elif fw and fw.get("type") and fw.get("type") != "LICHTMASCHINE" and cfg is None:  # v1.40: jeder andere type: 'Andere MobaLedLib Geraete'                         # v1.19: Servo-Modul (PicoServo-Tiny)
                info = {"kind": "servo" if fw["type"] == "PICOSERVO" else "other", "type": fw["type"], "ver": fw.get("ver", ""), "platform": fw.get("platform", "")}  # v1.40: unbekannter type-String wird als Typ uebernommen  # v1.49: Plattform fuer die Firmware-Auswahl
            elif cfg is not None or (fw and fw.get("type") == "LICHTMASCHINE"):
                info = dict(cfg) if cfg is not None else {}
                if fw and fw.get("type") == "LICHTMASCHINE":                 # v1.20: webMLL-Version und Plattform aus ~MLLINFO
                    info["ver"] = fw.get("ver", "")
                    info["platform"] = fw.get("platform", "")
            dt_ms = (time.monotonic() - t0) * 1000.0
            if info is None:                                                 # v1.36: jede Abfrage mit Ergebnis und Dauer ins Protokoll
                what = "keine Antwort"
            else:
                what = (info.get("type") or info.get("kind") or "LichtMaschine") + " V" + str(info.get("ver", ""))  # v1.63
                if info.get("platform"):
                    what += " " + str(info["platform"])
            logger.info("Geraeteabfrage %s (%s): %s, %.0f ms%s", dev, board, what, dt_ms, " (langsam)" if dt_ms > 100 else "")
            prev = self._info.get(dev)
            tries = (prev[2] if prev else 0) + 1                            # v1.25: Anzahl der Versuche
            self._info[dev] = (time.monotonic(), info, tries)
            with self._info_lock:
                self._info_busy.discard(dev)
            if getattr(self, "IsActive", False):                            # v1.19: Servo-Module sofort aus der Auswahl nehmen
                try:
                    self._compute_new()
                except Exception:                                           # noqa: BLE001
                    logger.debug("Geraeteliste nach der Firmware-Abfrage nicht neu berechnet", exc_info=True)
            try:                                                            # v1.39
                self._update_blocked_status()
            except Exception:                                               # noqa: BLE001
                logger.debug("Status 'Anschluss belegt' nicht gesetzt", exc_info=True)
            ui_ = self._ui
            if ui_ and ui_.get("render_list"):
                try:
                    ui_["loop"].call_soon_threadsafe(ui_["render_list"])
                except Exception:                                           # noqa: BLE001  (Dialog inzwischen geschlossen)
                    logger.debug("Geraeteliste nach der Firmware-Abfrage nicht aktualisiert", exc_info=True)

        def _boot_suffix(self, dev):  # v1.43: Zusatz zum Typ 'Nano' nach der Bootloader-Abfrage
            names = {M02.BOARD_NANO_OLD: " alt", M02.BOARD_NANO_NEW: " neu", M02.BOARD_NANO_FULL: " Full"}
            return names.get(self._boot.get(dev), "")

        def _boot_one(self, dev):  # v1.43: Bootloader des gewaehlten Nano ermitteln (einmal je Oeffnen des Dialogs)
            board = None
            try:
                import proggen.M07_COM_Port_New as M07New
                board = M07New.Query_Nano_Bootloader(dev)
            except Exception:                                               # noqa: BLE001
                logger.debug("Bootloader-Abfrage an %s fehlgeschlagen", dev, exc_info=True)
            self._boot[dev] = board or ""
            with self._info_lock:
                self._boot_busy.discard(dev)
            if getattr(self, "IsActive", False):
                try:
                    self._compute_new()
                except Exception:                                           # noqa: BLE001
                    logger.debug("Geraeteliste nach der Bootloader-Abfrage nicht neu berechnet", exc_info=True)
            ui_ = self._ui
            if ui_ and ui_.get("render_list"):
                try:
                    ui_["loop"].call_soon_threadsafe(ui_["render_list"])
                except Exception:                                           # noqa: BLE001
                    logger.debug("Geraeteliste nach der Bootloader-Abfrage nicht aktualisiert", exc_info=True)

        def _needs_bootloader(self, row):  # v1.63: Bootloader abfragen? Bei OK fuer jedes ATMEGA-Geraet (Hardware AM328), nicht beim Uno, nicht ohne Geraet und nicht, wenn die Einstellung die Abfrage ausschaltet
            if row is None or row["offline"] or str(row["dev"]).upper().startswith("IP:") or row["dev"] in self._boot:
                return False
            if (row.get("hw") or self._select_spec().hardware) != "AM328":
                return False
            if not self._sheetless() and self._sheet_is_uno():
                return False
            return bool(M07.Detect_Bootloader_Enabled())

        def _check_bootloader(self, dev):  # v1.63: Bootloader des gewaehlten Geraets abfragen (setzt den Nano per DTR zurueck); blockierend, im Hintergrund-Thread aufrufen
            logger.info("Geraeteauswahl: Bootloader am %s wird geprueft ...", dev)  # v1.63
            self._boot_busy.add(dev)
            self._boot_one(dev)
            board = self._boot.get(dev)  # v1.63
            logger.info("Geraeteauswahl: Bootloader am %s: %s", dev, ("Nano%s (%s)" % (self._boot_suffix(dev), board)) if board else "nicht erkannt")  # v1.63

        def _apply_nano_bootloader(self):  # v1.43: bei OK den ermittelten Bootloader des gewaehlten Nano in die Geraeteoptionen (Build Optionen) eintragen
            dev = self._sel_dev
            board = self._boot.get(dev) if dev else None
            row = self._row(dev) if dev else None
            if not board or row is None or row["typ"] != "Classic":
                return
            if self._sheet_is_uno():  # v1.52: Haupttyp Uno: das Blatt bleibt Uno (der Bootloader eines Uno sieht aus wie Nano neu)
                return  # v1.52
            try:
                import proggen.M28_Diverse as M28
                old = M28.Get_Old_Board(True)
                if old == board:
                    return
                M28.Change_Board_Typ(True, board)
                logger.info("Geraeteauswahl: Bootloader des Nano an %s ermittelt, Board %s eingetragen (vorher %r)", dev, board, old)
            except Exception:                                               # noqa: BLE001
                logger.exception("Board des Nano nicht eingetragen")

        def _needs_chip_check(self, row):  # v1.59
            """Soll esptool den Chip pruefen? Nur bei einer LichtMaschine Pro, bei einem Wechsel des Anschlusses (nicht der gespeicherte), nicht bei WLAN und einmal je Anschluss und Programmlauf"""  # v1.59
            from headless import headless_usb_detect as UD  # v1.59
            dev = str(self._sel_dev or "")  # v1.59
            if not UD.s3_enabled() or self._fw_mode or row is None or row["typ"] != "Pro" or not dev or dev.upper().startswith("IP:") or dev.upper() in UD.VERIFIED:  # v1.59: nur mit der Einstellung ESP32-S3 Unterstuetzung
                return False  # v1.59
            if dev.upper() == str(self._stored_port or "").strip().upper():  # v1.59: derselbe Anschluss wie vorher: kein Wechsel
                return False  # v1.59
            if str(getattr(self, "_port_chips", {}).get(dev, "")) == "ESP32S3_USB":  # v1.59: der USB-Stecker des ESP32-S3 ist gesperrt, dort gibt es nichts zu pruefen
                return False  # v1.59
            plat = self._device_platform(dev).upper()  # v1.59: hat die Firmware schon auf ~MLLINFO geantwortet, steht der Chip in platform= (ohne Reset, ohne die ca. 2 s von esptool)
            if plat in ("ESP32", "ESP32S3"):  # v1.59
                UD.set_verified_chip(dev, plat)  # v1.59
                logger.info("Chip-Pruefung an %s: %s laut ~MLLINFO, esptool nicht noetig", dev, plat)  # v1.59
                return False  # v1.59
            return True  # v1.59: ohne Antwort der Firmware (aeltere Firmware, Bootloader, leerer Chip) prueft esptool

        def _verify_esp32_chip(self, dev):  # v1.59
            """Chip des Anschlusses mit esptool bestimmen (headless_esp32_ota.detect_chip) und fuer diesen Programmlauf merken (headless_usb_detect.set_verified_chip). Laeuft im Hintergrund.
            Der Anschluss wird vorher getrennt, falls das Programm damit verbunden ist (esptool braucht ihn). Schlaegt die Pruefung fehl, gilt weiter die USB-Kennung. True, wenn der Chip bestaetigt wurde."""  # v1.59
            try:  # v1.59
                # from headless import headless_usb_detect as UD  # v1.59  # v1.60 (entfallen)
                # from headless import headless_esp32_ota as OTA  # v1.59  # v1.60 (entfallen)
                try:  # v1.59
                    import mlpyproggen.Prog_Generator as PG  # v1.59
                    c = PG.global_controller  # v1.59
                    if c.is_connection_open() and str(getattr(c, "ARDUINO_current_portname", "") or "").upper() == str(dev).upper():  # v1.59
                        c.disconnect()  # v1.59
                except Exception:                                      # noqa: BLE001  # v1.59
                    logger.debug("Trennen vor der Chip-Pruefung fehlgeschlagen", exc_info=True)  # v1.59
                # import proggen.M28_Diverse as M28  # v1.59  # v1.60 (entfallen)
                # import proggen.M08_ARDUINO as M08  # v1.59  # v1.60 (entfallen)
                # pio = M08.Find_PIO() if M28.Is_PlatformIO() else None  # v1.59  # v1.60 (entfallen)
                # chip = OTA.detect_chip(dev, lambda text: logger.info("esptool: %s", str(text).strip()[:400]), pio=pio)  # v1.59  # v1.60 (entfallen)
                # logger.info("Chip-Pruefung mit esptool an %s: %s", dev, chip or "nicht bestimmt (es gilt die USB-Kennung)")  # v1.59  # v1.60 (entfallen)
                # UD.set_verified_chip(dev, chip)  # v1.59  # v1.60 (entfallen)
                # return bool(chip)  # v1.59  # v1.60 (entfallen)
                from _web import web_serial as WS  # v1.60
                return WS.verify_esp32_chip(dev)  # v1.60: dieselbe Prüfung wie beim Verbinden, unter der Anschluss-Sperre
            except Exception:                                          # noqa: BLE001  # v1.59
                logger.exception("Chip-Pruefung mit esptool fehlgeschlagen")  # v1.59
                return False  # v1.59

        def _apply_esp32_chip(self):  # v1.59: bei OK die Build-Optionen nach dem Chip des gewaehlten Anschlusses (ESP32 oder ESP32-S3) in die Geraeteoptionen eintragen
            """Der Anwender waehlt immer LichtMaschine Pro. Ist der gewaehlte Anschluss ein ESP32-S3 (USB-Kennung 303A, csv/Lichtmaschinen_prop.json chips), gelten die Build Optionen BOARD_ESP32S3, bei einem
            klassischen ESP32 (CP210x) BOARD_ESP32. Ein Anschluss ohne bekannten Chip (zum Beispiel eine USB-UART-Bruecke CH343) laesst die Einstellung unveraendert. True, wenn die Option geaendert wurde."""  # v1.59
            dev = self._sel_dev  # v1.59
            row = self._row(dev) if dev else None  # v1.59
            if row is None or row["typ"] != "Pro" or self._fw_mode:  # v1.59
                return False  # v1.59
            try:  # v1.59
                from headless import headless_usb_detect as UD  # v1.59
                chip = UD.chip_for_device(dev, comports=ST.list_com_ports)  # v1.59: ESP32-S3 je nach Weg der seriellen Schnittstelle (USB oder UART)
                if UD.s3_enabled() and self._device_platform(dev) == "ESP32S3" and not str(chip).startswith("ESP32S3"):  # v1.59: nur mit der Einstellung ESP32-S3 Unterstuetzung; die Firmware meldet ESP32S3, die USB-Kennung nicht: S3 am UART-Anschluss (USB-UART-Bruecke)
                    chip = "ESP32S3"  # v1.59
                want = M02.ESP32_Board_for_chip(chip)  # v1.59
                cur = self._read_buildopt()  # v1.59
                if not want or M02.Same_ESP32_Option(cur, want):  # v1.59: das Blatt hat schon den richtigen Chip und Weg
                    return False  # v1.59
                self._remember_variant(cur)  # v1.59
                self._write_buildopt(want)  # v1.59
                logger.info("Geraeteauswahl: Chip an %s ist %s, Build Optionen %r (vorher %r)", dev, ("ESP32-S3 (USB)" if M02.Is_ESP32S3_USB(want) else "ESP32-S3 (UART)") if M02.Is_ESP32S3(want) else "ESP32", want, cur)  # v1.59
                return True  # v1.59
            except Exception:                                               # noqa: BLE001  # v1.59
                logger.exception("Chip des ESP32 nicht eingetragen")  # v1.59
                return False  # v1.59

        def _info_version(self, dev):  # v1.21: Version fuer die Spalte (webMLL-Version aus ~MLLINFO)
            import proggen.M07_COM_Port_New as _M07B  # v1.39
            if dev in _M07B.BLOCKED_PORTS:
                return ""
            ent = self._info.get(dev)
            if ent is None:
                return "…" if dev in self._info_busy else ""
            info = ent[1]
            if info is None:
                return "–" if ent[2] >= 3 else "…"            # v1.31: waehrend der Wiederholungen weiter Punkte statt Strich
            return info.get("ver") or "–"

        def _info_text(self, dev):  # v1.18: Text fuer die Zeile des Geraets (leer, solange nichts zu sagen ist)
            tr = M09.Get_Language_Str
            ent = self._info.get(dev)
            if ent is None:
                return tr("Firmware wird abgefragt ...") if dev in self._info_busy else ""
            info = ent[1]
            if info is None:
                return tr("keine Firmware-Antwort")
            if info.get("kind") == "other":                                # v1.40
                return str(OTHER_TYPE_NAMES.get(info.get("type"), info.get("type", ""))) + " V" + str(info.get("ver", ""))
            if info.get("kind") == "servo":                                 # v1.19
                return tr("Servo-Modul PicoServo-Tiny") + " V" + info["ver"]
            if info.get("ver"):                                             # v1.21: webMLL-Version, mit der die Firmware gebaut wurde
                return "V" + info["ver"]                                  # v1.22: nur die Version, wie beim Servo-Modul
            return tr("webMLL-Version unbekannt")

        # ------------------------------------------------------------ Aktualisierung (auch aus dem Zeitgeber-Thread)
        def _compute(self, DefaultPort):
            LocalComPorts, PortNames = M07.EnumComPorts(self._show_unknown, ns["PortNames"], PrintDebug=ns["LocalPrintDebug"])
            ns["LocalComPorts"], ns["PortNames"] = LocalComPorts, PortNames
            if not M30.isInitialised(LocalComPorts):
                M07.CheckCOMPort = "999"
                # Kein Port verfuegbar: _old_comport zuruecksetzen und Ident_Stop senden  # v1.10
                if self._old_comport is not None:  # v1.10
                    import proggen.M07_COM_Port_New as M07New  # v1.10
                    M07New._Ident_Send_Cmd(self._old_comport, M07New._Ident_Board(), "~MLLIDENT 0")  # v1.10
                    self._old_comport = None  # v1.10
                return [], "", ""
            spin = self._sel_index
            spin_max = len(LocalComPorts) - 1
            # if DefaultPort != " ":  # v1.05 (entfallen)
            if DefaultPort not in (" ", 0, "", None):                       # 0 heisst 'keine Vorgabe' (so ruft der Zeitgeber der blinkenden LEDs auf): sonst wurde ein neu angeschlossenes Geraet nie gewaehlt  # v1.05
                for i in range(len(LocalComPorts)):
                    if DefaultPort == LocalComPorts[i]:
                        spin = i
            else:
                old = ns["OldL_ComPorts"]
                if M30.isInitialised(old) and len(LocalComPorts) > len(old):
                    spin = len(LocalComPorts) - 1                           # ein Anschluss ist dazugekommen und steht am Ende: der neue wird gewaehlt  # v1.05
                    for ix in range(len(old)):
                        if LocalComPorts[ix] != old[ix]:
                            spin = ix
                            break
            spin = max(0, min(spin, spin_max))
            if PortNames == []:
                PortNames.append(" ")
                LocalComPorts.append(" ")
            M07.CheckCOMPort_Txt = PortNames[spin]
            port = LocalComPorts[spin]
            M07.CheckCOMPort = "999" if port == " " else port
            self.Com_Port_No = spin
            self._sel_index = spin

            # Pruefen ob sich der COM Port geaendert hat  # v1.10
            new_comport = port if port not in (" ", "999") else None  # v1.10
            old_comport = self._old_comport  # v1.10

            if new_comport != old_comport and (new_comport is not None or old_comport is not None):  # v1.10
                # COM Port hat sich geaendert: Ident_Stop an alten, Ident_Send_Keepalive an neuen  # v1.10
                logger.debug("COM Port gewechselt: %s -> %s", old_comport, new_comport)  # v1.10
                if old_comport is not None:  # v1.10
                    import proggen.M07_COM_Port_New as M07New  # v1.10
                    M07New._Ident_Send_Cmd(old_comport, M07New._Ident_Board(), "~MLLIDENT 0")  # v1.10
                if new_comport is not None:  # v1.10
                    import proggen.M07_COM_Port_New as M07New  # v1.10
                    M07New.Ident_Send_Keepalive(new_comport)  # v1.10
                self._old_comport = new_comport  # v1.10

            old_ = ns["OldL_ComPorts"]  # v1.05
            if not M30.isInitialised(old_) or list(old_) != list(LocalComPorts):  # v1.05
                try:                                                        # nur wenn sich die Liste aendert: die Zeile im Protokoll zeigt, was das Programm sieht (Anschluesse, Board, unbekannte Ports)  # v1.05
                    import proggen.M02a_Public as _M02a  # v1.05
                    logger.info("Anschluesse: %s (Board %s, unbekannte Ports anzeigen: %s, gewaehlt: %s)", list(LocalComPorts), _M02a.Get_BoardTyp(), self._show_unknown, port)  # v1.05
                except Exception:                                           # noqa: BLE001  # v1.05
                    logger.debug("Anschlussliste nicht protokolliert", exc_info=True)  # v1.05
            ns["OldL_ComPorts"] = LocalComPorts
            avail_txt = M30.DelLast("".join(p + " " for p in LocalComPorts)) if LocalComPorts else ""
            try:                                                            # v1.06/v1.07: "Andere Typen" als anklickbare Liste (Anschluss, Typ)
                self._other = M07.Other_Type_Port_List()
            except Exception:                                               # noqa: BLE001
                self._other = []
            return LocalComPorts, port, avail_txt

        def Update_SpinButton(self, DefaultPort):
            if not getattr(self, "IsActive", False):  # v1.03
                # Kein Dialog offen (geschlossen oder nie geoeffnet): den Zeitgeber der blinkenden LEDs beenden (CheckCOMPort = " "). Ohne das setzte das Tk-Original unten
                # CheckCOMPort immer wieder auf den ersten Port, der Zeitgeber lief endlos und oeffnete den Port jede Sekunde (esptool: Zugriff verweigert).
                M07.CheckCOMPort = " "  # v1.03
                return  # v1.03
            if not wd.bridge_usable() and self._ui is None:
                return super().Update_SpinButton(DefaultPort)
            if not self.isInitialised:
                return
            if self._new_layout:  # v1.11
                self._compute_new()
                ui_ = self._ui
                if ui_ and ui_.get("render_list"):
                    ui_["loop"].call_soon_threadsafe(ui_["render_list"])
                if self._sel_index != self._old_spin:
                    self._old_spin = self._sel_index
                    self.Show_Status(False, M09.Get_Language_Str("Aktualisiere Status ..."))
                return
            ports, port, avail = self._compute(DefaultPort)
            ui_ = self._ui
            if ui_ and ui_["select"] is not None:
                def apply():
                    sel = ui_["select"]
                    sel.set_options(ports, value=port if port in ports else None)
                    ui_["avail"].set_text(avail)
                    ui_["render_other"]()  # v1.07
                ui_["loop"].call_soon_threadsafe(apply)
            if self._sel_index != self._old_spin:
                self._old_spin = self._sel_index
                self.Show_Status(False, M09.Get_Language_Str("Aktualisiere Status ..."))

        def _blocked_text(self):  # v1.39: der vorhandene Text aus __Blink_Arduino_LED (M07_COM_Port_New)
            def t(x):
                return M09.Get_Language_Str(x, False, M09.xlWhole)
            return t("Achtung: Das Gerät wird von einem anderen Programm benutzt.") + vbCr + t("(Serieller Monitor?)") + vbCr + t("Das Programm muss geschlossen werden!")

        def _update_blocked_status(self):  # v1.39: Meldung sofort setzen bzw. loeschen, wenn sich Auswahl oder Zustand aendern (der Zeitgeber erneuert sie jede Sekunde)
            import proggen.M07_COM_Port_New as _M07B
            blocked = self._sel_dev is not None and self._sel_dev in _M07B.BLOCKED_PORTS
            if blocked or getattr(self, "_blocked_shown", False):
                self._blocked_shown = blocked
                self.Show_Status(False, "")

        def Show_Status(self, ErrBox, Msg):
            if not self.isInitialised or self._ui is None:
                return
            blocked_sel = False  # v1.39
            if getattr(self, "_new_layout", False) and self._sel_dev is not None:  # v1.39: der gewaehlte Anschluss wird von einem anderen Programm benutzt
                import proggen.M07_COM_Port_New as _M07B
                if self._sel_dev in _M07B.BLOCKED_PORTS:
                    blocked_sel = True
                    ErrBox, Msg = True, self._blocked_text()
            if ErrBox and not blocked_sel and getattr(self, "_new_layout", False) and any(not r["offline"] and r["typ"] != "Servo" for r in self._rows):  # v1.38: 'Kein COM Port erkannt' nicht, solange Geraete in der Liste stehen (der gewaehlte war nur offline)
                ErrBox, Msg = False, ""
            ui_ = self._ui

            def apply():
                if ErrBox:
                    ui_["error"].set_text(str(Msg))
                    ui_["error"].set_visibility(True)
                    ui_["status"].set_visibility(False)
                else:
                    ui_["status"].set_text(str(Msg))
                    # ui_["status"].set_visibility(True)  # v1.17 (entfallen)
                    ui_["status"].set_visibility(not getattr(self, "_new_layout", False))  # v1.17: Geraeteauswahl: Name des Anschlusses steht schon in der Liste, keine Statuszeile darueber
                    ui_["error"].set_visibility(False)
            ui_["loop"].call_soon_threadsafe(apply)

        # ------------------------------------------------------------ Dialog
        def SelectDevice(self, Title, key, storedPort="", allowIdentityChange=True, allowDeviceKeyChange=False, confirmIdentityChange=True, mode="", text="", own_type="", fw_platform=""):  # v1.63  # v1.63
            """Die eine Geraeteauswahl. Sie sucht das Geraet key (csv/Lichtmaschinen_prop.json, devices); die Regeln stehen in web_device_rules.evaluate_port:
            Geraete, deren Regel-Sets (detectionRules) zum key passen und deren Identitaet (~MLLINFO) stimmt oder nicht ermittelt werden kann, stehen in der Gruppe des key; Geraete mit derselben
            Hardware und anderer Identitaet unter 'Andere MobaLedLib Geraete' (waehlbar nur mit allowIdentityChange, OK fragt nach, wenn confirmIdentityChange); Geraete anderer Hardware und
            Anschluesse ohne Regel nur mit 'Unbekannte Ports anzeigen' (Geraete anderer Hardware waehlbar nur mit allowDeviceKeyChange, nur bei LichtMaschinen: OK fragt nach dem Geraet).
            storedPort ist von der Regelpruefung ausgenommen. mode: 'fw' (Firmware-Installation des Pico, anderes Bild); immer bleibt das Blatt unveraendert. text: Text neben der Liste (das Bild kommt
            von key), own_type: weiterer type, mit dem sich das gesuchte Geraet auf ~MLLINFO meldet. Rueckgabe: (Anschluss, Board-Option des Bootloaders oder '')"""
            import proggen.M07_COM_Port_New as M07New
            from _web import web_device_rules as DS
            from _web import web_startpage as SP
            spec = DS.build_spec(key, SP.load_devices(SP._own_base_dir()), allow_identity_change=allowIdentityChange, allow_key_change=allowDeviceKeyChange,
                                 confirm_identity_change=confirmIdentityChange, extra_identities=(own_type,), text=text)
            self._spec = spec
            self._fw_mode = mode == "fw"
            self._fw_platform, self._sel_user = str(fw_platform or ""), False
            self.chosen_board, self.chosen_kind = "", ""
            try:
                if mode == "fw":
                    pressed, port = M07New.Select_Arduino_w_Blinking_LEDs_Dialog(M09.Get_Language_Str("Überprüfung des USB Ports"), Title, "", "PICO_Image", False,
                                                                                M09.Get_Language_Str(' ; A Abbruch; O Ok'), storedPort, MainBoard=True)
                else:
                    pressed, port = M07New.Select_Arduino_w_Blinking_LEDs_Dialog(M09.Get_Language_Str("Überprüfung des USB Ports"), Title, "", "LED_Image", True,
                                                                                M09.Get_Language_Str(' ; A Abbruch; O Ok'), storedPort)
            finally:
                self._spec = None
                self._fw_mode = False
                self._fw_platform = ""
            port = str(port or "").strip().lstrip("*-").strip()
            if pressed == 3 and port not in ("", "999"):
                return port, self.chosen_board
            return "", ""

        def SelectPicoDevice(self, Title, stored="", platform=""):  # v1.45  # v1.49: platform der gewaehlten Firmware  # v1.63: Aufruf von SelectDevice
            """Geraeteauswahl fuer die Firmware-Installation des Pico (siehe SelectDevice): Pico-Geraete, auch mit unbekannter Firmware, und andere MobaLedLib Geraete sind waehlbar (ohne Abfrage); das Blatt bleibt unveraendert.
            Rueckgabe: der gewaehlte Anschluss oder '' (Abbruch oder kein Geraet)."""  # v1.45
            return self.SelectDevice(Title, "Pico", stored, allowIdentityChange=True, allowDeviceKeyChange=False, confirmIdentityChange=False, mode="fw", fw_platform=platform)[0]  # v1.63

        def ShowDialog(self, Caption, Title, Text, Picture, Buttons, FocusButton, Show_ComPort, Red_Hint,
                       ComPort_IO, PrintDebug=False):
            if not wd.bridge_usable():
                return super().ShowDialog(Caption, Title, Text, Picture, Buttons, FocusButton, Show_ComPort,
                                          Red_Hint, ComPort_IO, PrintDebug)
            # wlan_device = InStr(P01.Cells(M02.SH_VARS_ROW, M25.BUILDOP_COL), "WLAN") > 0 and not self._fw_mode  # v1.45  # v1.63 (entfallen)
            wlan_device = InStr(P01.Cells(M02.SH_VARS_ROW, M25.BUILDOP_COL), "WLAN") > 0 and not self._sheetless()  # v1.45  # v1.63
            if wlan_device:
                Caption = M09.Get_Language_Str("Überprüfung des mDNS-Gerät")
                Title = M09.Get_Language_Str("Auswahl der mDNS-IP Adresse")
                Text = M09.Get_Language_Str("Es werden alle mDNS-IP Adressen gesucht mit denen sich ein MLL-Gerät meldet.")
                Red_Hint = ""
                Picture = "PICOWL_Image"
            buttons = split_buttons(Buttons)
            if len(Buttons.split(";")) != 3:
                P01.MsgBox("Internal Error in Select_COM_Port_UserForm: 'Buttons' must be a string with 3 buttons "
                           "separated by ';'" + vbCr + "Wrong: '" + Buttons + "'", vbCritical, "Internal Error")
                M30.EndProg()
            windows = P01.checkplatform("Windows") is True
            # self._show_unknown = not windows  # v1.04 (entfallen)
            self._show_unknown = self._initial_show_unknown(windows)  # v1.04
            hints = info["hints"]
            hint = ""
            if Show_ComPort and hints:
                hint = hints[0] if not windows else (hints[1] if len(hints) > 1 else hints[0])
                if wlan_device and len(hints) > 2:
                    hint = hints[2]
                hint = M09.Get_Language_Str(hint)
            image = ""
            # img_file = os.path.join(here, "images", Picture + ".png")  # v1.08 (entfallen)
            # if os.path.exists(img_file):  # v1.08 (entfallen)
            #     image = "/mll_images/" + Picture + ".png"  # v1.08 (entfallen)
            try:  # v1.08: Dateiname ohne Beachtung der Gross-/Kleinschreibung (LED_Image -> LED_image.png), sonst fehlt das Bild unter Linux
                wanted = (Picture + ".png").lower()  # v1.08
                found = next((f for f in os.listdir(os.path.join(here, "images")) if f.lower() == wanted), None)  # v1.08
            except OSError:  # v1.08
                found = None  # v1.08
            if found:  # v1.08
                image = "/mll_images/" + found  # v1.08
            self.title = M09.Get_Language_Str(Caption)
            self._old_spin = -1
            self._sel_index = -1
            self._old_comport = None  # Zuruecksetzen beim Oeffnen des Dialogs  # v1.10
            ns["__LocalPrintDebug"] = PrintDebug
            ns["Pressed_Button"] = 0
            ports, port, avail = [], "", ""
            self.isInitialised = False
            self._other = []  # v1.07
            self._orig_buildopt = None  # v1.07: Build-Optionen beim Oeffnen, fuer 'Abbrechen' nach einem Typwechsel
            # if Show_ComPort and not wlan_device and not self._fw_mode:  # v1.07  # v1.45: die Firmware-Auswahl liest und aendert die Build Optionen des Blatts nicht  # v1.63 (entfallen)
            if Show_ComPort and not wlan_device and not self._sheetless():  # v1.07  # v1.45: die Firmware-Auswahl liest und aendert die Build Optionen des Blatts nicht  # v1.63
                self._orig_buildopt = self._read_buildopt()
                self._remember_variant(self._orig_buildopt)
            self._new_layout = bool(Show_ComPort and not wlan_device and Picture in ("LED_Image", "ESP32_Image", "PICO_Image"))  # v1.11
            if self._new_layout:  # v1.11: neuer Dialog der Lichtmaschine
                # self._show_unknown = bool(self._fw_mode)  # v1.46 (entfallen v1.48: auch in der Firmware-Auswahl zunaechst aus)
                self._show_unknown = False  # v1.48
                self._rows, self._sel_dev, self._prev_devs = [], None, None
                import proggen.M07_COM_Port_New as _M07B  # v1.39
                _M07B.OTHER_TYPES.clear()
                _M07B.BLOCKED_PORTS.clear()  # v1.39: blockierte Anschluesse werden bei jedem Oeffnen neu ermittelt
                M07.SERVO_PORTS.clear()  # v1.34: auch die Servo-Erkennung gilt nur fuer einen Dialog; Typ und Version werden bei jedem Oeffnen neu ermittelt
                self._boot, self._boot_busy = {}, set()  # v1.43: Bootloader-Abfrage je Nano (Anschluss -> Board-Option oder '')
                self._info, self._info_busy, self._info_queue, self._info_thread = {}, set(), [], None                     # v1.18: Firmware-Info je Anschluss (dev -> (Zeit, Info oder None))
                self._stored_port = self._norm_port(ComPort_IO)
                self._compute_new()
                view = self._board_view()
                tr = M09.Get_Language_Str
                hint = tr("Zur Identifikation blinken die LEDs des ausgewählten Geräts schnell.\nEin anderes Gerät kann in der obigen Liste gewählt werden.\n"  # v1.14: Hinweis zur Liste (statt Pfeiltasten)
                          "Das Gerät kann auch nachträglich angesteckt werden.")  # v1.14
                # v1.55: kein Rueckfall auf das Bild des Aufrufers (Picture, bei Uno das Bild der Classic): ohne Bild der Lichtmaschine bleibt die Flaeche leer
                spec = {"title": Title, "text": view["text"], "red_hint": view["red_hint"], "image": view["image"], "hint": hint, "buttons": buttons,
                        "list_title": tr("Gefundene Geräte"), "unknown_text": tr(info["unknown"] or "Unbekante Ports anzeigen"),  # v1.14: Geräte statt Boards
                        # "none_text": tr("Kein Board gefunden. Bitte das Board per USB anschließen."),  # v1.15 (entfallen)
                        "none_text": tr("Kein Gerät gefunden. Bitte das Gerät per USB anschließen."),  # v1.15: Gerät statt Board
                        "col_type": tr("Typ"), "col_port": tr("Port"), "col_usb": tr("USB-ID"), "col_version": tr("Version"), "col_name": tr("USB Kennung"), "offline_text": tr("offline"),
                        # "groups": {"Classic": "Classic (Nano / Uno)", "Pro": "Pro (ESP32)", "Pico": "Pico (Raspberry Pico)", "Servo": tr("Andere MobaLedLib Geräte") if self._fw_mode else tr("Andere MobaLedLib Geräte - nicht als Lichtmaschine wählbar"),"unbekannt": tr("Unbekannt")},  # v1.45  # v1.52 (entfallen)
                        # "groups": {"Classic": "Uno" if self._sheet_is_uno() else "Classic (Nano)", "Pro": "Pro (ESP32)", "Pico": "Pico (Raspberry Pico)", "Servo": tr("Andere MobaLedLib Geräte") if self._fw_mode else tr("Andere MobaLedLib Geräte - nicht als Lichtmaschine wählbar"),"unbekannt": tr("Unbekannt")},  # v1.45  # v1.52: Uno ist ein eigener Haupttyp  # v1.54 (entfallen)
                        "groups": {**self._key_groups(), "Classic": "Uno" if self._sheet_is_uno() else "Classic (Nano)", "Pro": "Pro (ESP32)", "Pico": "Pico (Raspberry Pico)", "Servo": tr("Andere MobaLedLib Geräte"), "unbekannt": tr("Unbekannt")},  # v1.45  # v1.52  # v1.54: beim Pico waehlbar (mit Sicherheitsabfrage)
                        "confirm_title": _wtr("Anderes MobaLedLib Gerät verwenden?"),  # v1.54
                        # "confirm_text": ...  # v1.54  # v1.63  # v1.63 (entfallen: ein Text fuer jedes gesuchte Geraet)
                        "confirm_text": _wtr("An %1 ist nicht {name} angeschlossen, sondern ein anderes MobaLedLib Gerät (%2).\nDiese Hardware ist für {name} möglicherweise ungeeignet. Das Programm für {name} kann die Firmware des Geräts überschreiben.\n\nSoll dieses Gerät wirklich als {name} verwendet werden?", name=self._select_spec().name),  # v1.63: Name des gesuchten Geraets (devices.name)
                        "yes_text": _wtr("Ja, verwenden"), "no_text_confirm": _wtr("Nein"),  # v1.54
                        "fw_mode": self._fw_mode,  # v1.45
                        "types": {"unbekannt": tr("unbekannt"), "Servo": tr("Servo")},
                        "ask_text": tr("Um welchen Typ handelt es sich bei %1?"), "no_text": tr("Abbrechen"),
                        "ask_options": {"Classic": "Classic (Nano / Uno)", "Pro": "Pro (ESP32)", "Pico": "Pico (Raspberry Pico)"}}
                import proggen.M07_COM_Port_New as _M07Dlg  # v1.37
                _M07Dlg.Device_Dialog_Open = True  # v1.37: stilles Verbinden (web_serial) ruht, solange der Dialog die Anschluesse belegt
                self.IsActive = True
                try:
                    pressed = wd.call_in_loop(_comport_async_new, self, spec, default=2)
                finally:
                    _M07Dlg.Device_Dialog_Open = False
                self.IsActive = False
                with self._info_lock:  # v1.30: keine weiteren Abfragen mehr; eine laufende abwarten, bevor der Anschluss frei gegeben wird
                    self._info_queue.clear()
                th = self._info_thread
                if th is not None and th is not threading.current_thread():
                    th.join(timeout=3)
                if self._old_comport is not None:
                    import proggen.M07_COM_Port_New as M07New
                    M07New._Ident_Send_Cmd(self._old_comport, M07New.Ident_Board_For(self._old_comport), "~MLLIDENT 0")  # v1.63
                    self._old_comport = None
                M07.CheckCOMPort = " "
                if pressed != 3:                                            # Abbrechen: Typwechsel rueckgaengig machen
                    if self._orig_buildopt is not None and self._read_buildopt() != self._orig_buildopt:
                        self._write_buildopt(self._orig_buildopt)
                        logger.info("Typwechsel in der Port-Auswahl durch Abbrechen rueckgaengig gemacht")
                ns["Pressed_Button"] = pressed
                if self._sel_dev:
                    ComPort_IO = self._sel_dev
                self._new_layout = False
                return pressed, ComPort_IO
            if Show_ComPort:
                ports, port, avail = self._compute(ComPort_IO)
                # _old_comport initialisieren nach dem ersten _compute  # v1.10
                self._old_comport = port if port not in (" ", "999") else None  # v1.10
            spec = {"title": Title, "text": Text, "red_hint": Red_Hint, "image": image, "show_port": Show_ComPort,
                    "ports": ports, "port": port if port in ports else None, "avail": avail,
                    "unknown_text": M09.Get_Language_Str(info["unknown"] or "Unbekante Ports anzeigen"),
                    "show_unknown": self._show_unknown, "hint": hint, "buttons": buttons,
                    "other_text": M09.Get_Language_Str("Andere Typen:"),
                    "switch_text": M09.Get_Language_Str("Zentrale auf %1 umstellen und %2 verwenden?"),
                    "yes_text": M09.Get_Language_Str("Ja"), "no_text": M09.Get_Language_Str("Nein"),  # v1.07
                    "main_col": Picture in ("LED_Image", "ESP32_Image", "PICO_Image", "PICOWL_Image")}  # v1.09: nur der Dialog der Lichtmaschine wechselt Bild und Text
            self.IsActive = True
            pressed = wd.call_in_loop(_comport_async, self, spec, default=2)
            self.IsActive = False
            # Ident_Stop an den aktiven COM Port senden beim Schliessen des Dialogs  # v1.10
            if self._old_comport is not None:  # v1.10
                import proggen.M07_COM_Port_New as M07New  # v1.10
                M07New._Ident_Send_Cmd(self._old_comport, M07New._Ident_Board(), "~MLLIDENT 0")  # v1.10
                self._old_comport = None  # v1.10
            M07.CheckCOMPort = " "
            if pressed == 2 and self._orig_buildopt is not None and self._read_buildopt() != self._orig_buildopt:  # v1.07: Abbrechen macht den Typwechsel rueckgaengig
                self._write_buildopt(self._orig_buildopt)
                logger.info("Typwechsel in der Port-Auswahl durch Abbrechen rueckgaengig gemacht")
            ns["Pressed_Button"] = pressed
            if Show_ComPort and M30.isInitialised(ns["LocalComPorts"]):
                ComPort_IO = ns["LocalComPorts"][max(0, min(self.Com_Port_No, len(ns["LocalComPorts"]) - 1))]
            return pressed, ComPort_IO

    return WebSelectComPort


def install_instance(F00):
    orig = getattr(F00, "Select_COM_Port_UserForm", None)
    if orig is not None and not getattr(type(orig), "_is_web", False):
        cls = make_class(type(orig))
        cls._is_web = True
        F00.Select_COM_Port_UserForm = cls()
        logger.info("Web-Formular installiert (Select_COM_Port_UserForm)")
