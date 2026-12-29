# Datei-Version: 1.114 (2026-12-29) - options.py
# ----------------------------------------------------------------------------------------------
# Name:           options.py
# Path:           _web/forms/options.py
# Version:        1.114
# Last Update:    2026-12-29
# Author:         Harold Linke, Jürgen Winkler
# Licence:        LGPL V2.1
# History of Change:
#   1.114  2026-12-29  Pico: Während die Firmware geschrieben wird, steht ein Wartefenster (web_dialogs.busy_window). Zeilen mit '# v1.114'
#   1.113  2026-12-29  Issue 480: Der Knopf „ESP32-Firmware über WLAN hochladen“ steht im Fenster Firmware installieren statt im Reiter WLAN (OTA). Zeilen mit '# v1.113'
#   1.112  2026-12-27  Der DCC Arduino meldet seine Variante für „Taste losgelassen“ (GEN_BUTTON_RELEASE_COM); passt sie nicht zur Einstellung, wird das Aktualisieren angeboten
#   1.111  2026-12-27  Taste losgelassen selbst erzeugen (GEN_BUTTON_RELEASE_COM) in den Hardware Optionen wählbar, Vorgabe GEN_AUTOMATIC (Get_Button_Release_Option)
#   1.110  2026-12-27  Nach einem Wechsel des Protokolls wird die Firmware des rechten Arduino neu geprüft (_web_recheck_right_arduino); der Reiter des rechten Arduino zeigt dessen Firmware-Version (right_arduino_version_text). Zeilen mit '# v1.110'
#   1.109  2026-12-28  ESP32-Geräteoptionen: Haken 'ESP32 mit CH340 oder FTDI bei der Suche erkennen', im Blatt gespeichert. Zeilen mit '# v1.109'
#   1.108 2026-12-28  Vor dem Schließen des Fensters fragt das Programm nach nicht gespeicherten Änderungen im Reiter WLAN (OTA) (Wunsch von Harold, 7.01). Zeilen mit '# v1.108'
#   1.107 2026-12-27  Issue 282: Reiter DCC/Selectrix/LNet Arduino: nur noch der Knopf 'DCC Programm installieren' (Geräteauswahl, dann sofort der Upload, keine Frage vorher), darüber der Hinweis auf das USB-Kabel mit dem Bild DCC_Image. Nach dem Hochladen folgt der Hinweis, das Kabel wieder an den linken Arduino zu stecken. Board-Auswahl, Automatisch erkennen und die Knöpfe zum Erkennen gibt es nur noch für die LichtMaschine; der Code der rechten Seite dafür ist gelöscht. Zeilen mit '# v1.107'
#   1.106  2026-12-27  Issue 332: WLAN-Pico entfernt (Auswahl, IP Adresse suchen/eingeben, WLAN-Pico Konfig)
#   1.105  2026-12-26  Issue 328: Anschlussliste aus headless_ports (is_present, list_ports). Zeilen mit '# v1.105'
#   1.104 2026-12-24  Version 6.66 (Issue 241, Schritt D): die Fenster Wartung und Firmware installieren haben auch im Anfänger Modus ihre Reiter (vorher IndexError, kein Fenster)
#   1.103  2026-12-24  Version 6.65 (Issue 241, Schritt C): aus web_form_options.py und proggen/UserForm_Options.py zu einer Datei zusammengefasst (Klasse CUserForm_Options, Knoepfe und Texte fest im Modul, kein Tk-Formular mehr)
#   1.102 2026-12-24  Version 6.64 (Issue 241): auskommentierte alte Zeilen (vor 6.20 entfallen) entfernt, History auf 30 Einträge begrenzt
#   1.101 2026-12-21  Die Erkennung haengt an der Plattform (csv/Lichtmaschinen_prop.json 1.18, devices.detect entfaellt): device_groups gruppiert nach der Gruppe der Plattform (Uno gehoert zur Gruppe AM328, die Menuegruppen bleiben wie vorher), detect_sets_for_main liefert die Plattformen der LichtMaschinen mit dem Haupttyp. Zeilen mit '# v1.101'
#   1.100 2026-12-20  Knopf Erkennen (Board und USB Port erkennen): ein Uno bleibt immer ein Uno, auch bei 57600 Baud. Knopf Suchen trennt vorher eine bestehende Verbindung (Bootloader wird sonst nicht abgefragt). Gemeinsame Funktion _web_disconnect. Zeilen mit '# v1.100'
#   1.99  2026-12-17  Version 6.39: Fenster Erweiterungen: die Zusatzhardware (zum Beispiel IR-Empfänger) wird uebersetzt; Namen und Beschreibungen der bekannten Erweiterungen stehen jetzt im Katalog. Zeilen mit '# v1.99'
#   1.98  2026-12-16  Neu: device_list (alle Eintraege von device_groups als flache Liste) und store_sheet_device (key der LichtMaschine im Blatt speichern), fuer die Geraeteauswahl (web_form_comport 1.61); device_entry und der Wechsel des Haupttyps nutzen sie. Zeilen mit '# v1.98'
#   1.97  2026-12-14  LichtMaschine Pro mit ESP32-S3: Board und USB Port erkennen stellt bei einem Anschluss mit ESP32-S3 (USB-Kennung 303A) BOARD_ESP32S3 ein; ein eingestellter ESP32-S3 bleibt bei unbekanntem Chip erhalten. Zeilen mit '# v1.97'
#   1.96  2026-12-14  Aenderung der LichtMaschine im Reiter LichtMaschine: bei anderem Haupttyp erscheint die Geraeteauswahl sofort, die Rueckfrage 'Soll jetzt nach der angeschlossenen LichtMaschine gesucht werden?' entfaellt. Zeilen mit # v1.96
#   1.95  2026-12-11  Version 6.21: Fehler beim Hinzufuegen einer Erweiterung steht auch im Protokoll; Meldung bleibt stehen, bis sie geschlossen wird
#   1.94  2026-12-02  Importieren v. altem Prog.: das Hinweisfenster zeigt, welche Seite gerade uebernommen wird (Seite Nr von Anzahl). Zeilen mit # v1.94
#   1.93  2026-12-02  Importieren v. altem Prog. (Issue 107): Hinweisfenster, Auswahl der Prog_Generator-Datei (.xlsm) und Import aller Daten-Tabellenblaetter (M17.Import_Data_Sheets_from_Excel_File) statt nur der Anleitung. Zeilen mit # v1.93
#   1.92  2026-11-30  Pull Request 95 (Jueff, dort 1.90 und 1.91), Version 5.83: Knopf im Reiter Firmware Installation heisst 'Pico Firmware installieren' (Zeilen mit '# v1.90'); die Knoepfe aller Knopflisten sind gleich breit (w-64 mit shrink-0, Zeilen mit '# v1.91')
#   1.90  2026-11-30  Schreibweise LichtMaschine statt Lichtmaschine in allen Texten und Ausgaben (webmobaledlib 5.74). Zeilen mit '# v5.74'
#   1.89  2026-11-30  Optionen Dialog: die Knopfreihe unten bleibt sichtbar (sticky), Hoehe in dvh ueber die Seite (webmobaledlib 5.69, iPad). Zeilen mit '# v1.89'
#   1.88  2026-11-28  Neu: detect_sets_for_main (Regel-Sets der Lichtmaschinen eines Haupttyps, fuer die Geraeteauswahl, web_form_comport 1.56). Zeilen mit '# v1.88'
#   1.87  2026-11-28  Reiter Lichtmaschine: der Knopf heisst 'Suchen' (statt 'Erkennen') und steht rechts in der Gerätezeile, buendig mit der Trennlinie. Zeilen mit '# v1.87'
#   1.86  2026-11-28  Lichtmaschine ohne Protokoll (devices.protocols leer, zum Beispiel Mini): Reiter Lichtmaschine ohne Protokollauswahl, kein Reiter DCC/Selectrix/LNet
#                     Arduino (_web_has_protocol, protocol_ok). Zeilen mit '# v1.86'
#   1.85  2026-11-28  Neu auf Modulebene: sheet_device_key (Lichtmaschine eines Blattes) und device_image (Bild einer Lichtmaschine), auch fuer die Geraeteauswahl
#                     (web_form_comport 1.55). Zeilen mit '# v1.85'
#   1.84  2026-11-27  Reiter Lichtmaschine folgt der gewaehlten Lichtmaschine (auch bei gleicher Plattform, zum Beispiel Pico Zero -> MoLLi, Classic -> Mini): Bild aus devices.image
#                     (fehlt es oder die Datei: leere Flaeche gleicher Groesse; feste Flaeche 15 x 11,25 rem, Bild eingepasst), Protokolle aus devices.protocols (ohne Eintrag in
#                     devices wie bisher die Plattform). Die plattformabhaengigen Einstellungen (Schnelles Update, Display) folgen wie bisher dem Board des Blattes, das beim
#                     Wechsel umgestellt und danach neu gelesen wird. Zeilen mit '# v1.84'
#   1.83  2026-11-27  Menue der Lichtmaschine: Gruppen nach sortPriority der platforms, Eintraege nach sortPriority der devices (csv/Lichtmaschinen_prop.json 1.10), hoechste Zahl
#                     zuerst, bei gleicher Zahl nach Namen. Zeilen mit '# v1.83'
#   1.82  2026-11-27  Reiter Lichtmaschine: fester Text 'Gerät:' statt 'Hardware:', '(keine Schnittstelle gewählt)' statt '(kein Port gewählt)'. Zeilen mit '# v1.82'
#   1.81  2026-11-27  Ist im Blatt noch keine Lichtmaschine gespeichert, zeigt das Menue die Vorgabe der Plattform (platforms.defaultDevice in csv/Lichtmaschinen_prop.json:
#                     ATMega -> Classic, Raspberry Pico -> Pico Zero), wenn sie zum Haupttyp des Blattes passt; sonst wie bisher den ersten Eintrag. Neu: default_devices.
#                     Zeilen mit '# v1.81'
#   1.80  2026-11-27  Reiter Lichtmaschine: die Lichtmaschine wird wieder im Dialog gewaehlt (Menue in der Hardware-Zeile), weil die USB-Kennung die Hardware nicht sicher bestimmt.
#                     Eintraege aus devices in csv/Lichtmaschinen_prop.json, gruppiert nach Plattform (Name aus platforms), nach Namen sortiert; ohne Eintrag mit board Uno kommt
#                     'Arduino Uno' dazu. Haupttyp aus board (Nano = Classic, Uno, ESP32 = Pro, Pico); der gewaehlte key steht im Blatt (esp32_options['device']), sonst zeigt das Menue
#                     den ersten Eintrag des Haupttyps des Blattes. Das Auswahlfeld Hardwarevariante entfaellt (Nano alt/neu/voller Speicher bestimmt die Bootloader-Abfrage der
#                     Geraeteauswahl). Anderer Haupttyp: Build Optionen umstellen, Verbindung trennen, COM Port im Blatt zuruecksetzen (auch zwischen Classic und Uno), danach
#                     Rueckfrage, ob gesucht werden soll (Ja: Geraeteauswahl). Neu: device_groups, sheet_device, main_type_of, main_type_board, _web_device, _web_change_main_type.
#                     Zeilen mit '# v1.80'
#   1.79  2026-11-26  Wechsel des Protokolls auf LNet: der Dialog LNet Lizenzbestimmungen (private, nicht-kommerzielle Nutzung, LocoNet Personal Edition) muss bestaetigt werden; bei Abbrechen bleibt das bisherige Protokoll. Die Bestaetigung gilt je Blatt (esp32_options['lnet_license'], wird mit dem Blatt gesichert). Zeilen mit '# v1.79'
#   1.78  2026-11-26  Reiter Lichtmaschine, Einstellungen: die erlaubten Protokolle kommen aus der Einstellung protocols in csv/Lichtmaschinen_prop.json (web_startpage.protocols_for_platform: Vereinigung der Lichtmaschinen der Plattform); ist die Plattform dort nicht eingetragen, gilt wie bisher Platform_Parameters. Zeilen mit '# v1.78'
# ----------------------------------------------------------------------------------------------
"""Hardware Optionen, Wartung und Firmware installieren (F00.UserForm_Options).

Die Aktionen der Knoepfe (Port erkennen, Bootloader, Bibliotheken aktualisieren ...) laufen im Worker-Thread, der Dialog im Browser:
  * Hide() merkt sich nur, dass die Aktion den Dialog schliessen wollte.
  * Show() zeigt den Dialog. Wird Show() aus einer Aktion aufgerufen (z. B. nach der Port-Erkennung), wird der Dialog nach der Aktion neu geoeffnet.
  * Boards und "Automatisch erkennen" werden beim Druck auf einen Knopf angewendet.
"""
from __future__ import annotations

import logging
import os  # v1.10
import sys

from headless import headless_git as HG                          # Git finden und installieren (Windows, macOS, Linux: Texte)  # v1.15  # v1.15

import ExcelAPI.XLA_Application as P01
import mlpyproggen.Prog_Generator as PG
import proggen.M02_Public as M02
import proggen.M07_COM_Port as M07
import proggen.M08_ARDUINO as M08
import proggen.M08_Install_FastBootLoader as M08IN
import proggen.M09_Language as M09
import proggen.M18_Save_Load as M18
import proggen.M25_Columns as M25
import proggen.M28_Diverse as M28
import proggen.M30_Tools as M30
import proggen.M37_Inst_Libraries as M37
from vb2py.vbconstants import vbCr, vbCritical, vbInformation, vbOK, vbOKCancel, vbQuestion, vbYes, vbYesNo
from vb2py.vbfunctions import InStr, Replace, Trim
from _web import web_dialogs as wd
from headless import headless_ports as HP  # v1.105
try:  # v1.04
    from _web.web_i18n import tr  # v1.04
except ImportError:                                   # aeltere Installation ohne web_i18n.py: Texte bleiben deutsch  # v1.04
    def tr(text, **values):  # v1.04
        return text.format(**values) if values else text  # v1.04

logger = logging.getLogger(__name__)

NOT_IN_WEB: set = set()          # Speichern/Laden laufen jetzt ueber Browser-Download und -Upload (web_dialogs)


# Knoepfe des Dialogs: Aktion (Methode von CUserForm_Options) -> Eintraege (Text und Beschreibung sind Schluessel des Blattes Languages)
BUTTONS = {
    "__HardiForum_Button_Click": [{"text": "Hilfe im Forum", "label": "", "disabled": False}],
    "__Close_Button_Click": [{"text": "Schließen", "label": "", "disabled": False}],
    "__Import_Button_Click": [{"text": "Importieren v. altem Prog.", "label": "", "disabled": True}],
    "__Save_Button_Click": [{"text": "Speichern in Datei", "label": "", "disabled": False}],
    "__Load_Button_Click": [{"text": "Laden aus Datei", "label": "", "disabled": False}],
    "__Update_to_Arduino_Button_Click": [{"text": "Aktualisiere Bibliotheke", "label": "Aktualisiert die MobaLedLib auf den offiziellen freigegebenen Stand welcher in der Arduino IDE verfügbar ist.", "disabled": False}],
    "__Update_Beta_Button_Click": [{"text": "Installiere Korrekturversion", "label": "Installiert die Korrekturversion der MobaLedLib Bibliothek. Bitte vorher prüfen, ob es eine neue Korrektur gibt!", "disabled": False}],
    "__Show_Lib_and_Board_Page_Button_Click": [{"text": "Status der Bibliotheken", "label": "Zeigt den Status aller installierten Bibliotheken und Boards an.", "disabled": False}],
    "__FastBootloader_Button_Click": [{"text": "Schnellen Bootloader", "label": "Installiert den schnellen Bootloader auf dem linken Arduino.", "disabled": False}],
    "__ProInstall_Button_Click": [{"text": "{protokoll} Programm installieren", "label": "", "disabled": False}],
    "__Detect_LED_Port_Button_Click": [{"text": "USB Port erkennen", "label": "", "disabled": False}],
}


class Var:
    def __init__(self, v=0):
        self._v = v

    def get(self):
        return self._v

    def set(self, v):
        self._v = v


def _choose_detected_board_type(cands):  # v1.48 (Pull Request 39, Juergen)
    """Bei mehreren gefundenen Board-Typen (Nano, ESP32, Pico) den gewuenschten Typ waehlen lassen. cands: [(Anschluss, Typ)]. Rueckgabe: Typ oder None (Abbrechen)"""  # v1.48
    types = [typ for typ in ("Nano", "ESP32", "Pico") if any(candidate_type == typ for _, candidate_type in cands)]  # v1.48
    if len(types) <= 1:  # v1.48
        return types[0] if types else None  # v1.48

    labels = {  # v1.48
        "Nano": tr("Arduino Nano (Typ wird automatisch erkannt)"),  # v1.48
        "ESP32": "ESP32",  # v1.48
        "Pico": tr("Raspberry Pi Pico"),  # v1.48
    }  # v1.48
    options = {  # v1.48
        typ: f"{labels[typ]} ({', '.join(dev for dev, candidate_type in cands if candidate_type == typ)})"  # v1.48
        for typ in types  # v1.48
    }  # v1.48

    async def show_dialog():  # v1.48
        from nicegui import ui  # v1.48
        with wd._bridge["client"]:  # v1.48
            with ui.dialog().props("persistent") as dlg, ui.card().classes("min-w-[380px] max-w-[640px]"):  # v1.48
                title = tr("Unterschiedliche LichtMaschinen-Modelle gefunden")  # v1.48  # v5.74
                prompt = tr("Bitte wählen Sie das gewünschte Modell aus:")  # v1.48
                ui.label(title).classes("text-h6")  # v1.48
                ui.label(prompt)  # v1.48
                choice = ui.radio(options, value=None).props("dense")  # v1.48
                with ui.row().classes("justify-end w-full"):  # v1.48
                    ui.button(tr("Abbrechen"), on_click=lambda: dlg.submit(None)).props("outline").classes("mll-cancel")  # v1.48
                    confirm = ui.button("OK", on_click=lambda: dlg.submit(choice.value)).classes("mll-default")  # v1.48
                    confirm.disable()  # v1.48
                    choice.on_value_change(lambda event: confirm.enable() if event.value in types else confirm.disable())  # v1.48
            result = await dlg  # v1.48
            wd.safe_delete(dlg)  # v1.48
        return result  # v1.48

    selected = wd.call_in_loop(show_dialog, default=None)  # v1.48
    return selected if selected in types else None  # v1.48


BOARD_MAIN_TYPE = {"nano": "Classic", "uno": "Uno", "esp32": "Pro", "pico": "Pico"}  # v1.80: Feld board der devices (csv/Lichtmaschinen_prop.json) -> Haupttyp
UNO_DEVICE = ("Uno", "Arduino Uno", "Uno")  # v1.80: (key, Name, Haupttyp), wenn devices keinen Eintrag mit board Uno hat (Plattform AM328)
_LAST_NANO = {}  # v1.80: zuletzt benutzte Nano-Variante (Build-Option), gilt bis zum Neustart; beim Wechsel zurueck auf Classic


def main_type_of(board_typ, buildopt, M02):  # v1.80
    """Haupttyp des Blattes: 'Pro' (ESP32), 'Pico', 'Uno' (Build-Option arduino:avr:uno) oder 'Classic' (Nano)."""  # v1.80
    if board_typ == M02.HT_ESP32:  # v1.80
        return "Pro"  # v1.80
    if board_typ == M02.HT_PICO:  # v1.80
        return "Pico"  # v1.80
    return "Uno" if M02.BOARD_UNO_NORM in str(buildopt or "") else "Classic"  # v1.80


def main_type_board(main_type, M02):  # v1.80
    """Build-Option eines Haupttyps. Classic: die zuletzt benutzte Nano-Variante, sonst Nano (neue Version)."""  # v1.80
    if main_type == "Classic":  # v1.80
        return _LAST_NANO.get("board") or M02.BOARD_NANO_NEW  # v1.80
    return {"Uno": M02.BOARD_UNO_NORM, "Pro": M02.BOARD_ESP32, "Pico": M02.BOARD_PICO}.get(main_type)  # v1.80


def device_groups(base_dir=None):  # v1.80
    """Eintraege des Auswahlfelds aus devices (csv/Lichtmaschinen_prop.json), gruppiert nach Plattform: [(Name der Plattform, [(key, Name, Haupttyp)])].
    Name der Plattform aus platforms (web_startpage.platform_name), sonst die Plattform selbst. Gruppen und Eintraege nach sortPriority (hoechste zuerst), bei gleicher Zahl nach Namen.
    Eintraege mit unbekanntem board fehlen. Ohne Eintrag mit board Uno kommt UNO_DEVICE zur Plattform AM328."""  # v1.80
    from _web import web_startpage as SP  # v1.80
    base = base_dir or SP._own_base_dir()  # v1.80
    groups = {}  # v1.80: Plattform -> Eintraege
    gmap = SP.group_map(base)  # v1.101: Plattform (klein) -> Gruppe (Uno -> AM328)
    prio = {}  # v1.83: key -> sortPriority der Lichtmaschine
    for m in SP.load_machines(base):  # v1.80
        main = BOARD_MAIN_TYPE.get(str(m.get("board", "")).strip().lower())  # v1.80
        if main:  # v1.80
            # groups.setdefault(str(m.get("platform", "")).strip() or "?", []).append((m["key"], tr(m["name"]), main))  # v1.80  # v1.101 (entfallen)
            plat_ = str(m.get("platform", "")).strip()  # v1.101
            groups.setdefault(gmap.get(plat_.lower(), plat_) or "?", []).append((m["key"], tr(m["name"]), main))  # v1.80  # v1.101: Gruppe der Plattform
            prio[m["key"]] = SP.sort_priority(m.get("sortPriority"))  # v1.83
    if not any(main == "Uno" for items in groups.values() for _k, _n, main in items):  # v1.80
        groups.setdefault("AM328", []).append(UNO_DEVICE)  # v1.80
    plat_prio = {p["platform"].upper(): p.get("sortPriority", 0) for p in SP.load_platforms(base)}  # v1.83: sortPriority der Plattformen
    out = [(plat_prio.get(plat.upper(), 0), SP.platform_name(plat, base) or plat,  # v1.83: hoechste sortPriority zuerst, bei gleicher Zahl nach Namen
            sorted(items, key=lambda x: (-prio.get(x[0], 0), x[1].lower()))) for plat, items in groups.items()]  # v1.83
    return [(name, items) for _p, name, items in sorted(out, key=lambda g: (-g[0], g[1].lower()))]  # v1.83


def device_list(groups=None):  # v1.98
    """Alle Eintraege von device_groups als flache Liste [(key, Name, Haupttyp)], in der Reihenfolge des Menues"""
    return [d for _g, items in (groups if groups is not None else device_groups()) for d in items]  # v1.98


def device_entry(groups, key):  # v1.80: (key, Name, Haupttyp) zu einem key oder None
    # return next((d for _g, items in groups for d in items if d[0] == key), None)  # v1.80  # v1.98 (entfallen)
    return next((d for d in device_list(groups) if d[0] == key), None)  # v1.98


def store_sheet_device(sheet, key):  # v1.98
    """Die gewaehlte LichtMaschine (key aus devices) im Blatt speichern (esp32_options['device']); True, wenn sich der key geaendert hat"""
    opts = dict(getattr(sheet, "esp32_options", None) or {})  # v1.98
    if opts.get("device") == key:  # v1.98
        return False  # v1.98
    opts["device"] = key  # v1.98
    sheet.esp32_options = opts  # v1.98
    return True  # v1.98


def default_devices(base_dir=None):  # v1.81
    """keys der Vorgaben je Plattform (platforms.defaultDevice in csv/Lichtmaschinen_prop.json), zum Beispiel ['Classic', 'Pro', 'PicoZero']"""  # v1.81
    from _web import web_startpage as SP  # v1.81
    return [p["defaultDevice"] for p in SP.load_platforms(base_dir or SP._own_base_dir()) if p.get("defaultDevice")]  # v1.81


def sheet_device(groups, main_type, stored_key, defaults=()):  # v1.80  # v1.81: defaults
    """Eintrag, den das Auswahlfeld zeigt: der im Blatt gespeicherte key, wenn er zum Haupttyp des Blattes passt; sonst die Vorgabe der Plattform (defaults, platforms.defaultDevice),
    wenn sie zum Haupttyp passt; sonst der erste Eintrag dieses Haupttyps (Reihenfolge der Anzeige)."""  # v1.80  # v1.81
    ent = device_entry(groups, stored_key)  # v1.80
    if ent and ent[2] == main_type:  # v1.80
        return ent  # v1.80
    for key in defaults or ():  # v1.81: Vorgabe der Plattform (zum Beispiel Pico Zero statt MoLLi)
        ent = device_entry(groups, key)  # v1.81
        if ent and ent[2] == main_type:  # v1.81
            return ent  # v1.81
    return next((d for _g, items in groups for d in items if d[2] == main_type), None)  # v1.80


def detect_sets_for_main(main_type, base_dir=None):  # v1.88
    """Regel-Sets (Plattformen devices.platform, klein) der LichtMaschinen mit diesem Haupttyp (Classic, Uno, Pro, Pico), zum Beispiel {'uno'}; leer, wenn keine eine Plattform hat"""  # v1.88  # v5.74  # v1.101
    from _web import web_startpage as SP  # v1.88
    # return {str(m.get("detect", "")).strip().lower() for m in SP.load_machines(base_dir or SP._own_base_dir())  # v1.88  # v1.101 (entfallen)
    #         if str(m.get("detect", "")).strip() and BOARD_MAIN_TYPE.get(str(m.get("board", "")).strip().lower()) == main_type}  # v1.88  # v1.101 (entfallen)
    return {str(m.get("platform", "")).strip().lower() for m in SP.load_machines(base_dir or SP._own_base_dir())  # v1.88  # v1.101: Plattform statt detect
            if str(m.get("platform", "")).strip() and BOARD_MAIN_TYPE.get(str(m.get("board", "")).strip().lower()) == main_type}  # v1.88  # v1.101


def sheet_device_key(board_typ, buildopt, stored_key, M02):  # v1.85
    """key der LichtMaschine, die das Menue fuer ein Blatt zeigt (gespeichert, sonst Vorgabe der Plattform, sonst erster Eintrag des Haupttyps); '' wenn keine passt"""  # v1.85  # v5.74
    groups = device_groups()  # v1.85
    ent = sheet_device(groups, main_type_of(board_typ, buildopt, M02), stored_key, default_devices())  # v1.85
    return ent[0] if ent else ""  # v1.85


def device_image(key):  # v1.85
    """Web-Pfad des Bildes einer LichtMaschine (devices.image, Gross-/Kleinschreibung egal); '' wenn es keinen Eintrag, kein Bild oder die Datei nicht gibt (dann leere Flaeche)"""  # v1.85  # v5.74
    from _web import web_startpage as SP  # v1.85
    from _web.forms import select_com_port as wfc_  # v1.85
    m = SP.machine_by_key(key) if key else None  # v1.85
    name = str((m or {}).get("image", "") or "").strip()  # v1.85
    return wfc_.find_image(os.path.splitext(name)[0]) if name else ""  # v1.85


def install_text(protocol):  # v1.107: Beschriftung des Knopfs im Reiter des rechten Arduino
    return tr(BUTTONS["__ProInstall_Button_Click"][0]["text"], protokoll=protocol)


def right_arduino_version_text() -> str:  # v1.110
    """Zeile im Reiter des rechten Arduino: die bei der offenen Verbindung abgefragte Firmware-Version"""
    from headless import headless_right_arduino as RA
    found = RA.current(getattr(PG, "global_controller", None))
    if found is None:
        value = tr("unbekannt, dazu die LichtMaschine verbinden")
    elif found.state == RA.VERSION:
        value = found.text + (" (" + tr(RA.MODE_NAMES[found.mode]) + ")" if found.mode else "")
    elif found.state == RA.LED_OLD:
        value = tr("noch nicht abfragbar, dazu bitte das Programm der LichtMaschine neu übertragen")
    else:
        value = tr("keine Antwort")
    return tr("Firmware-Version des rechten Arduino: {version}", version=value)


def button_release_select(protocol):  # v1.111
    """Auswahl im Reiter des rechten Arduino, ob der DCC Arduino 'Taste losgelassen' selbst erzeugt; bei Selectrix und LNet unsichtbar. Gilt sofort."""
    from nicegui import ui
    from headless import headless_right_arduino as RA
    import proggen.M28_Diverse as M28

    def changed(e):
        M28.Set_Button_Release_Option(e.value)
        recheck = getattr(getattr(PG, "global_controller", None), "recheck_right_arduino", None)
        if recheck is not None:
            recheck()                                              # nach dem Schließen mit dem installierten Programm vergleichen

    with ui.column().classes("gap-0") as box:
        ui.select({value: tr(RA.MODE_NAMES[mode]) for value, mode in RA.RELEASE_MODES.items()}, value=M28.Get_Button_Release_Option() or M28.BUTTON_RELEASE_DEFAULT,
                  label=tr("Taste losgelassen selbst erzeugen"), on_change=changed).props("outlined dense").classes("w-64")
        ui.label(tr("Tastfunktionen brauchen zwei Meldungen: „Taste gedrückt“ und „Taste losgelassen“. Manche Zentralen (zum Beispiel die Lenz LZV100) senden das Loslassen nicht, dann bleibt die Funktion gedrückt. Der DCC Arduino kann es deshalb selbst erzeugen, kurz nach dem letzten Befehl der Zentrale. Aus: nie. Immer: bei jedem Tastendruck. Automatisch: Er beobachtet, ob die Zentrale das Loslassen sendet (bleibt es 30 Sekunden nach dem ersten Tastendruck aus, erzeugt er es), merkt sich das Ergebnis und prüft es nach jedem Einschalten erneut. Nach einer Änderung das DCC Programm und das Programm der LichtMaschine neu übertragen.")).classes("text-caption text-grey-8")
    box.set_visibility(str(protocol) == "DCC")
    return box


def tab_buttons(handlers: list[str]) -> list[dict]:
    res = []
    for h in handlers:
        for e in BUTTONS.get(h, [])[:1]:
            res.append(dict(e, handler=h))
    return res


# ------------------------------------------------------------------ Dialog (Event-Loop)
arduino_settings_handler = None  # v1.40: Funktion der Hauptseite (webmobaledlib.py): Fenster ARDUINO-IDE Einstellungen
ota_upload_handler = None  # v1.40: Funktion der Hauptseite: Fenster ESP32-Firmware ueber WLAN hochladen
_FW_PORT = {"port": ""}  # v1.47 (Issue 58): Anschluss fuer die Firmware-Installation des Pico: eigener Wert, beim Start des Programms ungueltig, unabhaengig vom Blatt und der Lichtmaschine


async def _pick_fw_port_async(ports, connected, stored, title, texts):  # v1.47 (Issue 58)
    """Auswahl des Pico-Anschlusses fuer die Firmware: ports = Liste der Pico-Anschluesse, connected = Anschluss der verbundenen LichtMaschine (oder ''), stored = zuletzt gewaehlter. Rueckgabe: Anschluss oder None (Abbrechen)."""  # v1.47  # v5.74
    from nicegui import ui  # v1.47
    client = wd._bridge["client"]  # v1.47
    options = {p: (p + (" " + texts["connected"] if connected and p.upper() == connected.upper() else "")) for p in ports}  # v1.47
    free = [p for p in ports if not (connected and p.upper() == connected.upper())]  # v1.47
    start = stored if stored in ports else (free[0] if free else ports[0])  # v1.47
    with client:  # v1.47
        with ui.dialog().props("persistent") as dlg, ui.card().classes("min-w-[380px] max-w-[640px]"):  # v1.47
            ui.label(title).classes("text-h6")  # v1.47
            ui.label(texts["info"]).style("white-space: pre-line")  # v1.47
            sel = ui.select(options, value=start, label=texts["label"]).classes("w-full")  # v1.47
            with ui.row().classes("justify-end w-full"):  # v1.47
                ui.button("OK", on_click=lambda: dlg.submit(sel.value)).classes("mll-default")  # v1.47
                ui.button(texts["cancel"], on_click=lambda: dlg.submit(None)).props("flat").classes("mll-cancel")  # v1.47
        result = await dlg  # v1.47
        wd.safe_delete(dlg)  # v1.47
    return result  # v1.47


VIEW = {"only": None}  # v1.75: None = Hardware Optionen; "wartung" = Reiter Entwicklungsumgebung und Update, "firmware" = Reiter Firmware Installation (Menue Werkzeuge)
_TAB = {"name": None, "keep": False}  # v1.35: zuletzt gewaehlter Reiter; keep: beim naechsten Oeffnen wieder dort beginnen (nach Board erkennen)

def ext_panel(vals):  # v1.41 (vorher in _options_async, Reiter Erweiterungen)  # v1.31  # v1.32
    from nicegui import ui  # v1.41
    import headless.headless_extensions as HE  # v1.31
    from nicegui import run  # v1.31
    ui.label(tr("MobaLedLib Extensions (MLX) erweitern die Makros um zusätzliche Funktionen. Sie sind optional, manche brauchen Zusatzhardware. Eine eingeschaltete Erweiterung erscheint in der Makroauswahl in der Gruppe „Erweiterungen“.")).classes("text-grey-8").style("white-space: pre-line")  # v1.31
    ui.label(tr("Alle Änderungen werden sofort wirksam, du musst nichts speichern.")).classes("text-body2 text-weight-medium")  # v1.42
    state = {"busy": False}  # v1.31
    holder = ui.column().classes("w-full gap-1")  # v1.32

    def status_text(ent):  # v1.31
        st_ = HE.status(ent)  # v1.31
        return {"bundled": tr("im Programmpaket"), "loaded": tr("geladen"), "missing": tr("noch nicht geladen")}[st_]  # v1.31

    async def confirm_foreign_code(spec):  # v1.32
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[520px] max-w-full"):  # v1.32
            ui.label(tr("Fremden Code einbinden?")).classes("text-h6")  # v1.32
            ui.label(tr("Die Erweiterung {spec} wird aus dem Internet geladen. Ihr Code wird beim Übersetzen in Ihr Programm eingebunden und auf der LichtMaschine ausgeführt. Fügen Sie nur Erweiterungen aus Quellen hinzu, denen Sie vertrauen.", spec=spec)).style("white-space: pre-line")  # v1.32  # v1.66: Lichtmaschine statt Arduino  # v5.74
            with ui.row().classes("justify-end w-full"):  # v1.32
                ui.button(tr("Abbrechen"), on_click=lambda: dlg.submit(False)).props("flat")  # v1.32
                ui.button(tr("Hinzufügen"), on_click=lambda: dlg.submit(True)).props("color=primary")  # v1.32
        dlg.open()  # v1.32
        answer = await dlg  # v1.32
        dlg.delete()  # v1.32
        return bool(answer)  # v1.32

    def render():  # v1.32: die Liste neu aufbauen (nach Hinzufügen oder Entfernen)
        holder.clear()  # v1.32
        with holder:  # v1.32
            for group, title in (("standard", tr("Standard (vorab eingeschaltet)")), ("optional", tr("Optional (vorab ausgeschaltet)")), ("custom", tr("Eigene Erweiterungen"))):  # v1.32
                entries = [e_ for e_ in HE.all_entries() if e_.get("group") == group]  # v1.32
                if not entries:  # v1.32
                    continue  # v1.32
                ui.label(title).classes("text-subtitle2 q-mt-sm")  # v1.31
                for ent in entries:  # v1.31
                    with ui.row().classes("items-start no-wrap w-full"):  # v1.31
                        lib_info = HE.library_info(ent)  # v1.38: Name und Beschreibung aus libraries.json, wenn vorhanden
                        box = ui.checkbox(lib_info.get("name") or ent["name"], value=HE.is_enabled(ent["id"])).classes("w-72")  # v1.38
                        with ui.column().classes("gap-0 grow"):  # v1.31
                            info = ui.label(status_text(ent)).classes("text-caption")  # v1.31
                            ui.label(lib_info.get("description") or ent.get("description", "")).classes("text-caption text-grey-8")  # v1.38
                            if ent.get("hardware"):  # v1.31
                                # ui.label(tr("Braucht Zusatzhardware: {hardware}", hardware=ent["hardware"])).classes("text-caption text-orange-9")  # v1.31  # v1.99 (entfallen)
                                ui.label(tr("Braucht Zusatzhardware: {hardware}", hardware=tr(ent["hardware"]))).classes("text-caption text-orange-9")  # v1.99: Hardware in der Sprache der Oberflaeche
                        if group == "custom":  # v1.32
                            def remove(ent=ent):  # v1.32
                                HE.remove_custom(ent["id"])  # v1.32
                                vals["ext_changed"] = True  # v1.32
                                render()  # v1.32
                            ui.button(tr("Entfernen"), on_click=remove).props("flat dense no-caps color=negative")  # v1.32

                    async def toggled(event, ent=ent, box=box, info=info):  # v1.31
                        if state["busy"]:  # v1.31
                            return  # v1.31
                        if event.value and HE.status(ent) == "missing":  # v1.31: erst laden, dann einschalten
                            state["busy"] = True  # v1.31
                            info.set_text(tr("wird geladen …"))  # v1.31
                            try:  # v1.31
                                await run.io_bound(HE.download, ent)  # v1.31
                            except HE.ExtensionError as ex:  # v1.31
                                ui.notify(tr("Die Erweiterung {name} konnte nicht geladen werden: {fehler}", name=ent["id"], fehler=ex), type="negative")  # v1.31
                                state["busy"] = False  # v1.32
                                box.set_value(False)  # v1.31
                                info.set_text(status_text(ent))  # v1.31
                                return  # v1.31
                            state["busy"] = False  # v1.31
                        HE.set_enabled(ent["id"], bool(event.value))  # v1.31
                        info.set_text(status_text(ent))  # v1.31
                        vals["ext_changed"] = True  # v1.31
                    box.on_value_change(toggled)  # v1.31
            ui.label(tr("Eigene Erweiterung hinzufügen")).classes("text-subtitle2 q-mt-md")  # v1.32
            with ui.row().classes("items-center no-wrap w-full"):  # v1.32
                spec_input = ui.input(placeholder="MeineNeueExtensionMLX=https://github.com/…").props("outlined dense clearable").classes("grow")  # v1.32

                async def add():  # v1.32
                    if state["busy"]:  # v1.32
                        return  # v1.32
                    try:  # v1.32
                        parsed = HE.parse_spec(spec_input.value)  # v1.32
                    except HE.ExtensionError as ex:  # v1.32
                        ui.notify(tr(str(ex)), type="negative")  # v1.32
                        return  # v1.32
                    if parsed["kind"] == "url" and not HE.warned():  # v1.32: beim ersten Hinzufügen einer Adresse
                        if not await confirm_foreign_code(parsed["spec"]):  # v1.32
                            return  # v1.32
                        HE.set_warned()  # v1.32
                    state["busy"] = True  # v1.32
                    ui.notify(tr("wird geladen …"))  # v1.32
                    try:  # v1.32
                        await run.io_bound(HE.add_custom, parsed["spec"])  # v1.32
                    except HE.ExtensionError as ex:  # v1.32
                        state["busy"] = False  # v1.32
                        logger.warning("Erweiterung %s (%s) nicht hinzugefuegt: %s", parsed["id"], parsed["spec"], ex)  # v1.95: auch ins Protokoll
                        # ui.notify(tr("Die Erweiterung {name} konnte nicht geladen werden: {fehler}", name=parsed["id"], fehler=ex), type="negative")  # v1.32  # v1.95 (entfallen)
                        ui.notify(tr("Die Erweiterung {name} konnte nicht geladen werden: {fehler}", name=parsed["id"], fehler=tr(str(ex))), type="negative",  # v1.95
                                  multi_line=True, close_button=tr("Schließen"), timeout=0)  # v1.95: langer Text, bleibt stehen
                        return  # v1.32
                    except Exception as ex:  # noqa: BLE001  # v1.95: unerwarteter Fehler (Datei, Rechte): Protokoll und Meldung statt stillem Abbruch
                        state["busy"] = False  # v1.95
                        logger.exception("Erweiterung %s (%s) nicht hinzugefuegt", parsed["id"], parsed["spec"])  # v1.95
                        ui.notify(tr("Die Erweiterung {name} konnte nicht geladen werden: {fehler}", name=parsed["id"], fehler=ex), type="negative",  # v1.95
                                  multi_line=True, close_button=tr("Schließen"), timeout=0)  # v1.95
                        return  # v1.95
                    state["busy"] = False  # v1.32
                    logger.info("Erweiterung %s hinzugefuegt (%s)", parsed["id"], parsed["spec"])  # v1.95
                    vals["ext_changed"] = True  # v1.32
                    render()  # v1.32
                ui.button(tr("Hinzufügen"), on_click=add).props("outline no-caps")  # v1.32
            ui.label(tr("Eine Zeile: Name (aktuelle Version aus der PlatformIO-Registry), Name@=1.1.0 (genau diese Version), Name=https://github.com/Besitzer/Repo (Code aus dem Repository, nach # ein Tag oder Zweig) oder nur die Adresse.")).classes("text-caption text-grey-8")  # v1.32
    render()  # v1.32


async def open_extensions_window():  # v1.41
    """Eigenes Fenster Erweiterungen (Menue Einstellungen): wie der fruehere Reiter, die Haken wirken sofort; nur Schliessen. Danach werden die Makros neu eingelesen, wenn sich etwas geaendert hat"""  # v1.41
    from nicegui import ui, run  # v1.41
    state = {}  # v1.41
    with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[900px] max-w-full").style("max-height: 96vh; overflow-y: auto"):  # v1.41
        ui.label(tr("Erweiterungen")).classes("text-h6")  # v1.41
        ext_panel(state)  # v1.41
        with ui.row().classes("justify-end w-full"):  # v1.41
            ui.button(tr("Schließen"), on_click=lambda: dlg.submit(True)).props("color=primary no-caps").classes("mll-default mll-cancel")  # v1.41
    await dlg  # v1.41
    wd.safe_delete(dlg)  # v1.41
    if state.get("ext_changed"):  # v1.41: Erweiterungen ein- oder ausgeschaltet: die Makros neu einlesen (wie vorher beim Schliessen der Optionen)
        try:  # v1.41
            import proggen.M38_Extensions as M38  # v1.41
            await run.io_bound(M38.Load_Extensions)  # v1.41
        except Exception:                                      # noqa: BLE001  # v1.41
            logger.exception("Erweiterungen konnten nicht neu eingelesen werden")  # v1.41


async def _options_async(spec: dict, st: dict):
    from nicegui import ui
    from _web.web_esp32_ota import settings_panel
    vals = dict(st)

    with wd._bridge["client"]:
        ui.add_css(".mll-opttabs .q-tab { flex: 0 1 auto; min-width: 0; padding: 0 10px; min-height: 36px; }"                    # v1.33  # v1.62: Reiter nur so breit wie ihre Beschriftung
                   ".mll-opttabs .q-tab__label { white-space: normal; text-align: center; line-height: 1.15; font-size: 0.78rem; overflow-wrap: anywhere; }"  # v1.33
                   ".mll-opttabs .q-tabs__content { flex-wrap: nowrap; }")  # v1.33: lange Beschriftungen zweizeilig, alle Reiter sichtbar (ESP Einstellungen, Erweiterungen)
        ui.add_css(".mll-optcard .mll-hw-panel.q-tab-panel { padding: 8px 4px; }")  # v1.59: Reiter Lichtmaschine kompakter
        ui.add_css(".mll-optcard > .q-row:last-child, .mll-optcard > .row:last-child { position: sticky; bottom: 0; z-index: 3; background: #fff; padding-top: 4px; }")  # v1.89: die Knoepfe unten bleiben im scrollenden Dialog sichtbar (iPad)
        ui.add_css(".mll-optcard > * { flex-shrink: 0; }")       # die Karte ist eine Spalte (flex): ohne das schrumpfen die Reiter und schneiden die unteren Knoepfe und Texte ab  # v1.14
        with ui.dialog().props("persistent") as dlg, ui.card().classes("w-[900px] max-w-full mll-optcard").style("max-height: 96vh; overflow-y: auto"):    # auf kleinen Bildschirmen (Laptop) scrollen, sonst fehlen die unteren Boards (Pico)  # v1.14
            ui.label(spec["title"]).classes("text-h6")

            def collect():
                return dict(vals)

            wlan = {"may_leave": None}  # v1.108

            async def leave(handler):  # v1.108
                """Fenster schließen und handler ausführen. Nicht gespeicherte Änderungen im Reiter WLAN (OTA): zuerst fragen, sonst gehen sie verloren."""
                if wlan["may_leave"] is not None and not await wlan["may_leave"]():
                    tabs.set_value(ota_tab)
                    return False
                dlg.submit(("action", handler, collect()))
                return True

            def action(handler):
                # return lambda: dlg.submit(("action", handler, collect()))  # v1.108 (entfallen)
                return lambda: leave(handler)  # v1.108

            # The options are committed by the same OK/action flow as the board selection.  # v1.30
            esp_settings = dict(vals.get("esp32_options") or {})  # v1.30
            modes = {  # v1.30
                0: tr("Aus"), 1: tr("MLL-Zeit"), 2: tr("LDR-Wert"),  # v1.30
                3: tr("MLL-Zeit und LDR-Wert"), 4: tr("WLAN, IP, LDR und Zeit"),  # v1.30
                5: tr("WLAN, IP und Hostname"),  # v1.30
            }  # v1.30
            wifi_state = {"apply": None}  # v1.66: die Anzeigen mit WLAN (4, 5) gibt es nur, wenn WLAN am ESP32 eingeschaltet ist (Haken im Reiter WLAN (OTA))

            def shown_modes():  # v1.66
                return {k: v for k, v in modes.items() if vals.get("esp32_wifi") or k not in (4, 5)}  # v1.66

            def esp_panel(compact=False):  # v1.30  # v1.59: compact (Hauptseite): kleinere Vorschau
                with ui.row().classes("items-start " + ("gap-3 no-wrap" if compact else "gap-6")):  # v1.30  # v1.59
                    with ui.column():  # v1.30
                        start_mode = esp_settings.get("oled", 0) if esp_settings.get("oled", 0) in shown_modes() else 0  # v1.66: ohne WLAN keine WLAN-Anzeige
                        mode = ui.select(shown_modes(), value=start_mode, label=tr("Anzeige auf dem Display")).props("outlined dense" if compact else "").classes("w-56" if compact else "w-64")  # v1.30  # v1.53  # v1.66: nur die Anzeigen, die zum WLAN passen
                        oled_types = {2: '0,96"', 1: '1,3"'}  # v1.72: OLED_TYP der Firmware (ESP32Extensions.h); v1.73: nur die Groesse, ohne Uebersetzung
                        OLED_TYP_DEFAULT = 2  # v1.73: wie in ESP32Extensions.h (#define OLED_TYP 2 = 0,96" an der ESP32-Hauptplatine)
                        start_typ = esp_settings.get("oled_typ", OLED_TYP_DEFAULT) if esp_settings.get("oled_typ", OLED_TYP_DEFAULT) in oled_types else OLED_TYP_DEFAULT  # v1.72  # v1.73
                        oled_typ = ui.select(oled_types, value=start_typ, label=tr("Displaytyp")).props("outlined dense" if compact else "").classes("w-56" if compact else "w-64")  # v1.72
                        usb_cb = ui.checkbox(tr("ESP32 mit CH340 oder FTDI bei der Suche erkennen"), value=esp_settings.get("usb_serial") is True).props("dense").classes("q-py-xs")  # v1.109
                        usb_cb.tooltip(tr("Mit Haken sucht das Programm eine ESP32-Platine auch an Anschlüssen mit CH340, CH341, FTDI oder CH9102. Derselbe USB-Chip sitzt auch auf Arduino Nano, deshalb wird bei Bedarf der Chip geprüft (das Gerät startet dabei neu). Wird im Blatt gespeichert. Vorgabe: aus."))  # v1.109
                        usb_cb.on_value_change(lambda e: vals.__setitem__("esp32_options", {**vals["esp32_options"], "usb_serial": bool(e.value)}))  # v1.109
                        # ldr/store (Lichtsensor, Zustaende speichern) stehen jetzt auf der Hauptseite (Einstellungen)  # v1.52
                    with ui.column().classes("items-center gap-0" if compact else "items-center gap-1"):  # v1.30  # v1.59
                        if not compact:  # v1.59: auf der Hauptseite steht die Ueberschrift als Tooltip
                            ui.label(tr("Vorschau des Displays")).classes("text-caption")  # v1.30  # v1.53
                        size = ("width:176px; height:88px; padding:4px; font: 10px/19px monospace; " if compact else  # v1.59
                                "width:256px; height:128px; padding:8px; font: 15px/27px monospace; ")  # v1.30
                        display = ui.label().style(  # v1.30
                            size + "max-width:100%; "  # v1.30  # v1.59
                            "background:#0c151b; color:#8edaff; white-space:pre; overflow:hidden; "  # v1.30
                            "text-align:center; border-radius:6px"  # v1.30  # v1.59
                        )  # v1.30
                        if compact:  # v1.59
                            display.tooltip(tr("Vorschau des Displays"))  # v1.59

                frame = 0  # v1.30

                def preview():  # v1.30
                    minutes = 18 * 60 + frame % 60  # v1.30
                    clock = f"{minutes // 60:02d}:{minutes % 60:02d}"  # v1.30
                    sensor = f"LDR: {110 + frame % 30}" if vals.get("ldr") else "LDR: aus"  # v1.30  # v1.52  # v1.55
                    hostname = vals["esp32_hostname"]  # v1.30
                    # The firmware uses a smaller font when a long hostname needs two lines.  # v1.30
                    split = 18 if len(hostname) <= 36 else 32  # v1.30
                    host_lines = [hostname[:split], hostname[split:]]  # v1.30
                    connected = vals["esp32_wifi"] and frame % 12 >= 2  # v1.30
                    status = "WLAN verbunden" if connected else (  # v1.30
                        "WLAN getrennt" if vals["esp32_wifi"] else "WLAN deaktiviert"  # v1.30
                    )  # v1.30
                    address = "192.168.1.42" if connected else "IP: -"  # v1.30
                    lines = {  # v1.30
                        0: [], 1: ["MobaLedLib", "Zeit", clock],  # v1.30
                        2: ["MobaLedLib", "LDR SunSet", sensor],  # v1.30
                        3: ["MobaLedLib", f"PM {clock}", sensor],  # v1.30
                        4: [status, address, sensor, f"MLL-Zeit: {clock}"],  # v1.30
                        5: [status, address, *host_lines],  # v1.30
                    }  # v1.30
                    big, small = ("10px", "7px") if compact else ("15px", "11px")  # v1.59
                    display.style("font-size: " + (small if mode.value == 5 and split == 32 else big))  # v1.30  # v1.59
                    display.set_text("\n".join(lines[mode.value]))  # v1.30

                def tick():  # v1.30
                    nonlocal frame  # v1.30
                    if tabs.value in (esp_tab.props["name"], tab_objs[0].props["name"]):  # v1.30  # v1.53: auch auf der Hauptseite (Lichtmaschine)
                        frame += 1  # v1.30
                        preview()  # v1.30

                def update(_event):  # v1.30
                    vals["esp32_options"] = {**vals["esp32_options"], "oled": mode.value, "oled_typ": oled_typ.value}  # v1.30  # v1.52: ldr und store setzt die Hauptseite  # v1.72: Displaytyp
                    preview()  # v1.30

                for control in (mode, oled_typ):  # v1.30  # v1.52  # v1.72: Displaytyp
                    control.on_value_change(update)  # v1.30

                def apply_wifi(on):  # v1.66: Haken 'WLAN am ESP32 aktivieren' geaendert: Auswahl anpassen
                    vals["esp32_wifi"] = bool(on)  # v1.66
                    mode.set_options(shown_modes(), value=mode.value if mode.value in shown_modes() else 0)  # v1.66
                    preview()  # v1.66
                wifi_state["apply"] = apply_wifi  # v1.66
                if mode.value != esp_settings.get("oled", 0):  # v1.66: WLAN-Anzeige ohne WLAN wurde auf Aus gestellt
                    vals["esp32_options"] = {**vals["esp32_options"], "oled": mode.value}  # v1.66
                preview()  # v1.30
                ui.timer(1, tick)  # v1.30




            # (ext_panel steht jetzt auf Modulebene, siehe oben)  # v1.41

            pico_rows = []                                             # Knoepfe nur fuer den Pico (Firmware installieren)  # v1.09
            pico_values = list(spec["pages"]["left"].get("pico_values") or [])  # v1.09
            fw_avail = bool(spec["pages"]["left"].get("firmware_available"))        # nur mit mindestens einer *.uf2 im Ordner MobaLedLib/firmware  # v1.11

            def update_pico_buttons():  # v1.09
                show = vals.get("L") in pico_values and fw_avail  # v1.11
                for r_ in pico_rows:  # v1.09
                    r_.set_visibility(show)  # v1.09

            def button_row(b, compact=False):  # v1.20: compact (Reiter LED ARDUINO): der Kommentar steht unter dem Knopf, nicht daneben (er nahm der Auswahl des Boards den Platz)
                if compact:  # v1.20
                    with ui.column().classes("gap-0") as row_el:  # v1.20
                        btn = ui.button(wd.clean_text(b["text"]), on_click=action(b["handler"])).props("outline no-caps").classes("w-64")  # v1.20
                        if b.get("disabled"):  # v1.20
                            btn.disable()  # v1.20
                        if b.get("label"):  # v1.20
                            ui.label(b["label"]).classes("text-caption text-grey-7").style("width: 16rem; white-space: pre-line")  # v1.20: so breit wie der Knopf
                else:  # v1.20
                  with ui.row().classes("items-center w-full no-wrap") as row_el:  # v1.09
                    btn = ui.button(wd.clean_text(b["text"]), on_click=action(b["handler"])).props("outline no-caps").classes("w-64 shrink-0")  # v1.91: schrumpft nicht, alle Knoepfe gleich breit
                    if b.get("disabled"):
                        btn.disable()
                    if b.get("label"):
                        ui.label(b["label"]).classes("text-grey-8").style("white-space: pre-line")
                if b.get("pico_only"):  # v1.09
                    pico_rows.append(row_el)  # v1.09
                    row_el.set_visibility(vals.get("L") in pico_values and fw_avail)  # v1.11
                return btn  # v1.107

            ide_tabs = []                                              # Reiter, die es nur mit der ARDUINO IDE gibt (nicht mit PlatformIO)  # v1.07

            def update_ide_tabs():  # v1.07
                for tab in ide_tabs:  # v1.07
                    set_tab_visible(tab, not vals.get("use_pio"))  # v1.07
                refresh_boards()  # v1.08

            dcc = {"tab": None}  # v1.06

            def set_tab_visible(tab, visible):  # v1.06
                try:  # v1.06
                    tab.set_visibility(bool(visible))  # v1.06
                except AttributeError:                                     # andere NiceGUI-Version: Eigenschaft visible  # v1.06
                    tab.visible = bool(visible)  # v1.06

            def update_dcc_tab():  # v1.06
                """Reiter DCC Arduino nur zeigen, wenn oben ein Nano gewaehlt ist (bei automatischer Erkennung bleibt der Stand von vorher)"""  # v1.06
                tab = dcc["tab"]  # v1.06
                if tab is None:  # v1.06
                    return  # v1.06
                nano_values = spec["pages"]["left"].get("nano_values")  # v1.06
                if vals.get("auto_L") or vals.get("L") is None or nano_values is None:  # v1.06
                    nano = dcc["nano"]  # v1.64
                else:  # v1.06
                    nano = vals["L"] in nano_values  # v1.64
                proto = vals.get("protocol") or dcc["proto"]  # v1.64: Reiter heisst wie das Protokoll (DCC/LNet Arduino), bei CAN gibt es ihn nicht
                if "release" in dcc:  # v1.111
                    dcc["release"].set_visibility(proto == "DCC")  # v1.111
                set_tab_visible(tab, nano and proto != "CAN" and dcc.get("proto_ok", True))  # v1.64  # v1.86: Lichtmaschine ohne Protokoll (Mini): kein DCC/Selectrix/LNet Arduino
                if proto != "CAN" and tab.props.get("label") != proto + " Arduino":  # v1.64
                    tab.props["label"] = proto + " Arduino"  # v1.64
                    tab.update()  # v1.64
                    dcc["button"].set_text(install_text(proto))  # v1.107: der Knopf heisst wie der Reiter

            boards = []                                                # (Seite der Spezifikation, Radiogruppen) fuer refresh_boards  # v1.08

            def board_second(p):  # v1.08
                """Boards ab Wert 4 (Uno, IDE, ESP32, Pico ...): ESP32 nur, wenn PlatformIO eingestellt ist oder die ARDUINO IDE das ESP32-Paket hat"""  # v1.08
                esp = p.get("esp32_value")  # v1.08
                hide_esp = esp is not None and not (vals.get("use_pio") or p.get("esp32_lib"))  # v1.08
                return {v: t for v, t in p["radios"] if v > 3 and not (hide_esp and v == esp)}  # v1.08

            def refresh_boards():  # v1.08
                """Nach dem Wechsel der Entwicklungsumgebung im Dialog die Boardliste anpassen (ESP32 erscheint oder verschwindet sofort, ohne den Dialog neu zu oeffnen)"""  # v1.08
                for p, g in boards:  # v1.08
                    if g.get("b") is not None:  # v1.08
                        g["b"].set_options(board_second(p))  # v1.08

            def board_group():  # v1.107: nur LichtMaschine
                p = spec["pages"]["left"]  # v1.107
                with ui.column().classes("gap-0 shrink-0").style("min-width: 20rem"):  # v1.20: behaelt ihre Breite, die Beschriftungen (zum Beispiel Nano Normal (old Bootloader)) brechen nicht um
                    first = {v: t for v, t in p["radios"] if v <= 3}
                    second = board_second(p)  # v1.08
                    g = {}

                    def pick(which, e):
                        if e.value is None:
                            return
                        vals["L"] = e.value
                        update_pico_buttons()
                        ota_tab.set_visibility(vals.get("L") == esp32_value and esp32_value is not None and not view_only)  # v1.09  # v1.75
                        esp_tab.set_visibility(vals.get("L") == esp32_value and esp32_value is not None and not has_summary and not view_only)  # v1.30  # v1.53  # v1.75
                        update_dcc_tab()  # v1.06
                        other = g["b"] if which == "a" else g["a"]
                        if other is not None:
                            other.value = None
                    g["a"] = ui.radio(first, value=vals["L"] if vals["L"] in first else None).props("dense")  # v1.12
                    g["a"].on_value_change(lambda e: pick("a", e))
                    ui.label(p["subtitle"]).classes("text-caption q-ml-md")
                    g["b"] = ui.radio(second, value=vals["L"] if vals["L"] in second else None).props("dense") if second else None  # v1.12
                    if g["b"] is not None:
                        g["b"].on_value_change(lambda e: pick("b", e))
                    if not second:
                        g["b"] = None
                    boards.append((p, g))  # v1.08

            esp32_value = spec["pages"]["left"].get("esp32_value")
            view_only = bool(spec.get("view"))  # v1.75: Fenster Wartung / Firmware installieren: ohne die Reiter ESP Einstellungen und WLAN (OTA)
            has_summary = bool(spec["pages"]["left"].get("summary"))  # v1.53
            with ui.tabs().classes("w-full mll-opttabs").props("align=left") as tabs:  # v1.33  # v1.63: Reiter links ausgerichtet
                tab_objs = [ui.tab(t["name"]) for t in spec["tabs"]]
                for t, tab_obj in zip(spec["tabs"], tab_objs):  # v1.06
                    if t.get("ide_only"):  # v1.07
                        ide_tabs.append(tab_obj)  # v1.07
                        set_tab_visible(tab_obj, not vals.get("use_pio"))  # v1.07
                    if t.get("nano_only"):  # v1.06
                        dcc["tab"], dcc["initial"] = tab_obj, bool(t.get("visible", True))  # v1.06
                        dcc["nano"], dcc["proto"] = bool(t.get("nano", dcc["initial"])), str(vals.get("protocol") or "")  # v1.64
                        dcc["proto_ok"] = bool(t.get("protocol_ok", True))  # v1.86
                        set_tab_visible(tab_obj, dcc["initial"])  # v1.06
                esp_tab = ui.tab(tr("ESP Einstellungen"))  # v1.30
                esp_tab.set_visibility(vals.get("L") == esp32_value and esp32_value is not None and not has_summary and not view_only)  # v1.30  # v1.53: mit Hauptseite stehen die Einstellungen dort
                ota_tab = ui.tab(tr("WLAN (OTA)"))
                ota_tab.set_visibility(vals.get("L") == esp32_value and esp32_value is not None and not view_only)  # v1.75
            start_tab = next((t_ for t_ in tab_objs if _TAB["keep"] and t_.props["name"] == _TAB["name"]), tab_objs[0])  # v1.35
            _TAB["keep"] = False  # v1.35
            tabs.on_value_change(lambda e: _TAB.__setitem__("name", e.value))  # v1.35
            with ui.tab_panels(tabs, value=start_tab).classes("w-full"):  # v1.35
                with ui.tab_panel(esp_tab):  # v1.30
                    if not has_summary:  # v1.53: sonst auf der Hauptseite (esp_panel nur einmal aufbauen)
                        esp_panel()  # v1.30
                with ui.tab_panel(ota_tab):
                    wifi_cb, wlan["may_leave"] = settings_panel()  # v1.108  # v1.66: Haken WLAN, damit die Anzeige auf dem Display folgt
                    if wifi_cb is not None:  # v1.66
                        wifi_cb.on_value_change(lambda e: wifi_state["apply"] and wifi_state["apply"](bool(e.value)))  # v1.66
                for t, tab in zip(spec["tabs"], tab_objs):
                    with ui.tab_panel(tab).classes("mll-hw-panel" if t["kind"] == "arduino" and t["side"] == "left" and has_summary else ""):  # v1.59
                        if t["kind"] == "arduino" and t["side"] == "left" and spec["pages"]["left"].get("summary"):  # v1.49: nur Anzeige, die Auswahl steht im Dialog des Knopfes Suchen
                            sm = spec["pages"]["left"]["summary"]
                            with ui.row().classes("items-start w-full no-wrap gap-4"):  # v1.59: kompakt
                                with ui.column().classes("grow gap-1"):  # v1.59
                                    with ui.row().classes("items-center gap-2 no-wrap w-full"):  # v1.80  # v1.87: ganze Breite, der Knopf Suchen steht rechts (buendig mit der Trennlinie)
                                        ui.label(sm["hw_label"]).classes("text-body1 text-bold")  # v1.80

                                        async def device_changed(key):  # v1.108  # v1.80: andere Lichtmaschine: Dialog schliessen, umstellen und (bei anderem Haupttyp) nach der Suche fragen (_web_loop)
                                            if key and key != vals.get("device"):  # v1.80
                                                before = vals.get("device")  # v1.108
                                                vals["device"] = key  # v1.80
                                                # dlg.submit(("action", "__Main_Type_Changed", collect()))  # v1.80  # v1.108 (entfallen)
                                                if not await leave("__Main_Type_Changed"):  # v1.108
                                                    vals["device"] = before  # v1.108
                                        with ui.button(sm["device_label"]).props("outline no-caps dense icon-right=expand_more").classes("q-px-md"):  # v1.80: Auswahl als Menue mit Ueberschriften je Plattform
                                            with ui.menu().props("auto-close"):  # v1.80
                                                for gi, (gname, items) in enumerate(sm["device_groups"]):  # v1.80: Gruppen nach Plattform, sortiert nach Namen
                                                    if gi:  # v1.80
                                                        ui.separator()  # v1.80
                                                    ui.label(gname).classes("text-caption text-bold text-grey-7 q-px-md q-pt-sm")  # v1.80
                                                    for key_, name_, _main in items:  # v1.80
                                                        ui.menu_item(name_, on_click=lambda k=key_: device_changed(k)).classes(  # v1.80
                                                            "q-pl-lg" + (" text-primary text-bold" if key_ == sm["device"] else ""))  # v1.80
                                        ui.label(sm["line"]).classes("text-body1")  # v1.80
                                        ui.space()  # v1.87: schiebt den Knopf an den rechten Rand
                                        for b in t["buttons"]:  # v1.87: Knopf Suchen in der Gerätezeile (vorher darunter, v1.63)
                                            sb = ui.button(wd.clean_text(b["text"]), on_click=action(b["handler"])).props("outline no-caps dense").classes("q-px-md")  # v1.59  # v1.87
                                            if b.get("label"):  # v1.87
                                                sb.tooltip(b["label"])  # v1.87
                                    ui.separator().classes("q-my-xs")  # v1.59
                                    ui.label(sm["config_title"]).classes("text-subtitle2")
                                    with ui.row().classes("items-center gap-3 no-wrap"):  # v1.59: Protokoll und Variante nebeneinander
                                        if sm["protocols"]:  # v1.86: unterstuetzt die Lichtmaschine kein Protokoll (Mini), entfaellt die Auswahl
                                            ui.select(sm["protocols"], value=sm["protocol"], label=sm["protocol_label"],
                                                      on_change=lambda e: (vals.__setitem__("protocol", e.value), update_dcc_tab())).props("outlined dense").classes("w-40").set_enabled(len(sm["protocols"]) > 1)  # v1.58 (wie v1.56)  # v1.59  # v1.86: eingerueckt
                                    if sm["protocol_hint"]:  # v1.53: nur noch der Hinweis bei Selectrix
                                        ui.label(sm["protocol_hint"]).classes("text-caption text-grey-7")
                                    with ui.column().classes("gap-0"):  # v1.59: Haken eng untereinander
                                        if sm["fast_update"]:  # v1.51: Schnelles Update (nur ESP32/Pico)
                                            ui.checkbox(sm["serial_cfg_text"], value=bool(vals.get("serial_cfg")),
                                                        on_change=lambda e: vals.__setitem__("serial_cfg", bool(e.value))).props("dense").classes("q-py-xs").tooltip(
                                                next((x_["serial_cfg_hint"] for x_ in spec["tabs"] if x_.get("kind") == "ide"), ""))  # v1.59
                                        # v1.55: Lichtsensor und Schaltzustaende sind Makrozeilen des Blattes (headless_sheet_settings)
                                        ui.checkbox(sm["ldr_text"], value=bool(vals.get("ldr")), on_change=lambda e: vals.__setitem__("ldr", bool(e.value))).props("dense").classes("q-py-xs")  # v1.55  # v1.59
                                        ui.checkbox(sm["store_text"], value=bool(vals.get("store_status")), on_change=lambda e: vals.__setitem__("store_status", bool(e.value))).props("dense").classes("q-py-xs")  # v1.55  # v1.59
                                    if sm["esp_options"]:  # v1.52: nur die Display-Einstellung bleibt beim ESP32
                                        esp_panel(compact=True)  # v1.53  # v1.59
                                if sm["image"]:
                                    ui.image(sm["image"]).props("fit=contain").classes("w-60 shrink-0").style("height: 11.25rem")  # v1.84: feste Flaeche, Bild eingepasst
                                else:  # v1.84: kein passendes Bild: leere Flaeche gleicher Groesse (wie die Kacheln der Startseite)
                                    ui.element("div").classes("w-60 shrink-0").style("height: 11.25rem")  # v1.84
                        elif t["kind"] == "arduino" and t["side"] == "right":  # v1.110 (Issue 282): rechter Arduino (DCC, Selectrix, LNet): nur der Knopf 'DCC Programm installieren', Geraeteauswahl und Upload folgen
                            ui.label(t["version"]).classes("text-grey-8")  # v1.110: das Bild zum Kabel zeigt erst der Dialog nach dem Knopf
                            dcc["release"] = button_release_select(vals.get("protocol") or M25.Page_ID)  # v1.111
                            for b in t["buttons"]:
                                dcc["button"] = button_row(b, compact=True)
                        elif t["kind"] == "arduino":
                            with ui.row().classes("items-start w-full").style("flex-wrap: wrap; gap: 1rem 2rem"):  # v1.20: auf schmalen Bildschirmen rutscht die Auswahl des Boards unter die Knoepfe
                                with ui.column().classes("grow"):  # v1.20
                                    _dp = spec["pages"]["left"]  # v1.28  # v1.107
                                    ui.button(_dp["detect_text"], on_click=action("__Detect_Board_L")).props("outline no-caps").classes("w-64").tooltip(_dp["detect_hint"])  # v1.28: Board und USB Port erkennen steht ueber USB Port erkennen
                                    for b in t["buttons"]:
                                        button_row(b, compact=True)  # v1.20
                                board_group()
                        elif t["kind"] == "ide":  # v1.04
                            ui.label(t["intro"]).classes("text-grey-8").style("white-space: pre-line")  # v1.04
                            ide_btn = {}  # v1.44
                            ui.radio({1: t["pio_text"], 0: t["arduino_text"]}, value=1 if vals.get("use_pio") else 0,  # v1.44
                                     on_change=lambda e: (vals.__setitem__("use_pio", bool(e.value)), update_ide_tabs(), ide_btn["b"].set_visibility(not bool(e.value)) if "b" in ide_btn else None))  # v1.07  # v1.44
                            if not spec["pages"]["left"].get("summary"):  # v1.51: sonst steht der Haken auf der Hauptseite (Einstellungen)
                                ui.checkbox(t["serial_cfg_text"], value=bool(vals.get("serial_cfg")),  # v1.32
                                            on_change=lambda e: vals.__setitem__("serial_cfg", bool(e.value))).tooltip(t["serial_cfg_hint"])  # v1.32
                            ui.label(t["status"]).classes("text-grey-8").style("white-space: pre-line")  # v1.04
                            for b in t["buttons"]:  # v1.04
                                button_row(b)  # v1.04
                            if arduino_settings_handler is not None:  # v1.40
                                ide_btn["b"] = ui.button(tr("ARDUINO-IDE Einstellungen"), on_click=lambda: arduino_settings_handler()).props("outline no-caps")  # v1.44
                                ide_btn["b"].set_visibility(not vals.get("use_pio"))  # v1.44: nur mit ARDUINO-IDE
                            for text in t.get("texts", []):  # v1.07
                                ui.label(text).classes("text-grey-8").style("white-space: pre-line")  # v1.07
                        else:
                            for b in t["buttons"]:
                                button_row(b)
                            if t.get("ota_upload") and ota_upload_handler is not None:  # v1.113
                                ui.button(tr("ESP32-Firmware über WLAN hochladen …"), on_click=lambda: ota_upload_handler()).props("outline no-caps")  # v1.113
                            for text in t.get("texts", []):
                                ui.label(text).classes("text-grey-8").style("white-space: pre-line")
            with ui.row().classes("justify-end w-full"):
                for b in spec["lower"]:
                    ui.button(wd.clean_text(b["text"]), on_click=action(b["handler"])).props("outline no-caps" if b["handler"] != "__Close_Button_Click" else "no-caps").classes(
                        "mll-default mll-cancel" if b["handler"] == "__Close_Button_Click" else "")
        res = await dlg
        wd.safe_delete(dlg)
    return res


# ------------------------------------------------------------------ Klasse
class CUserForm_Options:
    """Hardware Optionen, Wartung und Firmware installieren. F00.UserForm_Options ist die einzige Instanz."""

    def __init__(self):
        self.controller = PG.get_global_controller()
        self.IsActive = False
        self.Controls = {}
        self.rb_res = {"_L": Var(0)}
        self.__Disable_Set_Arduino_Typ = True
        T = M09.Get_Language_Str
        nano = (("Nano_Normal", T("Nano Normal (old Bootloader)"), 1, M02.BOARD_NANO_OLD), ("Nano_New", T("Nano (neue Version)"), 2, M02.BOARD_NANO_NEW),
                ("Nano_Full", T("Nano (Full memory)"), 3, M02.BOARD_NANO_FULL), ("Uno", T("Uno"), 4, M02.BOARD_UNO_NORM), ("Board_IDE", T("Typ von Arduino IDE benutzen"), 5, ""))
        left = [("ESP32_L", T("ESP32 Wroom"), 6, M02.BOARD_ESP32), ("PICO_L", T("Raspberry Pico"), 7, M02.BOARD_PICO),
                ("ESP32S3_L", "ESP32-S3", 9, M02.BOARD_ESP32S3), ("ESP32S3_USB_L", "ESP32-S3 (USB)", 10, M02.BOARD_ESP32S3_USB)]
        entries = [(name + "_L", text, value, board) for name, text, value, board in nano] + left
        self.radiobuttons = {name: {"text": text, "value": value, "board": board} for name, text, value, board in entries}
        # Build-Option zum Wert (value) eines Eintrags
        self.boardlist = ("dummy", M02.BOARD_NANO_OLD, M02.BOARD_NANO_NEW, M02.BOARD_NANO_FULL, M02.BOARD_UNO_NORM, "", M02.BOARD_ESP32, M02.BOARD_PICO, "",  # v1.106: Wert 8 (WLAN-Pico) ist frei
                          M02.BOARD_ESP32S3, M02.BOARD_ESP32S3_USB)

    # -------------------------------------------------------------- Aktionen der Knoepfe (BUTTONS) und Board des Blattes
    def __Close_Button_Click(self):
        self.Hide()
        board=self.radiobutton_to_board()
        self.Change_Board(True, board)

    def __Detect_LED_Port_Button_Click(self):
        self.Hide()
        board=self.radiobutton_to_board()
        self.Change_Board(True, board)
        M07.Detect_Com_Port_and_Save_Result(False)
        self.Show()

    def __FastBootloader_Button_Click(self):
        self.Hide()
        M08IN.Install_FastBootloader()

    def __HardiForum_Button_Click(self):
        self.Hide()
        if P01.MsgBox(M09.Get_Language_Str("Öffnet das MobaLedLib Forum 'https://forum.MobaLedLib.de'." + vbCr + "Dort findet man Hilfe. Man kann Fragen stellen, wenn man im Forum angemeldet ist."), vbOKCancel, M09.Get_Language_Str("Hilfe im Forum")) == vbOK:
            P01.Shell("Explorer ""https://forum.MobaLedLib.de""")

    def __ProInstall_Button_Click(self):  # v1.110 (Issue 282): ohne die Frage 'Ist das Programm installiert?': Geraeteauswahl, dann sofort der Upload
        port = self._web_connected_port()  # v1.110: die Geräteauswahl trennt die Verbindung
        if M08.Connect_and_Upload_Prog_to_Right_Arduino():  # v1.110: erst jetzt der Hinweis mit Bild, wo das Kabel hingehört
            self._web_recheck_right_arduino(port)  # v1.110
            M08.Display_Connect_to_Left_Arduino()  # das USB-Kabel wieder an den linken Arduino stecken

    def __Autodetect_Typ_L_CheckBox_Click(self):
        self.__Set_Autodetect_Value(M25.BUILDOP_COL, self.Autodetect_Typ_L_CheckBox_var.get())
        self.Check_Board (self.Autodetect_Typ_L_CheckBox_var.get())

    def Change_Board(self, LeftArduino, NewBrd):
        if self.__Disable_Set_Arduino_Typ:
            return
        M28.Change_Board_Typ(LeftArduino, NewBrd)
        #UpdateDCCSubPage()

    def Check_Board(self, AutodetectChecked):
        if AutodetectChecked:
            buttonvalue = self.rb_res["_L"].get()
            if buttonvalue in range(4, 7):
                # zurueck auf den Nano
                self.rb_res["_L"].set(2)

    def __Set_Autodetect_Value(self, BuildOpt_Col, Value):
        with_0 = P01.Cells(M02.SH_VARS_ROW, BuildOpt_Col)
        if Value:
            if InStr(with_0.Value, M02.AUTODETECT_STR) == 0:
                with_0.Value = M02.AUTODETECT_STR + ' ' + Trim(with_0.Value)
        else:
            with_0.Value = M30.Replace_Multi_Space(Trim(Replace(with_0.Value, M02.AUTODETECT_STR, '')))

    def __Get_Arduino_Typ(self):  # v1.107: nur LichtMaschine
        Col = M25.BUILDOP_COL
        BuildOpt = P01.Cells(M02.SH_VARS_ROW, Col)
        self.Autodetect_Typ_L_CheckBox_var.set(InStr(str(BuildOpt), M02.AUTODETECT_STR) > 0)
        if InStr(str(BuildOpt), M02.BOARD_NANO_OLD) > 0:
            self.Controls['Nano_Normal_L'].Value = True
            return
        if InStr(str(BuildOpt), M02.BOARD_NANO_FULL) > 0:
            self.Controls['Nano_Full_L'].Value = True
            return
            # 28.10.20:
        if InStr(str(BuildOpt), M02.BOARD_NANO_NEW) > 0:
            self.Controls['Nano_New_L'].Value = True
            return
        if InStr(str(BuildOpt), M02.BOARD_UNO_NORM) > 0:
            self.Controls['Uno_L'].Value = True
            return
        if 'esp32s3' in str(BuildOpt).lower() and not M02.S3_Enabled():  # v1.07: Einstellung ESP32-S3 Unterstuetzung aus: das Blatt geht zurueck auf den klassischen ESP32
            P01.CellDict[M02.SH_VARS_ROW, Col] = M02.BOARD_ESP32  # v1.07
            BuildOpt = M02.BOARD_ESP32  # v1.07
        if InStr(str(BuildOpt), M02.BOARD_ESP32S3) > 0 and M28.Is_PlatformIO():  # v1.07: ESP32-S3 (LichtMaschine Pro S3), nur mit PlatformIO
            self.Controls['ESP32S3_USB_L' if M02.Is_ESP32S3_USB(BuildOpt) else 'ESP32S3_L'].Value = True  # v1.07
            return  # v1.07
        if InStr(str(BuildOpt), M02.BOARD_ESP32) > 0 and ( M37.ESP32_Lib_Installed() or M28.Is_PlatformIO() ):             # PlatformIO braucht das ESP32-Paket der IDE nicht  # v1.02
            self.Controls['ESP32_L'].Value = True
            return
            # 11.11.20:
        if InStr(str(BuildOpt), M02.BOARD_PICO) > 0: # and M37.PICO_Lib_Installed():
            if M37.PICO_Lib_Installed():  # v1.106
                self.Controls['PICO_L'].Value = True  # v1.106
            return
            # 18.04.21: Juergen
        if InStr(str(BuildOpt), '--board ') > 0:
            self.Controls['Nano_Normal_L'].Value = False
            self.Controls['Nano_New_L'].Value = False
            self.Controls['Uno_L'].Value = False
            self.Controls['Board_IDE_L'].Value = False
            self.Controls['ESP32_L'].Value = False
            self.Controls['PICO_L'].Value = False
            if 'ESP32S3_L' in self.Controls:  # v1.07
                self.Controls['ESP32S3_L'].Value = False  # v1.07
                self.Controls['ESP32S3_USB_L'].Value = False  # v1.07
            if InStr(str(BuildOpt), M02.BOARD_ESP32) > 0:  # v1.05: ESP32 ist eingetragen, aber das Paket der ARDUINO IDE fehlt (und PlatformIO ist nicht eingestellt)
                P01.MsgBox(M09.Get_Language_Str('Als Zentrale ist ESP32 eingetragen, aber das ESP32-Paket der ARDUINO IDE ist nicht installiert.') + vbCr + vbCr + M09.Get_Language_Str('Bitte in den Optionen unter Entwicklungsumgebung PlatformIO wählen oder in der ARDUINO IDE im Boardverwalter das Paket "esp32" von Espressif Systems installieren. Solange das fehlt, wird die Zentrale wie ein Nano behandelt und die ESP32-Pins werden abgelehnt.'), vbInformation, M09.Get_Language_Str('ESP32-Paket fehlt'))  # v1.05
            elif InStr(str(BuildOpt), M02.BOARD_ESP32S3) > 0:  # v1.07: ESP32-S3, aber nicht PlatformIO
                P01.MsgBox(M09.Get_Language_Str('Die LichtMaschine Pro S3 (ESP32-S3) braucht PlatformIO.') + vbCr + vbCr + M09.Get_Language_Str('Bitte in den Optionen unter Entwicklungsumgebung PlatformIO wählen.'), vbInformation, M09.Get_Language_Str('Unbekanntes Board'))  # v1.07
            else:  # v1.05
                P01.MsgBox(M09.Get_Language_Str('Unbekannte Board Option: ') + vbCr + BuildOpt, vbInformation, M09.Get_Language_Str('Unbekanntes Board'))  # v1.05
        self.Controls['Board_IDE_L'].Value = True

    def __Save_Button_Click(self):
        self.Hide()
        M18.Save_Data_to_File()

    def __Load_Button_Click(self):
        M18.Load_Data_from_File()

    def __Update_to_Arduino_Button_Click(self):
        self.Hide()
        M37.Update_MobaLedLib_from_Arduino_and_Restart_Excel()

    def __Update_Beta_Button_Click(self):
        self.Hide()
        M37.Update_MobaLedLib_from_Beta_and_Restart_Excel()

    def __Show_Lib_and_Board_Page_Button_Click(self):
        self.Hide()
        with_1 = PG.ThisWorkbook.Sheets(M02.LIBRARYS__SH)
        with_1.Visible = True
        with_1.Select()

    def control_to_radiobutton(self):
        for rb in self.radiobuttons.keys():
            control = self.Controls.get(rb,P01.CControl(False))
            if control.Value==True:
                rb_var=self.rb_res.get(rb[-2:])
                rb_var.set(self.radiobuttons[rb]["value"])

    def radiobutton_to_board(self):  # v1.107: nur LichtMaschine
        return self.boardlist[self.rb_res["_L"].get()]

    # -------------------------------------------------------------- Dialog
    def Hide(self):
        """Merkt sich nur, dass der Handler den Dialog schliessen wollte (der Browser-Dialog ist waehrend des Handlers schon zu)"""
        self._web_hidden = True

    def Show(self, first_page_only=False, view=None):  # v1.75: view: None, 'wartung' oder 'firmware' (Menue Werkzeuge)
        if not wd.bridge_usable():
            logger.info("Optionen ohne Browser: wie Abbrechen")
            return
        if getattr(self, "_web_running", False):       # Aufruf aus einem Handler: danach neu oeffnen
            self._web_reshow = True
            return
        self._web_running = True
        VIEW["only"] = view  # v1.75
        self._web_auto_connect = False  # v1.36
        port_before = self._web_port_state()  # v1.74
        try:
            self._web_loop(first_page_only)
        finally:
            self._web_running = False
            VIEW["only"] = None  # v1.75
            self.IsActive = False
            self._web_port_changed(port_before)  # v1.74: COM Port in der Hardwaresuche geaendert: Autoconnect nach dem Schliessen
            if getattr(self, "_web_auto_connect", False):  # v1.36: Anschluss der Lichtmaschine erkannt: danach gleich verbinden
                self._web_auto_connect = False  # v1.36
                hook, loop = wd._bridge.get("auto_connect"), wd._bridge.get("loop")  # v1.36
                client = wd._bridge.get("client")  # v1.39: die Seite, zu der der Befehl gehoert (die Bruecke wird nach dem Befehl geleert)
                if hook is not None and loop is not None:  # v1.36
                    try:  # v1.36
                        import asyncio  # v1.36
                        asyncio.run_coroutine_threadsafe(hook(client), loop)  # v1.39 (v1.36: hook()): nicht warten: der Befehl Optionen ist erst nach diesem Aufruf fertig
                    except Exception:                          # noqa: BLE001  # v1.36
                        logger.warning("Automatisches Verbinden nicht gestartet", exc_info=True)  # v1.36

    # --------------------------------------------------------------
    def _web_port_state(self):  # v1.74: (Anschluss im Blatt, Einstellung serportname) fuer den Vergleich vor/nach dem Oeffnen der Optionen
        try:
            cell = str(P01.Cells(M02.SH_VARS_ROW, M25.COMPort_COL) or "")
        except Exception:                                  # noqa: BLE001
            cell = ""
        try:
            import mlpyproggen.Prog_Generator as PG
            cfg = str(PG.global_controller.getConfigData("serportname") or "")
        except Exception:                                  # noqa: BLE001
            cfg = ""
        return cell, cfg

    @staticmethod
    def _web_norm_port(raw):  # v1.74: Geraetename oder "" (kein Anschluss: leer, 999, COM?, NO DEVICE, negative Zahl, IP:)
        raw = str(raw or "").strip().lstrip("*").strip()
        if raw.startswith("-") or raw.upper() in ("", "999", "COM?", "NO DEVICE") or raw.upper().startswith("IP:"):
            return ""
        if raw.isdigit():
            return ("COM" + raw) if os.name == "nt" else ""
        return raw

    def _web_port_changed(self, before):  # v1.74: Wurde der COM Port in der Hardwaresuche (Geraeteauswahl) geaendert, laeuft nach dem Schliessen des Fensters der Autoconnect
        try:
            after = self._web_port_state()
            if after == before or getattr(self, "_web_auto_connect", False):
                return
            new_port = self._web_norm_port(after[1]) or self._web_norm_port(after[0])
            if not new_port:
                return
            import mlpyproggen.Prog_Generator as PG
            from _web import web_tabs
            ctrl = PG.global_controller
            if not web_tabs.is_auto_connect(ctrl):
                logger.info("Optionen: COM Port geaendert (%s), Autoconnect ist ausgeschaltet", new_port)
                return
            if ctrl.is_connection_open() and str(getattr(ctrl.arduino, "port", "") or "").upper() != new_port.upper():
                ctrl.disconnect()                          # die Verbindung zum alten Anschluss beenden
            self._web_auto_connect = True
            logger.info("Optionen: COM Port geaendert (%s -> %s): nach dem Schliessen wird verbunden", before, after)
        except Exception:                                  # noqa: BLE001
            logger.debug("Aenderung des COM Ports nicht geprueft", exc_info=True)

    def _web_prepare(self):  # v1.107: ohne first_page_only (betraf nur den rechten Arduino)
        """Zustand wie UserForm_Initialize/Activate, aber ohne Tk."""
        M25.Make_sure_that_Col_Variables_match()
        self.rb_res = {"_L": Var(0)}
        self.Autodetect_Typ_L_CheckBox_var = Var(0)
        self.Controls = {rb: P01.CControl(False) for rb in self.radiobuttons}
        self.__Disable_Set_Arduino_Typ = True
        self.__Get_Arduino_Typ()
        self.__Disable_Set_Arduino_Typ = False
        self.control_to_radiobutton()
        import proggen.M28_Diverse as M28  # v1.04
        from headless import headless_sheet_settings as HSS  # v1.55
        from headless.headless_esp32_ota import load_settings  # v1.30
        import proggen.M42_Dyn_Config as M42  # v1.32
        wlan = load_settings(P01.ActiveSheet)  # v1.30
        return {"esp32_options": dict(getattr(P01.ActiveSheet, "esp32_options", None) or {}),  # v1.30
                "esp32_hostname": wlan["hostname"], "esp32_wifi": wlan["wifi"],  # v1.30
                "L": self.rb_res["_L"].get() or None,  # v1.30
                "auto_L": bool(self.Autodetect_Typ_L_CheckBox_var.get()),
                "protocol": str(M25.Page_ID or ""),  # v1.49
                "device": self._web_device()[0],  # v1.80: key der Lichtmaschine (devices)
                "use_pio": bool(M28.Get_Bool_Config_Var("Use_PlatformIO")),  # v1.04
                "serial_cfg": bool(M42.Option_Enabled()),  # v1.32  # v1.55: Einstellung des Blattes (M42 1.08)
                "ldr": HSS.is_set("ldr"), "store_status": HSS.is_set("store_status")}  # v1.55: Makrozeilen des Blattes

    def _web_main_type(self):  # v1.80: Haupttyp der Lichtmaschine laut Blatt
        import proggen.M02a_Public as M02a  # v1.80
        return main_type_of(M02a.Get_BoardTyp(), P01.Cells(M02.SH_VARS_ROW, M25.BUILDOP_COL).Value, M02)  # v1.80

    def _web_device(self, groups=None):  # v1.80: (key, Name, Haupttyp) der Lichtmaschine des Blattes; key gespeichert in esp32_options['device'] (wird mit dem Blatt gesichert)
        groups = groups if groups is not None else device_groups()  # v1.80
        main = self._web_main_type()  # v1.80
        stored = (getattr(P01.ActiveSheet, "esp32_options", None) or {}).get("device")  # v1.80
        return sheet_device(groups, main, stored, default_devices()) or ("", main, main)  # v1.81: ohne gespeicherte Lichtmaschine die Vorgabe der Plattform

    def _web_has_protocol(self):  # v1.86: unterstuetzt die Lichtmaschine des Blattes ein Protokoll? Nein nur, wenn ihr Eintrag in devices eine leere Liste protocols hat
        try:  # v1.86
            from _web import web_startpage as SP  # v1.86
            m = SP.machine_by_key(self._web_device()[0])  # v1.86
            return m is None or bool(m.get("protocols"))  # v1.86
        except Exception:                                      # noqa: BLE001  # v1.86
            logger.debug("Protokolle der LichtMaschine nicht lesbar", exc_info=True)  # v1.86  # v5.74
            return True  # v1.86

    def _web_change_main_type(self, new_key):  # v1.80
        """Andere LichtMaschine im Reiter LichtMaschine (key aus devices). Der key wird im Blatt gespeichert. Hat sie einen anderen Haupttyp (board): Build Optionen umstellen,
        Verbindung trennen, COM Port im Blatt zuruecksetzen (auch Classic <-> Uno), danach sofort die Geraeteauswahl oeffnen (v1.96, ohne Rueckfrage; sie zeigt
        nur Geraete des neuen Typs). True: Haupttyp gewechselt."""  # v1.80
        ent = device_entry(device_groups(), new_key)  # v1.80
        if ent is None:  # v1.80
            return False  # v1.80
        # opts = dict(getattr(P01.ActiveSheet, "esp32_options", None) or {})  # v1.80  # v1.98 (entfallen)
        # if opts.get("device") != new_key:  # v1.80  # v1.98 (entfallen)
        #     opts["device"] = new_key  # v1.80  # v1.98 (entfallen)
        #     P01.ActiveSheet.esp32_options = opts  # v1.80  # v1.98 (entfallen)
        store_sheet_device(P01.ActiveSheet, new_key)  # v1.98
        new_main, name = ent[2], ent[1]  # v1.80
        old_main = self._web_main_type()  # v1.80
        board = main_type_board(new_main, M02)  # v1.80
        if not board or new_main == old_main:  # v1.80: gleicher Haupttyp (zum Beispiel Classic -> Mini): Hardware und Port bleiben
            return False  # v1.80
        old_board = M28.Get_Old_Board(True)  # v1.80
        if old_main == "Classic" and old_board:  # v1.80: Nano-Variante merken (alt/neu/voller Speicher) fuer den Wechsel zurueck
            _LAST_NANO["board"] = old_board  # v1.80
            board = main_type_board(new_main, M02)  # v1.80
        if new_main in ("Pro", "Pico"):  # v1.80: ESP32 und Pico: die Build Optionen ersetzen (wie der Typwechsel der Geraeteauswahl, select_com_port._switch_type)
            P01.CellDict[M02.SH_VARS_ROW, M25.BUILDOP_COL] = board  # v1.80
        else:  # v1.80: Nano und Uno: nur den Board-Teil ersetzen, weitere Optionen bleiben
            M28.Change_Board_Typ(True, board)  # v1.80
        try:  # v1.80: die Auswahl des Formulars nachfuehren, sonst stellt 'USB Port erkennen' (Change_Board) das alte Board wieder ein (wie v1.35)
            self.rb_res["_L"].set(list(self.boardlist).index(board))  # v1.80
        except (ValueError, KeyError, AttributeError):  # v1.80
            logger.warning("Haupttyp: Board %s steht nicht in der Boardliste", board)  # v1.80
        self._web_board_changed()  # v1.80: Verbindung trennen, COM Port im Blatt zuruecksetzen
        logger.info("Optionen: Haupttyp %s -> %s (Build Optionen %r)", old_main, new_main, P01.Cells(M02.SH_VARS_ROW, M25.BUILDOP_COL).Value)  # v1.80
        # if P01.MsgBox(tr("Die LichtMaschine wurde auf {typ} umgestellt. Der COM Port wurde zurückgesetzt.", typ=name) + "\n\n" +  # v1.80  # v5.74  # v1.96 (entfallen)
        #               tr("Soll jetzt nach der angeschlossenen LichtMaschine gesucht werden?"), vbQuestion + vbYesNo, tr("Hardware Optionen")) == vbYes:  # v1.80  # v5.74  # v1.96 (entfallen)
        #     self.__Detect_LED_Port_Button_Click()  # v1.80: Geraeteauswahl (zeigt nur Geraete des neuen Typs)  # v1.96 (entfallen)
        self.__Detect_LED_Port_Button_Click()  # v1.96: die Geraeteauswahl erscheint sofort, ohne Rueckfrage und ohne Knopf Suchen (zeigt nur Geraete des neuen Typs)
        return True  # v1.80

    def _is_nano_value(self, value):  # v1.06
        """Gehoert der Wert des Radioknopfes zu einem Arduino Nano oder Uno (nicht ESP32 und nicht Pico)?"""  # v1.06
        try:  # v1.06
            board = str(self.boardlist[value]).lower()  # v1.06
        except (IndexError, KeyError, TypeError):  # v1.06
            return True  # v1.06
        return "esp32" not in board and "rp2040" not in board  # v1.06

    def _radios(self):  # v1.107: nur LichtMaschine
        items = []
        for rb, d in self.radiobuttons.items():
            if d.get("value") == 5:                                   # v1.25: 'Typ von Arduino IDE benutzen' entfaellt im Web (Vorschlag des Excel-Entwicklers)
                continue  # v1.25
            text_ = d["text"]  # v1.44
            text_ = {"Nano_New_L": tr("LichtMaschine Classic, Mini (Nano (neue Version))"), "ESP32_L": tr("LichtMaschine Pro (ESP32)"),  # v1.44  # v5.74
                     "PICO_L": tr("LichtMaschine Pico Zero, MoLLi (Raspberry Pico)")}.get(rb, text_)  # v1.44  # v5.74
            items.append((d["value"], text_))  # v1.44 (Kommentar v1.08: ESP32 immer: ob er angezeigt wird, entscheidet der Dialog live)
        return sorted(items)

    def _board_summary(self, M02a):  # v1.49: Anzeige im Reiter Lichtmaschine: Board, Variante, Port, Bild
        bt = M02a.Get_BoardTyp()
        raw = str(P01.Cells(M02.SH_VARS_ROW, M25.COMPort_COL) or "").strip().lstrip("*").strip()
        port = "" if raw.upper() in ("", "999", "COM?", "NO DEVICE") or (raw.startswith("-") and raw[1:].isdigit()) else (("COM" + raw) if raw.isdigit() and os.name == "nt" else raw)  # v1.71: negative Zahl (Excel-Kennzeichen fuer einen belegten Port) ist kein Port
        offline = False
        if port:
            # try:  # ist der gespeicherte Anschluss gerade am USB zu finden?  # v1.105 (entfallen)
                # from serial.tools import list_ports as _lp  # v1.105 (entfallen)
                # offline = port.upper() not in {str(c.device).upper() for c in _lp.comports(include_links=False)}  # v1.105 (entfallen)
            # except Exception:                                  # noqa: BLE001  # v1.105 (entfallen)
                # logger.debug("Anschlussliste nicht lesbar", exc_info=True)  # v1.105 (entfallen)
            offline = not HP.is_present(port)  # ist der gespeicherte Anschluss gerade am USB zu finden?  # v1.105
        if not port:
            line = "(" + tr("keine Schnittstelle gewählt") + ")"  # v1.82: Schnittstelle statt Port
        else:
            line = tr("an {port}", port=port) + (" (" + tr("offline") + ")" if offline else "")  # v1.80
        cur_pid = str(M25.Page_ID or "")                       # Protokoll: Selectrix hat andere Spalten als DCC/LNet/CAN, dort ist kein Wechsel moeglich
        import proggen.M30_Tools as M30_  # v1.67

        def _supports(pid):  # v1.67: Zeile Supports<Protokoll> der Tabelle Platform_Parameters (Spalte AM328, ESP32 oder PICO); nicht lesbar = unterstuetzt
            try:  # v1.67
                return bool(M30_.Get_Platform_Bool(bt, "Supports" + pid, True))  # v1.67
            except Exception:                                  # noqa: BLE001  # v1.67
                logger.debug("Supports%s fuer %s nicht lesbar", pid, bt, exc_info=True)  # v1.67
                return True  # v1.67
        groups = device_groups()  # v1.80: Auswahl der Lichtmaschine aus devices; ESP32 nur mit PlatformIO oder dem ESP32-Paket der ARDUINO IDE (wie board_second)  # v1.84: vor Bild und Protokollen
        if bt != M02.HT_ESP32 and not (M28.Is_PlatformIO() or M37.ESP32_Lib_Installed()):  # v1.80
            groups = [(g, [d for d in items if d[2] != "Pro"]) for g, items in groups]  # v1.80
            groups = [(g, items) for g, items in groups if items]  # v1.80
        device = self._web_device(groups)  # v1.80
        machine = None  # v1.84: Eintrag der gewaehlten Lichtmaschine in devices (Bild, Protokolle)
        allowed = None  # v1.78: Protokolle laut csv/Lichtmaschinen_prop.json (protocols)
        try:  # v1.78
            from _web import web_startpage as _SP  # v1.78
            machine = _SP.machine_by_key(device[0]) if device[0] else None  # v1.84
            if machine is not None:  # v1.84: Protokolle der gewaehlten Lichtmaschine (zum Beispiel Mini nur DCC)
                wanted_ = {str(c).strip().lower() for c in machine.get("protocols", [])}  # v1.84
                allowed = [p for p in ("DCC", "LNet", "CAN", "Selectrix") if p.lower() in wanted_]  # v1.84
            else:  # v1.84: ohne Eintrag in devices wie bisher die Plattform
                allowed = _SP.protocols_for_platform({M02.HT_AM328: "AM328", M02.HT_ESP32: "ESP32", M02.HT_PICO: "PICO"}.get(bt))  # v1.78
        except Exception:                                      # noqa: BLE001  # v1.78
            logger.debug("Protokolle aus Lichtmaschinen_prop.json nicht lesbar", exc_info=True)  # v1.78
        image = device_image(device[0])  # v1.84  # v1.85: gemeinsame Funktion (auch fuer die Geraeteauswahl); '' = leere Flaeche
        no_protocol = machine is not None and allowed is not None and len(allowed) == 0  # v1.86: die Lichtmaschine unterstuetzt kein Protokoll (devices.protocols leer, zum Beispiel Mini)
        pids = [] if no_protocol else ((list(allowed) if allowed is not None else [p for p in ("DCC", "LNet", "CAN", "Selectrix") if _supports(p)]) or ["DCC"])  # v1.68  # v1.78  # v1.86: ohne Protokoll keine Auswahl
        proto_hint = ""  # v1.68
        if cur_pid and cur_pid not in pids and not no_protocol:  # v1.68: das eingestellte Protokoll bleibt sichtbar, damit es umgestellt werden kann  # v1.86
            proto_hint = tr("Dieses Protokoll wird von der gewählten Hardware nicht unterstützt. Bitte auf {liste} umstellen.", liste=", ".join(pids))  # v1.68
            pids.insert(0, cur_pid)  # v1.68
        if cur_pid and cur_pid not in pids and not no_protocol:  # v1.86
            pids.append(cur_pid)
        variants = None                                        # Board-Variante nur fuer Classic (Wert = Index der Boardliste)
        # groups, device: siehe oben (v1.84)
        return {"line": line, "hw_label": tr("Gerät") + ":", "image": image,  # v1.62  # v1.82  # v1.84: Bild der Lichtmaschine oder '' (leere Flaeche)
                "config_title": tr("Einstellungen"),  # v1.51: vorher Weitere Einstellungen des Blattes
                "serial_cfg_text": tr("Schnelles Update"), "fast_update": bt in (M02.HT_ESP32, M02.HT_PICO),  # v1.51
                "esp_options": bt == M02.HT_ESP32, "ldr_text": tr("Lichtsensor aktivieren"), "store_text": tr("Schaltzustände speichern"),  # v1.54
                 # v1.52
                "protocols": {o: o for o in pids}, "protocol": cur_pid, "protocol_label": tr("Protokoll"),  # v1.66: nur 'LNet', der geschuetzte Begriff LocoNet steht nicht mehr in der Oberflaeche (5.25)
                "protocol_hint": proto_hint,  # v1.56
                "variants": variants, "variant_label": tr("Hardwarevariante"),  # v1.66: Hardwarevariante statt Board-Variante
                "device_groups": groups, "device": device[0], "device_label": device[1], "main_type": device[2]}  # v1.80

    def _web_spec(self, first_page_only):
        import proggen.M02a_Public as M02a  # v1.06
        try:  # v1.44
            import mlpyproggen.Prog_Generator as PG_  # v1.44
            from _web import web_tabs as WT_  # v1.44
            beginner = WT_.is_beginner_mode(PG_.global_controller)  # v1.44
        except Exception:                                      # noqa: BLE001  # v1.44
            beginner = False  # v1.44
        summary = self._board_summary(M02a)  # v1.49: Reiter Lichtmaschine zeigt nur Board und Port; gewaehlt wird im Dialog des Knopfes Suchen
        left = [{"text": tr("Suchen"), "handler": "__Detect_LED_Port_Button_Click", "disabled": False,  # v1.49  # v1.87: Suchen statt Erkennen
                 "label": tr("Sucht die angeschlossenen Boards an allen USB Anschlüssen und zeigt sie in einer Liste. Dort werden Board und Port gewählt.")}]  # v1.49  # v1.65: Protokoll steht auf der Hauptseite
        subtitle = M09.Get_Language_Str("Für andere Hauptplatine")
        auto_text = M09.Get_Language_Str("Automatisch erkennen")
        detect_text = tr("Board und USB Port erkennen")  # v1.25
        light_machine_hint = tr("Sucht an allen USB-Anschlüssen nach LichtMaschinen (Nano, ESP32, Pico). Werden unterschiedliche Typen gefunden, können Sie die gewünschte LichtMaschine auswählen. Anschließend wird der passende USB-Port angezeigt.")  # v5.18 (Pull Request 39, Juergen)  # v1.25  # v5.18  # v5.74
        tabs = [{"name": tr("LichtMaschine"), "kind": "arduino", "side": "left", "buttons": left}]  # v5.74
        esp32_value = next((d["value"] for rb, d in self.radiobuttons.items() if rb.startswith("ESP32") and rb.endswith("_L")), None)  # v1.08
        pages = {"left": {"radios": self._radios(), "subtitle": subtitle, "auto_text": auto_text, "detect_text": detect_text, "detect_hint": light_machine_hint,  # v1.08  # v1.25  # v5.18
                          "esp32_value": esp32_value, "esp32_lib": bool(M37.ESP32_Lib_Installed()),  # v1.09
                          "pico_values": [d["value"] for rb, d in self.radiobuttons.items() if rb.startswith("PICO") and rb.endswith("_L")],  # v1.11
                          "firmware_available": self._firmware_available()}}  # v1.11
        pages["left"]["summary"] = summary  # v1.49
        if not first_page_only:
            if True:  # v1.64
                # Wie im Excel-Programm (UpdateDCCSubPage): Der Reiter DCC Arduino gehoert nur zu einem Nano; bei Pico und ESP32 ist er ausgeblendet
                # (und erscheint wieder, wenn man oben ein Nano-Board waehlt: nano_values, siehe _options_async)
                tabs.append({"name": M25.Page_ID + " Arduino", "kind": "arduino", "side": "right",
                             "version": right_arduino_version_text(),  # v1.110
                             "buttons": [dict(b, text=install_text(M25.Page_ID)) for b in tab_buttons(["__ProInstall_Button_Click"])],  # v1.06  # v1.107: nur der Knopf DCC Programm installieren
                             "nano_only": True, "nano": M02a.Get_BoardTyp() == M02.HT_AM328,  # v1.64: Nano und Protokoll getrennt, der Dialog rechnet die Sichtbarkeit
                             "protocol_ok": self._web_has_protocol(),  # v1.86: ohne Protokoll (Mini) kein DCC/Selectrix/LNet Arduino
                             "visible": M02a.Get_BoardTyp() == M02.HT_AM328 and M25.Page_ID != "CAN" and self._web_has_protocol()})  # v1.06  # v1.64  # v1.86
                pages["left"]["nano_values"] = [v for v, _text in pages["left"]["radios"] if self._is_nano_value(v)]  # v1.06
            files = tab_buttons(["__Import_Button_Click", "__Save_Button_Click", "__Load_Button_Click", "__Copy_Page_Button_Click"])
            files = [b for b in files if b["handler"] != "__Copy_Page_Button_Click"]  # v1.29: ersetzt durch Seite duplizieren
            for b in files:
                if b["handler"][2:] in {h[2:] for h in NOT_IN_WEB}:
                    b["disabled"] = True
                if b["handler"] == "__Import_Button_Click":  # v1.29
                    b["disabled"] = False  # v1.29
            pio = M08.Find_PIO()  # v1.04
            tabs.append({"name": tr("Entwicklungsumgebung"), "kind": "ide",  # v1.04
                         "intro": tr("Womit sollen die Programme übersetzt und auf die LichtMaschine geladen werden?"),  # v1.04  # v1.66: Lichtmaschine statt Arduino  # v5.74
                         "texts": [tr("Das Programm MobaLedLib Studio selbst aktualisieren: Menü Hilfe → Update MobaLedLib Studio …")],  # v1.07  # v5.09
                         "arduino_text": tr("ARDUINO-IDE (nur Kompatibilität - nicht mehr nutzen)"), "pio_text": tr("PlatformIO (Standard)"),  # v1.04  # v1.44
                         "serial_cfg_text": tr("Schnelles Update: nur geänderte Konfiguration übertragen (ESP32/Pico)"),  # v1.39
                         "serial_cfg_hint": tr("Übertragen werden nur Änderungen an der Konfiguration, also Makros, Farben und Startwerte. Das dauert wenige Sekunden. Das Programm selbst wird nur beim ersten Mal oder nach Änderungen an Programm, Erweiterungen, LED-Anzahl oder Pins neu übertragen. Arduino Nano und Uno sind nicht betroffen. Nur mit PlatformIO und USB."),  # v1.39
                         "status": (tr("PlatformIO gefunden: {pfad}", pfad=pio) if pio else  # v1.04
                                    tr("PlatformIO wurde nicht gefunden. Installation: {hinweis}", hinweis=tr(M08.PIO_Install_Hint()))),  # v1.05
                         "buttons": [{"text": tr("PlatformIO prüfen"), "handler": "__Check_PIO_Button_Click", "disabled": False,  # v1.04
                                      "label": tr("Zeigt, ob PlatformIO installiert ist, und seine Version")}] +  # v1.05
                                    [{"text": tr("PlatformIO-Zwischenspeicher löschen"), "handler": "__Pio_Cache_Button_Click", "disabled": False,                     # v1.16  # v1.16
                                      "label": tr("Löscht den Zwischenspeicher von PlatformIO (übersetzte Dateien und Kopien der Bibliotheken im Projekt, Download-Zwischenspeicher) und erzwingt beim nächsten Übersetzen einen vollständigen Neuaufbau. Sinnvoll, wenn PlatformIO nach einer Änderung der Bibliothek MobaLedLib noch die alte Fassung benutzt. Plattformen und Compiler bleiben erhalten.")}] +  # v1.16
                                    ([{"text": tr("USB-Zugriff für den Pico einrichten"), "handler": "__Pico_Udev_Button_Click", "disabled": False,  # v1.05
                                       "label": tr("Linux: richtet einmalig die Regel ein, mit der PlatformIO den Pico im BOOTSEL-Modus ansprechen darf (fragt nach dem Passwort). Ohne sie meldet das Hochladen: picotool was unable to connect.")}]  # v1.05
                                     if sys.platform.startswith("linux") else []) +  # v1.13
                                    ([{"text": tr("Git installieren"), "handler": "__Install_Git_Button_Click", "disabled": False,          # unter Linux, Windows und macOS, nur wenn git fehlt  # v1.15
                                       "label": tr(HG.button_label())}]  # v1.15
                                     if not M08.Git_Installed() else [])})  # v1.15
            tabs.append({"name": M09.Get_Language_Str("Update"), "kind": "list", "buttons": tab_buttons(["__Update_to_Arduino_Button_Click", "__Update_Beta_Button_Click",
                          "__Show_Lib_and_Board_Page_Button_Click"]),
                "texts": ["Das Programm MobaLedLib Studio selbst aktualisieren: Menü Hilfe → Update MobaLedLib Studio …"],  # v1.07  # v5.09
                "ide_only": True})                               # nur mit der ARDUINO IDE (Bibliotheken und Boards aktualisieren)  # v1.07
            fw_btn = {"text": tr("Pico Firmware installieren"), "handler": "__Boot_Firmware_Button_Click", "disabled": False,  # v1.43 (vorher im Reiter Lichtmaschine)  # v1.90
                      "label": tr("Schreibt eine fertige Firmware (UF2-Datei aus dem Ordner MobaLedLib/firmware) auf den Raspberry Pi Pico")}  # v1.43
            tabs.append({"name": tr("Firmware Installation"), "kind": "list", "buttons": [fw_btn] + tab_buttons(  # v1.43
                ["__FastBootloader_Button_Click"]),  # v1.07
                "ota_upload": True,  # v1.113
                "ide_only": False})                      # der schnelle Bootloader braucht ArduinoISP und avrdude der IDE  # v1.17
        lower = [dict(BUTTONS[h][0], handler=h) for h in ("__HardiForum_Button_Click", "__Close_Button_Click") if h in BUTTONS]
        if beginner and VIEW["only"] is None:  # v1.44: im Anfaenger Modus fehlen diese Reiter in den Hardware Optionen  # v1.104: nicht in den eigenen Fenstern Wartung und Firmware installieren
            tabs = [t_ for t_ in tabs if t_["name"] not in (tr("Entwicklungsumgebung"), tr("Firmware Installation"))]  # v1.44
        view = VIEW["only"]  # v1.75: Menue Werkzeuge (Issue 75)
        names_ide = (tr("Entwicklungsumgebung"), M09.Get_Language_Str("Update"))  # v1.75
        names_fw = (tr("Firmware Installation"),)  # v1.75
        if view == "wartung":  # v1.75
            tabs = [t_ for t_ in tabs if t_["name"] in names_ide]  # v1.75
        elif view == "firmware":  # v1.75
            tabs = [t_ for t_ in tabs if t_["name"] in names_fw]  # v1.75
        else:  # v1.75: die Hardware Optionen enthalten diese Reiter nicht mehr
            tabs = [t_ for t_ in tabs if t_["name"] not in names_ide + names_fw]  # v1.75
        if view and not tabs:  # v1.75: nichts anzuzeigen (zum Beispiel Anfaenger Modus): alle Reiter wie bisher
            view = None  # v1.75
            VIEW["only"] = None  # v1.75
        return {"title": tr({"wartung": "Wartung", "firmware": "Firmware installieren"}.get(view, "Hardware Optionen")), "tabs": tabs, "view": view,  # v1.75
                "pages": pages, "lower": lower}

    def _web_ensure_text(self):
        """InStr(Zelle.Value, ...) bricht bei einer leeren Zelle ab (Value ist None): leere Zelle -> ''"""
        cell = P01.Cells(M02.SH_VARS_ROW, M25.BUILDOP_COL)
        if cell.Value is None:
            cell.Value = ""

    def _web_apply(self, vals, initial):
        """Aenderungen von Autodetect und Board wie die Klick-Handler ausfuehren."""
        if vals.get("ext_changed"):  # v1.31: Erweiterungen ein- oder ausgeschaltet: die Makros neu einlesen
            try:  # v1.31
                import proggen.M38_Extensions as M38  # v1.31
                M38.Load_Extensions()  # v1.31
            except Exception:                                      # noqa: BLE001  # v1.31
                logger.exception("Optionen: Erweiterungen konnten nicht neu eingelesen werden")  # v1.31
        if vals["esp32_options"] != initial["esp32_options"]:  # v1.30
            P01.ActiveSheet.esp32_options = dict(vals["esp32_options"])  # v1.30
        if "serial_cfg" in vals and vals["serial_cfg"] != initial.get("serial_cfg"):  # v1.32
            import proggen.M42_Dyn_Config as M42  # v1.32
            M42.Set_Sheet_Option(vals["serial_cfg"])  # v1.55: im Blatt
        from headless import headless_sheet_settings as HSS  # v1.55: Lichtsensor und Schaltzustaende als Makrozeilen des Blattes setzen oder entfernen
        for key_, text_ in (("ldr", "Lichtsensor aktivieren"), ("store_status", "Schaltzustände speichern")):  # v1.55
            if key_ in vals and vals[key_] != initial.get(key_):  # v1.55
                try:  # v1.55
                    HSS.apply(key_, vals[key_], description=tr(text_))  # v1.55
                except Exception:                                  # noqa: BLE001  # v1.55
                    logger.exception("Optionen: Einstellung %s nicht ins Blatt uebernommen", key_)  # v1.55
        try:  # v1.55: fruehere Eintraege in esp32_options (ldr, store_status) in Makrozeilen uebernehmen
            HSS.migrate_legacy()  # v1.55
        except Exception:                                          # noqa: BLE001  # v1.55
            logger.exception("Optionen: fruehere Einstellungen nicht uebernommen")  # v1.55
        if vals.get("protocol") and vals["protocol"] != initial.get("protocol"):  # v1.49: Protokoll (Page-ID) des Blattes
            self._web_set_protocol(initial.get("protocol"), vals)  # v1.68
        self.rb_res["_L"].set(vals["L"] or 0)
        self.Autodetect_Typ_L_CheckBox_var.set(1 if vals["auto_L"] else 0)
        logger.info("Optionen: Zustand vorher %s, nachher %s", initial, vals)
        if "use_pio" in vals and vals["use_pio"] != initial.get("use_pio"):  # v1.04
            import proggen.M28_Diverse as M28  # v1.04
            M28.Set_String_Config_Var("Use_PlatformIO", "1" if vals["use_pio"] else "0")           # Config: PlatformIO Build verwenden  # v1.04
            M02.Sketchbook_Path = ""                                  # der Sketchbook-Pfad der neuen Entwicklungsumgebung wird neu bestimmt (Python-Ordner oder preferences.txt der IDE)  # v1.07
            self._web_switched_to_ide = not vals["use_pio"]  # v1.07
        if vals["auto_L"] != initial["auto_L"]:
            self._web_ensure_text()
            self.__Autodetect_Typ_L_CheckBox_Click()     # inkl. Check_Board
        if vals["L"] != initial["L"] and self.rb_res["_L"].get():
            self.Change_Board(True, self.boardlist[self.rb_res["_L"].get()])
            self._web_board_changed(keep_port=initial["L"] is not None and self._is_nano_value(initial["L"]) and self._is_nano_value(vals["L"]))  # v1.23  # v1.49: Variante eines Nano: der Anschluss bleibt

    def _web_lnet_license(self):  # v1.79
        """Dialog LNet Lizenzbestimmungen (UserForm_ConfirmLicense), wenn das aktive Blatt sie noch nicht bestaetigt hat. True: bestaetigt (jetzt oder frueher)."""
        ws = P01.ActiveSheet  # v1.79
        opts = dict(getattr(ws, "esp32_options", None) or {})  # v1.79
        if opts.get("lnet_license"):  # v1.79
            return True  # v1.79
        try:  # v1.79
            import proggen.F00_mainbuttons as F00_  # v1.79
            confirmed = bool(F00_.UserForm_ConfirmLicense.ShowForm())  # v1.79
        except Exception:                                      # noqa: BLE001  # v1.79
            logger.exception("Optionen: Lizenzdialog LNet nicht angezeigt")  # v1.79
            confirmed = False  # v1.79
        if confirmed:  # v1.79
            opts["lnet_license"] = True  # v1.79
            ws.esp32_options = opts  # v1.79
        return confirmed  # v1.79

    def _web_set_protocol(self, old_pid, vals):  # v1.68
        """Protokoll des Blattes umstellen. Zwischen Selectrix und DCC/LNet/CAN aendern sich die Spalten: dann werden die Adressen umgerechnet, mit vorheriger Rueckfrage,
        wenn das Blatt Adressen (keine Variablen) enthaelt. Antwort Nein: das Protokoll bleibt, wie es war."""
        from headless import headless_protocol_switch as PS  # v1.68
        new_pid = vals["protocol"]  # v1.68
        if new_pid == "LNet" and old_pid != "LNet" and not self._web_lnet_license():  # v1.79: erst die Lizenzbestimmungen bestaetigen lassen (je Blatt einmal)
            vals["protocol"] = old_pid  # v1.79
            logger.info("Optionen: Wechsel des Protokolls %s -> LNet abgebrochen (Lizenzbestimmungen nicht bestaetigt)", old_pid)  # v1.79
            return  # v1.79
        if not PS.crosses(old_pid, new_pid):  # v1.68: DCC, LNet und CAN haben dieselben Spalten
            P01.CellDict[M02.SH_VARS_ROW, M02.PAGE_ID_COL] = new_pid  # v1.49
            M25.Page_ID = new_pid  # v1.49
            logger.info("Optionen: Protokoll des Blattes auf %s gestellt", new_pid)  # v1.49
            self._web_recheck_right_arduino()  # v1.110
            return  # v1.68
        ws = P01.ActiveSheet  # v1.68
        info = PS.analyze(ws, old_pid)  # v1.68
        if info["addresses"]:  # v1.68
            if P01.MsgBox(PS.warning_text(info, old_pid, new_pid, tr), vbQuestion + vbYesNo, tr("Protokoll umstellen")) != vbYes:  # v1.68
                vals["protocol"] = old_pid  # v1.68
                logger.info("Optionen: Wechsel des Protokolls %s -> %s abgebrochen", old_pid, new_pid)  # v1.68
                return  # v1.68
        try:  # v1.68
            PS.convert(ws, new_pid)  # v1.68
            self._web_recheck_right_arduino()  # v1.110
        except Exception as ex:                                    # noqa: BLE001  # v1.68
            logger.exception("Optionen: Protokoll konnte nicht umgestellt werden")  # v1.68
            vals["protocol"] = old_pid  # v1.68
            P01.MsgBox(tr("Das Protokoll konnte nicht umgestellt werden: {ex}", ex=ex), vbCritical, tr("Protokoll umstellen"))  # v1.68

    def _web_connected_port(self):  # v1.110: Anschluss der offenen USB-Verbindung zur LichtMaschine, sonst None
        ctrl = getattr(PG, "global_controller", None)
        if ctrl is None or not ctrl.is_connection_open() or getattr(ctrl, "ARDUINO_IP", False):
            return None
        return ctrl.ARDUINO_current_portname

    def _web_recheck_right_arduino(self, reconnect=None):  # v1.110
        """Der rechte Arduino braucht jetzt vielleicht ein anderes Programm: die Hauptseite prüft ihn, sobald die Optionen geschlossen sind."""
        try:
            import mlpyproggen.Prog_Generator as PG
            PG.global_controller.recheck_right_arduino(reconnect)
        except Exception:                                  # noqa: BLE001
            logger.debug("Prüfung des rechten Arduino nicht veranlasst", exc_info=True)

    def _web_disconnect(self):  # v1.100: eine bestehende Verbindung des Programms trennen (Anschluss wird frei)
        try:  # v1.100
            import mlpyproggen.Prog_Generator as PG  # v1.100
            if PG.global_controller.is_connection_open():  # v1.100
                PG.global_controller.disconnect()  # v1.100
        except Exception:                                  # noqa: BLE001  # v1.100
            logger.debug("Verbindung nicht getrennt", exc_info=True)  # v1.100

    def _web_board_changed(self, keep_port=False):  # v1.23  # v1.49: keep_port
        """Der Arduino-Typ wurde gewechselt: eine bestehende serielle Verbindung trennen und den gewaehlten COM Port zuruecksetzen. Beim naechsten Setup uebertragen startet dann
        die Port-Erkennung (port_is_available(' ') ist falsch) und es kommt nicht die Meldung 'Es ist kein ... an COM ... angeschlossen'."""  # v1.23
        self._web_disconnect()  # v1.23  # v1.100: gemeinsame Funktion
        try:  # v1.23
            if keep_port:  # v1.49
                return  # v1.49
            P01.Cells(M02.SH_VARS_ROW, M25.COMPort_COL).Value = " "  # v1.23
        except Exception:                                  # noqa: BLE001  # v1.23
            logger.debug("COM Port nicht zurueckgesetzt", exc_info=True)  # v1.23
        logger.info("Optionen: Arduino-Typ gewechselt: Verbindung getrennt, COM Port zurueckgesetzt")  # v1.23

    def _web_detect_board(self):  # v1.25  # v1.26  # v1.27 (Board und USB Port erkennen)
        """Knopf 'Board und USB Port erkennen': sucht unter allen seriellen Anschluessen nach einem Arduino. Beim ersten gefundenen Board wird dieses
        eingestellt und 'USB Port erkennen' aufgerufen; das Formular zeigt das gefundene Board mit Anschluss und wie bisher die anderen gefundenen Boards.
        ESP32 (CP210x) und Pico nach der Beschreibung des Anschlusses, bei einem Nano ueber den Bootloader: 57600 Baud alt, 115200 Baud neu."""
        import re  # v1.26
        import proggen.M07_COM_Port as M07  # v1.25
        import proggen.M08_ARDUINO as M08  # v1.25
        self._web_disconnect()  # v1.25 (eine bestehende Verbindung belegt den Anschluss)  # v1.100: gemeinsame Funktion
        cands = []  # v1.26: [(Anschluss, Typ)]
        try:  # v1.26
            # from serial.tools import list_ports as portlist  # v1.26  # v1.105 (entfallen)
            # for cp in portlist.comports(include_links=False):  # v1.26  # v1.105 (entfallen)
                # if os.name != "nt" and re.match(r"^/dev/ttyS\d+$", str(cp.device)) and str(cp.hwid).strip().lower() in ("n/a", ""):  # v1.26  # v1.105 (entfallen)
                    # continue  # v1.26  # v1.105 (entfallen)
            for cp in HP.list_ports():  # v1.105
                t = M07.Classify_Port(cp)  # v1.26
                # v1.70: keine serielle Abfrage beim Erkennen (nur USB-Kennung); Servo-Module erkennt der Dialog im Hintergrund
                if t and t != "Servo":  # v1.26  # v1.69: Servo-Module werden nicht als Board angeboten
                    cands.append((str(cp.device), t))  # v1.26
        except Exception:                                  # noqa: BLE001  # v1.26
            logger.debug("Anschlussliste nicht lesbar", exc_info=True)  # v1.26
        def _num(x):  # v1.27: wie im Formular nach der Nummer des Anschlusses sortiert
            m = re.search(r"(\d+)$", x[0])  # v1.27
            return (int(m.group(1)) if m else 0, x[0])  # v1.27
        cands.sort(key=_num)  # v1.27
        if not cands:  # v1.26
            P01.MsgBox(tr("Es wurde kein angeschlossener Arduino gefunden. Bitte den Arduino per USB anschließen und noch einmal „Board und USB Port erkennen“ drücken."), vbCritical, tr("Board und USB Port erkennen"))  # v1.26  # v1.27
            return  # v1.26
        def _stored_port(col):  # v1.34: gespeicherter Anschluss einer Seite als Geraetename, "" wenn keiner
            try:  # v1.34
                raw = str(P01.Cells(M02.SH_VARS_ROW, col)).strip().lstrip("*").strip()  # v1.34
            except Exception:                              # noqa: BLE001  # v1.34
                return ""  # v1.34
            if raw.startswith("-") and raw[1:].isdigit():  # v1.71: negative Zahl = belegter Port, kein Anschluss
                return ""  # v1.71
            if raw.isdigit():  # v1.34: Nummer: unter Windows COM<n>
                return ("COM" + raw) if os.name == "nt" else ""  # v1.34
            return raw if raw.upper() not in ("COM?", "NO DEVICE") and not raw.upper().startswith("IP:") else ""  # v1.34
        own_port = _stored_port(M25.COMPort_COL)  # v1.34
        other_port = _stored_port(M25.COMPrtR_COL)  # v1.34
        logger.info("Erkennen: eigener Anschluss '%s', Anschluss des rechten Arduino '%s', gefunden %s", own_port, other_port, cands)  # v1.34  # v5.74
        rest = [c for c in cands if not (other_port and c[0].upper() == other_port.upper())]  # v1.34: den Anschluss der anderen Seite auslassen
        if rest:  # v1.34
            cands = rest  # v1.34
        if len(set(t for _, t in cands)) > 1:  # v1.48: mehrere Board-Typen gefunden: den gewuenschten Typ waehlen lassen (Pull Request 39, Issue 35)
            selected_type = _choose_detected_board_type(cands)  # v1.48
            if selected_type is None:  # v1.48
                logger.info("Erkennen: Auswahl des Board-Typs abgebrochen")  # v1.48
                return  # v1.48
            cands = [candidate for candidate in cands if candidate[1] == selected_type]  # v1.48
        own = [c for c in cands if own_port and c[0].upper() == own_port.upper()]  # v1.34: der gespeicherte eigene Anschluss hat Vorrang
        dev, typ = (own or cands)[0]  # v1.34
        if typ == "ESP32":  # v1.26
            # new_board = M02.BOARD_ESP32  # v1.26  # v1.97 (entfallen)
            from headless import headless_usb_detect as UD  # v1.97
            # chip = UD.chip_for_device(dev, comports=M07.portlist.comports)  # v1.97: der Anwender waehlt nur LichtMaschine Pro, der Chip kommt aus der USB-Kennung  # v1.105 (entfallen)
            chip = UD.chip_for_device(dev)  # der Anwender waehlt nur LichtMaschine Pro, der Chip kommt aus der USB-Kennung  # v1.105
            if chip == "ESP32S3_USB":  # v1.97: ESP32-S3 am nativen USB-Anschluss
                new_board = M02.BOARD_ESP32S3_USB  # v1.97
            elif chip == "ESP32S3":  # v1.97: ESP32-S3 am UART-Anschluss
                new_board = M02.BOARD_ESP32S3  # v1.97
            elif not chip and M02.Is_ESP32S3(P01.Cells(M02.SH_VARS_ROW, M25.BUILDOP_COL).Value):  # v1.97: unbekannter Chip: der eingestellte S3 bleibt
                new_board = P01.Cells(M02.SH_VARS_ROW, M25.BUILDOP_COL).Value  # v1.97
            else:  # v1.97
                new_board = M02.BOARD_ESP32  # v1.97
        elif typ == "Pico":  # v1.26
            new_board = M02.BOARD_PICO  # v1.26
        else:  # v1.26: Nano: Bootloader ansprechen
            baud = M07.Get_Arduino_Baudrate(dev, 115200, 0, "")  # v1.26: probiert auch die andere Baudrate
            logger.info("Erkennen: COM Port %s, Baudrate %s", dev, baud)  # v1.26
            if baud == 57600:  # v1.26
                new_board = M02.BOARD_NANO_OLD  # v1.26
            elif baud == 115200:  # v1.26
                _fw, _sig = M07.Get_Last_Detect_Info()  # v1.37
                logger.info("Erkennen: Bootloader-Firmware '%s', Signatur 0x%06X", _fw, _sig)  # v1.37
                new_board = M08.Get_New_Board_Type(_fw, _sig)  # v1.37
            else:  # v1.27: Bootloader antwortet nicht: das Formular zeigt trotzdem den Anschluss; das Board bleibt unveraendert
                new_board = None  # v1.27
            if new_board and M02.BOARD_UNO_NORM in str(P01.Cells(M02.SH_VARS_ROW, M25.BUILDOP_COL).Value):  # v1.100: ein Uno bleibt immer ein Uno (nie ein Nano)
                new_board = M02.BOARD_UNO_NORM  # v1.100
        if new_board:  # v1.27
            M28.Change_Board_Typ(True, new_board)  # v1.25
            try:  # v1.35: auch die Auswahl des Formulars setzen. Sonst liest USB Port erkennen die alte Auswahl und ueberschreibt das erkannte Board (Issue 13)
                idx = list(self.boardlist).index(new_board)  # v1.35
                self.rb_res["_L"].set(idx)  # v1.35
            except (ValueError, KeyError, AttributeError):  # v1.35
                logger.warning("Erkennen: Board %s steht nicht in der Boardliste", new_board)  # v1.35
            logger.info("Erkennen: Board %s eingestellt (COM Port %s)", new_board, dev)  # v1.26
        # USB Port erkennen aufrufen: zeigt das Formular mit dem gefundenen Board und Anschluss und die anderen gefundenen Boards  # v1.27
        self.__Detect_LED_Port_Button_Click()  # v1.27
        # v1.36: wurde ein Anschluss eingetragen, nach dem Schliessen des Fensters verbinden
        try:  # v1.36
            import mlpyproggen.Prog_Generator as PG  # v1.36
            port = str(PG.global_controller.getConfigData("serportname") or "").strip()  # v1.36
            self._web_auto_connect = port != "" and port.upper() not in ("NO DEVICE", "COM?")  # v1.36
        except Exception:                              # noqa: BLE001  # v1.36
            logger.debug("Anschluss nach dem Erkennen nicht gelesen", exc_info=True)  # v1.36

    def _web_ide_libs_question(self):  # v1.07
        """Zurueck auf die ARDUINO IDE: Gibt es sie, und sollen die Bibliotheken und Boards jetzt geprueft werden (beim Start war das wegen PlatformIO entfallen)?"""  # v1.07
        import proggen.M08_ARDUINO as M08  # v1.07
        import proggen.M37_Inst_Libraries as M37mod  # v1.07
        if M08.Find_ArduinoExe() == "":  # v1.07
            P01.MsgBox(M09.Get_Language_Str('Die ARDUINO IDE wurde nicht gefunden. Entweder wurde ARDUINO noch nicht installiert (Windows) oder das ARDUINO-Verzeichnis wurde noch nicht eingegeben (LINUX/Mac)'), vbCritical, M09.Get_Language_Str('ARDUINO IDE nicht gefunden'))  # v1.07
            return  # v1.07
        if P01.MsgBox(tr("Die ARDUINO IDE ist jetzt die Entwicklungsumgebung. Sollen die Bibliotheken und Boards jetzt geprüft werden?"), vbYesNo + vbQuestion, tr("Entwicklungsumgebung")) == vbYes:  # v1.07
            M37mod.Install_Missing_Libraries_and_Board()  # v1.07

    def _web_check_pio(self):  # v1.04
        """Knopf PlatformIO pruefen: Ist pio installiert? Welche Version?"""  # v1.04
        import proggen.M08_ARDUINO as M08  # v1.04
        pio = M08.Find_PIO()  # v1.04
        if not pio:  # v1.04
            P01.MsgBox(tr("PlatformIO wurde nicht gefunden.") + "\n\n" +  # v1.04
                       tr("Installation: {hinweis}. Danach findet das Programm pio selbst.", hinweis=tr(M08.PIO_Install_Hint())), vbInformation, "PlatformIO")  # v1.05
            return  # v1.04
        version = M08.PIO_Version(pio)  # v1.04
        P01.MsgBox((version or tr("PlatformIO ist vorhanden, antwortet aber nicht.")) + "\n" + pio, vbInformation if version else vbCritical, "PlatformIO")  # v1.04

    def _web_import_info(self):  # v1.29  # v1.93: Importieren v. altem Prog.: wirklich importieren (Issue 107)
        """Knopf und Menue Importieren v. altem Prog.: zeigt Hinweise, laesst die Prog_Generator-Datei des Excel-Programms (.xlsm) auswaehlen und uebernimmt den
        kompletten Inhalt aller Daten-Tabellenblaetter (M17.Import_Data_Sheets_from_Excel_File); Config, Sprachen und Beispiele werden nicht gelesen"""  # v1.93
        import proggen.M17_Import_old_Data as M17  # v1.93
        title = tr("Importieren v. altem Prog.")  # v1.93
        question = (tr("Mit dieser Funktion übernimmst du die Daten aus der Datei Prog_Generator_MobaLedLib.xlsm des alten Excel-Programms:") + "\n\n"  # v1.93
                    + "  " + tr("Übernommen wird der komplette Inhalt aller Daten-Tabellenblätter (DCC, Selectrix, CAN, LNet und deren Kopien).") + "\n"  # v1.93
                    + "  " + tr("Nicht übernommen werden die Einstellungen (Config), die Sprachen und die Beispiele.") + "\n\n"  # v1.93
                    + tr("Achtung: Seiten mit demselben Namen werden in diesem Programm ersetzt. Seiten, die es hier noch nicht gibt, werden neu angelegt. Wenn du die jetzigen Daten behalten willst, speichere sie vorher mit Datei, ProgrammGenerator-Workbook speichern als.") + "\n\n"  # v1.93
                    + tr("Die Datei liegt im Ordner des alten Programms. Nach Ja wählst du sie aus."))  # v1.93
        if P01.MsgBox(question, vbYesNo + vbQuestion, title) != vbYes:  # v1.93
            return  # v1.93
        name = P01.Application.GetOpenFilename(fileFilter="Program generator  (*.xlsm), *.xlsm", Title=tr("Prog_Generator-Datei des alten Excel-Programms auswählen"))  # v1.93
        if not name:  # v1.93: Abbrechen
            return  # v1.93
        busy = wd.show_busy(tr("Die Daten werden aus dem alten Programm gelesen. Das kann einige Sekunden dauern ..."), title)  # v1.93
        try:  # v1.93
            def show_progress(nr, total, sheet_name):  # v1.94
                wd.update_busy(busy, tr("Die Daten werden aus dem alten Programm gelesen.") + "\n\n" + tr("Seite {nr} von {anzahl}: {name}", nr=nr, anzahl=total, name=sheet_name))  # v1.94
            result = M17.Import_Data_Sheets_from_Excel_File(str(name), show_progress)  # v1.94
        finally:  # v1.93
            wd.hide_busy(busy)  # v1.93
        if result["error"]:  # v1.93
            if result["error"] == "no data sheets":  # v1.93
                P01.MsgBox(tr("In der Datei wurden keine Daten-Tabellenblätter gefunden. Bitte die Datei Prog_Generator_MobaLedLib.xlsm des alten Excel-Programms wählen."), vbCritical, title)  # v1.93
            else:  # v1.93
                P01.MsgBox(tr("Die Datei konnte nicht gelesen werden:") + "\n\n" + str(result["error"]), vbCritical, title)  # v1.93
            return  # v1.93
        lines = []  # v1.93
        if result["imported"]:  # v1.93
            lines.append(tr("Übernommen (Seite ersetzt): {namen}", namen=", ".join(result["imported"])))  # v1.93
        if result["created"]:  # v1.93
            lines.append(tr("Neu angelegt: {namen}", namen=", ".join(result["created"])))  # v1.93
        reasons = {"type": tr("gleicher Name, aber anderer Seitentyp"), "create": tr("die Seite konnte nicht angelegt werden"), "error": tr("Fehler beim Übernehmen (siehe Protokoll)")}  # v1.93
        for sheet_name, reason in result["skipped"]:  # v1.93
            lines.append(tr("Nicht übernommen: {name} ({grund})", name=sheet_name, grund=reasons.get(reason, reason)))  # v1.93
        lines.append("")  # v1.93
        lines.append(tr("Prüfe danach die Tabellen, zum Beispiel die Spalten Verteiler-Nr. und Aktiv."))  # v1.93
        P01.MsgBox("\n".join(lines), vbInformation, title)  # v1.93

    def _web_pico_udev(self):  # v1.05
        """Knopf USB-Zugriff fuer den Pico einrichten (Linux): udev-Regel mit pkexec einrichten (install/install_pico_udev.sh)"""  # v1.05
        import proggen.M08_ARDUINO as M08  # v1.05
        if M08.Pico_Udev_Ok():  # v1.05
            P01.MsgBox(tr("Es gibt schon eine Regel für den USB-Zugriff auf den Raspberry Pi Pico."), vbInformation, "PlatformIO")  # v1.05
            return  # v1.05
        ok, text = M08.Setup_Pico_Udev()  # v1.05
        if ok:  # v1.05
            P01.MsgBox(tr("Die Regel für den USB-Zugriff auf den Pico ist eingerichtet. Bitte den Pico neu anstecken (BOOTSEL-Taste gedrückt halten) und das Hochladen wiederholen. Nach dem nächsten An- und Abmelden gilt es auch für Programme außerhalb dieser Sitzung."), vbInformation, "PlatformIO")  # v1.05
        else:  # v1.05
            P01.MsgBox(tr("Die Regel konnte nicht eingerichtet werden.") + "\n\n" + text, vbCritical, "PlatformIO")  # v1.05

    def _web_pio_cache(self):  # v1.16
        """Knopf PlatformIO-Zwischenspeicher löschen: nach Rückfrage den Ordner .pio der Projekte dieses Programms und den Download-Zwischenspeicher von PlatformIO löschen;
        das nächste Übersetzen baut alles neu auf (PlatformIO behält sonst Kopien der Bibliothek MobaLedLib, auch wenn sich eine .h-Datei geändert hat)"""
        import proggen.M08_ARDUINO as M08  # v1.16
        import headless.headless_pio_cache as HC  # v1.16
        title = tr("PlatformIO-Zwischenspeicher löschen")  # v1.16
        plan = M08.PIO_Cache_Plan()  # v1.16
        if not plan:  # v1.16
            P01.MsgBox(tr("Es gibt nichts zu löschen: PlatformIO hat noch keinen Zwischenspeicher angelegt."), vbInformation, title)  # v1.16
            return  # v1.16
        lines = []  # v1.16
        for entry in plan:  # v1.16
            if entry["kind"] == "project":  # v1.16
                lines.append("  " + tr("Übersetzte Dateien und Kopien der Bibliotheken im Projekt: {pfad} ({groesse})", pfad=entry["path"], groesse=HC.human_size(entry["size"])))  # v1.16
            else:  # v1.16
                lines.append("  " + tr("Download-Zwischenspeicher von PlatformIO: {pfad} ({groesse})", pfad=entry["path"], groesse=HC.human_size(entry["size"])))  # v1.16
        question = (tr("Der Zwischenspeicher von PlatformIO wird gelöscht, damit beim nächsten Übersetzen alles neu aufgebaut wird (zum Beispiel nach einer Änderung der Bibliothek MobaLedLib):")  # v1.16
                    + "\n\n" + "\n".join(lines) + "\n\n"  # v1.16
                    + tr("Die Plattformen und Compiler von PlatformIO bleiben erhalten. Das nächste Übersetzen dauert länger, weil die Bibliotheken neu geholt werden. Fortfahren?"))  # v1.16
        if P01.MsgBox(question, vbYesNo + vbQuestion, title) != vbYes:  # v1.16
            return  # v1.16
        busy = wd.show_busy(tr("Der Zwischenspeicher von PlatformIO wird gelöscht ..."), title)  # v1.16
        try:  # v1.16
            result = M08.PIO_Cache_Clean(plan)  # v1.16
        finally:  # v1.16
            wd.hide_busy(busy)  # v1.16
        if not result["failed"]:  # v1.16
            P01.MsgBox(tr("Der Zwischenspeicher wurde gelöscht ({groesse} freigegeben). Das nächste Übersetzen baut alles neu auf.", groesse=HC.human_size(result["freed"])), vbInformation, title)  # v1.16
            return  # v1.16
        details = "\n".join("  %s: %s" % (entry["path"], message) for entry, message in result["failed"])  # v1.16
        P01.MsgBox(tr("Nicht alles konnte gelöscht werden:") + "\n\n" + details + "\n\n" + tr("Läuft gerade ein Übersetzen oder ist eine Datei geöffnet? Bitte danach noch einmal versuchen."), vbCritical, title)  # v1.16

    def _web_install_git(self):  # v1.13
        """Knopf Git installieren: Linux pkexec mit install/install_git.sh, Windows winget oder das Installationsprogramm von Git for Windows, macOS Homebrew oder die Entwicklerwerkzeuge
        von Apple (siehe headless/headless_git.py); PlatformIO braucht den Git-Client fuer den Pico"""
        import proggen.M08_ARDUINO as M08  # v1.13
        if M08.Git_Installed():  # v1.13
            P01.MsgBox(tr("git ist schon installiert."), vbInformation, "PlatformIO")  # v1.13
            return  # v1.13
        busy = wd.show_busy(tr(HG.busy_text()), tr("Git installieren"))  # v1.15
        try:  # v1.14
            ok, text = M08.Setup_Git()  # v1.14
        finally:  # v1.14
            wd.hide_busy(busy)  # v1.14
        if ok is None:                                  # macOS: die Installation der Entwicklerwerkzeuge laeuft im Hintergrund weiter (Fenster von macOS)  # v1.15
            P01.MsgBox(text, vbInformation, "PlatformIO")  # v1.15
        elif ok:  # v1.15
            P01.MsgBox(tr("git ist installiert. Das Übersetzen für den Raspberry Pi Pico kann jetzt wiederholt werden."), vbInformation, "PlatformIO")  # v1.13
        else:  # v1.13
            P01.MsgBox(tr("git konnte nicht installiert werden.") + "\n\n" + text, vbCritical, "PlatformIO")  # v1.13

    def _firmware_available(self):  # v1.11
        """Liegt im Ordner MobaLedLib/firmware (Sketchbook-Ordner) mindestens eine Datei *.uf2?"""  # v1.11
        try:  # v1.11
            import headless.headless_pico as HP  # v1.11
            import proggen.M02a_Public as M02a  # v1.11
            return bool(HP.has_firmware(M02a.Get_FirmwareDir()))  # v1.11
        except Exception:                                                          # noqa: BLE001  # v1.11
            logger.debug("Firmware-Ordner nicht geprueft", exc_info=True)  # v1.11
            return False  # v1.11

    def _web_pico_firmware(self):  # v1.09
        """Knopf Firmware installieren (nur Pico): Firmware und Version waehlen, dann die UF2-Datei auf den Pico schreiben (Bootmodus-Laufwerk RPI-RP2 oder
        ueber den seriellen Anschluss in den Bootmodus versetzen, wie uf2conv.py im Excel-Programm)."""
        import headless.headless_pico as HP  # v1.09
        import proggen.M02a_Public as M02a  # v1.09
        from _web import web_form_firmware as WFF  # v1.09
        from _web.web_i18n import current_language  # v1.09
        title = tr("Firmware installieren")  # v1.09
        folder = HP.resolve_firmware_dir(M02a.Get_FirmwareDir())                      # auch Firmware statt firmware (Linux)  # v1.11
        try:  # v1.18: wie CreateFolder Get_FirmwareDir() im Excel-Programm 3.5.0L3
            os.makedirs(folder, exist_ok=True)  # v1.18
        except OSError:                                                            # noqa: BLE001  # v1.18
            logger.debug("Firmware-Ordner nicht angelegt", exc_info=True)  # v1.18
        lang_id = HP.language_id(current_language())  # v1.19
        groups = HP.scan_firmware(folder, lang_id)  # v1.09
        #     P01.MsgBox(tr("Im Ordner {ordner} gibt es keine Firmware-Dateien (*.uf2). Die fertigen Firmware-Dateien gehören in diesen Ordner (Unterordner MobaLedLib/firmware des Sketchbook-Ordners).", ordner=folder),  # v1.09
        #                vbInformation, title)  # v1.09
        #     return  # v1.09
        import headless.headless_firmware_dl as HFD  # v1.19
        from _web import web_form_firmware_download as WFD  # v1.19
        download_texts = WFD.translated_texts(M09.Get_Language_Str)                  # im Worker-Thread uebersetzen (Sprachtabelle des Excel-Programms)  # v1.19
        fw_texts = {"download": M09.Get_Language_Str("Firmware herunterladen")}  # v1.21

        async def download():  # v1.19: Dialog Firmware Herunterladen (Liste von GitHub, Download, Entpacken)
            return await WFD.firmware_download_async(folder, download_texts, HFD.language_code(current_language()))  # v1.19

        def rescan():  # v1.19: den Ordner nach dem Herunterladen neu einlesen
            return HP.scan_firmware(folder, lang_id)  # v1.19
        path = wd.call_in_loop(WFF.firmware_async, groups, folder, download, rescan, fw_texts, default=None)  # v1.19
        if not path:  # v1.09
            return  # v1.09
        serial_port = None  # v1.47 (Issue 58): nicht der Anschluss des Blatts (dort haengt die Lichtmaschine), sondern ein eigener, immer erfragter Pico-Anschluss
        if not HP.find_boot_drives():  # v1.47: ein Pico im Bootmodus (Laufwerk RPI-RP2) braucht keinen Anschluss
            # Die Geraeteauswahl der Lichtmaschine mit anderen Regeln (v1.76): nur Pico-Geraete, auch unbekannte und andere MobaLedLib Geraete sind wählbar; das Blatt bleibt unveraendert
            import mlpyproggen.Prog_Generator as PG_  # v1.47
            import proggen.F00_mainbuttons as F00_  # v1.76
            ctrl_ = PG_.global_controller  # v1.47
            connected = ""  # v1.47
            try:  # v1.47
                if ctrl_.is_connection_open():  # v1.47
                    connected = str(getattr(ctrl_, "ARDUINO_current_portname", "") or "").strip()  # v1.47
            except Exception:                                  # noqa: BLE001  # v1.47
                connected = ""  # v1.47
            serial_port = F00_.Select_COM_Port_UserForm.SelectPicoDevice(M09.Get_Language_Str("Geräteauswahl", False, M09.xlWhole), _FW_PORT["port"],
                                                                     next((v.get("platform", "") for g_ in groups for v in g_["versions"] if v["file"] == os.path.basename(path)), ""))  # v1.76  # v1.77: Plattform der Firmware
            if not serial_port:  # v1.47
                return  # v1.47
            _FW_PORT["port"] = serial_port  # v1.47
            if connected and serial_port.upper() == connected.upper():  # v1.47: der gewaehlte Anschluss ist die verbundene Lichtmaschine: Verbindung vorher trennen
                try:  # v1.47
                    ctrl_.disconnect()  # v1.47
                except Exception:                              # noqa: BLE001  # v1.47
                    logger.debug("Trennen vor der Firmware nicht moeglich", exc_info=True)  # v1.47
        try:  # v1.09
            with wd.busy_window(tr("Die Firmware wird auf den Pico geschrieben. Bitte warten und den Pico nicht abziehen ..."), title):  # v1.114
                HP.flash_uf2(path, serial_port=serial_port, log=lambda text: logger.info("%s", text))  # v1.47  # v1.114
        except RuntimeError as ex:  # v1.09
            P01.MsgBox(tr(str(ex)), vbCritical, title)  # v1.09
            return  # v1.09
        P01.MsgBox(tr("Die Firmware {datei} wurde auf den Pico geschrieben. Der Pico startet jetzt neu.", datei=os.path.basename(path)), vbInformation, title)  # v1.09

    def _web_loop(self, first_page_only):
        while True:
            initial = self._web_prepare()
            spec = self._web_spec(first_page_only)
            res = wd.call_in_loop(_options_async, spec, initial, default=None)
            if res is None:
                break
            _kind, handler, vals = res
            self._web_switched_to_ide = False  # v1.07
            self._web_apply(vals, initial)
            if self._web_switched_to_ide:  # v1.07
                self._web_switched_to_ide = False  # v1.07
                self._web_ide_libs_question()  # v1.07
            self._web_hidden = False
            self._web_reshow = False
            if handler == "__Detect_Board_L":    # Knopf Erkennen (gibt es nur im Web)  # v1.25
                _TAB["keep"] = True  # v1.35: danach auf dem Reiter dieser Seite weitermachen
                try:  # v1.25
                    self._web_detect_board()  # v1.25
                except Exception as ex:                                # noqa: BLE001  # v1.25
                    logger.exception("Optionen: Board erkennen fehlgeschlagen")  # v1.25
                    P01.MsgBox("Aktion fehlgeschlagen: " + str(ex), vbCritical, "Optionen")  # v1.25
                continue  # v1.25
            if handler == "__Main_Type_Changed":                      # v1.80: Auswahl des Haupttyps im Reiter Lichtmaschine geaendert
                _TAB["keep"] = True  # v1.80: danach wieder auf diesem Reiter
                try:  # v1.80
                    self._web_change_main_type(vals.get("device"))  # v1.80
                except Exception as ex:                                # noqa: BLE001  # v1.80
                    logger.exception("Optionen: Wechsel des Haupttyps fehlgeschlagen")  # v1.80
                    P01.MsgBox("Aktion fehlgeschlagen: " + str(ex), vbCritical, "Optionen")  # v1.80
                continue  # v1.80
            if handler == "__Check_PIO_Button_Click":                 # gibt es nur im Web (kein Knopf des Originals)  # v1.04
                self._web_check_pio()  # v1.04
                continue  # v1.09
            if handler == "__Boot_Firmware_Button_Click":             # Firmware des Pico installieren (Version K des Excel-Programms)  # v1.09
                self._web_pico_firmware()  # v1.09
                continue  # v1.05
            if handler == "__Pio_Cache_Button_Click":                 # gibt es nur im Web (kein Knopf des Originals)  # v1.16
                self._web_pio_cache()  # v1.16
                continue  # v1.16
            if handler == "__Install_Git_Button_Click":               # gibt es nur im Web, nur unter Linux, nur wenn git fehlt  # v1.13
                self._web_install_git()  # v1.13
                continue  # v1.13
            if handler == "__Import_Button_Click":                    # v1.29: Anleitung statt Import aus der Excel-Datei
                self._web_import_info()  # v1.29
                continue  # v1.29
            if handler == "__Pico_Udev_Button_Click":                 # gibt es nur im Web, nur unter Linux  # v1.05
                self._web_pico_udev()  # v1.05
                continue  # v1.04
            if handler == "__Detect_LED_Port_Button_Click":  # v1.100: vor der Geraeteauswahl (Knopf Suchen) trennen, sonst ist der Anschluss belegt und der Bootloader wird nicht abgefragt
                self._web_disconnect()  # v1.100
            try:
                getattr(self, "_CUserForm_Options" + handler)()
            except Exception as ex:                                  # noqa: BLE001
                logger.exception("Optionen: Aktion %s fehlgeschlagen", handler)
                P01.MsgBox("Aktion fehlgeschlagen: " + str(ex), vbCritical, "Optionen")
                continue
            if handler == "__Close_Button_Click":
                break
            if self._web_reshow or not self._web_hidden:
                continue
            break
