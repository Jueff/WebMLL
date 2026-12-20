# Datei-Version: 1.01 (2026-12-20)
# Name: headless_firmware_identity.py
# Path: headless/headless_firmware_identity.py
# Version: 1.01
# Last Update: 2026-12-20
# Author: moosbewohner, Jürgen Winkler
# Licence: LGPL V2.1
# History of Change:
#   1.00 2026-12-17 Gerätetyp vor Firmware-Übertragung über bestehende Studio-Protokolle prüfen.
#   1.01 2026-12-20 query_usb_info (Typ, Version, Plattform) für die Geräteauswahl; confirm_foreign: ein vom Anwender bestätigtes anderes Gerät wird beim Übertragen nicht mehr gesperrt; die Meldung 'Gerätekennung bestätigt: …' im Fenster entfällt. Zeilen mit '# v1.01'
"""Typprüfung ohne eigene serielle Transportlogik; alte Firmware bleibt aktualisierbar."""  # v1.00


_CONFIRMED = set()  # v1.01: (Anschluss, erwartet, gefunden), vom Anwender in der Geräteauswahl bestätigt


def _key(target, expected, actual):  # v1.01
    return (str(target).strip().casefold(), str(expected).upper(), str(actual).upper())  # v1.01


def confirm_foreign(target, expected, actual):  # v1.01
    """Der Anwender hat in der Geräteauswahl bestätigt, dass dieses andere Gerät verwendet wird (Abfrage 'Anderes MobaLedLib Gerät verwenden?').
    Die Bestätigung gilt für diesen Anschluss mit genau dieser Firmware; eine andere Firmware wird wieder gesperrt."""  # v1.01
    if actual:  # v1.01
        _CONFIRMED.add(_key(target, expected, actual))  # v1.01


def is_confirmed_foreign(target, expected, actual):  # v1.01
    return _key(target, expected, actual) in _CONFIRMED  # v1.01


def has_confirmed_foreign(target, expected):  # v1.01
    """Hat der Anwender für diesen Anschluss ein anderes Gerät (beliebige Firmware) bestätigt? Die Typprüfung des Blatts fragt dann nicht noch einmal."""  # v1.01
    key = str(target).strip().casefold()  # v1.01
    return any(k[0] == key and k[1] == str(expected).upper() for k in _CONFIRMED)  # v1.01


def query_usb_info(port):  # v1.01
    """Typ (Großbuchstaben, 'LICHTMASCHINE' bei alter Konfigurationsantwort, sonst ''), Version und Plattform des Geräts am Anschluss. Öffnet den Anschluss."""  # v1.01
    from proggen import M07_COM_Port_New as protocol  # v1.01
    config, info = protocol.Query_Info(str(port), 'esp32', Timeout=0.6)  # v1.01
    info = info or {}  # v1.01
    if info.get('type'):  # v1.01
        kind = str(info['type']).strip().upper()  # v1.01
    else:  # v1.01
        kind = 'LICHTMASCHINE' if config is not None else ''  # v1.01
    return {'type': kind, 'ver': str(info.get('ver') or ''), 'platform': str(info.get('platform') or '')}  # v1.01


def query_usb(port):  # v1.00
    return query_usb_info(port)['type']  # v1.01 (vorher: Query_Info hier)


def query_wlan(host, password):  # v1.00
    from headless.headless_dyn_config import TcpLink, DynConfigError  # v1.00
    from proggen.M07_COM_Port_New import _Kv  # v1.00
    link = None  # v1.00
    try:  # v1.00
        link = TcpLink(host, password, timeout=1.5)  # v1.00
        link.ser.write(b'~MLLINFO\n')  # v1.00
        # Der bestehende Gerätekanal ist nach dem HMAC-Handshake authentifiziert.  # v1.00
        import time  # v1.00
        end = time.monotonic() + 1.5  # v1.00
        while time.monotonic() < end:  # v1.00
            line = link.ser.read_until(timeout=min(0.3, max(0.01, end-time.monotonic())))  # v1.00
            info = _Kv(line.decode('utf-8', errors='replace'), '~MLLINFO ')  # v1.00
            if info and info.get('type'):  # v1.00
                return str(info['type']).strip().upper()  # v1.00
        return ''  # v1.00
    except (OSError, DynConfigError):  # v1.00
        return ''  # v1.00: Alte OTA-Firmware hat noch keinen Gerätekanal.
    finally:  # v1.00
        if link is not None:  # v1.00
            link.close()  # v1.00


def ensure_target(target, expected, *, wlan=False, password='', report=None):  # v1.00
    actual = query_wlan(target, password) if wlan else query_usb(target)  # v1.00
    if actual and actual != expected and not is_confirmed_foreign(target, expected, actual):  # v1.00  # v1.01: bestätigtes anderes Gerät nicht sperren
        if expected == 'ZUGZIELANZEIGER':  # v1.00
            raise ValueError('Übertragung gesperrt: Das Zielgerät ist kein Zugzielanzeiger. Bitte das richtige Gerät auswählen.')  # v1.00
        raise ValueError('Übertragung gesperrt: Das Zielgerät ist keine LichtMaschine. Bitte das richtige Gerät auswählen.')  # v1.00
    if report is not None and not actual:  # v1.00  # v1.01: 'Gerätekennung bestätigt: ...' wird nicht mehr gemeldet, nur der fehlende Typ
        from _web.web_i18n import tr  # v1.00
        report(tr('Keine Gerätekennung verfügbar. Erstinstallation oder ältere Firmware; der Gerätetyp kann nicht geprüft werden.'))  # v1.00
    return actual  # v1.00
