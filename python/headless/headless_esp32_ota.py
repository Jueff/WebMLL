# Datei-Version: 1.37 (2026-12-30) - headless_esp32_ota.py
# ----------------------------------------------------------------------------------------------
# Name:           headless_esp32_ota.py
# Path:           headless/headless_esp32_ota.py
# Version:        1.37
# Last Update:    2026-12-30
# Author:         Harold Linke (Beitrag des Fork-Entwicklers, uebernommen in 3.37), Jürgen Winkler, moosbewohner
# Licence:        LGPL V2.1
# History of Change:
#   1.37  2026-12-30  Issue 498: nach einem gescheiterten Download zweiter Versuch mit den Zertifikaten von Windows. Zeilen mit '# v1.37'
#   1.36  2026-12-30  Issue 512: Eine veraltete Kopie der Bibliothek im Build-Ordner der WLAN-Firmware wird erneuert. Zeilen mit '# v1.36'
#   1.35  2026-12-30  build_platformio_project: Die Kopfdatei hat jetzt einen festen Zeitstempel (headless_dyn_config.apply_start_stamp, M06), der Vergleich ohne Datum entfällt
#   1.34  2026-12-29  Issue 490: Passt die Partitionstabelle auf dem ESP32 nicht zum Projekt, überträgt flash_usb auch Bootloader und Partitionstabelle, statt abzubrechen. Issue 479: wifi_usb liest das gespeicherte WLAN (current_wifi). Zeilen mit '# v1.34'
#   1.33  2026-12-28  Issue 65, Schritt 6: Wahl USB oder WLAN je Blatt (transport, transport_of). Zeilen mit '# v1.33'
#   1.32  2026-12-28  Issue 288: eindeutiger Name für neue Blätter (new_hostname, name_new_sheet), das Blatt merkt sich die Kennung der LichtMaschine (known_device, remember_device). Zeilen mit '# v1.32'
#   1.31  2026-12-28  Issue 65, Schritt 4: BuildFailed und FlashFailed unterscheiden Fehler des Compilers und des Hochladens. Zeilen mit '# v1.31'
#   1.30  2026-12-28  Issue 65, Schritt 3: resolve_host aus upload herausgelöst, M43 prüft damit das WLAN-Ziel vor dem Kompilieren. Zeilen mit '# v1.30'
#   1.29  2026-12-28  Issue 65, Schritt 2: pio, Pakete, Build-Ordner, esptool und espota kommen aus headless_pio.py. Zeilen mit '# v1.29'
#   1.28  2026-12-28  Issue 65, Schritt 1: run_streaming und cancel_running laufen ueber headless_process.py (UTF-8, Prozessgruppe). WLAN-Upload (espota) zeigt den Fortschritt und laesst sich abbrechen (upload, Parameter report); flash_usb: Abbrechen wirkt auch beim Lesen der Partitionstabelle. Zeilen mit '# v1.28'
#   1.27  2026-12-27  Testwerkzeug: bei einem Fake wird das Dateisystem nicht gelöscht. Zeilen mit '# v1.27'
#   1.26  2026-12-27  flash_usb: Nach dem gelungenen Hochladen gilt die Bestätigung eines anderen Geräts nicht mehr (M07_COM_Port_New.Foreign_Upload_Done). Zeilen mit '# v1.26'
#   1.25  2026-12-24  Version 6.64 (Issue 241): auskommentierte alte Zeilen (vor 6.20 entfallen) entfernt
#   1.24  2026-12-23  upload: Bricht die Uebertragung mittendrin ab ('Error Uploading'), wird sie bis zu zweimal wiederholt (OTA_ATTEMPTS); andere Fehler (Passwort, keine Antwort) nicht. Ist der Rueckkanal-Port 32323 noch belegt, wird der naechste freie genommen (back_port). Zeilen mit '# v1.24'
#   1.23  2026-12-21  Erst-Firmware antwortet auf ~MLLINFO (type=LICHTMASCHINE): _MINIMAL_HEADER enthaelt MLL_FW_VERSION und MLL_IDENTIFY, minimal_header(version) setzt die webMLL-Version ein. Zeilen mit '# v1.23'
#                 Ausserdem blinkt ~MLLIDENT mit den Status LEDs der Hauptplatine: zweites Pixel auf LED Kanal 7 (Pin 0, ESP32-S3: Pin 13), MLL_STATUS_LED_OFFSET 1, NUM_LEDS 2
#   1.22 2026-12-19 Bekannte fremde Gerätetypen vor ESP32-USB- und WLAN-Firmware-Upload sperren.
#   1.21  2026-12-19  _MINIMAL_HEADER: die LED-Kette wird mit controller0.showColor(CRGB(0, 0, 0), 256, 0) gelöscht statt mit clearLeds(256) (FastLED 3.10 überschreibt mit clearLeds(256) Speicher hinter leds[]). Zeile mit '# v1.21'
#   1.20  2026-12-15  erase_filesystem: Parameter chip (Standard esp32), fuer den ESP32-S3 esp32s3 statt fest --chip esp32; neu detect_chip (Chip des Anschlusses mit esptool chip_id) und chip_from_esptool_output. Zeilen mit '# v1.20'
#   1.19  2026-12-15  Vorgabe fuer Blaetter ohne eigene WLAN-Einstellungen (wifi, ota, hostname) je Arbeitsbereich in esp32_wlan_vorgabe.json
#                     im Ordner des Bereichs statt global in esp32-ota.json; ohne Vorgabe ist WLAN/OTA aus (die alten globalen Werte gelten nur
#                     noch im Bereich Standard). Fehler: WLAN/OTA eines Bereichs galt nach dem Wechsel auch im anderen. Zeilen mit '# v1.19'
#   1.18  2026-12-14  wifi_usb öffnet über serial_transport.open_port (DTR und RTS vor open() aus) und löst den Neustart über transport.pulse_esp32_reset aus. Zeilen mit '# v1.18'
#   1.17  2026-12-12  _esptool_tools: pio kann unter Windows pio.cmd im Ordner penv\mll_bin sein (Smart App Control, M08_ARDUINO 1.47); python.exe wird dann in penv\Scripts gesucht. Zeilen mit '# v1.17'
#   1.16  2026-11-30  platformio_packages: Kernordner von PlatformIO über headless_pio_cache.core_dir (Windows: C:\.platformio, wenn vorhanden); vorher Meldung 'esptool.py fehlt im PlatformIO-ESP32-Paket.', obwohl es installiert war. Zeilen mit '# v1.16'
#   1.15  2026-11-27  run_streaming liest blockweise (read1, UTF-8) statt zeilenweise: Fortschrittsanzeigen mit CR kommen sofort und bleiben als Text erhalten (das Log-Fenster wertet sie aus, _web/web_ansi.py). Zeilen mit '# v1.15'
#   1.14  2026-11-24  erase_filesystem: Dateisystem-Partition (LittleFS) des ESP32 nach vollstaendigem USB-Upload loeschen (Absturzschleife 'lfs_fs_grow_ assert failed', wenn dort ein altes Dateisystem anderer Groesse liegt); esptool-Suche als _esptool_tools
#   1.13 2026-11-23 ESP32-Firmware aus dem von PlatformIO berechneten Build-Verzeichnis lesen, auch externe Pfade.
#   1.12  2026-11-23  Statische IP oder DHCP fuer den ESP32: Einstellungen ip_mode/ip/gateway/mask/dns1/dns2 (validate_network, network_of), Defines MLL_WIFI_STATIC_IP im Sketch
#   1.11  2026-11-19  Zeitstempel-Vergleich der Kopfdatei: auch MLL_P_START_MSG (dynamische Konfiguration) wird ohne Datum verglichen
#   1.10  2026-11-19  run_streaming: Build (PlatformIO, Arduino Builder) und Flashen geben die Ausgabe zeilenweise ins Protokoll, sobald sie kommt; cancel_running() beendet den laufenden Vorgang (Vorgang abbrechen im Protokoll-Fenster)
#   1.09  2026-11-18  WLAN ohne OTA: Arduino.h und WiFi.h fuer USB-WLAN-Einrichtung immer einbinden
#   1.06  2026-11-14  Firewall-Hinweis wandert in die Oberflaeche (uebersetzbar); NO_RESPONSE und HOST_PORT dort verwendbar
#   1.07  2026-11-14  minimal_header(): minimale Konfiguration (DCC-Adresse 100 und Heartbeat-LED) fuer die Erst-Firmware per USB
# ----------------------------------------------------------------------------------------------
"""Upload a compiled ESP32 application using the installed Arduino core."""
import datetime
import logging
import os
import re
import secrets  # v1.32
import shutil
from pathlib import Path
import socket
import subprocess
import struct
import sys
import tempfile
import time  # v1.24
from threading import Lock  # v1.10  # v1.28

from headless import headless_pio  # v1.29
from headless import headless_process  # v1.28
from headless import headless_certs  # v1.37

MAX_IMAGE_SIZE = 16 * 1024 * 1024


class BuildFailed(ValueError):  # v1.31
    """Der Compiler ist gescheitert, die Einzelheiten stehen in der Ausgabe"""


class FlashFailed(ValueError):  # v1.31
    """esptool ist am USB-Anschluss gescheitert, die Einzelheiten stehen in der Ausgabe"""


# ------------------------------------------------------------------ v1.10: Ausgabe sofort ins Protokoll, Abbrechen; seit v1.28 in headless_process.py (alle Upload-Wege)
cancel_running = headless_process.cancel_running  # v1.28


def run_streaming(command, report, timeout, secrets=(), *, ansi=True, env=None):  # v1.10  # v1.28  # v1.29
    """Befehl ausfuehren, jede Zeile geht sofort an report (Geheimnisse maskiert).
    Rueckgabe: Rueckgabewert des Programms. Bei Abbruch ValueError, bei Zeitueberschreitung ebenfalls."""
    # return headless_process.run(command, report, timeout=timeout, secrets=secrets, ansi=ansi, whole_lines=True, env=env)  # v1.28  # v1.29  # v1.37 (entfallen)
    parts = []  # v1.37

    def show(text):  # v1.37
        parts.append(text)  # v1.37
        report(text)  # v1.37

    code = headless_process.run(command, show, timeout=timeout, secrets=secrets, ansi=ansi, whole_lines=True, env=env)  # v1.37
    if code != 0 and headless_certs.use_windows_store("".join(parts)):  # v1.37
        from _web.web_i18n import tr  # v1.37
        report("\n" + tr("PlatformIO konnte nichts herunterladen. Zweiter Versuch mit den Zertifikaten von Windows ...") + "\n")  # v1.37
        code = headless_process.run(command, report, timeout=timeout, secrets=secrets, ansi=ansi, whole_lines=True, env=env)  # v1.37
    return code  # v1.37


def _final_text(parts):  # v1.28
    """Ausgabe als Text ohne die ueberschriebenen Zwischenstaende einer Fortschrittsanzeige (CR ohne LF)"""
    return re.sub(r"[^\r\n]*\r+(?=[^\r\n])", "", "".join(parts)).replace("\r", "").strip()


def find_uploader():
    if sys.platform == "win32":
        roots = [Path(os.environ["LOCALAPPDATA"]) / "Arduino15"]
    else:
        roots = [Path.home() / ".arduino15", Path.home() / "Library/Arduino15"]
    for root in roots:
        tools = root / "packages/esp32/hardware/esp32"
        versions = sorted(
            (p for p in tools.glob("*") if all(x.isdecimal() for x in p.name.split("."))),
            key=lambda p: tuple(map(int, p.name.split("."))),
            reverse=True,
        )
        for version in versions:
            executable = version / "tools/espota.exe"
            script = version / "tools/espota.py"
            if sys.platform == "win32" and executable.is_file():
                return [str(executable)]
            if script.is_file():
                return [sys.executable, str(script)]
    raise ValueError("espota fehlt. Bitte den Arduino-ESP32-Board-Core installieren.")


def platformio_packages():
    # import headless.headless_pio_cache as HC  # v1.16  # v1.29 (entfallen)
    return headless_pio.packages_dir()  # v1.29
    # return Path(HC.core_dir()) / "packages"  # v1.29 (entfallen)  # v1.16: derselbe Kernordner wie PlatformIO (Windows: C:\.platformio, wenn vorhanden)


# Minimale Konfiguration fuer die Erst-Firmware: eine DCC-Adresse (100) und die Heartbeat-LED des Mainboards (WS2812 an Pin 27)  # v1.07
# _MINIMAL_HEADER: controller0.clearLeds(256) entfallen, jetzt controller0.showColor(...)  # v1.21
_MINIMAL_HEADER = '// This file contains the DCC and LED definitions.\n//\n// It was automatically generated by the program ProgGenerator Ver. 3.5.0L3      by Hardi\n// File creation: {created}\n// (Attention: The display in the Arduino IDE is not updated if Options/External Editor is disabled)\n\n#ifndef __LEDS_AUTOPROG_H__\n#define __LEDS_AUTOPROG_H__\n\n#ifndef CONFIG_ONLY\n#ifndef ARDUINO_RASPBERRY_PI_PICO\n#ifndef FASTLED_ESP32_I2S\n#define FASTLED_INTERNAL       // Disable version number message in FastLED library (looks like an error)\n#endif\n#include <FastLED.h>           // The FastLED library must be installed in addition if you got the error message "..fatal error: FastLED.h: No such file or directory"\n                               // Arduino IDE: Sketch / Include library / Manage libraries                    Deutsche IDE: Sketch / Bibliothek einbinden / Bibliothek verwalten\n                               //              Type "FastLED" in the "Filter your search..." field                          "FastLED" in das "Grenzen Sie ihre Suche ein" Feld eingeben\n                               //              Select the entry and click "Install"                                         Gefundenen Eintrag auswaehlen und "Install" anklicken\n#else\n#include <PicoFastLED.h>       // Juergens minimum version or FastLED for Raspberry Pico\n#endif\n#endif // CONFIG_ONLY\n\n#include <MobaLedLib.h>\n\n#define MLL_FW_VERSION \"{version}\"   // v1.23: Antwort auf ~MLLINFO\n#define MLL_IDENTIFY                   // v1.23: ~MLLINFO und ~MLLIDENT einschalten (MLLAdminCommunication.h)\n#include <sdkconfig.h>                // v1.23: CONFIG_IDF_TARGET_ESP32S3\n#if defined(CONFIG_IDF_TARGET_ESP32S3)\n#define MLL_STATUS_LED_PIN 13          // v1.23: LED Kanal 7 (Status LEDs der Hauptplatine) beim ESP32-S3\n#else\n#define MLL_STATUS_LED_PIN 0           // v1.23: LED Kanal 7 (Status LEDs der Hauptplatine) beim ESP32\n#endif\n#define MLL_STATUS_LED_OFFSET 1        // v1.23: Pixel der Status LEDs in leds[] (nach der Heartbeat-LED), ~MLLIDENT lässt sie blinken\n\n#define START_MSG "LEDs_AutoProg Ver 3: ESP32 minimal DCC + Heartbeat"\n\n#define TWO_BUTTONS_PER_ADDRESS 1      // Two buttons (Red/Green) are used (DCC/LNet/CAN)\n#ifdef NUM_LEDS\n  #warning "\'NUM_LEDS\' definition in the main program is replaced by the included \'LEDs_AutoProg.h\' with 2"\n  #undef NUM_LEDS\n#endif\n\n#define NUM_LEDS 2                     // Number of LEDs (Maximal 256 RGB LEDs could be used)\n\n#define LEDS_PER_CHANNEL ",1,0,0,0,0,0,0,1"\n\n#define USE_PROTOCOL_DCC\n\n#define RECEIVE_LED_COLOR_PER_RS232\n\n#define GEN_BUTTON_RELEASE\n#define GEN_BUTTON_RELEASE_COM GEN_OFF\n#define USE_EXT_ADDR\n#define USE_RS232_OR_SPI_AS_INPUT      // Use the RS232 or SPI Input to read DCC/SX commands from the second Arduino and from the PC (The SPI is only used if enabled with USE_SPI_COM)\n#define ADDR_OFFSET 0\n\n#define ADDR_MSK  0x3FFF  // 14 Bits are used for the Address\n\n#define S_ONOFF   (uint16_t)0\n#define B_RED     (uint16_t)(1<<14)\n#define B_GREEN   (uint16_t)(2<<14)\n#define O_RET_MSG (uint16_t)(3<<14)    // Return messages (Rueckmelder)\n#define B_TAST    B_RED\n\n\ntypedef struct\n    {\n    uint16_t AddrAndTyp; // Addr range: 0..16383. The upper two bytes are used for the type\n    uint8_t  InCnt;\n    } __attribute__ ((packed)) Ext_Addr_T;\n\n// Definition of external adresses\n#ifdef CONFIG_ONLY\nconst Ext_Addr_T Ext_Addr[] __attribute__ ((section (".MLLAddressConfig"))) =\n#else\nconst PROGMEM Ext_Addr_T Ext_Addr[] =\n#endif\n         { // Addr & Typ    InCnt\n           { 100  + S_ONOFF,   1 },      // test (Heartbeat-Firmware)\n         };\n\n\n// Input channel defines for local inputs and expert users\n#define INCH_DCC_100_ONOFF      0      // test (Heartbeat-Firmware)\n\n\n\n#define TOTAL_SWITCHES_A  0                                        // Number of used inputs for analog keyboard\n#define TOTAL_SWITCHES_B  0                                        // Number of used inputs for keyboard 1\n#define TOTAL_SWITCHES_C  0                                        // Number of used inputs for keyboard 2\n#define TOTAL_SWITCHES_D  0                                        // Number of used inputs for main board switches\n#define TOTAL_VARIABLES   0                                        // Number of used variables\n/*********************/\n#define SETUP_FASTLED()                                                      \\\n/*********************/                                                      \\\n  CLEDController& controller0 = FastLED.addLeds<NEOPIXEL, 27>(leds+  0, 1);  \\\n                                                                             \\\n  controller0.showColor(CRGB(0, 0, 0), 256, 0);                              \\\n  CLEDController& controller7 = FastLED.addLeds<NEOPIXEL, MLL_STATUS_LED_PIN>(leds+  1, 1);  \\\n  controller7.showColor(CRGB(0, 0, 0), 256, 0);                              \\\n  FastLED.setDither(DISABLE_DITHER);       // avoid sending slightly modified brightness values\n/*End*/\n\n\n\n//*******************************************************************\n// *** Configuration array which defines the behavior of the LEDs ***\nMobaLedLib_Configuration()\n  {\n  RGB_Heartbeat(0)                                                                                            /* LED auf dem Mainboard                                                                                                                                                                       */\n  EndCfg // End of the configuration\n  };\n//*******************************************************************\n\n#ifndef COPYLED_OFF\n#define COPYLED_OFF 0\n#endif\n\n#ifndef COPYLED_OFF_ONCE\n#define COPYLED_OFF_ONCE 1\n#endif\n\n//---------------------------------------------\nvoid Set_Start_Values(MobaLedLib_C &MobaLedLib)\n//---------------------------------------------\n{\n}\n\n\n// if function returns TRUE the calling loop stops\ntypedef bool(*HandleValue_t) (uint8_t CallbackType, inch_t ValueId, uint8_t* Value, uint16_t EEPromAddr, inch_t TargetValueId, uint8_t Options);\n\n\n#define InCnt_MSK  0x003F  // 6 bits are used for the InCnt, 2 bits for the type ttcc cccc => Max InCnt=63\n#define IS_COUNTER (uint8_t)0x80\n#define IS_PULSE   (uint8_t)0x40\n#define IS_TOGGLE  (uint8_t)0x00\n#define COUNTER_ID\n\ntypedef struct\n    {\n    uint8_t TypAndInCnt; // Type bits 7 & 6, InCnt 0..5\n    uint8_t Channel;\n    } __attribute__ ((packed)) Store_Channel_T;\n\n// Definition of channels and counters that need to store state in EEProm\nconst PROGMEM Store_Channel_T Store_Values[] =\n         { // Mode + InCnt , Channel\n           { IS_TOGGLE + 1 , INCH_DCC_100_ONOFF  },      // test (Heartbeat-Firmware)\n         };\n\n#ifndef CONFIG_ONLY\n#endif // CONFIG_ONLY\n\n\n\n\n\n#endif // __LEDS_AUTOPROG_H__\n'  # v1.21


def minimal_header(version="unknown"):  # v1.23
    """Text der minimalen LEDs_AutoProg.h (DCC + Heartbeat), mit Zeitstempel."""  # v1.07
    # return _MINIMAL_HEADER.replace("{created}", datetime.datetime.now().strftime("%m/%d/%y %H:%M:%S"))  # v1.23 (entfallen)
    return _MINIMAL_HEADER.replace("{created}", datetime.datetime.now().strftime("%m/%d/%y %H:%M:%S")).replace("{version}", version)  # v1.23


NO_RESPONSE = "No response from device"
HOST_PORT = 32323  # v1.05: fester Rueckkanal-Port (der ESP32 verbindet sich nach der Anmeldung zum PC zurueck); eine Firewall-Regel braucht eine feste Portnummer


def _tr(text, **values):  # v1.24
    try:
        from _web.web_i18n import tr
        return tr(text, **values)
    except ImportError:
        return text.format(**values)


UPLOAD_ABORTED = "Error Uploading"  # v1.24: Meldung von espota, wenn die Uebertragung nach dem Start abbricht
OTA_ATTEMPTS = 3  # v1.24
OTA_RETRY_WAIT = 5.0  # v1.24: Sekunden, bis der ESP32 den abgebrochenen Versuch verworfen hat


def back_port():  # v1.24
    """Port fuer den Rueckkanal: HOST_PORT (Firewall-Regel); ist er vom abgebrochenen Versuch noch belegt (TIME_WAIT unter Linux und macOS), der naechste freie."""
    for port in range(HOST_PORT, HOST_PORT + OTA_ATTEMPTS):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            try:
                probe.bind(("0.0.0.0", port))
                return port
            except OSError:
                continue
    return HOST_PORT


def resolve_host(host):  # v1.30: aus upload, auch fuer die Pruefung vor dem Kompilieren (M43)
    """IP-Adresse des ESP32; ValueError, wenn der Name nicht aufgeloest wird"""
    try:
        address = socket.gethostbyname(host.strip()) if host.strip() else None
    except (OSError, UnicodeError):  # UnicodeError: Hostname mit zu langem Namensteil
        address = None
    if address is None:
        raise ValueError("IP-Adresse oder Hostname des ESP32 ist ungültig oder nicht erreichbar.")
    return address


@headless_process.operation()  # v1.28: ein Vorgang, Abbrechen wirkt auch vor, zwischen und nach den Versuchen
def upload(host, password, filename, image, *, pio=None, report=None):  # v1.28
    """Firmware mit espota uebertragen. report bekommt die Ausgabe sofort (mit Fortschritt). Rueckgabe: Rueckgabewert und ganze Ausgabe.
    ValueError bei falschen Angaben, Abbruch und Zeitueberschreitung."""  # v1.28
    if (
        not filename.lower().endswith(".bin")
        or filename.lower().endswith((".merged.bin", ".bootloader.bin", ".partitions.bin"))
        or not 24 <= len(image) <= MAX_IMAGE_SIZE
        or image[0] != 0xE9
    ):
        raise ValueError("Bitte die kompilierte ESP32-Anwendungsdatei (.bin) auswählen.")
    address = resolve_host(host)  # v1.30
    from headless.headless_firmware_identity import ensure_target  # v1.22
    ensure_target(address, 'LICHTMASCHINE', wlan=True, password=password)  # v1.22
    if pio:
        # script = platformio_packages() / "framework-arduinoespressif32/tools/espota.py"  # v1.29 (entfallen)
        # if not script.is_file():  # v1.29 (entfallen)
        #     raise ValueError("espota.py fehlt im PlatformIO-ESP32-Framework.")  # v1.29 (entfallen)
        # uploader = [sys.executable, str(script)]  # v1.29 (entfallen)
        uploader = headless_pio.espota(platformio_packages())  # v1.29
    else:
        uploader = find_uploader()
    with tempfile.TemporaryDirectory(prefix="webmll-ota-") as folder:
        firmware = Path(folder) / "firmware.bin"
        firmware.write_bytes(image)
        # result = subprocess.run(  # v1.24 (entfallen)
        #     [*uploader, "-i", address, "-p", "3232", "-P", str(HOST_PORT), "-d", "--auth=" + password,
        #      "-f", str(firmware)],
        #     capture_output=True, text=True, errors="replace", timeout=180,
        # )
        outputs = []  # v1.24
        with headless_process.operation() as job:  # v1.28
            for attempt in range(1, OTA_ATTEMPTS + 1):  # v1.24
                # result = subprocess.run(  # v1.24  # v1.28 (entfallen)
                #     [*uploader, "-i", address, "-p", "3232", "-P", str(back_port()), "-d", "--auth=" + password,
                #      "-f", str(firmware)],
                #     capture_output=True, text=True, errors="replace", timeout=180,
                # )
                # outputs.append((result.stdout + result.stderr).strip())  # v1.28 (entfallen)
                parts = []  # v1.28

                def show(text):  # v1.28
                    parts.append(text)
                    if report is not None:
                        report(text)

                returncode = run_streaming(  # v1.28
                    [*uploader, "-i", address, "-p", "3232", "-P", str(back_port()), "-d", "--progress", "--auth=" + password,
                     "-f", str(firmware)], show, 180, (password,))
                outputs.append(_final_text(parts))  # v1.28
                if returncode == 0 or UPLOAD_ABORTED not in outputs[-1] or attempt == OTA_ATTEMPTS:  # v1.28
                    break
                outputs.append(_tr("Die Übertragung wurde unterbrochen. Neuer Versuch ({n} von {max}) …", n=attempt + 1, max=OTA_ATTEMPTS))
                if report is not None:  # v1.28
                    report(outputs[-1] + "\n")  # v1.28
                # time.sleep(OTA_RETRY_WAIT)  # v1.28 (entfallen)
                job.wait(OTA_RETRY_WAIT)  # v1.28
    # output = (result.stdout + result.stderr).strip()  # v1.24 (entfallen)
    output = "\n".join(outputs)  # v1.24
    # if password:  # v1.28 (entfallen): maskiert headless_process.run
    #     output = output.replace(password, "********")  # v1.28 (entfallen)
    return returncode, output  # v1.28


def arduino_library_dir(packages, sketchbook):
    # The Arduino Builder uses the IDE sketchbook, even in a PlatformIO project.
    preferences = packages.parent / "preferences.txt"
    if preferences.is_file():
        for line in preferences.read_text(encoding="utf-8-sig").splitlines():
            key, _, value = line.partition("=")
            if key == "sketchbook.path" and value.strip():
                sketchbook = value.strip()
                break
    libraries = Path(sketchbook) / "libraries"
    if not libraries.is_dir():
        raise ValueError(f"Arduino-Bibliotheksordner fehlt: {libraries}")
    return libraries


def prepare_ota_sketch(sketch, password, hostname="", ota=True, network=None):  # v1.12
    if ota and not re.fullmatch(r"[!-~]{1,64}", password):
        raise ValueError("Das OTA-Passwort muss 1 bis 64 druckbare ASCII-Zeichen haben.")
    source = sketch / "LEDs_AutoProg.ino"
    secret = password.replace("\\", "\\\\").replace('"', '\\"')
    prefix = "#define USE_WIFI\n#define MLL_OTA_SAVED_WIFI\n#include <Arduino.h>\n#include <WiFi.h>\n"  # v1.09
    if hostname:
        prefix += f'#define MLL_WIFI_HOSTNAME "{hostname}"\n'
    if network:  # v1.12: feste IP-Adresse statt DHCP
        prefix += "#define MLL_WIFI_STATIC_IP\n"  # v1.12
        for key, name in (("ip", "IP"), ("gateway", "GATEWAY"), ("mask", "MASK"), ("dns1", "DNS1"), ("dns2", "DNS2")):  # v1.12
            prefix += f'#define MLL_WIFI_{name} "{network[key]}"\n'  # v1.12
    if ota:
        prefix += (f'#define USE_OTA\n#define MLL_OTA_PASSWORD "{secret}"\n'
                   'extern WiFiClient mllDeviceClient;\n'
                   'extern bool mllDeviceAuthenticated;\n'
                   'extern bool mllDeviceNewSession;\n')
    source.write_bytes(prefix.encode("ascii") + source.read_bytes())
    return secret


def build_project(sketch_dir, ide, sketchbook, fqbn, password, report, *, hostname="", ota=True, network=None):  # v1.12
    """Compile an isolated sketch that uses the device's saved Wi-Fi credentials."""
    if fqbn.split(":", 3)[:3] != ["esp32", "esp32", "esp32"]:
        raise ValueError("Für OTA muss das ESP32-Standardboard gewählt sein.")
    options = fqbn.split(":", 3)
    if len(options) == 4:
        for option in options[3].split(","):
            if option.startswith("PartitionScheme=") and option.split("=", 1)[1] not in {
                "default", "defaultffat", "min_spiffs", "minimal", "default_8MB", "default_16MB",
            }:
                raise ValueError("Das ESP32-Boardprofil braucht ein OTA-fähiges Partitionsschema.")

    ide = Path(ide).parent
    builder = ide / ("arduino-builder.exe" if sys.platform == "win32" else "arduino-builder")
    if not builder.is_file():
        raise ValueError("Arduino Builder wurde neben der konfigurierten Arduino IDE nicht gefunden.")
    uploader = find_uploader()
    packages = Path(uploader[-1]).parents[5]
    libraries = arduino_library_dir(packages, sketchbook)
    with tempfile.TemporaryDirectory(prefix="webmll-ota-build-") as folder:
        sketch = Path(folder) / "LEDs_AutoProg"
        build = Path(folder) / "build"
        build.mkdir()
        shutil.copytree(sketch_dir, sketch)
        secret = prepare_ota_sketch(sketch, password, hostname, ota, network)  # v1.12
        command = [
            str(builder), "-compile", "-hardware", str(ide / "hardware"),
            "-hardware", str(packages), "-tools", str(ide / "tools-builder"),
            "-tools", str(ide / "hardware/tools/avr"), "-tools", str(packages),
            "-built-in-libraries", str(ide / "libraries"),
            "-libraries", str(libraries), "-fqbn", fqbn,
            "-build-path", str(build), str(sketch / "LEDs_AutoProg.ino"),
        ]
        returncode = run_streaming(command, report, 600, (password, secret) if password else ())  # v1.10
        if returncode:  # v1.10
            raise BuildFailed("ESP32-Kompilierung fehlgeschlagen.")  # v1.31
        return (
            (build / "LEDs_AutoProg.ino.bin").read_bytes(),
            (build / "LEDs_AutoProg.ino.partitions.bin").read_bytes(),
            _read_optional(build / "LEDs_AutoProg.ino.bootloader.bin"),  # v1.34
        )


_platformio_build_lock = Lock()


def platformio_ota_project():
    import userdata

    return Path(userdata.data_dir()) / "platformio-ota"


def sync_build_tree(source, target):
    target.mkdir(parents=True, exist_ok=True)
    for file in source.rglob("*"):
        if file.is_file():
            destination = target / file.relative_to(source)
            data = file.read_bytes()
            if not destination.is_file() or destination.read_bytes() != data:
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(data)
    for file in target.rglob("*"):
        if file.is_file() and not (source / file.relative_to(target)).is_file():
            file.unlink()


def platformio_build_directory(pio, project, environment="esp32"):  # v1.13
    """PlatformIO resolves ini interpolation and PLATFORMIO_* directory overrides."""  # v1.13
    import json  # v1.13
    project = Path(project).resolve()  # v1.13
    result = subprocess.run([*headless_pio.command(pio), "project", "config", "--project-dir", str(project), "--json-output"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)  # v1.13
    try:  # v1.13
        if result.returncode:  # v1.13
            raise ValueError()  # v1.13
        sections = dict(json.loads(result.stdout))  # v1.13
        options = dict(sections.get("platformio", []))  # v1.13
        # workspace = Path(options.get("workspace_dir") or os.getenv("PLATFORMIO_WORKSPACE_DIR") or project / ".pio").expanduser()  # v1.13  # v1.29 (entfallen)
        # build = Path(options.get("build_dir") or os.getenv("PLATFORMIO_BUILD_DIR") or workspace / "build").expanduser()  # v1.13  # v1.29 (entfallen)
        # if not build.is_absolute():  # v1.13  # v1.29 (entfallen)
        #     build = project / build  # v1.13  # v1.29 (entfallen)
        # return build / environment  # v1.13  # v1.29 (entfallen)
        return headless_pio.build_dir(project, environment, options)  # v1.29
    except (ValueError, TypeError, KeyError):  # v1.13
        # Never log config JSON: it may contain WLAN or OTA credentials.  # v1.13
        raise ValueError("Die PlatformIO-Build-Pfade konnten nicht ermittelt werden.") from None  # v1.13


def build_platformio_project(sketch_dir, pio, password, report, write_config, *, hostname="", ota=True, network=None):  # v1.12
    """Compile the WebMLL ESP32 configuration in a reusable build project."""
    if not pio:
        raise ValueError("PlatformIO wurde nicht gefunden.")
    with _platformio_build_lock, tempfile.TemporaryDirectory(prefix="webmll-ota-pio-") as folder:
        staged = Path(folder)
        sketch = staged / "LEDs_AutoProg"
        shutil.copytree(sketch_dir, sketch)
        if not write_config(sketch.as_posix() + "/"):
            raise ValueError("Die PlatformIO-Konfiguration konnte nicht erzeugt werden.")
        secret = prepare_ota_sketch(sketch, password, hostname, ota, network)  # v1.12
        project = platformio_ota_project()
        sync_build_tree(sketch, project / sketch.name)
        config = (staged / "platformio.ini").read_bytes()
        ini = project / "platformio.ini"
        if not ini.is_file() or ini.read_bytes() != config:
            ini.write_bytes(config)
        sync_build_tree(Path(sketch_dir).parent / "libraries", project / "libraries")
        for copy in headless_pio.refresh_library_copy(project):  # v1.36
            logging.getLogger(__name__).info("PlatformIO: veraltete Kopie der Bibliothek MobaLedLib gelöscht (%s)", copy)  # v1.36
        returncode = run_streaming([*headless_pio.command(pio), "run", "--project-dir", str(project), "-e", "esp32"], report, 900, (password, secret) if password else ())  # v1.10
        if returncode:  # v1.10
            raise BuildFailed("ESP32-Kompilierung mit PlatformIO fehlgeschlagen.")  # v1.31
        build = platformio_build_directory(pio, project)  # v1.13
        logging.getLogger(__name__).info("ESP32 PlatformIO build directory: %s", build)  # v1.13
        try:  # v1.13
            return (build / "firmware.bin").read_bytes(), (build / "partitions.bin").read_bytes(), _read_optional(build / "bootloader.bin")  # v1.13  # v1.34
        except FileNotFoundError:  # v1.13
            raise ValueError("Die kompilierten ESP32-Dateien wurden im PlatformIO-Build-Verzeichnis nicht gefunden.") from None  # v1.13


def _read_optional(path):  # v1.34
    """Inhalt der Datei oder b'', wenn es sie nicht gibt (der alte ESP32-Kern der Arduino IDE erzeugt keinen Bootloader)"""
    return path.read_bytes() if path.is_file() else b""


def filesystem_region(table):  # v1.34
    """Anfang und Länge der Dateisystem-Partition (LittleFS) oder None"""
    for magic, kind, subtype, start, size, _name, _flags in struct.iter_unpack("<HBBII16sI", table[:len(table) // 32 * 32]):
        if magic != 0x50AA:
            break
        if (kind, subtype) == (1, 0x82):
            return start, size
    return None


def ota_partitions(table):
    """Read the OTA data and application slots from an ESP32 partition table."""
    partitions = {}
    for entry in struct.iter_unpack("<HBBII16sI", table):
        magic, kind, subtype, start, size, _, flags = entry
        if magic != 0x50AA:
            break
        key = kind, subtype
        if key in {(1, 0), (0, 0x10), (0, 0x11)}:
            partitions[key] = start, size, flags
    return partitions


def _esptool_tools(pio=None):  # v1.14
    """Kern des ESP32-Boardpakets und Aufruf von esptool (PlatformIO-Paket oder Arduino-Boardpaket)."""  # v1.14
    if pio:  # v1.14
        packages = platformio_packages()  # v1.14
        core = packages / headless_pio.FRAMEWORK_ESP32  # v1.14  # v1.29
        # script = packages / "tool-esptoolpy/esptool.py"  # v1.14  # v1.29 (entfallen)
        # python = Path(pio).with_name("python.exe" if os.name == "nt" else "python")  # v1.14  # v1.29 (entfallen)
        # if not python.is_file() and Path(pio).parent.name == "mll_bin":  # pio.cmd fuer Smart App Control (M08_ARDUINO.PIO_SAC_Shim)  # v1.17
        #     python = Path(pio).parent.parent / "Scripts" / "python.exe"  # v1.17  # v1.29 (entfallen)
        # if not script.is_file():  # v1.14  # v1.29 (entfallen)
        #     raise ValueError("esptool.py fehlt im PlatformIO-ESP32-Paket.")  # v1.14  # v1.29 (entfallen)
        # return core, [str(python if python.is_file() else Path(sys.executable)), str(script)]  # v1.14  # v1.29 (entfallen)
        return core, headless_pio.esptool(pio, packages)  # v1.29
    core = Path(find_uploader()[-1]).parents[1]  # v1.14
    tool_root = core.parents[2] / "tools/esptool_py"  # v1.14
    tools = sorted(  # v1.14
        (p for name in ("esptool.exe", "esptool") for p in tool_root.glob("*/" + name) if all(x.isdecimal() for x in p.parent.name.split("."))),  # v1.14
        key=lambda p: tuple(map(int, p.parent.name.split("."))),  # v1.14
        reverse=True,  # v1.14
    )  # v1.14
    if not tools:  # v1.14
        raise ValueError("esptool fehlt im installierten ESP32-Board-Core.")  # v1.14
    return core, [str(tools[0])]  # v1.14


def chip_from_esptool_output(text):  # v1.20
    """Chip aus der Ausgabe von esptool ('Chip is ESP32-S3 (revision v0.2)', 'Detecting chip type... ESP32-D0WDQ6'): 'ESP32S3', 'ESP32' (klassisch) oder '' (anderer oder unbekannter Chip)"""  # v1.20
    m = re.search(r"(?:Chip is|Detecting chip type\.\.\.)\s+(ESP32[A-Za-z0-9-]*)", str(text or ""))  # v1.20
    if not m:  # v1.20
        return ""  # v1.20
    name = m.group(1).upper()  # v1.20
    if name.startswith("ESP32-S3"):  # v1.20
        return "ESP32S3"  # v1.20
    if name == "ESP32" or re.match(r"ESP32-(D0|D2|PICO|U4|S0|V3)", name):  # v1.20: ESP32-D0WDQ6, ESP32-PICO-D4, ESP32-U4WDH ...
        return "ESP32"  # v1.20
    return ""  # v1.20: ESP32-S2, -C3, -C6 ... sind keine LichtMaschine Pro


def detect_chip(port, report, *, pio=None, timeout=25):  # v1.20
    """Chip des ESP32 an diesem Anschluss mit esptool (chip_id, Chip 'auto'): 'ESP32S3', 'ESP32' oder '' (anderer Chip, esptool findet den Chip nicht, Fehler, Zeitueberschreitung).
    esptool versetzt den Chip dabei in den Bootloader und startet ihn danach neu (Reset ueber DTR und RTS); der Anschluss darf nicht belegt sein."""  # v1.20
    port = (port or "").strip()  # v1.20
    if not re.fullmatch(r"COM[1-9][0-9]*|/dev/(tty|cu)\.?[A-Za-z0-9_.-]+", port, re.IGNORECASE):  # v1.20
        return ""  # v1.20
    port = port.upper() if port[:3].upper() == "COM" else port  # v1.20
    try:  # v1.20
        _core, tool = _esptool_tools(pio)  # v1.20
        result = subprocess.run([*tool, "--chip", "auto", "--port", port, "--baud", "115200", "--connect-attempts", "2", "chip_id"], capture_output=True, text=True, errors="replace", timeout=timeout)  # v1.20
    except (ValueError, OSError, subprocess.SubprocessError) as ex:  # v1.20
        report(str(ex))  # v1.20
        return ""  # v1.20
    text = (result.stdout or "") + (result.stderr or "")  # v1.20
    chip = chip_from_esptool_output(text)  # v1.20
    if not chip:  # v1.20
        report(text)  # v1.20
    return chip  # v1.20


# def erase_filesystem(port, report, *, pio=None):  # v1.14  # v1.20 (entfallen)
def erase_filesystem(port, report, *, pio=None, chip="esp32"):  # v1.14  # v1.20: chip fuer esptool (esp32 oder esp32s3)
    """Loescht die Dateisystem-Partition (LittleFS) des ESP32. Ein altes Dateisystem anderer Groesse an derselben Stelle laesst die Firmware beim
    Mounten abstuerzen ('assert failed: lfs_fs_grow_'): Neustart ohne Ende. Die Konfiguration (/mllcfg.bin) wird danach neu uebertragen,
    WLAN-Zugangsdaten (NVS) bleiben erhalten. Rueckgabe: True wenn geloescht."""  # v1.14
    port = (port or "").strip()  # v1.14
    if not re.fullmatch(r"COM[1-9][0-9]*|/dev/(tty|cu)\.?[A-Za-z0-9_.-]+", port, re.IGNORECASE):  # v1.14
        return False  # v1.14
    port = port.upper() if port[:3].upper() == "COM" else port  # v1.14
    import serial_transport as ST  # v1.27
    if ST.ist_testfake(port):  # v1.27: ein Fake hat kein Dateisystem, das esptool löschen kann (erase_region und read_flash brauchen den Stub)
        report("Testgerät (Fake): Das Dateisystem wird nicht gelöscht")  # v1.27
        return False  # v1.27
    _core, tool = _esptool_tools(pio)  # v1.14
    # base = [*tool, "--chip", "esp32", "--port", port, "--baud", "460800"]  # v1.14  # v1.20 (entfallen)
    base = [*tool, "--chip", chip, "--port", port, "--baud", "460800"]  # v1.14  # v1.20
    with tempfile.TemporaryDirectory(prefix="webmll-fs-") as folder:  # v1.14
        table_file = Path(folder) / "partitions.bin"  # v1.14
        result = subprocess.run([*base, "read_flash", "0x8000", "0xC00", str(table_file)], capture_output=True, text=True, errors="replace", timeout=60)  # v1.14
        if result.returncode or not table_file.is_file():  # v1.14
            report(result.stdout + result.stderr)  # v1.14
            return False  # v1.14
        region = None  # v1.14
        for magic, kind, subtype, start, size, _name, _flags in struct.iter_unpack("<HBBII16sI", table_file.read_bytes()):  # v1.14
            if magic != 0x50AA:  # v1.14
                break  # v1.14
            if kind == 1 and subtype == 0x82:  # v1.14: Daten, spiffs/LittleFS
                region = start, size  # v1.14
        if region is None or region[0] % 0x1000 or region[1] % 0x1000:  # v1.14
            return False  # v1.14
        return run_streaming([*base, "erase_region", hex(region[0]), hex(region[1])], report, 120) == 0  # v1.14


@headless_process.operation()  # v1.28: Abbrechen gilt fuer beide Befehle
def flash_usb(port, image, partition_table, report, *, pio=None, bootloader=b""):  # v1.34
    """Programm über USB übertragen. Passt die Partitionstabelle auf dem Chip nicht zum Projekt, kommen Bootloader und Partitionstabelle dazu."""  # v1.34
    port = (port or "").strip()
    if not re.fullmatch(r"COM[1-9][0-9]*|/dev/(tty|cu)\.?[A-Za-z0-9_.-]+", port, re.IGNORECASE):  # v1.04: auch Linux/Mac
        raise ValueError("Bitte in den ARDUINO-Einstellungen zuerst einen ESP32-COM-Port wählen.")
    port = port.upper() if port[:3].upper() == "COM" else port
    from headless.headless_firmware_identity import ensure_target  # v1.22
    ensure_target(port, 'LICHTMASCHINE', report=report)  # v1.22
    core, tool = _esptool_tools(pio)  # v1.14
    base = [*tool, "--chip", "esp32", "--port", port, "--baud", "460800"]
    with tempfile.TemporaryDirectory(prefix="webmll-ota-usb-") as folder:
        work = Path(folder)
        current = work / "partitions.bin"
        # result = subprocess.run(  # v1.28 (entfallen)
        #     [*base, "read_flash", "0x8000", str(len(partition_table)), str(current)],
        #     capture_output=True, text=True, errors="replace", timeout=30,
        # )
        # if result.returncode:  # v1.28 (entfallen)
        #     report(result.stdout + result.stderr)  # v1.28 (entfallen)
        parts = []  # v1.28
        if run_streaming([*base, "read_flash", "0x8000", str(len(partition_table)), str(current)], parts.append, 30):  # v1.28
            report("".join(parts))  # v1.28
            raise FlashFailed("Die ESP32-Partitionstabelle konnte nicht gelesen werden.")  # v1.31
        expected = ota_partitions(partition_table)
        if (
            len(expected) != 3
            or expected[(1, 0)][:2] != (0xE000, 0x2000)
            or expected[(0, 0x10)][0] != 0x10000
            or len(image) > min(expected[(0, slot)][1] for slot in (0x10, 0x11))
        ):
            raise ValueError("Die Partitionstabelle des Projekts passt nicht zu OTA oder das Programm ist zu groß.")  # v1.34
        app = work / "application.bin"
        app.write_bytes(image)
        full = []  # v1.34
        found = ota_partitions(current.read_bytes())  # v1.34
        if found != expected:  # v1.34
            if not bootloader:
                raise ValueError("Die OTA-Partitionen des ESP32 passen nicht zum Projekt. Zuerst den normalen USB-Upload ausführen.")
            report(_tr("Die Partitionstabelle des ESP32 passt nicht zum Projekt. Bootloader und Partitionstabelle werden mit übertragen.") + "\n")
            logging.getLogger(__name__).info("Partitionen des ESP32: %s, Projekt: %s", found, expected)
            region = filesystem_region(partition_table)
            import serial_transport as ST
            if region and not ST.ist_testfake(port):       # Reste an dieser Stelle lassen die Firmware beim Mounten abstürzen (siehe erase_filesystem)
                if run_streaming([*base, "erase_region", hex(region[0]), hex(region[1])], report, 120):
                    raise FlashFailed("ESP32-Upload über USB fehlgeschlagen.")
            (work / "bootloader.bin").write_bytes(bootloader)
            (work / "table.bin").write_bytes(partition_table)
            full = ["0x1000", str(work / "bootloader.bin"), "0x8000", str(work / "table.bin")]
        returncode = run_streaming([*base, "write_flash", "-z", *full, "0xe000", str(core / "tools/partitions/boot_app0.bin"), "0x10000", str(app)], report, 120)  # v1.10  # v1.34
        if returncode:  # v1.10
            raise FlashFailed("ESP32-Upload über USB fehlgeschlagen.")  # v1.31
        from proggen import M07_COM_Port_New  # v1.26
        M07_COM_Port_New.Foreign_Upload_Done(port)  # v1.26: die Bestaetigung eines anderen Geraets galt nur fuer dieses Hochladen

# v1.08: Die Einstellungen gehoeren zum Blatt (jedes Blatt kann einen anderen ESP32 meinen): wifi, ota, hostname, address stehen im Blatt (Attribut esp32_wlan,
# wird mit der Arbeitsmappe gesichert). Das Passwort steht nie in der Arbeitsmappe, sondern lokal in esp32-ota.json je Geraet (Hostname).
sheet_provider = None  # Funktion ohne Argument, liefert das aktive Blatt (setzt webmobaledlib.py)  # v1.08


def _sheet():
    try:
        return sheet_provider() if sheet_provider else None
    except Exception:  # noqa: BLE001
        return None


def active_sheet():  # v1.32
    return _sheet()


def _read_store():
    import json
    import userdata

    try:
        data = json.loads((Path(userdata.data_dir()) / "esp32-ota.json").read_text(encoding="utf8"))
    except (OSError, ValueError):
        data = {}
    return data if isinstance(data, dict) else {}


NET_KEYS = ("ip_mode", "ip", "gateway", "mask", "dns1", "dns2")  # v1.12


def validate_network(settings):  # v1.12
    """Statische IP: prueft die Eingaben; liefert dict(ip, gateway, mask, dns1, dns2) oder None bei DHCP. Fehler: ValueError (deutscher Text, uebersetzbar)."""
    import ipaddress
    if settings.get("ip_mode") != "static":
        return None

    def address(key, message, required=True):
        text = str(settings.get(key, "") or "").strip()
        if not text:
            if required:
                raise ValueError(message)
            return None
        try:
            return ipaddress.IPv4Address(text)
        except ValueError:
            raise ValueError(message) from None

    ip = address("ip", "IP-Adresse des ESP32: bitte eine gültige IPv4-Adresse eingeben (z. B. 192.168.1.50).")
    gateway = address("gateway", "Gateway: bitte eine gültige IPv4-Adresse eingeben (meist die Adresse des Routers).")
    mask_text = str(settings.get("mask", "") or "").strip()
    try:
        net = ipaddress.IPv4Network(f"{ip}/{mask_text}", strict=False)
        if not 8 <= net.prefixlen <= 30:
            raise ValueError
        ipaddress.IPv4Address(mask_text)
    except ValueError:
        raise ValueError("Subnetzmaske: bitte eine gültige Maske eingeben (z. B. 255.255.255.0).") from None
    dns1 = address("dns1", "DNS-Server 1: ungültige IPv4-Adresse.", required=False) or gateway
    dns2 = address("dns2", "DNS-Server 2: ungültige IPv4-Adresse.", required=False) or dns1
    if ip in (net.network_address, net.broadcast_address):
        raise ValueError("Die IP-Adresse darf nicht die Netz- oder Broadcast-Adresse sein.")
    if gateway not in net:
        raise ValueError("Gateway und IP-Adresse müssen im selben Netz liegen (Subnetzmaske beachten).")
    if gateway == ip:
        raise ValueError("Die IP-Adresse des ESP32 darf nicht die Adresse des Gateways sein.")
    return {"ip": str(ip), "gateway": str(gateway), "mask": mask_text, "dns1": str(dns1), "dns2": str(dns2)}


def network_of(settings):  # v1.12
    """Netzwerkwerte fuer die Firmware (None = DHCP oder WLAN aus)."""
    return validate_network(settings) if settings.get("wifi") else None


DEFAULTS_FILE = "esp32_wlan_vorgabe.json"  # v1.19: Vorgabe je Arbeitsbereich (arbeitsbereich.AREA_FILE_PREFIXES nimmt sie mit)
DEFAULT_KEYS = ("wifi", "ota", "hostname", "address")  # v1.19


def _area_dir():  # v1.19
    """Ordner des laufenden Arbeitsbereichs (Standard: der Datenordner) und ob es der Bereich Standard ist"""
    import userdata
    try:
        import arbeitsbereich
        return Path(arbeitsbereich.current_dir()), arbeitsbereich.is_standard(arbeitsbereich.current_name())
    except Exception:  # noqa: BLE001
        logging.getLogger(__name__).debug("Arbeitsbereich nicht ermittelt: Datenordner", exc_info=True)
        return Path(userdata.data_dir()), True


def _read_area_defaults():  # v1.19
    """Vorgabe des Arbeitsbereichs; fehlt sie, im Bereich Standard die alten globalen Werte aus esp32-ota.json (bis 6.34), sonst leer (WLAN/OTA aus)"""
    import json
    directory, standard = _area_dir()
    try:
        data = json.loads((directory / DEFAULTS_FILE).read_text(encoding="utf8"))
        if isinstance(data, dict):
            return {k: data[k] for k in DEFAULT_KEYS if k in data}
    except (OSError, ValueError):
        pass
    if standard:
        store = _read_store()
        return {k: store[k] for k in DEFAULT_KEYS if k in store}
    return {}


def _write_json(directory, name, data):  # v1.19
    import json
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf8", dir=directory, delete=False) as file:
        path = Path(file.name)
        json.dump(data, file)
    try:
        path.replace(directory / name)
    finally:
        path.unlink(missing_ok=True)


def new_hostname():  # v1.32
    """Eindeutiger Name fuer den ESP32 eines neuen Blatts, zum Beispiel mobaledlib-3F2A (Issue 288)"""
    passwords = _read_store().get("passwords")
    while True:
        name = "mobaledlib-" + secrets.token_hex(2).upper()
        if name.lower() not in (passwords if isinstance(passwords, dict) else {}):
            return name


def _proposed_hostname(sheet):  # v1.32
    """Name fuer ein Blatt ohne eigene WLAN-Einstellungen. Bleibt bis zum Beenden gleich, gespeichert wird er mit den Einstellungen."""
    if sheet is None:
        return "mobaledlib"
    if not getattr(sheet, "esp32_name", ""):
        sheet.esp32_name = new_hostname()
    return sheet.esp32_name


def name_new_sheet(sheet):  # v1.32
    """Ein neues Blatt bekommt die Vorgaben des Arbeitsbereichs mit einem eigenen Namen. Das Passwort der Vorgabe gilt auch fuer den neuen Namen."""
    settings = load_settings(sheet)
    name = new_hostname()
    sheet.esp32_wlan = {k: settings[k] for k in DEFAULT_KEYS + NET_KEYS} | {"hostname": name, "address": "", "transport": "usb"}  # v1.33
    if settings["password"]:
        store = _read_store()
        store["passwords"] = dict(store.get("passwords") or {}, **{name.lower(): settings["password"]})
        import userdata
        _write_json(userdata.data_dir(), "esp32-ota.json", store)


def transport_of(settings):  # v1.33
    """Weg zur LichtMaschine des Blatts: 'usb', 'wlan' oder '' (WLAN und OTA sind an, der Anwender hat noch nicht gewaehlt)"""
    if not (settings["wifi"] and settings["ota"]):
        return "usb"
    return settings["transport"] if settings["transport"] in ("usb", "wlan") else ""


def known_device(sheet=None):  # v1.32
    """Kennung (MAC-Adresse) der LichtMaschine, auf die dieses Blatt zuletzt uebertragen wurde, '' wenn unbekannt"""
    own = getattr(sheet or _sheet(), "esp32_wlan", None)
    return str(own.get("device") or "") if isinstance(own, dict) else ""


def remember_device(device, sheet=None):  # v1.32
    """Kennung der LichtMaschine im Blatt merken"""
    sheet = sheet or _sheet()
    if sheet is None or not device or device == known_device(sheet):
        return
    settings = load_settings(sheet)
    sheet.esp32_wlan = {k: settings[k] for k in DEFAULT_KEYS + NET_KEYS} | {"device": device, "transport": settings["transport"]}  # v1.33


def device_in_output(lines):  # v1.32
    """Kennung aus der Ausgabe von esptool (Zeile 'MAC: 24:6f:28:ab:cd:ef'), '' wenn sie fehlt"""
    for line in lines:
        found = re.match(r"\s*(?:BASE )?MAC:\s*((?:[0-9a-f]{2}:){5}[0-9a-f]{2})\s*$", line, re.I)
        if found:
            return found[1].replace(":", "").upper()
    return ""


def load_settings(sheet=None):
    store = _read_store()
    sheet = sheet or _sheet()
    own = getattr(sheet, "esp32_wlan", None) if sheet is not None else None
    base = {"wifi": False, "ota": False, "hostname": "", "address": "", "password": "", "transport": "",  # v1.32: hostname  # v1.33: transport usb, wlan oder leer (noch nicht gewaehlt)
            "ip_mode": "dhcp", "ip": "", "gateway": "", "mask": "255.255.255.0", "dns1": "", "dns2": ""}  # v1.12
    # Vorgabe fuer Blaetter ohne eigene Werte: die alten Einstellungen der Installation (bis 3.39)  # v1.19 (entfallen)
    # legacy = {k: store[k] for k in ("wifi", "ota", "hostname", "address") if k in store}  # v1.19 (entfallen)
    legacy = _read_area_defaults()  # v1.19: Vorgabe fuer Blaetter ohne eigene Werte: die des Arbeitsbereichs
    values = base | legacy | (own if isinstance(own, dict) else {})
    values["hostname"] = values.get("hostname") or ("mobaledlib" if isinstance(own, dict) else _proposed_hostname(sheet))  # v1.32: vorhandene Namen bleiben
    passwords = store.get("passwords") if isinstance(store.get("passwords"), dict) else {}
    values["password"] = passwords.get(values["hostname"].lower()) or (store.get("password", "") if not isinstance(own, dict) else "")
    return values


def save_settings(settings, sheet=None):
    import json
    import userdata

    hostname = settings["hostname"].strip() or "mobaledlib"
    if hostname and not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?", hostname):
        raise ValueError("Hostname: 1 bis 63 Buchstaben, Ziffern oder Bindestriche.")
    if settings["ota"] and not re.fullmatch(r"[!-~]{1,64}", settings["password"]):
        raise ValueError("Für OTA bitte ein Passwort mit 1 bis 64 druckbaren ASCII-Zeichen eingeben.")
    net = {}  # v1.12
    if settings.get("wifi") and settings.get("ip_mode") == "static":  # v1.12: Eingaben pruefen und bereinigt speichern
        net = validate_network(settings)  # v1.12
    settings = dict(settings, hostname=hostname, address=settings["address"].strip(),
                    ota=bool(settings["wifi"] and settings["ota"]))  # v1.12
    for key in NET_KEYS:  # v1.12
        settings[key] = str(settings.get(key, "")).strip() if key not in net else net[key]  # v1.12
    if settings.get("ip_mode") != "static":  # v1.12
        settings["ip_mode"] = "dhcp"  # v1.12
    sheet = sheet or _sheet()
    store = _read_store()
    passwords = dict(store.get("passwords") if isinstance(store.get("passwords"), dict) else {})
    if settings["password"]:
        passwords[hostname.lower()] = settings["password"]
    store["passwords"] = passwords
    if store.get("password") and store.get("hostname"):  # altes Einzelpasswort (bis 3.39) gehoert zum damaligen Hostnamen
        passwords.setdefault(str(store["hostname"]).lower(), store["password"])
        store["passwords"] = passwords
    store.pop("password", None)  # altes Einzelpasswort: jetzt je Geraet
    own = {k: settings[k] for k in ("wifi", "ota", "hostname", "address") + NET_KEYS}  # v1.12
    own["transport"] = settings.get("transport") or "" if own["ota"] else "usb"  # v1.33: ohne OTA geht nur USB
    # if sheet is not None:  # v1.19 (entfallen)
    #     sheet.esp32_wlan = own  # v1.19 (entfallen)
    #     for key in ("wifi", "ota", "hostname", "address"):   # Vorgabe fuer neue Blaetter (ohne Adresse)  # v1.19 (entfallen)
    #         if key != "address":  # v1.19 (entfallen)
    #             store[key] = own[key]  # v1.19 (entfallen)
    #     store.pop("address", None)  # v1.19 (entfallen)
    # else:  # v1.19 (entfallen)
    #     store.update(own)  # v1.19 (entfallen)
    if sheet is not None:  # v1.19
        before = getattr(sheet, "esp32_wlan", None)  # v1.32
        if isinstance(before, dict) and before.get("device") and all(before.get(k) == own[k] for k in ("hostname", "address")):  # v1.32: anderer Name oder andere Adresse: vielleicht ein anderes Geraet
            own["device"] = before["device"]  # v1.32
        sheet.esp32_wlan = own  # v1.19
        defaults = {k: own[k] for k in ("wifi", "ota", "hostname")}  # v1.19: Vorgabe fuer neue Blaetter dieses Arbeitsbereichs (ohne Adresse)
    else:  # v1.19
        defaults = {k: own[k] for k in DEFAULT_KEYS}  # v1.19
    store.pop("address", None)  # v1.19
    _write_json(_area_dir()[0], DEFAULTS_FILE, defaults)  # v1.19: WLAN/OTA nicht mehr global (galt sonst in allen Arbeitsbereichen)
    # directory = Path(userdata.data_dir())  # v1.19 (entfallen: _write_json)
    # with tempfile.NamedTemporaryFile(mode="w", encoding="utf8", dir=directory, delete=False) as file:  # v1.19 (entfallen)
    #     path = Path(file.name)  # v1.19 (entfallen)
    #     json.dump(store, file)  # v1.19 (entfallen)
    # try:  # v1.19 (entfallen)
    #     path.replace(directory / "esp32-ota.json")  # v1.19 (entfallen)
    # finally:  # v1.19 (entfallen)
    #     path.unlink(missing_ok=True)  # v1.19 (entfallen)
    _write_json(userdata.data_dir(), "esp32-ota.json", store)  # v1.19: Passwoerter je Geraet bleiben global (gehoeren zum Rechner)


def current_wifi(port):  # v1.34
    """Das im ESP32 gespeicherte WLAN: (Name, IP-Adresse, gefundene WLANs). Ist er verbunden, wird nicht gesucht. Das Passwort gibt die Firmware nicht heraus. Eine ältere Firmware nennt keinen Namen."""
    saved = {}
    networks = wifi_usb(port, saved=saved)
    return saved.get("ssid", ""), saved.get("ip", ""), networks


def _read_saved_wifi(device, saved):  # v1.34
    """Gespeichertes WLAN abfragen und kurz warten, bis der ESP32 nach dem Neustart verbunden ist. Trägt ssid und ip in saved ein."""
    import time
    start = time.monotonic()
    while time.monotonic() < start + (8 if saved.get("ssid") else 3):
        device.write(b"!MLLWIFI INFO\n")
        answer = time.monotonic() + 1
        while time.monotonic() < answer:
            parts = device.read_until(size=512).decode("ascii", errors="ignore").split()
            if len(parts) == 4 and parts[:2] == ["!MLLWIFI", "SAVED"]:
                saved["ssid"] = "" if parts[2] == "-" else bytes.fromhex(parts[2]).decode("utf8", errors="replace")
                saved["ip"] = "" if parts[3] == "0.0.0.0" else parts[3]
                if saved["ip"] or not saved["ssid"]:
                    return


def wifi_usb(port, ssid=None, password="", saved=None):  # v1.34
    """Scan or configure Wi-Fi through the ESP32's USB serial port."""
    import ipaddress
    import time
    import serial

    if not re.fullmatch(r"COM[1-9][0-9]*|/dev/[A-Za-z0-9_.-]+", port, re.IGNORECASE):
        raise ValueError("Bitte zuerst den USB-Port des ESP32 auswählen.")
    command = "!MLLWIFI SCAN"
    if ssid is not None:
        name, key = ssid.encode("utf8"), password.encode("utf8")
        if not 1 <= len(name) <= 32 or len(key) > 64 or b"\0" in name + key:
            raise ValueError("Ungültiger WLAN-Name oder WLAN-Schlüssel.")
        command = f"!MLLWIFI JOIN {name.hex()} {key.hex()}"

    import serial_transport as transport  # v1.18
    device = transport.open_port(serial, port, False, timeout=0.4, write_timeout=2)  # v1.18: DTR und RTS vor open() aus (gemeinsam mit web_serial); die Verbindung wird unten vom with-Block geschlossen
    networks = {}
    with device:
        # v1.01: Beim Oeffnen des Anschlusses startet der ESP32 oft neu (CP210x/Windows). Bis er wieder laeuft,
        # gehen gesendete Zeichen verloren. Deshalb zuerst auf das Ende des Starts warten und den Scan-Befehl wiederholen,
        # bis die erste Antwort kommt. JOIN wird nur einmal gesendet (er wuerde bei jeder Wiederholung neu verbinden).
        received = []
        try:                                                        # v1.03: Neustart ueber RTS (EN-Leitung), DTR bleibt aus (GPIO0 = normaler Start)
            transport.pulse_esp32_reset(device)  # v1.18: DTR aus, RTS 150 ms an, dann aus
        except (OSError, ValueError, serial.SerialException):
            pass
        boot_end = time.monotonic() + 3.0                          # Start des ESP32 mitlesen (ROM-Meldungen, Firmware, Abstuerze)
        while time.monotonic() < boot_end:
            raw = device.read_until(size=512)
            if raw:
                received.append(raw)
                logging.getLogger("webmobaledlib.arduino").info("WLAN-USB %s Start: %r", port, raw[:200])
        device.reset_input_buffer()
        if saved is not None:  # v1.34
            _read_saved_wifi(device, saved)
            if saved.get("ip"):
                return []
        start = time.monotonic()
        deadline = start + (35 if ssid is not None else 25 if saved is None else 15)  # v1.34
        next_send = start
        answered = False
        while time.monotonic() < deadline:
            now = time.monotonic()
            if now >= next_send and not answered:
                device.write(command.encode("ascii") + b"\n")
                next_send = now + (1e9 if ssid is not None else 6)
            raw = device.read_until(size=512)
            line = raw.decode("ascii", errors="ignore").strip()
            if raw:
                received.append(raw)
                logging.getLogger("webmobaledlib.arduino").info("WLAN-USB %s empfangen: %r", port, raw[:200])
            if line.startswith("!MLLWIFI"):
                answered = True
            if line.startswith("!MLLWIFI ERROR "):
                raise ValueError(line[len("!MLLWIFI ERROR "):])
            if ssid is not None and line.startswith("!MLLWIFI IP "):
                return str(ipaddress.IPv4Address(line.split()[-1]))
            if ssid is None and line == "!MLLWIFI DONE":
                return sorted(networks.items(), key=lambda item: (-item[1], item[0]))
            if ssid is None and line.startswith("!MLLWIFI NET "):
                _, _, signal, encoded = line.split()
                name = bytes.fromhex(encoded).decode("utf8", errors="replace")
                networks[name] = max(networks.get(name, -128), int(signal))
    got = b"".join(received)[-300:]
    logging.getLogger("webmobaledlib.arduino").warning("WLAN-USB %s: keine gueltige Antwort, empfangen: %r", port, got)
    raise ValueError("Keine Antwort über USB. USB-Port und Firmware mit WLAN-USB-Einrichtung prüfen. "
                     + ("Vom ESP32 empfangen: " + repr(got.decode("ascii", errors="replace")) if got else "Vom ESP32 kam nichts."))
