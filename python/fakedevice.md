# Fake-Gerät (Testwerkzeug für webMLL)

Nur für den Testordner. Nicht Teil eines Pull Requests.

Das Fake-Gerät spielt einen Nano, einen ESP32, einen ESP32-S3 oder einen Pico am seriellen Anschluss vor. Damit lassen sich Verbinden, Identifikation und der Upload testen, ohne echtes Gerät. Es gibt drei Dateien:

| Datei | Zweck |
|---|---|
| `fake_geraete.py` | Das Gerät selbst: STK500 (Nano, avrdude), ROM-Bootloader (ESP32, esptool), `~MLLINFO`/`~MLLCFG` (Anwendung, einschließlich Konfigurationsübertragung) |
| `fake_start.py` | Startet ein Fake an einem COM-Port, für webMLL und avrdude von Hand |
| `test_fake_geraete.py` | Automatische Tests (`python -m unittest test_fake_geraete`) |

## 1. Einmalige Einrichtung: com0com

Ein COM-Paar verbindet zwei virtuelle Ports. Das Fake hängt an einem Ende, webMLL oder avrdude am anderen Ende.

**Installation** (einmal, braucht Administratorrechte):

1. Quelle: SourceForge, Projekt com0com, Datei `com0com-3.0.0.0-i386-and-x64-signed.zip` (Version 3.0.0.0).
2. Zip entpacken. Für Windows 64 Bit: `Setup_com0com_v3.0.0.0_W7_x64_signed.exe`.
3. Signatur prüfen (Herausgeber CyberCircuits):
   ```powershell
   Get-AuthenticodeSignature 'C:\Pfad\Setup_com0com_v3.0.0.0_W7_x64_signed.exe' | Select-Object Status, SignerCertificate
   ```
   Status muss `Valid` sein.
4. Installieren, als Administrator, ohne Dialog:
   ```powershell
   Start-Process -FilePath 'C:\Pfad\Setup_com0com_v3.0.0.0_W7_x64_signed.exe' -ArgumentList '/S' -Verb RunAs -Wait
   ```
   Danach liegt `setupc.exe` in `C:\Program Files (x86)\com0com`.

**Ein Paar anlegen** (als Administrator, aus dem Ordner von `setupc.exe`, sonst findet es die INF-Datei nicht):
```powershell
Start-Process -FilePath 'cmd.exe' -ArgumentList '/c cd /d "C:\Program Files (x86)\com0com" && setupc.exe install PortName=COM40 PortName=COM41 > "%TEMP%\setupc.log" 2>&1' -Verb RunAs -Wait -WindowStyle Hidden
```
Die Ports müssen frei sein. Vorher prüfen:
```powershell
Get-CimInstance Win32_SerialPort | Select-Object DeviceID, Name
```

**Prüfen:**
```powershell
Get-CimInstance Win32_SerialPort | Where-Object { $_.DeviceID -in 'COM40','COM41' } | Select-Object DeviceID, Name
```
Der Name enthält `com0com`. In den Logs von webMLL erscheinen die Ports als `com0com (virtuell)`; der genaue Gerätename ist nicht nachgeprüft.

**Hinweise zu com0com:**
- Im Gerätemanager erscheinen die Ports nicht immer unter „Anschlüsse (COM & LPT)“. Dann „Ausgeblendete Geräte anzeigen“ einschalten oder die PowerShell-Abfrage oben nehmen.
- pyserial (`serial.tools.list_ports`) zählt die Ports nicht auf. Die Ergänzung über die Registry (Schlüssel SERIALCOMM) ist in dieser Kopie **nicht** in `proggen/M07_COM_Port.py` enthalten: `test_com0com_ports` schlägt deshalb fehl (siehe Abschnitt 4). Woher webMLL die com0com-Ports im Log bezieht, ist nicht geklärt. Die Ports werden nach dem Kontrollkästchen „Unbekannte Ports zeigen“ angeboten (Quelle: `pattgen/Select_COM_Port_UserForm*.py`).
- Entfernen: `setupc.exe list` zeigt die Nummern der Paare. Dann `setupc.exe remove <Nummer>` als Administrator. Die Nummer vorher prüfen.

## 2. Ein Gerät starten

Im Testordner, in einem eigenen PowerShell-Fenster:

```powershell
python fake_start.py --type nano_new --port COM40
```

Die Arten:

| `--type` | Gerät |
|---|---|
| `nano_old` | Nano mit altem Bootloader (57600 Baud) |
| `nano_new` | Nano mit neuem Bootloader (115200) |
| `nano_full` | Nano, Full (Bootloader 108.1) |
| `esp32` | ESP32 |
| `esp32s3` | ESP32-S3 |
| `esp32_ohne_cfg` | ESP32 ohne dynamische Konfiguration |
| `pico` | Pico mit LichtMaschine-Firmware (Identifikation und Konfiguration); mit `--fw` eine andere Firmware, kein Upload |
| `stumm` | Gerät antwortet nie |

Weitere Schalter:
- `--ver 6.36`: Firmware-Version, die das Fake meldet.
- `--sig <16 Zeichen>`: Signatur der Firmware (ESP32/S3/Pico). Ohne Angabe wird sie beim Start aus `Configuration/dyn/mllcfg.bin` gelesen (Offset 36), sonst `FAKE`. Ohne `--sig` übernimmt das Fake die Signatur aus der Datei erneut, **nachdem ein Upload Flash beschrieben hat** (beim RTS-Reset danach); die gespeicherte Konfiguration ist dann gelöscht. Das blosse Öffnen durch webMLL ändert die Signatur nicht. Die Firmware verlangt dieselbe Signatur im Konfigurationskopf. Stimmt sie nicht, lädt webMLL das ganze Programm hoch oder meldet „Konfiguration nicht übertragen“. Beim Start zeigt das Fake die verwendete Signatur an. **Weg „Firmware weicht ab, Programm wird hochgeladen“ prüfen:** Fake mit `--sig` und einer anderen Signatur starten (zum Beispiel `--sig 0000000000000000`) oder die Datei `mllcfg.bin` nach dem Start des Fake neu erzeugen lassen und das Fake nicht neu starten.
- `--fw <Typ>` (nur `--type pico`): der Typ, den das Fake auf `~MLLINFO` meldet; der Wert wird ungeprüft übernommen. Standard `LICHTMASCHINE`. Beispiele: `--fw PICOSERVO` (Servo-Software: `~MLLINFO type=PICOSERVO ver=...`), `--fw MEINGERAET` (`~MLLINFO type=MEINGERAET platform=PICO ver=...`). Jede andere Firmware als `LICHTMASCHINE` hat keine Konfiguration (`~MLLCFG` und die anderen `~`-Befehle antworten `~MLLERR cmd`) und keine Startmeldung auf `#?`. Der Wert darf kein Leerzeichen enthalten (das trennt die Felder der Antwort).
- `--boot`: Pakete des Bootloaders als Hex ausgeben. Ohne den Schalter erscheint der übrige Verkehr, der Bootloader bleibt still.
- `--guru`: ESP32 (nur die ESP32-Arten) meldet nach der ersten Antwort auf `~MLLINFO`/`~MLLCFG` eine Absturzmeldung (Guru Meditation) und bleibt danach stumm. Zum Test der Fehlerbehandlung.
- Startmeldung (Nano und ESP32/S3): `,20 1` (LEDs je Kanal, vom Nutzer genannt). webMLL liest daraus „Summe 20 (höchste LED-Nummer 19)“, nicht 21. Ob das so gewollt ist, ist offen. Die Zahlen stehen fest im Fake (`fake_geraete.py`), nicht als Schalter.
- `--boot-window 600`: Bootloader-Fenster in Sekunden. Nur zum Testen. Standard 1,0 s.

**Ausgabe:** Der Verkehr erscheint als Hexdump, 16 Bytes je Zeile, dahinter die ASCII-Zeichen:
```
<- 0000  20 21 22 23 24 25 26 27 28 29 2a 2b 2c 2d 2e 2f   !"#$%&'()*+,-./
```
`<-` ist vom PC zum Fake, `->` ist die Antwort. Strg+C beendet das Fake.

**Beenden:** Strg+C, Strg+Pause oder SIGTERM beenden das Fake sauber und entfernen seinen Eintrag in `com0com_test_namen.json` (geprüft mit Strg+Pause über COM42/COM43). Wird der Prozess hart beendet (Fenster schließen, `Stop-Process -Force`), bleibt der Eintrag stehen und webMLL zeigt das Gerät weiter an; das nächste Fake auf demselben Paar überschreibt ihn. Endet die Schleife des Fake mit einem Fehler, steht der Traceback in der Ausgabe und das Programm endet mit Rückgabewert 1 (vorher blieb ein stummer Prozess zurück). Lässt sich der Anschluss nicht öffnen (belegt, nicht vorhanden), steht das im Klartext da.

**Verhalten nach dem Start:**
- Nano: Ein DTR-Reset (webMLL macht das beim Verbinden und Hochladen) öffnet das Bootloader-Fenster. Die Meldung „DTR-Reset erkannt“ erscheint dann. DTR kommt über com0com am anderen Ende als DSR an (so im Code umgesetzt; ein eigener Test dafür fehlt). Auch der ESP32 setzt sich bei DTR zurück (Auto-Reset-Schaltung), der Pico und das stumme Gerät nicht.
- Baudrate: com0com meldet die Baudrate der Gegenseite nicht (gemessen: das Fake sieht immer 115200, auch bei Datenaustausch mit 57600; `EmuBR` wirkt nicht). Das Fake prüft sie deshalb nicht, und der Bootloader antwortet auf jede Baudrate. Die Baudrate in webMLL kommt stattdessen aus der Art: Das Fake schreibt die Art (`nano_old`, `nano_new`, `nano_full`) in `com0com_test_arten.json` im Datenordner, webMLL liest sie. Die Bootloader-Abfrage läuft wie bei einem echten Nano und liefert Firmware und Signatur; die Baudrate meldet webMLL nach der Art (`nano_old` 57600, sonst 115200). Die Prüfung der Baudrate gilt nur in den Prozess-Tests (`FakeBus`/`FakePort`).
- Das Bootloader-Fenster verlängert sich bei jedem Paket. Ist der Nano im Bootloader, wartet das Fake 5 ms je Paket (simuliert das Schreiben ins Flash).
- ESP32: Der ROM-Bootloader läuft bei esptool-Verkehr (SLIP-Rahmen). Auch dort wartet das Fake 5 ms je Paket.
- ESP32 nach dem Hochladen: esptool setzt den Chip über RTS zurück (com0com: RTS kommt am Fake als CTS an). Das Fake verlässt dann den ROM-Modus und meldet `rst:...`, sonst antwortet es nicht auf `~MLLCFG INFO`. Meldung: „RTS-Reset erkannt“. Das gilt nur, wenn esptool-Verkehr vorausging (ROM-Modus aktiv oder Flash beschrieben); ein RTS-Wechsel beim blossen Öffnen durch webMLL setzt das Fake nicht zurück. Diese Stelle ist nur per Code gelesen und im Test auf Funktionsebene geprüft, nicht mit einem echten Upload über COM40/COM41.
- Pico: Ein DTR-Wechsel setzt ihn nicht zurück. Mit `--fw` meldet er eine andere Firmware (siehe oben). Ein Pico im Bootmodus (1200-Baud-Berührung, Laufwerk `RPI-RP2`) lässt sich über com0com **nicht** nachbilden: Die Baudrate der Gegenseite ist nicht sichtbar (gemessen auf COM42/COM43), und das Schließen des Ports unterscheidet sich nicht von einem normalen Schließen. In den Prozess-Tests (`FakePort`) gibt es das: Schließen mit 1200 Baud setzt `bootsel` (kein Anschluss mehr) bis `bootsel_verlassen()`. Zum Testen der Konfiguration ohne Upload den Pico mit passender Signatur starten: webMLL soll die Firmware dann als passend erkennen, den Upload überspringen und nur die Konfiguration übertragen (nur im Code von `M42_Dyn_Config.py` gelesen, nicht mit einem Lauf von webMLL geprüft).

## 3. Mehrere Geräte gleichzeitig

Jedes Fake braucht ein eigenes COM-Paar und einen eigenen Prozess.

1. Pro Gerät ein Paar anlegen, zum Beispiel:
   - Paar 1: `COM40` (Fake) und `COM41` (webMLL oder avrdude)
   - Paar 2: `COM42` (Fake) und `COM43` (webMLL oder avrdude)
   Jeder Aufruf von `setupc.exe install` legt ein neues Paar an. Die Nummern vorher mit `Get-CimInstance Win32_SerialPort` prüfen.
2. Jedes Fake in einem eigenen Fenster starten:
   ```powershell
   python fake_start.py --type nano_new --port COM40
   python fake_start.py --type esp32 --port COM42
   ```
3. webMLL oder avrdude sprechen jeweils mit dem anderen Ende (COM41, COM43).

**Grenzen:**
- Pro Port nur ein Programm. Ein zweites Programm am selben Ende blockiert den Anschluss.
- webMLL zeigt alle Ports, die es findet. Die Geräte sind dann über ihre Nummer unterscheidbar.
- Es gibt kein eingebautes „Gerät an Port X ändern“. Für einen anderen Gerätetyp das Fake-Fenster neu starten.

**In den automatischen Tests** braucht es keine COM-Paare. `FakeBus` hält mehrere Geräte in einem Prozess:
```python
bus = FG.FakeBus()
bus.add("COM7", "nano_new")
bus.add("COM25", "esp32")
```
Die Tests patchen dann `serial.Serial`, so dass jeder Anschlussname das passende Fake bekommt. `FakePort` verhält sich dabei wie `serial.Serial`: Mit Anschlussname und Baudrate im Aufruf wird sofort geöffnet, DTR und RTS sind nach dem Öffnen an (ein Nano setzt sich dabei zurück, ein ESP32 auch), es gibt `with`. `bus.add("COM9", "pico", fw="PICOSERVO")` wählt die Firmware des Pico.

## 4. Tests

```powershell
cd 'C:\Users\Jürgen\Documents\Arduino\MobaLedLib\webMLL'
python -m unittest test_fake_geraete
python -m unittest test_com0com_ports
```

Der Stand (Windows, 19.12.2026): `test_fake_geraete` 62 Tests, OK. Dieselben Fakes nutzen `test_serial_transport` (69 Tests), `test_dyn_config_wlan` (23) und `test_schon_uebertragen` (7): alle OK. `test_com0com_ports` 6 Tests: 5 Fehler (`M07` hat `_read_serialcomm` und `_com0com_zusatz` nicht), 1 übersprungen (Stand der früheren Prüfung, nicht erneut ausgeführt). Der Test ist also rot, bis die Registry-Ergänzung in `M07_COM_Port.py` steht oder der Test angepasst wird.

Die Tests prüfen:
- Nano: Identifikation (alter, neuer und Full-Bootloader), Verbinden, STK500-Programmierbefehle, Signatur, LEAVE.
- ESP32 und S3: `~MLLINFO`, `~MLLCFG`, ROM-Protokoll (Sync, Chip-Erkennung, Flash, MD5, falsche Prüfsumme).
- Konfigurationsübertragung: `~MLLCFG BEGIN`, `DATA`, `END`, `ABORT` mit Länge, CRC32 und Signatur im Kopf. Danach liefert `~MLLCFG INFO` die gespeicherte Konfiguration (`cfg`, `valid`). Der Test `KonfigurationUebertragung` nutzt `DC.send_blob` aus `headless_dyn_config.py`.
- ESP32-Download mit dem echten esptool (über `socket://`, ohne COM-Paar).
- Treue zur Firmware (`LEDs_AutoProg/MLLAdminCommunication.h`, `MLLDynConfig.h`): Befehle werden exakt verglichen (`~MLLINFO ` mit Leerzeichen ergibt `~MLLERR cmd`), Zeilen über 259 Zeichen ergeben `~MLLERR line`, `~MLLIDENT` nur mit 1 oder 0, ohne Konfiguration beantwortet jede `~MLLCFG`-Zeile `MLLCFG not supported`, `BEGIN`/`DATA` lesen Zahlen wie `strtoul` und prüfen in der Reihenfolge der Firmware, der Neustart nach `END` meldet `SW_CPU_RESET`.
- ROM-Protokoll: Grenzen des Flash, Fehlercodes (0x05, 0x06, 0x08, 0x0B), komprimiertes Schreiben (`FLASH_DEFL_*`) mit MD5.
- Pico: Firmwaretyp (`fw`), 1200-Baud-Berührung in `FakePort`; TCP-Brücke mit mehreren Verbindungen; Hilfen in `fake_start.py` (Signatur nur nach beschriebenem Flash, Prüfung der Argumente, nicht zu öffnender Anschluss).
- Das Bootloader-Fenster verlängert sich bei jedem Paket.

## 5. Was das Fake nicht kann

- Keine echte Hardware. Zeitverhalten, Stromversorgung und Fehler auf der Leitung fehlen.
- Der Nano-Upload mit dem echten avrdude über COM-Paare ist nicht durchgehend getestet. Der avrdude-Test über TCP (`net:`) scheitert unter Windows.
- Das Bootloader-Fenster von 1,0 s ist eine Annahme aus meiner Erinnerung an optiboot, nicht gemessen.
- Flash-Größe und Fuses sind vereinfacht: Fuses und Locks liefert das Fake als 0.
- Der Pico-Upload über das Laufwerk `RPI-RP2` fehlt. Ebenso der Neustart des Pico, bei dem sein USB-Anschluss kurz verschwindet (nach `~MLLCFG END` bleibt der Anschluss im Fake bestehen).
- Zeitverhalten der Firmware fehlt: die Zeilenzeitgrenze (1 s ohne Zeilenende ergibt `~MLLERR line`) und die Neustartverzögerung nach `~MLLCFG OK` (ESP32 750 ms, Pico 300 ms). Das Fake startet sofort neu.
- Boot-Meldungen sind vereinfacht (ESP32 `rst:0x1 (POWERON)` und `rst:0xc (SW_CPU_RESET)`, auch beim S3; nicht mit echter Hardware verglichen).
- Die Konfigurationsübertragung prüft nur Länge, CRC32 und Signatur. Die Prüfung der Kopffelder in der Firmware (`MllCfgParseHeader`) fehlt. Ein Kopf mit richtiger Signatur, aber falschen Feldern wird angenommen.
- Speicher: Die Konfiguration bleibt beim Reset erhalten. Freier Platz im Dateisystem ist mit 1310720 Bytes angenommen, nicht gemessen.
- Die Stub-Variante von esptool ist nicht getestet, nur `--no-stub`.
- Die Angaben zur Quelle und zur Signatur von com0com (Abschnitt 1) habe ich nicht nachgeprüft.
- Linux und macOS sind nicht geprüft.
