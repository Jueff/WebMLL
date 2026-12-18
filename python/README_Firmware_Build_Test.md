# Firmware-Build-Test

`test_firmware_build.py` baut die Firmware-Varianten von MobaLedLib mit PlatformIO und prüft, dass jede Variante fehlerfrei kompiliert. Der Test erzeugt dafür die Kopfdatei `LEDs_AutoProg.h` über den Headless-Generator (ohne Excel und ohne Oberfläche), startet `pio run` und prüft das Ergebnis.

## Voraussetzungen

- Python 3.13 (Windows oder Linux)
- PlatformIO Core mit `pio` im `PATH` (fehlt `pio`, werden die Builds übersprungen)
- Der Ordner `python/` des Repositorys, mit `headless/`, `proggen/`, `csv/` und `Boards/`
- Internetzugang beim ersten Lauf, damit PlatformIO die Plattformen und Werkzeuge nachladen kann

## Was getestet wird

Für jede Variante wird geprüft:

- Die Kopfdatei enthält das Protokoll (`USE_PROTOCOL_DCC` usw.) und die Option (DMX, Selectrix, LNet, CAN, OTA).
- Mit schnellem Upload entsteht eine getrennte Konfigurationsdatei (`MLL_DYNAMIC_CONFIG`, `mllcfg.bin`). Ohne schnellen Upload darf keine entstehen.
- `pio run` baut ohne Fehler, und die Firmware-Datei ist vorhanden.
- Bei OTA passt die Firmware in den OTA-Steckplatz der Partitionstabelle.

Varianten:

| Platine | Varianten |
|---|---|
| Nano (`nano_new`, `nano_old`, `nano_full`) | DCC ohne schnellen Upload |
| Pico (`pico_v1`, `pico_schnell`) | DCC ohne und mit schnellem Upload |
| ESP32 | DCC ohne und mit schnellem Upload, mit OTA, mit DMX, Selectrix, LNet und CAN |
| ESP32-S3 | DCC ohne und mit schnellem Upload, mit OTA |
| Konfigurationen | jede Datei in `testConfigurations/*.MLL_pgf` mit Variante `schnell` |

Die Konfigurationen werden in ein DCC-Blatt geladen. Die Platine kommt aus der Zeile `Board` in der Datei, nicht aus dem Blatt.

## Starten

Alle Befehle im Ordner `python/` ausführen.

**Alles, parallel (Standard):**

```powershell
python test_firmware_build.py
```

Der Lauf teilt die Tests in drei Gruppen: Nano und Pico, ESP32 ohne S3, ESP32-S3 mit den Konfigurationen. Jede Gruppe läuft als eigener Prozess mit eigenem Build-Ordner. Am Ende steht je Gruppe eine Zusammenfassung, die Protokolle liegen im Temp-Ordner unter `mll_fw_logs_*`.

**Alles, nacheinander:**

```powershell
python test_firmware_build.py --seriell
```

**Einzelne Gruppen oder Tests (immer nacheinander):**

```powershell
python test_firmware_build.py -k esp32s3
python test_firmware_build.py test_nano_new
python test_firmware_build.py -v -k konfig
```

Mit `-v` steht bei jedem Test das Ergebnis in einer eigenen Zeile.

## Dauer

Gemessen am 18.12.2026 mit warmen Build-Ordnern:

- seriell: rund 640 s (etwa 11 Minuten)
- parallel: rund 480 s (etwa 8 Minuten)
- Einzeltest: etwa 10 s (Nano) bis 65 s (ESP32-S3); die Konfiguration rund 110 s

Der allererste Lauf dauert deutlich länger, weil PlatformIO Werkzeuge und Bibliotheken nachlädt und das Framework übersetzt.

## Build-Ordner

Die Builds liegen im Temp-Ordner unter `mll_fw_build_cache` (parallel: mit Suffix `_A`, `_B`, `_C`). Sie bleiben zwischen den Läufen erhalten, damit unveränderte Teile nicht neu übersetzt werden. Zum Zurücksetzen den Ordner löschen; der nächste Lauf baut dann wieder alles.

## Eigene Konfiguration testen

Eine `.MLL_pgf`-Datei in den Ordner `testConfigurations/` legen. Der Test nimmt sie beim nächsten Lauf automatisch mit, als `test_konfig_<Dateiname>_schnell`. Die Datei muss eine Zeile `Board` mit einem `--board`-Eintrag enthalten (also aus einem Blatt mit Protokoll DCC exportiert sein).

## Was nicht geprüft wird

- Das Hochladen auf eine echte Platine und der Betrieb der Firmware
- OTA-Hochladen über das Netzwerk
- macOS und Raspberry Pi

## Bekannte Einschränkungen

- Die Gruppe ESP32-S3 läuft nacheinander, weil die Konfigurationstests dieselbe Umgebung `esp32s3` benutzen.
- In der Anwendung ist der OTA-Build für ESP32-S3 fest auf die Umgebung `esp32` eingestellt (`headless_esp32_ota.build_platformio_project`). Der Test ist davon nicht betroffen, er baut die S3-OTA-Firmware mit `esp32s3`.
