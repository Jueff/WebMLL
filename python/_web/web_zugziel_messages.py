# Datei-Version: 1.00 (2026-12-20)
# Name: web_zugziel_messages.py | Version: 1.00 | Author: moosbewohner
# Path: _web/web_zugziel_messages.py | Last Update: 2026-12-20
# Licence: LGPL V2.1
# History: 1.00 2026-12-19 ZZA-Fehler verständlich in der gewählten Sprache anzeigen.
#   2026-12-20 Zeichenüberschreitung mit Zeile, Feld und erlaubter Länge erklären.
import json  # v1.00
import re  # v1.00
import socket  # v1.00
from _web.web_i18n import load_catalog, tr  # v1.00
from headless.headless_zugziel import TextLengthError  # v1.00


def error_text(error, *, context='file', wlan=False):  # v1.00
    """Betriebssystemtexte und zusammengesetzte Werte nicht als Übersetzungsschlüssel verwenden."""  # v1.00
    if isinstance(error, TextLengthError):  # v1.00
        return tr('Zeile {row}, {field}: höchstens {count} Zeichen erlaubt.', row=error.row, field=tr(error.field), count=error.maximum)  # v1.00
    if isinstance(error, socket.gaierror):  # v1.00
        return tr('Der Hostname konnte nicht aufgelöst werden. Bitte Hostnamen und WLAN-Verbindung prüfen oder die IP-Adresse des ESP32 eingeben.')  # v1.00
    if isinstance(error, ConnectionRefusedError):  # v1.00
        return tr('Der ESP32 lehnt die Verbindung ab. Bitte Zieladresse und ZZA-Firmware prüfen. Der Gerätekanal benötigt TCP-Port 2323.')  # v1.00
    if isinstance(error, TimeoutError):  # v1.00
        return tr('Der ESP32 antwortet nicht rechtzeitig. Bitte Stromversorgung, Zieladresse und Netzwerkverbindung prüfen.')  # v1.00
    if isinstance(error, ConnectionError):  # v1.00
        return tr('Die Verbindung zum ESP32 wurde unterbrochen. Bitte Gerät und Verbindung prüfen und erneut versuchen.')  # v1.00
    if isinstance(error, PermissionError):  # v1.00
        return tr('Der Zugriff wurde verweigert. Bitte prüfen, ob der Anschluss oder die Datei von einem anderen Programm verwendet wird.')  # v1.00
    if isinstance(error, FileNotFoundError):  # v1.00
        return tr('Die benötigte Datei oder das Programm wurde nicht gefunden. Bitte Pfad und Installation prüfen.')  # v1.00
    if isinstance(error, OSError):  # v1.00
        if context == 'device':  # v1.00
            return tr('Der ESP32 ist über WLAN nicht erreichbar. Bitte Zieladresse, Stromversorgung, Netzwerk und Firewall prüfen.') if wlan else tr('Die USB-Verbindung konnte nicht verwendet werden. Bitte Anschluss, Kabel und andere Programme prüfen.')  # v1.00
        return tr('Die Datei konnte nicht gelesen oder gespeichert werden. Bitte Pfad, Zugriffsrechte und freien Speicher prüfen.')  # v1.00
    if isinstance(error, (json.JSONDecodeError, UnicodeError)):  # v1.00
        return tr('Die Bahnhof-Datei ist keine gültige UTF-8-JSON-Datei. Bitte eine passende Bahnhof-Datei laden.')  # v1.00
    message = str(error)  # v1.00
    if message == 'Die Anzeige antwortet nicht.':  # v1.00
        return tr('Am gewählten Kanal antwortet kein Display. Bitte Display, Verkabelung, Stromversorgung und Kanalauswahl prüfen.')  # v1.00
    if message.startswith('JSON:'):  # v1.00
        return tr('Die Bahnhof-Datei hat ein ungültiges Format oder überschreitet die zulässige Größe. Bitte eine passende Bahnhof-Datei laden.')  # v1.00
    match = re.fullmatch(r'GPIO (\d+): belegt oder kein geeigneter SDA-Ausgang', message)  # v1.00
    if match:return tr('GPIO {pin} ist belegt oder kein geeigneter SDA-Ausgang.', pin=match[1])  # v1.00
    match = re.fullmatch(r'Kanal / GPIO (\d+): doppelt', message)  # v1.00
    if match:return tr('Kanal / GPIO {pin} ist bereits zugeordnet. Bitte einen freien Anschluss wählen.', pin=match[1])  # v1.00
    match = re.fullmatch(r'Text: maximal (\d+) Zeichen \(.*\)', message, re.DOTALL)  # v1.00
    if match:return tr('Der Text ist zu lang. Erlaubt sind höchstens {count} Zeichen.', count=match[1])  # v1.00
    match = re.fullmatch(r'(.+): (\d+)–(\d+)', message)  # v1.00
    if match:return tr('Ungültiger Wert für {field}. Bitte eine Zahl von {minimum} bis {maximum} eingeben.', field=tr(match[1]), minimum=match[2], maximum=match[3])  # v1.00
    if message in load_catalog():return tr(message)  # v1.00
    return tr('Der Vorgang konnte nicht abgeschlossen werden. Bitte Eingaben, Gerät und Verbindung prüfen.')  # v1.00
