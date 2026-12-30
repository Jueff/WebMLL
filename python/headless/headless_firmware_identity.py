# Datei-Version: 1.05 (2026-12-29)
# Name: headless_firmware_identity.py
# Path: headless/headless_firmware_identity.py
# Version: 1.05
# Last Update: 2026-12-29
# Author: moosbewohner, Jürgen Winkler
# Licence: LGPL V2.1
# History of Change:
#   1.05 2026-12-29 Die Abfrage des Gerätetyps meldet ihre Schritte (report in query_board und foreign_device), M08 zeigt sie im Log-Fenster. Zeilen mit '# v1.05'
#   1.04 2026-12-29 Issue 501: Gerätetyp auch bei Nano und Pico vor dem Hochladen abfragen (query_board, foreign_device). Zeilen mit '# v1.04'
#   1.03 2026-12-28 Kennung (MAC-Adresse) der LichtMaschine über WLAN: info_wlan, device_id_wlan (Issue 288). Zeilen mit '# v1.03'
#   1.02 2026-12-28 wlan_state: ist der ESP32 über WLAN erreichbar und stimmt das Passwort (Issue 65, Schritt 4). Zeilen mit '# v1.02'
#   1.01 2026-12-27 Ein in der Geraeteauswahl bestaetigter anderer Typ wird nicht mehr gesperrt (Is_Foreign_Confirmed), aber nur fuer das Geraet, fuer das bestaetigt wurde, und nur bis zum Hochladen. Zeilen mit '# v1.01'
#   1.00 2026-12-17 Gerätetyp vor Firmware-Übertragung über bestehende Studio-Protokolle prüfen.
"""Typprüfung ohne eigene serielle Transportlogik; alte Firmware bleibt aktualisierbar."""  # v1.00


def query_usb(port):  # v1.00
    from proggen import M07_COM_Port_New as protocol  # v1.00
    config, info = protocol.Query_Info(str(port), 'esp32', Timeout=0.6)  # v1.00
    if info and info.get('type'):  # v1.00
        return str(info['type']).strip().upper()  # v1.00
    return 'LICHTMASCHINE' if config is not None else ''  # v1.00


# def query_board(port, board):  # v1.05 (entfallen)
def query_board(port, board, report=None):  # v1.04  # v1.05: report(text, **werte) zeigt die Schritte
    """type des Geräts an einem Nano- oder Pico-Anschluss (board 'nano' oder 'pico') wie in der Geräteauswahl, '' ohne Antwort. Der Nano wird mit '#?' gefragt, ohne Reset.
    Nach dem Anstecken startet er beim ersten Öffnen trotzdem neu und verpasst die Abfrage: ohne Antwort deshalb ein zweites Mal fragen."""
    from proggen import M07_COM_Port_New as protocol
    port = str(port)
    if board == 'nano':
        # for _attempt in range(2):  # v1.05 (entfallen)
        for attempt in range(2):  # v1.05
            if attempt and report is not None:  # v1.05
                report('Keine Antwort, das Gerät wird noch einmal gefragt ...')
            nano, info = protocol.Query_Nano_Device(port, first=True)
            if nano is not None:
                return 'LICHTMASCHINE'
            if info is None and protocol._Main_Connection(port)[0] is not None:  # aktive Verbindung (Serial Monitor): dort kennt Query_Nano_Device nur die LichtMaschine
                info = protocol.Query_Info(port, 'nano', with_cfg=False)[1]
            if info is not None:
                break
    else:
        info = protocol.Query_Info(port, board, with_cfg=False, first=True)[1]
    return str((info or {}).get('type') or '').strip().upper()


# def foreign_device(port, board, expected='LICHTMASCHINE'):  # v1.05 (entfallen)
def foreign_device(port, board, expected='LICHTMASCHINE', report=None):  # v1.04  # v1.05: report
    """type des anderen Geräts, das vor dem Überschreiben eine Rückfrage braucht. '' bei expected, ohne Antwort und wenn der Anwender das Gerät in der Geräteauswahl bestätigt hat."""
    if report is not None:  # v1.05
        report('Das Gerät an {port} wird nach seinem Typ gefragt ...', port=port)
    # actual = query_board(port, board)  # v1.05 (entfallen)
    actual = query_board(port, board, report)  # v1.05
    if report is not None:  # v1.05
        if actual:
            report('Das Gerät meldet sich als {type}.', type=actual)
        else:
            report('Das Gerät meldet keinen Typ (unbekannt, noch nicht programmiert oder ältere Firmware).')
    if actual == expected:  # wie in ensure_target: eine alte Bestätigung gilt nicht mehr
        from proggen import M07_COM_Port_New as protocol
        protocol.Foreign_Upload_Done(str(port))
    return '' if actual in ('', expected) or _confirmed(port, expected) else actual


def info_wlan(host, password):  # v1.03 (vorher query_wlan)
    """Antwort auf ~MLLINFO ueber den Geraetekanal als Dict, {} ohne Antwort"""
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
                return info  # v1.03
        return {}  # v1.03
    except (OSError, DynConfigError):  # v1.00
        return {}  # v1.03: Alte OTA-Firmware hat noch keinen Gerätekanal.
    finally:  # v1.00
        if link is not None:  # v1.00
            link.close()  # v1.00


def query_wlan(host, password):  # v1.00  # v1.03
    return str(info_wlan(host, password).get('type') or '').strip().upper()


def device_id_wlan(host, password):  # v1.03
    """Kennung (MAC-Adresse) der LichtMaschine, '' bei aelterer Firmware oder ohne Antwort"""
    return str(info_wlan(host, password).get('id') or '').strip().upper()


SESSION_PAUSE = 1.0  # v1.02: Sekunden, bis der ESP32 die vorige Verbindung freigegeben hat (wie in M42._wlan_attempts)


def wlan_state(host, password):  # v1.02
    """Vor dem Hochladen und Verbinden: 'ok', 'password' (der ESP32 hat ein anderes OTA-Passwort) oder 'unreachable'.
    Aeltere Firmware ohne Geraetekanal lehnt die Verbindung ab, der ESP32 ist dann erreichbar ('ok'). Ebenso 'ok', wenn der Kanal gerade besetzt ist."""
    from headless.headless_dyn_config import DynConfigError, LoginError, TcpLink
    from headless.headless_esp32_ota import resolve_host
    import logging
    import time
    for attempt in range(1, 4):  # kurz nach dem Trennen scheitert die erste Anmeldung auch mit richtigem Passwort: wie in M42 dreimal versuchen
        time.sleep(SESSION_PAUSE)
        start = time.monotonic()
        try:
            TcpLink(resolve_host(host), password, timeout=5).close()
            time.sleep(SESSION_PAUSE)                      # fuer die naechste Verbindung
            return 'ok'
        except LoginError as error:
            seconds = time.monotonic() - start
            logging.getLogger('webmobaledlib').info('ESP32 %s: Anmeldung %d von 3 fehlgeschlagen nach %.1f s (%s)', host, attempt, seconds, error)
        except (ConnectionError, DynConfigError):
            return 'ok'
        except (OSError, ValueError):
            return 'unreachable'
    # Ein falsches Passwort lehnt der ESP32 sofort ab. Laeuft nur seine Frist von 5 s ab, sagt das nichts ueber das Passwort: dann entscheidet das Hochladen.
    return 'password' if seconds < 3 else 'ok'


def _confirmed(target, expected):  # v1.01
    from proggen import M07_COM_Port_New as protocol  # v1.01
    return protocol.Is_Foreign_Confirmed(str(target), expected, before_upload=True)  # v1.01


def ensure_target(target, expected, *, wlan=False, password='', report=None):  # v1.00
    actual = query_wlan(target, password) if wlan else query_usb(target)  # v1.00
    if actual and actual != expected and _confirmed(target, expected):  # v1.01: der Anwender hat dieses Geraet in der Geraeteauswahl als Ziel bestaetigt
        if report is not None:  # v1.01
            from _web.web_i18n import tr  # v1.01
            report(tr('Gerätekennung bestätigt: {type}', type=actual))  # v1.01
        return actual  # v1.01
    if actual and actual == expected:  # v1.01: das Geraet ist schon das gesuchte: eine alte Bestaetigung gilt nicht mehr
        from proggen import M07_COM_Port_New as protocol  # v1.01
        protocol.Foreign_Upload_Done(str(target))  # v1.01
    if actual and actual != expected:  # v1.00
        if expected == 'ZUGZIELANZEIGER':  # v1.00
            raise ValueError('Übertragung gesperrt: Das Zielgerät ist kein Zugzielanzeiger. Bitte das richtige Gerät auswählen.')  # v1.00
        raise ValueError('Übertragung gesperrt: Das Zielgerät ist keine LichtMaschine. Bitte das richtige Gerät auswählen.')  # v1.00
    if report is not None:  # v1.00
        from _web.web_i18n import tr  # v1.00
        report(tr('Gerätekennung bestätigt: {type}', type=actual) if actual else tr('Keine Gerätekennung verfügbar. Erstinstallation oder ältere Firmware; der Gerätetyp kann nicht geprüft werden.'))  # v1.00
    return actual  # v1.00
