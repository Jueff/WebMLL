# Datei-Version: 1.03 (2026-12-29) - M43_ESP32_OTA.py
# ----------------------------------------------------------------------------------------------
# Name:           M43_ESP32_OTA.py
# Path:           proggen/M43_ESP32_OTA.py
# Version:        1.03
# Last Update:    2026-12-29
# Author:         Harold Linke
# Licence:        LGPL V2.1
# History of Change:
#   1.03  2026-12-29  Issue 490: Der Bootloader geht mit an flash_usb. Zeilen mit '# v1.03'
#   1.02  2026-12-28  Issue 288: Rückfrage, wenn über WLAN eine andere LichtMaschine antwortet als beim letzten Hochladen. Zeilen mit '# v1.02'
#   1.01  2026-12-28  Issue 65, Schritt 4: Fehler kommen auch als Meldung, mit den gemeinsamen Funktionen aus M08. Zeilen mit '# v1.01'
#   1.00  2026-12-28  Neu (6.98, Issue 65, Schritt 3): Compile_and_Upload_ESP32_Setup aus M08_ARDUINO.py und die minimale Firmware aus _web/main/upload.py, gemeinsam gebaut. Das Zielgerät
#                     wird vor dem Kompilieren geprüft; stellt sich ein ESP32-S3 heraus, übernimmt der normale Weg in M08.
# ----------------------------------------------------------------------------------------------
"""ESP32 mit WLAN und OTA: Setup übertragen (USB oder WLAN) und minimale Firmware (USB).

Ablauf: Anschluss, Kopfdatei, schnelles Update, Ziel prüfen, kompilieren, übertragen, Konfiguration. Bauen und Flashen stehen in headless/headless_esp32_ota.py.
Der ESP32-S3 geht immer über M08.Compile_and_Upload_Prog_to_Arduino."""
import contextlib
import hashlib
import json
import logging
import os
import subprocess

import ExcelAPI.XLA_Application as P01
import proggen.M02_Public as M02
import proggen.M02a_Public as M02a
import proggen.M06_Write_Header as M06
import proggen.M07_COM_Port as M07
import proggen.M08_ARDUINO as M08
import proggen.M25_Columns as M25
import proggen.M28_Diverse as M28
import proggen.M42_Dyn_Config as M42
from headless import headless_esp32_ota
from headless import headless_process  # v1.01
from headless import headless_usb_detect
from headless.headless_firmware_identity import device_id_wlan, ensure_target, wlan_state  # v1.01  # v1.02
from vb2py.vbconstants import vbCritical, vbDefaultButton2, vbQuestion, vbYes, vbYesNo  # v1.01  # v1.02

logger = logging.getLogger("webmobaledlib")  # v1.01


def _tr(text, **values):
    from _web.web_i18n import tr
    return tr(text, **values)


@contextlib.contextmanager
def _errors_shown(log, watch):  # v1.01 (vorher _errors_to_log)
    """Fehler des Vorgangs im Fenster „Kompilieren und Hochladen“ und in einer Meldung zeigen. Nach „Vorgang abbrechen“ kommt keine Meldung."""
    try:
        yield
    except ValueError as error:
        text = _tr(str(error))
        log.add_text_to_textwindow(text, highlight="Error")
        if watch.broken:                                   # Linkerfehler im ESP32-Paket von PlatformIO
            log.add_text_to_textwindow(M08.Broken_ESP32_Framework_Hint(), highlight="Error")
        if isinstance(error, headless_process.Cancelled):  # v1.01
            return
        if isinstance(error, headless_esp32_ota.BuildFailed):  # v1.01
            M08.Show_Build_Failed(watch.lines())
        elif isinstance(error, headless_esp32_ota.FlashFailed):  # v1.01
            M08.Show_Upload_Failed(watch.lines())
        else:
            _message(text)  # v1.01
    except (OSError, subprocess.TimeoutExpired) as error:
        logger.warning("ESP32: Build oder Upload abgebrochen: %s", error)  # v1.01
        text = _tr("Build oder Upload konnte nicht abgeschlossen werden.")
        log.add_text_to_textwindow(text, highlight="Error")
        _message(text)  # v1.01


def _check_wlan(host, password):  # v1.01
    """Vor dem schnellen Update und dem Kompilieren: ohne Antwort oder mit falschem Passwort braucht nichts gebaut zu werden. Eine IP-Adresse gilt fuer resolve_host immer als gefunden."""
    state = wlan_state(host, password)
    if state == 'unreachable':
        raise ValueError(_tr("Die LichtMaschine ist unter {host} nicht erreichbar. Es wurde nichts übertragen. Ist sie eingeschaltet und im WLAN? Die Adresse steht in den Hardware Optionen, Reiter WLAN (OTA).", host=host))
    if state == 'password':
        raise ValueError(_tr("Die LichtMaschine lehnt das OTA-Passwort ab. Es wurde nichts übertragen. Bitte das Passwort eingeben, mit dem die Firmware zuletzt übertragen wurde."))


def _check_device(host, password, sheet):  # v1.02
    """Antwortet ueber WLAN eine andere LichtMaschine als beim letzten Hochladen dieses Blatts, entscheidet der Anwender. Rueckgabe: Kennung des Geraets ('' bei aelterer Firmware)."""
    device = device_id_wlan(headless_esp32_ota.resolve_host(host), password)
    known = headless_esp32_ota.known_device(sheet)
    if device and known and device != known:
        question = "\n\n".join((
            _tr("Unter der Adresse {host} antwortet eine andere LichtMaschine als beim letzten Hochladen dieses Blatts.", host=host),
            _tr("Bisher: {known}", known=known) + "\n" + _tr("Jetzt: {device}", device=device),
            _tr("Trotzdem auf diese LichtMaschine hochladen?")))
        if P01.MsgBox(question, vbYesNo + vbQuestion + vbDefaultButton2, _tr("Andere LichtMaschine")) != vbYes:
            raise headless_process.Cancelled("Nicht hochgeladen: Unter dieser Adresse antwortet eine andere LichtMaschine.")
    return device


def _message(text):  # v1.01
    P01.MsgBox(text, vbCritical, _tr("ESP32-Setup übertragen"))


def _disconnect(ctrl):
    if ctrl.is_connection_open():
        ctrl.disconnect()


def _existing_port(port):
    """Der Anschluss im Blatt muss am Rechner existieren"""
    found = M07.Ensure_Existing_USB_Port(M25.COMPort_COL)
    if not found:
        raise ValueError(_tr("Der USB-Anschluss {port} ist nicht vorhanden. Bitte „Board und USB Port erkennen“ ausführen.").replace("{port}", port))
    return found


def _build_option():
    return P01.Cells(M02.SH_VARS_ROW, M25.BUILDOP_COL).Value


def _other_board():
    """True, wenn das Blatt inzwischen kein klassischer ESP32 mehr ist (Geräteauswahl oder Chip am Anschluss)"""
    return M02a.Get_BoardTyp() != M02.HT_ESP32 or M02.Is_ESP32S3(_build_option())


def _build(log, watch, sketch, board, password, *, hostname, ota, network):
    """Firmware mit WLAN kompilieren. Rückgabe: Programm, Partitionstabelle, Bootloader und pio (None beim Arduino Builder)"""
    log.add_text_to_textwindow(_tr("ESP32-Firmware wird kompiliert …"))
    options = {"hostname": hostname, "ota": ota, "network": network}
    if M28.Is_PlatformIO():
        pio = M08.Find_PIO()
        if not M08.Ensure_Git('esp32'):
            raise ValueError(_tr("git fehlt. Bitte git installieren und den Vorgang wiederholen."))
        log.add_text_to_textwindow(_tr("Build-Umgebung: PlatformIO"))
        image, partitions, bootloader = headless_esp32_ota.build_platformio_project(
            sketch, pio, password, watch, lambda path: M08.Write_PIO_Project("esp32", path), **options)
        return image, partitions, bootloader, pio  # v1.03
    log.add_text_to_textwindow(_tr("Build-Umgebung: Arduino Builder"))
    image, partitions, bootloader = headless_esp32_ota.build_project(
        sketch, M08.Find_ArduinoExe(), M02a.Get_Sketchbook_Path(), board, password, watch, **options)  # v1.01
    return image, partitions, bootloader, None  # v1.03


def Compile_and_Upload_ESP32_Setup(ctrl, board, port, *, host, upload_password, password, hostname, ota, firewall_hint, network_settings=None):
    """Setup des Blatts mit WLAN kompilieren und über USB (host leer) oder WLAN übertragen. Ergebnis in M08.Last_Upload."""
    M08.Last_Upload.update(ok=False, host='')
    log = ctrl.weblog
    log.set_title(_tr("ESP32-Setup über WLAN übertragen") if host else _tr("ESP32-Setup über USB übertragen"))
    log.delete_text_from_textwindow()
    log.show()
    watch = M08.Build_Watch(log.add_text_to_textwindow)
    board_before = M02a.Get_BoardTyp()
    option_before = _build_option()
    start = P01.Time()  # v1.01
    sheet = headless_esp32_ota.active_sheet()  # v1.02: der Anwender kann waehrend des Kompilierens das Blatt wechseln
    device = ''  # v1.02
    with _errors_shown(log, watch):  # v1.01
        if host:  # v1.01
            _disconnect(ctrl)                              # der Gerätekanal nimmt nur eine Verbindung an
            _check_wlan(host, upload_password)
        if not host:                                       # Issue 50: Anschluss vor dem langen Build prüfen; leer: aktive Verbindung übernehmen oder Geräteauswahl
            if not M07.Check_USB_Port_with_Dialog(M25.COMPort_COL):
                log.close_later(0)                         # Abbrechen in der Geräteauswahl
                return
            if _other_board():                             # anderes Gerät gewählt
                M08.Restart_With_New_Board(board_before)
                return
            raw = str(P01.Cells(M02.SH_VARS_ROW, M25.COMPort_COL)).strip().lstrip("*").strip()
            port = _existing_port(("COM" + raw) if (raw.isdigit() and os.name == "nt") else raw)
            if M08.Device_Type_Of_Port(port) and not M08.Check_Device_Type_For_Sheet():  # Meldung kommt von M08; ein unbekannter Wandler sperrt nicht
                return
        network = headless_esp32_ota.network_of(network_settings) if network_settings else None  # feste IP-Adresse (None = DHCP)
        firmware_key = hashlib.sha256(json.dumps([hostname, password, bool(ota)] + ([network] if network else []), ensure_ascii=True, sort_keys=True).encode("utf-8")).hexdigest()
        if not M06.Create_HeaderFile(HeaderOnly=True, DynamicConfig=True, DynFirmwareKey=firmware_key):
            raise ValueError(_tr("Die Projektkonfiguration konnte nicht erzeugt werden."))
        if _other_board():                                 # M06 hat das Blatt auf den ESP32-S3 am USB-Anschluss umgestellt; die Kopfdatei hat jetzt dessen Pins
            if host:
                P01.CellDict[M02.SH_VARS_ROW, M25.BUILDOP_COL] = option_before
                raise ValueError(_tr("Am USB-Anschluss des Blatts steckt ein ESP32-S3. Über WLAN kann nur ein ESP32 ohne S3 übertragen werden. Bitte den ESP32-S3 abziehen oder im Blatt einen anderen Anschluss wählen."))
            M08.Restart_With_New_Board(board_before)
            return
        if host:  # v1.02
            device = _check_device(host, upload_password, sheet)
        if M42.Active() and getattr(ctrl, "execute_upload", True):
            fast = M08.Run_Fast_Update(host or port, host=host, password=upload_password)  # v1.01
            if fast == 'done':  # v1.01
                M08.Show_Upload_Done(start, ConfigOnly=True)  # v1.01
                M08.Last_Upload.update(ok=True, host=host or '')
                headless_esp32_ota.remember_device(device, sheet)  # v1.02
            if fast != 'build':  # v1.01
                return
        _disconnect(ctrl)
        if host:                                           # Ziel vor dem Build prüfen; upload und flash_usb prüfen vor dem Schreiben noch einmal
            ensure_target(headless_esp32_ota.resolve_host(host), 'LICHTMASCHINE', wlan=True, password=upload_password)
        else:
            ensure_target(port, 'LICHTMASCHINE')
        sketch = os.path.join(M08.GetWorkbookPath(), M02.Ino_Dir_LED)
        image, partitions, bootloader, pio = _build(log, watch, sketch, board, password, hostname=hostname, ota=ota, network=network)
        _disconnect(ctrl)                                  # falls während des Builds wieder verbunden wurde
        if not host:
            log.add_text_to_textwindow(_tr("Firmware wird per USB übertragen …"))
            headless_esp32_ota.flash_usb(port, image, partitions, watch, pio=pio, bootloader=bootloader)  # v1.01  # v1.03
            log.add_text_to_textwindow(_tr("USB-Upload erfolgreich."), highlight="OK")
            headless_esp32_ota.remember_device(headless_esp32_ota.device_in_output(watch.lines()), sheet)  # v1.02
            ok = not M42.Active() or M08.Send_Config_After_Flash(port)  # v1.01
        else:  # v1.01
            _check_wlan(host, upload_password)             # während des Builds ausgeschaltet: espota wartet sonst 100 s ohne eine Zeile im Fenster
            ok = _upload_wlan(log, watch, host, upload_password, image, pio, firewall_hint)
            if ok:  # v1.02
                headless_esp32_ota.remember_device(device, sheet)
            ok = ok and (not M42.Active() or M08.Send_Config_After_Flash(host, host=host, password=password))  # v1.01
        M08.Last_Upload.update(ok=ok, host=host if ok else '')
        if ok:  # v1.01
            M08.Show_Upload_Done(start)


def _upload_wlan(log, watch, host, password, image, pio, firewall_hint):
    """Firmware mit espota übertragen, Ergebnis ins Fenster. Alle Zeilen mit Zeilenende, sonst erreicht die letzte die Logdatei nicht."""
    log.add_text_to_textwindow(_tr("Firmware wird per WLAN übertragen …"), "\n")
    result, output = headless_esp32_ota.upload(host, password, "LEDs_AutoProg.ino.bin", image, pio=pio, report=watch)  # v1.01
    log.add_text_to_textwindow("\n")
    hint = _tr(firewall_hint, port=headless_esp32_ota.HOST_PORT) if result and headless_esp32_ota.NO_RESPONSE in output else ""  # v1.01
    if hint:  # v1.01
        log.add_text_to_textwindow(hint, "\n", highlight="Error")
    if result:
        log.add_text_to_textwindow(_tr("OTA-Upload fehlgeschlagen."), "\n", highlight="Error")
        M08.Show_Upload_Failed(watch.lines(), Wlan=True, Hint=hint)  # v1.01
    else:
        log.add_text_to_textwindow(_tr("OTA-Upload erfolgreich."), "\n", highlight="OK")
    return result == 0


@contextlib.contextmanager
def _minimal_header(sketch, version):
    """LEDs_AutoProg.h nur für diesen Build durch die minimale Konfiguration ersetzen"""
    header = os.path.join(sketch, "LEDs_AutoProg.h")
    saved = None
    if os.path.isfile(header):
        with open(header, "rb") as handle:
            saved = handle.read()
    try:
        with open(header, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(headless_esp32_ota.minimal_header(version))
        yield
    finally:
        with contextlib.suppress(OSError):
            if saved is not None:
                with open(header, "wb") as handle:
                    handle.write(saved)
            elif os.path.isfile(header):
                os.remove(header)


def Upload_Minimal_Firmware(ctrl, board, port, settings, version):
    """Reiter OTA: minimale Firmware (DCC, Heartbeat-LED, WLAN und OTA) über USB auf den ESP32 laden. True, wenn sie übertragen wurde."""
    log = ctrl.weblog
    log.set_title(_tr("Minimale ESP32-Firmware über USB übertragen"))
    log.delete_text_from_textwindow()
    log.show()
    sheet = headless_esp32_ota.active_sheet()  # v1.02
    watch = M08.Build_Watch(log.add_text_to_textwindow)
    with _errors_shown(log, watch):  # v1.01
        port = _existing_port(port)
        if headless_usb_detect.chip_for_device(port) in ('ESP32S3', 'ESP32S3_USB'):
            raise ValueError(_tr("Am Anschluss {port} steckt ein ESP32-S3. Die minimale Firmware gibt es nur für den ESP32 ohne S3.", port=port))
        network = headless_esp32_ota.validate_network(settings)  # feste IP-Adresse (None = DHCP)
        _disconnect(ctrl)
        ensure_target(port, 'LICHTMASCHINE')               # vor dem Build; flash_usb prüft noch einmal
        sketch = os.path.join(M08.GetWorkbookPath(), M02.Ino_Dir_LED)
        with _minimal_header(sketch, version):
            image, partitions, bootloader, pio = _build(log, watch, sketch, board, settings["password"], hostname=settings["hostname"], ota=True, network=network)
        _disconnect(ctrl)
        log.add_text_to_textwindow(_tr("Firmware wird per USB übertragen …"))
        headless_esp32_ota.flash_usb(port, image, partitions, watch, pio=pio, bootloader=bootloader)  # v1.01  # v1.03
        headless_esp32_ota.remember_device(headless_esp32_ota.device_in_output(watch.lines()), sheet)  # v1.02
        log.add_text_to_textwindow(_tr("Minimale Firmware übertragen. Als Nächstes im Reiter OTA „WLAN über USB einrichten“."), highlight="OK")
        return True
    return False
