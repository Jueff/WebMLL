*Datei-Version: 1.05 (2026-12-31), gilt für Version 7.29*

# Fake-Gerät (Testwerkzeug für webMLL)

Testwerkzeug für Entwickler. Für den normalen Betrieb von webMLL wird es nicht gebraucht: Ohne com0com und ohne gestartetes Fake ändert sich nichts.

Das Fake-Gerät spielt jedes von webMLL unterstützte Gerät am seriellen Anschluss vor: die LichtMaschinen (Nano, Uno, ESP32, ESP32-S3, Pico), die Sound- und Servo-Module, das S88 Gateway, den Zugzielanzeiger, den Sicherungsverteiler PRO, den Tiny-UniProg und den rechten Arduino der Hauptplatine (DCC, Selectrix, LNet), jeweils mit alten und neuen Firmwareständen. Damit lassen sich Verbinden, Identifikation und der Upload testen, ohne echtes Gerät. WLAN und OTA gibt es nicht. Die Dateien:

| Datei | Zweck |
|---|---|
| `fake_geraete.py` | Das Gerät selbst: STK500 (Nano, avrdude), ROM-Bootloader (ESP32, esptool), `~MLLINFO`/`~MLLCFG` (Anwendung, einschließlich Konfigurationsübertragung), Lernen aus dem Upload |
| `fake_firmware.py` | Katalog: Geräte, Firmwarestände, Wortlaut der Meldungen, Störungen; liest die Meldungen aus einem hochgeladenen Programm |
| `fake_start.py` | Startet ein Fake an einem COM-Port, für webMLL, avrdude und esptool von Hand |
| `test_fake_geraete.py`, `test_fake_firmware.py` | Automatische Tests (Protokolle; Geräte, Stände und Störungen) |

## 0. Wozu die Fakes gut sind

**Für Entwickler:**
- **Ohne Hardware testen.** Verbinden, Gerätesuche, Hochladen und Konfiguration lassen sich ohne Platine und USB-Kabel prüfen. Die automatischen Tests laufen in weniger als einer Minute und brauchen keine COM-Paare.
- **Fehler nachstellen.** Ein Bericht wie „der Pro wird nicht erkannt“ wird zum Fake mit der gleichen Firmware, dem gleichen Stand und der gleichen Störung (`--device`, `--bootmessage`, `--bootloader`, `--fault`). So muss man nicht auf das Gerät des Anwenders warten.
- **Verschiedene Firmwarestände in einem Lauf.** Mit V0 bis V2 prüft man, ob webMLL ältere Geräte richtig einordnet, ohne alte Platinen zu besitzen.
- **Mehrere Geräte gleichzeitig.** Mit `FakeBus` stehen in einem Testlauf eine LichtMaschine, ein Sound-Modul und ein ESP32 nebeneinander. Man sieht, wie die Gerätesuche mit mehreren Anschlüssen zurechtkommt.
- **Echte Werkzeuge testen.** avrdude (STK500) und esptool (ROM-Bootloader) sprechen mit dem Fake wie mit dem Gerät. Fehler im Hochladen fallen so vor dem Test an der Platine auf.
- **Hochladen bis zum Ende prüfen.** Mit `--learn` meldet sich das Fake nach dem Upload wie das hochgeladene Programm, mit dessen Version, Datum und LEDs je Kanal. So sieht man, ob webMLL das Gerät danach mit den neuen Angaben erkennt und ob die richtige Datei angekommen ist.
- **Regeln absichern.** Kommt ein neues Gerät in `csv/Lichtmaschinen_prop.json`, schlägt `test_fake_firmware` fehl, bis es ein Fake gibt. So bleibt die Geräteauswahl vollständig.
- **Ohne Risiko für Geräte.** Ein Fake läuft nur auf seinem COM-Paar. Eine echte Lichtmaschine am USB-Anschluss wird dabei nicht angesprochen.

**So setzt man sie ein:**
1. **Automatisch prüfen:** `python -m unittest test_fake_geraete`, `test_fake_firmware`, `test_com0com_ports`. Vor jeder Änderung an der Geräteerkennung laufen lassen.
2. **Einen Fehler nachstellen:** Gerät und Stand des Berichts mit `fake_start.py` starten (Abschnitt 2), dann webMLL mit dem anderen Ende des COM-Paares verbinden und den Ablauf wiederholen.
3. **Ein neues Gerät ergänzen:** Eintrag im Katalog `fake_firmware.py` (Wortlaut der Meldungen aus der Firmware), dann die Tests laufen lassen. Die Tests zeigen, was noch fehlt.
4. **Einen Upload prüfen:** Fake mit altem Stand und `--learn` starten, zum Beispiel `--device lm_nano --bootloader old --bootmessage=V0 --learn`, dann hochladen. Die Ausgabe des Fake nennt die gelernte Meldung (Abschnitt 2, „Vom Upload lernen“).
5. **Mehrere Geräte prüfen:** Ein COM-Paar pro Gerät anlegen (Abschnitt 3) oder im Test `FakeBus` nutzen.

**Grenzen:** Das Fake ersetzt keinen Test an der echten Hardware. Zeitverhalten, Stromversorgung und Fehler auf der Leitung fehlen (Abschnitt 5).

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
- pyserial (`serial.tools.list_ports`) zählt die Ports nicht auf. webMLL ergänzt sie aus der Registry (`serial_transport.list_com_ports`), aber nur, wenn `com0com_test_namen.json` im Datenordner Einträge hat. `fake_start.py` trägt den Anschluss der Gegenseite dort ein.
- Hat am anderen Ende niemand den Anschluss offen, blockiert com0com das Schreiben (gemessen mit COM58/COM59). Das Fake verwirft die Meldung nach 0,5 s und schreibt das in die Ausgabe.
- Entfernen: `setupc.exe list` zeigt die Nummern der Paare. Dann `setupc.exe remove <Nummer>` als Administrator. Die Nummer vorher prüfen.

## 2. Ein Gerät starten

Im Ordner `python`, in einem eigenen PowerShell-Fenster:

```powershell
python fake_start.py --list
python fake_start.py --device picosound --port COM40
python fake_start.py --device lm_nano --port COM42 --bootloader old --bootmessage=V2
python fake_start.py --device lm_esp32 --port COM44 --bootmessage=V1 --learn
```

### Geräte und Firmwarestände

Regel für Entwickler: Alle Argumente von `fake_start.py` (Namen, Werte, Platzhalter) sind englisch.

- `--device` wählt das Gerät.
- `--bootmessage=V0` bis `V2` legt die Form von Bootmeldung und `~MLLINFO` fest. Ab `V2` meldet das Gerät seine Hardware (`hw=`). Jedes Gerät hat alle drei, ohne Angabe gilt `V2` (*).
- `--bootloader old|new|full` gibt es bei allen Geräten mit ATmega: alter (57600), neuer (115200, Standard) oder Full-Bootloader (108.1). Beim Uno gibt es nur `full`. Die Kennung in V2 (`AM328(DA:O)`, `AM328(DA:N)`, `AM328(DE)`) folgt immer dem Bootloader.
- `--variant esp32|s3` gibt es nur bei `lm_esp32`: der Chip (Standard `esp32`).

Die USB-Kennung steht dabei im Datenordner in `com0com_test_usb.json`, und webMLL erkennt das Fake bei der Gerätesuche daran wie ein echtes Gerät (`detectionRules`):

| Gerät | USB-Kennung |
|---|---|
| alle mit Nano | `1A86:7523` (CH340) |
| `lm_uno`, `tinyuniprog` | `2341:0043` |
| `lm_esp32`, `zza` | `10C4:EA60` (CP2102) |
| `lm_esp32 --variant s3` | `1A86:55D3` (CH343, UART-Stecker). Nur mit der Einstellung ESP32-S3 Unterstützung wird er erkannt |
| alle mit Pico | `2E8A:000A` |

- `--usbid VID:PID` setzt eine andere Kennung, zum Beispiel `--usbid 0403:6001` (Nano mit FTDI) oder `--usbid 303A:1001` (ESP32-S3 am USB-Stecker). `--usbid none` trägt keine ein.
- `--linux` trägt die Texte ein, die Linux zu dieser Kennung meldet (Beschreibung, Hersteller, Produkt). VID und PID sind unter Windows und Linux gleich. Der Anschluss heißt weiter `COMn`.

| `--device` | Gerät | dazu |
|---|---|---|
| `lm_nano` | LichtMaschine Classic und Mini | `--bootloader` |
| `lm_uno` | LichtMaschine auf dem Uno | `--bootloader` (nur full) |
| `lm_esp32` | LichtMaschine Pro | `--variant` |
| `lm_pico` | LichtMaschine Pico Zero und MoLLi | |
| `picoservo`, `picosound`, `pico2x3` | Sound- und Servo-Module | |
| `picosoundpro`, `pico2x3pro`, `picocharlieplexing` | neue Module | |
| `s88gateway` | S88 Gateway | |
| `zza` | Zugzielanzeiger | |
| `svp` | Sicherungsverteiler PRO | `--bootloader` |
| `dcc`, `selectrix`, `loconet` | rechter Arduino (DCC, Selectrix, LNet): Startmeldung, ab V1 Antwort auf `#?` und `~MLLINFO` (Right_Arduino_Serial.h) | `--bootloader` |
| `tinyuniprog` | Tiny-UniProg: Programmiergerät für den ATtiny85 auf dem Uno | `--bootloader` (nur full) |

Was die Stände bedeuten:

| | LichtMaschine Nano/Uno | rechter Arduino (Bootmeldung) | alle anderen (`~MLLINFO`) |
|---|---|---|---|
| V0 | Bootmeldung `Ver 1`, keine Antwort auf `#?` | nur der Name | keine Antwort; die LichtMaschinen antworten noch auf `#?` |
| V1 | `AM328` | Name und Version; Antwort auf `#?` und `~MLLINFO` | `type= platform= ver=` |
| V2 | Kennung des Bootloaders, zum Beispiel `AM328(DA:O)` | dazu die Kennung des Bootloaders | dazu `hw=`; LichtMaschine Pro mit `platform=PRO` und `id=` (MAC-Adresse, immer dieselbe), Pico mit `~MLLRESET` |

Der Sicherungsverteiler antwortet in V1 und V2 auch auf `#?`.

Angenommen, weil die Firmware es heute noch nicht sendet: `V2` beim Zugzielanzeiger (`platform=ZZA hw=ESP32`) und beim rechten Arduino (Kennung hinter der Version, zum Beispiel `DCC_Rail_Decoder Serial Version 1.63 AM328(DA:N)`, und `hw=` in der Antwort). `V1` ist beim rechten Arduino die Firmware mit Right_Arduino_Serial.h (DCC 1.63, Selectrix 1.60, LNet 1.30; Versionen aus den HEX-Dateien): Startmeldung mit Version und Antwort `~MLLINFO type=DCC_INTERFACE platform=Classic ver=1.63` auf `#?` und `~MLLINFO`. Die Firmware davor (DCC 1.61, Selectrix 1.5, LNet 1.2) nennt beim Start auch die Version, beantwortet aber nichts: `--bootmessage=V1 --ver 1.61 --fault no_mllinfo`. Ebenso angenommen sind `V0` und `V1` bei `picosoundpro`, `pico2x3pro` und `picocharlieplexing` (sie melden sich seit der ersten Version wie `V2`) und `V0` bei `s88gateway`, `zza`, `svp`, `dcc` und `loconet`.

Der Stand V2 der LichtMaschinen ist in `main` (6.87). Beim Sicherungsverteiler sendet die Firmware in `main` noch kein `hw=`. Ändert sich ein Wortlaut, sind `fake_firmware.py` und `test_fake_firmware.py` anzupassen.

### Vom Upload lernen (`--learn`)

Ab dem ersten Upload meldet sich das Fake wie das hochgeladene Programm, bei V0, V1 und V2. Ohne `--learn` ändert ein Upload die Meldungen nicht. Die Meldungen liest es aus den Texten im empfangenen Flash. Das Programm selbst läuft nicht.

| Gerät | Was es aus dem Programm lernt | Was es aus der Konfiguration des schnellen Updates (`~MLLCFG`) lernt |
|---|---|---|
| Nano, Uno | Bootmeldung, Antwort auf `#?`, beim rechten Arduino auch `~MLLINFO` | nichts, sie haben kein schnelles Update |
| ESP32, ESP32-S3 | `~MLLINFO` mit Version und Chip, Signatur für `~MLLCFG INFO`; ohne schnelles Update auch Bootmeldung und `#?` | Bootmeldung und `#?` mit den LEDs je Kanal |
| Pico | nichts: sein Programm kommt über USB (picotool) oder das Laufwerk `RPI-RP2`, nicht über den COM-Port | Bootmeldung und `#?` mit den LEDs je Kanal; Version und Signatur bleiben die vom Start |

Einzelheiten:

- Erkannt werden die LichtMaschine und beim Nano auch der rechte Arduino (DCC, Selectrix, LNet), unabhängig davon, als was das Fake gestartet wurde. Beim Tiny-UniProg, bei den Pico-Modulen und beim Pico mit V0 gibt es `--learn` nicht.
- ESP32 mit schnellem Update: Nach dem Upload meldet das Fake `LEDs_AutoProg: no configuration` (auf `#?` mit `,0` LEDs), bis die Konfiguration übertragen ist. Kommt ein Programm mit anderer Signatur, ist die gespeicherte Konfiguration weg.
- Die Kennung des Bootloaders, zum Beispiel `AM328(DA:O)`, steht nicht in der Datei, die Firmware fügt sie beim Start ein. Das Fake fügt sie nur ein, wenn das Programm das High-Fuse liest; sie richtet sich nach `--bootloader`.
- Fehlt im Programm der Text mit den LEDs je Kanal, bleibt `#?` ohne Antwort, wie bei der echten Firmware.
- Findet das Fake keine bekannte Meldung, meldet es sich wie bisher und gibt einen Hinweis aus.
- `--fault`, `--mllinfo`, `--start-text` und `--boot-text` gelten weiter. `--ver`, `--leds` und `--sig` gelten nur bis zum Upload.
- Nach einem Neustart des Fake ist der Upload vergessen; es beginnt wieder mit `--bootmessage`.

```powershell
python fake_start.py --device lm_nano --port COM40 --bootloader old --bootmessage=V0 --learn
```

Die Ausgabe des Fake nach einem Upload, hier beim Nano und beim ESP32 mit schnellem Update:
```
Upload: das Fake meldet sich jetzt mit 'LEDs_AutoProg Ver 3: AM328(DA:O) 3.6.0 27.12.26 23:48'
Upload: das Fake meldet sich jetzt mit 'LEDs_AutoProg: no configuration', type=LICHTMASCHINE platform=PRO hw=ESP32 ver=6.87, Signatur f849bfc8f4e392c7
Konfiguration: das Fake meldet sich jetzt mit 'LEDs_AutoProg Ver 3: ESP32 3.6.0 27.12.26 23:59'
```

### Laufender Betrieb der LichtMaschine

Nach dem Verbinden bildet das Fake nach, was webMLL an die LichtMaschine sendet:

| Befehl | Verhalten |
|---|---|
| `#?`, `#L ...`, `#X` | Farbtest: `#?` meldet die Startmeldung, `#L` setzt Farben, `#X` beendet ihn. Wie die Firmware kennt das Fake dazwischen keine `~`-Befehle (`#Unknown cmd:`) |
| `@...` | DCC-Befehl; das Fake gibt Adresse, Richtung und Ausgang aus |
| `?*` | Rückmeldung der Eingänge (`0xD0`), wenn `--inputs` angegeben ist, zum Beispiel `--inputs 10000011` |
| `!...` und Break | Nano und Uno ab V2 geben die Version des rechten Arduino weiter |

`--commversion` legt die Meldung des rechten Arduino fest. Ohne Angabe ist es `!DCCA1.63` (DCC 1.63, Taste loslassen „Automatisch“). Weitere Beispiele: `--commversion !DCCO1.61`, `--commversion "!SX  1.60"`, `--commversion "!LN  1.30"`, `--commversion none` (keiner meldet sich). In PowerShell braucht die Meldung mit Leerzeichen Anführungszeichen. Den Break erkennt `fake_start.py` unter Windows; com0com überträgt ihn (geprüft über COM58/COM59 mit `break_condition`).

### Tiny-UniProg

Das Fake spricht wie `02.Tiny_UniProg.ino` STK500 (`AVR ISP`, 19200 Baud) und hat einen nachgebildeten ATtiny85 im Sockel: Signatur, 8 KB Flash, 512 Byte EEPROM und Fuses. Es beantwortet weder `#?` noch `~MLLINFO`. Die Bootmeldung kommt nur, wenn 0,5 s nach dem Bootloader-Fenster kein Zeichen gekommen ist. `V2` (Kennung hinter der Version) ist angenommen.

```powershell
python fake_start.py --device tinyuniprog --port COM40
avrdude -C avrdude.conf -v -pattiny85 -cstk500v1 -PCOM41 -b19200 -U flash:w:programm.hex:i
```

Nicht nachgebildet: die Taster, die Programmierung mit 12 V und die Meldung der Fuses nach dem Einschalten.

### Fehlende und falsche Meldungen

`--fault <Name>` (mehrfach möglich) verändert die richtige Meldung des Geräts; `--list` zeigt alle Namen. Beispiele:

```powershell
python fake_start.py --device lm_esp32 --port COM40 --fault no_mllinfo
python fake_start.py --device lm_nano --port COM42 --bootloader old --bootmessage=V2 --fault boot_id_wrong
python fake_start.py --device lm_pico --port COM44 --fault wrong_boot_message --fault mllinfo_unknown_type
```

Eigene Texte gehen mit `--mllinfo`, `--start-text` (Antwort auf `#?`) und `--boot-text`: `none` oder die ganze Zeile, zum Beispiel `--mllinfo "~MLLINFO type=X"`. `--boot-text debug` zeigt den Starttext der Pico-Module bei gedrücktem Debug-Taster (ohne ihn starten sie still).

### Arten (`--type`)

Statt `--device` geht weiter `--type` (Hardware) mit `--fw` (Firmware):

| `--type` | Hardware |
|---|---|
| `nano_old`, `nano_new`, `nano_full` | Nano mit altem Bootloader (57600 Baud), neuem (115200) oder Full (108.1) |
| `uno` | Uno (115200) |
| `esp32`, `esp32s3` | ESP32, ESP32-S3 |
| `esp32_no_cfg` | ESP32 ohne dynamische Konfiguration |
| `pico` | Pico |
| `silent` | Gerät antwortet nie |

Weitere Schalter:
- `--ver 6.36`: gemeldete Version. Ohne Angabe die Version des Firmwarestands.
- `--leds 20,1`: LEDs je Kanal in der Startmeldung.
- `--learn`: nach einem Upload die Meldungen des hochgeladenen Programms übernehmen (siehe „Vom Upload lernen“).
- `--no-config`: ESP32/S3/Pico ohne gespeicherte Konfiguration. Ohne den Schalter hat das Fake schon eine gültige Konfiguration (`valid=1`) und meldet die Texte seines Firmwarestands. Ohne Konfiguration meldet es wie die Firmware `LEDs_AutoProg: no configuration`, `#?` mit `,0` LEDs und `valid=0`.
- `--sig <16 Zeichen>`: Signatur der Firmware (ESP32/S3/Pico). Ohne Angabe wird sie beim Start aus `Configuration/dyn/mllcfg.bin` gelesen (Offset 36), sonst `FAKEFAKEFAKEFAKE`. Ohne `--sig` übernimmt das Fake die Signatur aus der Datei erneut, **nachdem ein Upload Flash beschrieben hat** (beim RTS-Reset danach); die gespeicherte Konfiguration ist dann gelöscht. Mit `--learn` kommt sie nach dem Upload aus dem Programm selbst, auch wenn `--sig` angegeben ist. Das blosse Öffnen durch webMLL ändert die Signatur nicht. Die Firmware verlangt dieselbe Signatur im Konfigurationskopf. Stimmt sie nicht, lädt webMLL das ganze Programm hoch oder meldet „Konfiguration nicht übertragen“. Beim Start zeigt das Fake die verwendete Signatur an. **Weg „Firmware weicht ab, Programm wird hochgeladen“ prüfen:** Fake mit `--sig` und einer anderen Signatur starten (zum Beispiel `--sig 0000000000000000`) oder die Datei `mllcfg.bin` nach dem Start des Fake neu erzeugen lassen und das Fake nicht neu starten.
- `--fw <Typ>`: Typ der Firmware (`type=` in `~MLLINFO`). Bekannte Typen haben den Wortlaut ihrer Firmware. Beim Pico geht auch ein freier Name, der ungeprüft übernommen wird: `--fw MEINGERAET` meldet `~MLLINFO type=MEINGERAET platform=PICO hw=RP2040 ver=6.36`. Der Name darf kein Leerzeichen enthalten.
- `--boot`: Pakete des Bootloaders als Hex ausgeben. Ohne den Schalter erscheint der übrige Verkehr, der Bootloader bleibt still.
- `--guru`: ESP32 (nur die ESP32-Arten) meldet nach der ersten Antwort auf `~MLLINFO`/`~MLLCFG` eine Absturzmeldung (Guru Meditation) und bleibt danach stumm. Zum Test der Fehlerbehandlung.
- `--boot-window 600`: Bootloader-Fenster in Sekunden. Nur zum Testen. Standard 1,0 s.

**Ausgabe:** Der Verkehr erscheint als Hexdump, 16 Bytes je Zeile, dahinter die ASCII-Zeichen:
```
<- 0000  20 21 22 23 24 25 26 27 28 29 2a 2b 2c 2d 2e 2f   !"#$%&'()*+,-./
```
`<-` ist vom PC zum Fake, `->` ist die Antwort. Strg+C beendet das Fake.

**Beenden:** Strg+C, Strg+Pause oder SIGTERM beenden das Fake sauber und entfernen seinen Eintrag in `com0com_test_namen.json` (geprüft mit Strg+Pause über COM42/COM43). Wird der Prozess hart beendet (Fenster schließen, `Stop-Process -Force`), bleibt der Eintrag stehen und webMLL zeigt das Gerät weiter an; das nächste Fake auf demselben Paar überschreibt ihn. Endet die Schleife des Fake mit einem Fehler, steht der Traceback in der Ausgabe und das Programm endet mit Rückgabewert 1 (vorher blieb ein stummer Prozess zurück). Lässt sich der Anschluss nicht öffnen (belegt, nicht vorhanden), steht das im Klartext da.

**Verhalten nach dem Start:**
- Nano: Ein DTR-Reset (webMLL macht das beim Verbinden und Hochladen) öffnet das Bootloader-Fenster. Die Meldung „DTR-Reset erkannt“ erscheint dann. DTR kommt über com0com am anderen Ende als DSR an (geprüft mit der Startmeldung des rechten Arduino über COM54/COM55). Auch der ESP32 setzt sich bei DTR zurück (Auto-Reset-Schaltung), der Pico und das stumme Gerät nicht.
- Baudrate: com0com meldet die Baudrate der Gegenseite nicht (gemessen: das Fake sieht immer 115200, auch bei Datenaustausch mit 57600; `EmuBR` wirkt nicht). Das Fake prüft sie deshalb nicht, und der Bootloader antwortet auf jede Baudrate. Die Baudrate in webMLL kommt stattdessen aus der Art: Das Fake schreibt die Art (`nano_old`, `uno`, `esp32` usw.) in `com0com_test_arten.json` im Datenordner, webMLL liest sie. Die Bootloader-Abfrage läuft wie bei einem echten Nano und liefert Firmware und Signatur; die Baudrate meldet webMLL nach der Art (`nano_old` 57600, sonst 115200). Die Prüfung der Baudrate gilt nur in den Prozess-Tests (`FakeBus`/`FakePort`).
- Das Bootloader-Fenster verlängert sich bei jedem Paket. Ist der Nano im Bootloader, wartet das Fake 5 ms je Paket (simuliert das Schreiben ins Flash).
- ESP32: Der ROM-Bootloader läuft bei esptool-Verkehr (SLIP-Rahmen). Auch dort wartet das Fake 5 ms je Paket.
- ESP32 nach dem Hochladen: esptool setzt den Chip über RTS zurück (com0com: RTS kommt am Fake als CTS an). Das Fake verlässt dann den ROM-Modus und meldet `rst:...`, sonst antwortet es nicht auf `~MLLCFG INFO`. Meldung: „RTS-Reset erkannt“. Das gilt nur, wenn esptool-Verkehr vorausging (ROM-Modus aktiv oder Flash beschrieben); ein RTS-Wechsel beim blossen Öffnen durch webMLL setzt das Fake nicht zurück. Geprüft über COM54/COM55 mit `read_mac` und mit vollständigen Uploads (Bootloader, Partitionstabelle, Programm).
- ESP32 mit esptool: Das Fake spielt auch den Stub vor, den esptool zum Schreiben in den Chip lädt („Stub running...“). `--no-stub` geht ebenso. Mit dem Stub liest es auch Flash (`read_flash`, READ_FLASH 0xD2), so wie webMLL die Partitionstabelle vor dem Upload liest. Im ROM-Modus ist das Lesen abgelehnt, wie beim Chip. Ein ESP32 hat standardmäßig die Partitionstabelle des Standardschemas (`default.csv` des Boardpakets, mit otadata, app0, app1); `FakeDevice(..., partitions=False)` lässt den Flash leer.
- Anlauf nach einem Reset: ESP32/S3 und Pico antworten erst 1,5 s nach dem Reset (`ANLAUF`, Schätzwert). Davor kommt keine Startmeldung und keine Antwort, die Eingabe geht verloren. Der ROM-Bootloader des ESP32 antwortet esptool dagegen sofort. Tests, die nach einem Reset lesen, stellen die Uhr vor (`dev.clock.t`) oder warten; direkt nach dem Anlegen eines `FakeDevice` gibt es keinen Anlauf. Der Nano wartet wie bisher das Bootloader-Fenster.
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

**Zustand und Fehler in den Tests** (`FakeDevice`):
- Mitschnitt: `zeilen()` (alles an die Anwendung), `farben`, `farbmodus`, `dcc`; `setze_eingaenge([...])` meldet eine Änderung wie die Firmware von selbst.
- `belegt = True`: ein fremdes Programm hat den Anschluss. Auch ein zweites Öffnen in `FakePort` wird abgelehnt, wie unter Windows.
- `abziehen()` und `anstecken()`: offene Anschlüsse werden ungültig. `FakeBus.anschluesse()` liefert die vorhandenen Namen für eine gefälschte Portliste.
- `schreibt_nicht = True`: `write` läuft in die Zeitgrenze (ohne `write_timeout` hängt es), `flush` hängt, bis der Anschluss geschlossen wird.
- ESP32: ein RTS-Puls (`pulse_esp32_reset`) startet das Gerät neu.
- Pico: nach `~MLLRESET` und `~MLLCFG END` fehlt der Anschluss kurz (0,3 s nach der Antwort, für 1,0 s; die 1,0 s sind geschätzt).

**In den automatischen Tests** braucht es keine COM-Paare. `FakeBus` hält mehrere Geräte in einem Prozess:
```python
bus = FG.FakeBus()
bus.add("COM7", "nano_new")
bus.add("COM25", "esp32")
```
Die Tests patchen dann `serial.Serial`, so dass jeder Anschlussname das passende Fake bekommt. `FakePort` verhält sich dabei wie `serial.Serial`: Mit Anschlussname und Baudrate im Aufruf wird sofort geöffnet, DTR und RTS sind nach dem Öffnen an (ein Nano setzt sich dabei zurück, ein ESP32 auch), es gibt `with`. `bus.add("COM9", "pico", fw="PICOSERVO")` wählt die Firmware des Pico.

## 4. Tests

```powershell
cd python
python -m unittest test_fake_geraete
python -m unittest test_fake_firmware
python -m unittest test_com0com_ports
```

Der Stand (Windows, 28.12.2026): `test_fake_geraete` 85 Tests, `test_fake_firmware` 38, `test_com0com_ports` 26 (1 übersprungen), alle OK.

Über echte com0com-Paare (COM54 bis COM59) geprüft:
- **Abfrage von webMLL:** rechter Arduino (DCC, Selectrix, LNet), Nano mit altem Bootloader, Sicherungsverteiler, ESP32-S3 und Pico, am 26.12.2026 auch Uno, ESP32, Zugzielanzeiger, Sound-Modul und S88 Gateway. Dazu die Startmeldung des rechten Arduino nach einem DTR-Reset (`V0`).
- **Upload mit avrdude und `--learn`:** Nano mit altem Bootloader, zuerst eine LichtMaschine, danach die DCC-Firmware.
- **Upload mit esptool und `--learn`:** ESP32 mit und ohne schnelles Update, dazu die Konfiguration mit `DC.send_blob`.
- **Konfiguration und `--learn`:** Pico.

Nicht geprüft sind die Oberfläche von webMLL mit den neuen Fakes und `--learn` mit einem echten Programm für den ESP32-S3.

Die Tests prüfen:
- Nano: Identifikation (alter, neuer und Full-Bootloader), Verbinden, STK500-Programmierbefehle, Signatur, LEAVE.
- ESP32 und S3: `~MLLINFO`, `~MLLCFG`, ROM-Protokoll (Sync, Chip-Erkennung, Flash, MD5, falsche Prüfsumme).
- Konfigurationsübertragung: `~MLLCFG BEGIN`, `DATA`, `END`, `ABORT` mit Länge, CRC32 und Kopf (Kennung, Version, Signatur, Summe der Längen). CRC der Nutzdaten und Parameter werden wie in der Firmware erst beim Laden nach dem Neustart geprüft; schlägt das fehl, ist `valid=0` (`KonfigurationPruefung`). Danach liefert `~MLLCFG INFO` die gespeicherte Konfiguration (`cfg`, `valid`). Der Test `KonfigurationUebertragung` nutzt `DC.send_blob` aus `headless_dyn_config.py`.
- ESP32-Download mit dem echten esptool, mit und ohne Stub (über `socket://`, ohne COM-Paar).
- Lernen aus dem Upload (`MeldungAusDemUpload`, `LernenMitSchnellemUpdate`): Nano, ESP32 und Pico, mehrere Uploads nacheinander, unbekanntes Programm, die mitgelieferten HEX-Dateien des rechten Arduino, und dass ohne `--learn` alles bleibt.
- Treue zur Firmware (`LEDs_AutoProg/MLLAdminCommunication.h`, `MLLDynConfig.h`): Befehle werden exakt verglichen (`~MLLINFO ` mit Leerzeichen ergibt `~MLLERR cmd`), Zeilen über 259 Zeichen ergeben `~MLLERR line`, `~MLLIDENT` nur mit 1 oder 0, ohne Konfiguration beantwortet jede `~MLLCFG`-Zeile `MLLCFG not supported`, `BEGIN`/`DATA` lesen Zahlen wie `strtoul` und prüfen in der Reihenfolge der Firmware, der Neustart nach `END` meldet `SW_CPU_RESET`.
- ROM-Protokoll: Grenzen des Flash, Fehlercodes (0x05, 0x06, 0x08, 0x0B), komprimiertes Schreiben (`FLASH_DEFL_*`) mit MD5.
- Pico: Firmwaretyp (`fw`), 1200-Baud-Berührung in `FakePort`; TCP-Brücke mit mehreren Verbindungen; Hilfen in `fake_start.py` (Signatur nur nach beschriebenem Flash, Prüfung der Argumente, nicht zu öffnender Anschluss).
- Das Bootloader-Fenster verlängert sich bei jedem Paket.
- Anlauf nach dem Reset (`test_fake_geraete`, `AnlaufNachReset`).
- Geräte (`test_fake_firmware`): Wortlaut je Gerät und Stand, jede Störung, und zu jedem Gerät aus `csv/Lichtmaschinen_prop.json` ein Fake, das die Regel der Geräteauswahl als dieses Gerät einordnet. Kommt dort ein Gerät dazu, schlägt der Test fehl, bis es ein Fake gibt.

## 5. Was das Fake nicht kann

- Die Texte stammen aus den Quellen der Firmware (Firmware in `python/`, Projekte `Pico/*`, die Interface-Sketche der MobaLedLib), nicht aus Mitschnitten echter Geräte. Zahlenwerte wie Datum und Kalibrierung sind Beispiele.
- Die Module und das S88 Gateway antworten nur auf `~`-Befehle (S88 dazu `0` bis `3`, `i`, `?`). Einstellungen und Statuszeilen fehlen, ebenso die weiteren Befehle des Zugzielanzeigers und die Schaltbefehle des rechten Arduino.
- Über com0com verschwindet der Anschluss nie: Abziehen und der Neustart des Pico gibt es nur in `FakePort`.
- Keine echte Hardware. Zeitverhalten, Stromversorgung und Fehler auf der Leitung fehlen.
- Der Nano-Upload mit dem echten avrdude (6.3.0, alter Bootloader, mit Kontrolllesen) ist über COM54/COM55 geprüft, aus webMLL heraus noch nicht. Der avrdude-Test über TCP (`net:`) scheitert unter Windows.
- Das Bootloader-Fenster von 1,0 s ist eine Annahme aus meiner Erinnerung an optiboot, nicht gemessen. Der Anlauf von 1,5 s bei ESP32/S3 und Pico ist ebenfalls nicht gemessen.
- Flash-Größe und Fuses sind vereinfacht: Fuses und Locks liefert das Fake als 0.
- Der Pico-Upload über das Laufwerk `RPI-RP2` fehlt. Der Pico-Neustart mit verschwindendem USB-Anschluss fehlt über com0com.
- Zeitverhalten der Firmware: die Zeilenzeitgrenze (1 s ohne Zeichen ergibt `~MLLERR line`) ist nur bei der LichtMaschine nachgebildet. Es fehlt die Neustartverzögerung des ESP32 nach `~MLLCFG OK` (750 ms). Der Anlauf nach dem Reset (1,5 s) ist eine Schätzung.
- Boot-Meldungen sind vereinfacht (ESP32 `rst:0x1 (POWERON)` und `rst:0xc (SW_CPU_RESET)`, auch beim S3; nicht mit echter Hardware verglichen).
- Die Prüfungen der Konfiguration (CRC, Kopf, Parameter) sind aus `MLLDynConfig.h` abgeschrieben, nicht aus ihr übersetzt: Bei Änderungen dort muss `fake_geraete.py` nachgezogen werden. Automatisch verglichen werden nur Formatversion und Text ohne Konfiguration.
- Speicher: Die Konfiguration bleibt beim Reset erhalten. Freier Platz im Dateisystem ist mit 1310720 Bytes angenommen, nicht gemessen.
- Der Stub von esptool ist nur so weit nachgebildet, wie es Chip-Erkennung und `write_flash` brauchen; andere Befehle wie `erase_flash` fehlen.
- Mit `--learn` liest das Fake nur die Meldungen. Es führt weder das Programm noch die Konfiguration aus: DCC-Befehle (`@`) werden nur vermerkt und schalten nichts.
- Die Angaben zur Quelle und zur Signatur von com0com (Abschnitt 1) habe ich nicht nachgeprüft.
- Linux und macOS sind nicht geprüft.
