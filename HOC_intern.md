Datei-Version: 1.349 (2027-01-01) - HOC_intern.md
Stand: Version 7.38

# webMobaLedLib: History of Change (intern, ausführlich)

Enthält die Versionen ab 6.00. Ältere Einträge stehen in der `HOC_intern.md` im Release-Stand 6.61. Basis der Versionsnummer ist `VERSION` in `webmobaledlib.py`.
Pro Version: was sich geändert hat und die Tabelle der geänderten Dateien (Datei, Version, Änderung). Neueste Version oben.
Pfade beziehen sich auf den Ordner `python`.

---

## 7.38 (2027-01-01): Hinweis auf den CH340-Treiber

**Anlass.** Bernd (Stand 6.61, Windows 11): Zwei Nanos melden beim Übertragen, ein anderes Programm benutze den Anschluss. Laut Protokoll lehnt Windows das Öffnen 48-mal mit Fehler 31 ab („Ein an das System angeschlossenes Gerät funktioniert nicht“), dazwischen klappt es. Ursache ist sehr wahrscheinlich der CH340-Treiber: Ab Version 3.8 funktionieren manche Nachbauten damit nicht, Arduino empfiehlt 3.7.2022.01 (support.arduino.cc, Artikel 13148652511260).

**Schon vorhanden.** Seit 7.16 (Issue 500) melden das Verbinden und die Geräteauswahl einen Gerätefehler statt eines anderen Programms, aber ohne den Treiber zu nennen. Beim Übertragen stand noch die alte Meldung.

**Treiber.** `driver_hint` in `headless_ports.py` ergänzt `device_error_text` bei Windows-Fehler 31, wenn die USB-Kennung zu CH340 oder CH341 gehört (1A86:7523, 7522, 5523). Das wirkt beim Verbinden, in der Geräteauswahl und beim Übertragen. Andere Chips und Fehlernummern behalten den bisherigen Text.

**Übertragen.** `DetectArduino` merkt sich den Fehler (`Get_Last_Open_Error`), M08 zeigt dazu `open_failure_text`. Ein wirklich belegter Anschluss (Fehler 5, 32, 33, 170) behält die bisherige Meldung. Nebenbei nennt das Übertragen unter Linux und macOS jetzt auch fehlende Rechte, wie das Verbinden seit 7.13.

**Prüfung.** Im Container (Linux) mit nachgestellten Windows-Fehlern: alle 241 Testdateien außer `test_dyn_config_ext.py` bestanden. Dieser Test scheitert in diesem Container genauso auf main (7.36), also nicht durch diese Version. **Nicht geprüft:** ein echter CH340 mit Treiber 3.8 unter Windows, die Anzeige im Browser, `test_firmware_build.py` (läuft beim Release). Die Übersetzungen sind Vorschläge von Claude.

**Neue Punkte für die Checkliste:** 882 und 883, schon eingetragen.

| Datei | Version | Änderung |
|---|---|---|
| `headless/headless_ports.py` | 1.06 | `driver_hint`, `open_failure_text` |
| `proggen/M07_COM_Port.py` | 1.38 | Fehler beim Öffnen merken |
| `proggen/M08_ARDUINO.py` | 1.95 | Meldung vor dem Hochladen |
| `_web/forms/select_com_port.py` | 1.85 | USB-Kennung aus der Liste übergeben |
| `csv/Languages.csv` | – | ein neuer Text |
| `test_geraetefehler.py` | 1.02 | Treiberhinweis, Hochladen |
| `install/BETATEST_Checkliste.md` | 5.27 | Punkte 882 und 883 |
| `webmobaledlib.py` | 7.38 | VERSION, REQUIRED_FILES |
| Wiki `fehlersuche`, `windows`, `seiten_update` | | CH340-Treiber |

## 7.37 (2027-01-01): Bildpfade in Mappen, CodeQL-Meldungen 1 und 2

**Anlass.** Harold hat CodeQL eingeschaltet (zehn Meldungen). Keine davon ist ausnutzbar, Nr. 1 und 2 sind echte Schleifenfehler. Beim Durchsehen fiel zusätzlich auf, dass Bildpfade in Mappen ungeprüft sind (nicht von CodeQL gemeldet).

**Bildpfade.** `picture_url` in `web_pattgen.py` lieferte jede vorhandene Datei aus, deren Pfad in einer Mappe als Bild eingetragen ist. Wer angemeldet ist oder ohne Passwort zugreifen darf, konnte mit einer eigenen Mappe jede Datei lesen, die das Programm lesen kann. Jetzt gelten nur die Endungen png, jpg, jpeg, gif, bmp und webp, bei Verknüpfungen zählt das Ziel. Andere Einträge werden übergangen.

**CodeQL 1.** `Set_Test_Outp` in `Test_Buttons.cpp` zählte mit 8 Bit, mit mehr als 256 LEDs endete „alle LEDs“ nie. Der Code ist abgeschaltet (`_TEST_BUTTONS` in `Lib_Config.h`), die normale Firmware ändert sich dadurch nicht.

**CodeQL 2.** Der Zähler in `Update_LED2Var` (`wrapper_linux.cpp`) ist so breit wie die Grenze. Wirkt erst ab 65536 Einträgen, also praktisch nie. Die Simulator-DLL für Windows (x64) ist neu gebaut (MinGW 13, statisch).

**Übrige Meldungen.** Nr. 5, 7, 8, 9 betreffen nur Tests, Nr. 3 prüft nur, ob ein Port frei ist, Nr. 4 (Tabellen-Abgleich), 6 (Z21-Simulator) und 10 (OTA-Passwort im Sketch) sind gewollt. Harold verwirft sie auf GitHub.

**Prüfung.** Im Container (Linux): alle 241 Testdateien bestanden. Der neue Test schlägt mit dem alten Code fehl (Textdatei wird ausgeliefert, LED-Test läuft endlos). Die neue DLL hat dieselben Exporte wie die bisherige. **Nicht geprüft:** die neue DLL unter Windows, Bilder im Browser von Hand, `test_firmware_build.py` (läuft beim Release).

**Neue Punkte für die Checkliste:** 880 und 881, schon eingetragen.

| Datei | Version | Änderung |
|---|---|---|
| `_web/web_pattgen.py` | 1.35 | `picture_url`: nur Bilddateien |
| `libraries/MobaLedLib/src/Test_Buttons.cpp`, `MobaLedLib.h` | `// v7.37` | Zähler mit 16 Bit |
| `simulator_linux/wrapper_linux.cpp` | 1.04 | Zähler in `Update_LED2Var` |
| `Configuration/default/x64/MobaLedLibWrapper.dll` | – | neu gebaut |
| `test_codeql_737.py` | 1.00 | neu |
| `install/BETATEST_Checkliste.md` | 5.26 | Punkte 880 und 881 |
| `webmobaledlib.py` | 7.37 | VERSION, REQUIRED_FILES |

## 7.36 (2027-01-01): Farben von Feuer und Kamin, Simulator mit PlatformIO ohne Arduino IDE

**Anlass.** Harold: Pull Requests 592 (Issue 589) und 593 von Jueff übernehmen.

**592, Farbpalette.** `ColorFromPalette` in `PicoFastLED.cpp` und im Simulator-Stub `FastLEDStub.cpp` las die Palette mit 3 Byte je Eintrag (`CRGB`). `TProgmemRGBPalette16` ist aber `uint32_t[16]`. Dadurch zeigten `Fire()` und der Kamin auf dem Pico und im Simulator falsche Farben (Eintrag 7: Soll 255,102,0, gelesen 0,255,0). Jetzt wird jeder Eintrag wie in FastLED als 0xRRGGBB gelesen, auch beim Überblenden. Nano und ESP32 benutzen FastLED selbst und sind nicht betroffen.

**593, AVR-Werkzeuge.** Das Übersetzungsskript des Simulators rief unter Windows immer `Find_ArduinoExe()` auf, mit PlatformIO kam die Meldung, dass `arduino_debug.exe` fehlt. Windows und Linux benutzen jetzt `_avr_tools()` in `M39_Simulator.py`. Die IDE wird nur ohne PlatformIO gesucht. Mit PlatformIO werden fehlende Pakete (`toolchain-atmelavr`, `framework-arduino-avr`) einmalig installiert.

**Abweichungen von den Pull Requests.** Die Zeilen in den C++-Dateien sind mit `// v7.36` markiert (im Pull Request `v7.35`, die Nummer war schon vergeben). Fehlen die Werkzeuge, nennt die Meldung die durchsuchten Ordner (im Pull Request stand dort „None / None“). Die Simulator-DLL für Windows (x64) ist mit 592 neu gebaut (MinGW 13, statisch), sonst blieben die Farben ohne g++ falsch.

**Prüfung.** Im Container (Linux): alle 240 Testdateien bestanden, darunter der Vergleich aller 256 Farbwerte mit FastLED für Pico und Simulator. Die fehlenden AVR-Pakete ließen sich mit PlatformIO installieren, das erzeugte `build_linux.sh` lief damit durch (`LEDConfig.bin`, `AddressConfig.bin`, `L2VConfig.bin`), ohne Suche nach der IDE. Die neue DLL hat dieselben Exporte wie die bisherige. Jueff hat `build.cmd` unter Windows mit den PlatformIO-Werkzeugen geprüft und die geänderten C++-Dateien für den Pico übersetzt. **Nicht geprüft:** LEDs am Pico, die neue DLL unter Windows, ein Windows-PC ohne Arduino IDE, `test_firmware_build.py` (läuft beim Release).

**Neue Punkte für die Checkliste:** 876 bis 878, schon eingetragen.

| Datei | Version | Änderung |
|---|---|---|
| `libraries/MobaLedLib/src/PicoFastLED.cpp` | `// v7.36` | Palette mit 4 Byte je Eintrag |
| `simulator_linux/Arduino-stub/FastLEDStub.cpp` | `// v7.36` | wie oben |
| `Configuration/default/x64/MobaLedLibWrapper.dll` | – | neu gebaut |
| `proggen/M39_Simulator.py` | 1.22 | AVR-Werkzeuge auch bei PlatformIO finden |
| `test_farbpalette_fastled.py` | 1.00 | neu |
| `test_simulator_avr_werkzeuge.py` | 1.00 | neu |
| `install/BETATEST_Checkliste.md` | 5.25 | Punkte 876 bis 878 |
| `webmobaledlib.py` | 7.36 | VERSION, REQUIRED_FILES |

**Test-Release V4.1.0-7.36 (2027-01-01, „Die beiden neuen PRs 592 und 593 noch übernehmen und dann testrelease“ von Harold).** Achtes Test-Release, enthält 7.28 bis 7.36 und ersetzt das gebaute, aber nicht veröffentlichte Test-Release 7.34 (Lücke, siehe 7.35). Kein neuer Programmcode. Prüfungen von Harold und Testern: siehe 7.34.

**Prüfung des Pakets.** Gesamtlauf: alle 240 Testdateien bestanden. Firmware-Build-Test im Container: 17 von 17 Varianten übersetzt (Nano, Pico, ESP32, ESP32-S3). Das ZIP ist unter Linux wie in `zip_erstellen.bat` gebaut und mit `release_tools.py check` gegen das veröffentlichte 7.27 geprüft. Eingespielt auf 7.27, 7.19 und V4.0.1, dazu beide Änderungs-ZIPs, jeweils danach die Prüfliste ohne Abweichung. Im aktualisierten Programm liefern die Adressen der App-Symbole auch mit `?path=` nur das Symbol.

| Datei | Version | Änderung |
|---|---|---|
| `install/BETATEST_Checkliste.md` | 5.26 | Punkt 874 auf 7.36 |
| `install/ANLEITUNG_Installation.md` | 7.36 | nur Stand |
| `../wiki/webmobaledlib/seiten_update.txt` | 1.65 | Stand 7.36, Test-Release |

## 7.35 (2027-01-01): Sicherheitslücke an der Adresse der App-Symbole

**Anlass.** Harold: `GET /mll-app-icon-192.png?path=<Datei>` (ebenso 512) lieferte jede Datei, die das Programm lesen kann. Betroffen sind die Versionen 7.28 bis 7.34, auch ihre Änderungs-ZIPs. Ein Release auf GitHub enthält die Lücke nicht, das neueste dort ist 7.27.

**Ursache.** Die Route bekam den Pfad als Vorgabewert eines `lambda`. FastAPI macht aus jedem Parameter einer Routenfunktion einen Abfrageparameter, auch aus Vorgabewerten, `path` ließ sich also von außen setzen. Mit 7.34 nachgestellt: Beide Adressen lieferten `/etc/hostname`.

**Umsetzung.** `_icon_route` bindet den Pfad fest ein, die Routenfunktion hat keine Parameter mehr. Ein `?path=` wird ignoriert.

**Durchgesehen.** Alle anderen Adressen des Programms (`webmobaledlib.py`, `web_app_offline.py`, `web_graph.py`, `web_colorcheck.py`, `web_pattgen.py`, `web_timeline2.py`, `main_page.py`): Das Muster kommt dort nicht vor, kein Parameter wird als Dateiname benutzt.

**Prüfung.** Der neue Test schlägt mit dem alten Code fehl und besteht mit dem neuen. Im laufenden Programm unter Linux liefern beide Adressen mit `?path=/etc/hostname` das Symbol. Gesamtlauf: 236 von 238 Testdateien bestanden, `test_dyn_config_ext` scheitert im Container auch mit 7.34, `test_sprachcode` nur an der dort fehlenden deutschen Locale (ohne `LC_ALL` bestanden). Nicht geprüft: Windows, Raspberry Pi, Installation als App.

**Neuer Punkt für die Checkliste:** 875, schon eingetragen.

| Datei | Version | Änderung |
|---|---|---|
| `_web/web_app_install.py` | 1.01 | `_icon_route`: Pfad kein Parameter der Route |
| `test_app_install.py` | 1.01 | keine Abfrageparameter, `?path=` liefert das Symbol |
| `install/BETATEST_Checkliste.md` | 5.24 | Punkt 875 |
| `webmobaledlib.py` | 7.35 | VERSION, REQUIRED_FILES |

## 7.34 (2026-12-31): Goto-Muster und PingPong

**Anlass.** Pull Request 584 von Jueff, zwei Punkte aus Issue 535 (N6.3 und PingPong ab 128 Zuständen).

**Ursache.** `Find_GotoState` liefert `PT_INACTIVE` (255), wenn der Goto-Wert größer ist als die Zahl der Startmarken. Der Zustand wurde ungeprüft als Index benutzt, das Muster las hinter seinen Daten aus dem Flash. Dasselbe passierte beim Aus- und Wiedereinschalten über Enable. Bei PingPong speichert Bit 7 des Zustands die Richtung, ab 129 Zuständen wurde der Zustand 128 als „rückwärts, Zustand 0“ gelesen.

**Umsetzung.** Ohne ausgewählten Zustand endet der Durchlauf, ohne die LEDs zu ändern, die Sprungtabelle wird dann nicht gelesen. PingPong-Muster mit mehr als 128 Zuständen laufen vorwärts und beginnen von vorn. Der RAM-Bedarf bleibt gleich. Die Zeilen in `AnalogPattern.cpp` sind mit `// v7.34` markiert (im Pull Request `v7.31`). Die Simulator-DLL für Windows (x64) ist mit der Änderung neu gebaut (MinGW 13, statisch).

**Hinweis.** Nach dem Wiedereinschalten über Enable bleibt ein Goto-Muster aus, bis sich der Goto-Wert ändert. Vorher zeigte es an dieser Stelle zufällige Werte.

**Prüfung.** `test_analogpattern_goto.py` führt die echte Datei mit g++ aus, die Simulator-Tests sind grün. Jueff hat 15 Muster auf einem Pico mit altem und neuem Stand verglichen: gleich bis auf die beiden behobenen Fälle. `test_firmware_build.py` im Container: 17 von 17 Varianten übersetzt (Nano, Pico, ESP32, ESP32-S3), das schließt 7.33 ein. **Nicht geprüft:** LEDs an Hardware, die neue DLL unter Windows.

**Neue Punkte für die Checkliste:** 871 bis 873, schon eingetragen.

| Datei | Version | Änderung |
|---|---|---|
| `libraries/MobaLedLib/src/AnalogPattern.cpp` | `// v7.34` | Goto ohne Zustand, PingPong nur bis 128 Zustände |
| `Configuration/default/x64/MobaLedLibWrapper.dll` | – | neu gebaut |
| `test_analogpattern_goto.py` | 1.00 | neu |
| `install/BETATEST_Checkliste.md` | 5.22 | Punkte 871 bis 873 |
| `webmobaledlib.py` | 7.34 | VERSION |

**Test-Release V4.1.0-7.34 (2026-12-31, „ja,testrelease“ von Harold, nicht veröffentlicht, ersetzt durch 7.36).** Achtes Test-Release, enthält 7.28 bis 7.34, kein neuer Programmcode. Harold hat geprüft: Update auf 7.27 am Raspberry Pi mit Nano, ESP32 und Pico; mit 7.30 „Setup übertragen“ mit Nano, ESP32 (USB und WLAN) und Pico samt schnellem Update und das Markieren von Zellen; das Baustellenlicht 3-15x mit 7.32; mit 7.34 Pico Zero, Goto-Muster ohne Startmarke und den Simulator mit der neuen DLL unter Windows. Ein Tester hat mit 7.27 den ESP32 nach zwei Minuten Funkpause, Sound am Pico und die Spaltenbreiten am iPad geprüft. Offen: „Als App installieren“ unter Windows, MoLLi, GPIO 16 am Pico, Goto-Muster mit Enable, Soundmodul Pro, DCC Arduino 1.63, Proxy, Safari, Arch und Manjaro.

**Prüfung des Pakets.** Gesamtlauf: alle 238 Testdateien bestanden. Das ZIP ist unter Linux wie in `zip_erstellen.bat` gebaut und mit `release_tools.py check` gegen das veröffentlichte 7.27 geprüft. Eingespielt mit dem Update-Code der alten Version: auf 7.27 (15 Löschungen, ohne Rückfrage), 7.19 und V4.0.1 (259 Löschungen, mit Rückfrage), jeweils danach die Prüfliste ohne Abweichung. Die Warnung „15 Dateien des vorherigen Releases fehlen“ in `zip_erstellen.bat` ist richtig: Es sind `LEDs_AutoConfig/` und `SoundProcessorPro.h` (7.29).

| Datei | Version | Änderung |
|---|---|---|
| `install/BETATEST_Checkliste.md` | 5.23 | Prüfungen von Harold und Testern, Punkt 874 |
| `install/ANLEITUNG_Installation.md` | 7.34 | nur Stand |
| `../RELEASE_Ablauf.md` | 1.15 | vier Anhänge, auch `START_HIER.md` |
| `../wiki/webmobaledlib/seiten_update.txt` | 1.64 | Stand 7.34, Test-Release |

## 7.33 (2026-12-31): Pico Zero und MoLLi identifizieren

**Anlass.** Pull Request 586 von Jueff. Die MoLLi hat keine Mainboard LEDs. Beim Auswählen des COM-Ports blinkte die Firmware dort mit den Pins 11 bis 13 ins Leere.

**Umsetzung.** In `csv/Lichtmaschinen_prop.json` steht je Pico Gerät, welche LED-Kanäle eine RGB-LED auf der Platine haben (`identLedChannels`: Pico Zero 6, MoLLi 0 und 6) und ob es Mainboard LEDs gibt (`mainboardLeds`). Der Programm Generator schreibt daraus `MLL_IDENT_LED_CHANNELS` (mit Konfigurationsdatei) oder `MLL_IDENT_LED_OFFSETS` (ohne) und `MLL_IDENT_NO_MAINBOARD_LEDS` in die Kopfdatei. Ein unbenutzter Kanal 6 bekommt wie Kanal 7 beim ESP32 eine immer ausgeschaltete LED. Ist im Blatt kein Pico Gerät gespeichert, gilt die Pico Zero. Der Knopf „Anfangen“ der Startseite speichert die gewählte LichtMaschine jetzt im Blatt, bisher galt eine MoLLi als Pico Zero.

**Abweichungen vom Pull Request (M06 1.53).** GPIO 16 ist durch den ergänzten Kanal 6 auf jedem Pico belegt. `Mainboard_LED(GPIO16, …)` brach deshalb mit „Pin wird bereits als LED Pin benutzt“ ab. Jetzt geht die Zeile des Anwenders vor, der Kanal wird dann nicht ergänzt (`Ident_Pin_Conflict`). Außerdem fehlte ohne Konfigurationsdatei die Zeile `MLL_LED_BUS_PINS`, die Pico Zero hätte dann auch einen LED-Bus an den Pins 11 bis 13 als Mainboard LED angesteuert.

**Prüfung.** Kopfdatei für den Pico mit und ohne Konfigurationsdatei erzeugt. Firmware laut Jueff mit PlatformIO für den Pico übersetzt, in beiden Varianten. **Nicht geprüft:** Hardware, `test_firmware_build.py`.

**Neue Punkte für die Checkliste:** 868 bis 870, schon eingetragen.

| Datei | Version | Änderung |
|---|---|---|
| `LEDs_AutoProg/MLLIdentify.h` | 1.02 | RGB-LEDs blinken gelb, weiß, blau |
| `proggen/M06_Write_Header.py` | 1.53 | Defines für die Identifikation, `Ensure_LED_Channel`, `Ident_Pin_Conflict` |
| `_web/web_startpage.py` | 1.26 | `identLedChannels`, `mainboardLeds`, `ident_leds` |
| `_web/main/startup.py` | 1.03 | Startseite speichert die LichtMaschine im Blatt |
| `csv/Lichtmaschinen_prop.json` | 1.24 | Daten für Pico Zero und MoLLi |
| `test_molli_identify.py` | 1.01 | neu |
| `test_mainboard_pin_alias.py` | 1.01 | GPIO 16 am Pico |
| `test_identify.py`, `test_main_page.py` | 1.05, 1.11 | Ersatzobjekte |
| `install/BETATEST_Checkliste.md` | 5.21 | Punkte 868 bis 870 |
| `webmobaledlib.py` | 7.33 | VERSION, REQUIRED_FILES |

## 7.32 (2026-12-31): Frage „Überlappende Kanäle“

**Anlass.** Harold: Zwei Baustellenlichter 3-15x stehen hintereinander. Beim Bearbeiten des zweiten kommt „Überlappende Kanäle entdeckt“, obwohl die LED-Nummern 7 und 11 sich nicht überschneiden.

**Ursache.** `SelectMacros` vergleicht nur den Text der Spalte LEDs mit dem der Zeile davor (`C1-12` und `C1-12`), nicht die LED-Nummern. Die Frage kommt so aus dem Excel-Programm und betrifft alle Makros mit einzelnen Kanälen (`C…`), auch bei jedem Bearbeiten einer vorhandenen Zeile. Bei mehr als drei Kanälen ist sie sinnlos: „Ja“ setzt ein `^`, `Update_Start_LedNr` geht damit aber nicht zur ersten LED der Zeile davor zurück. Bei `C1-12` ändert „Ja“ nichts, bei `C1-4` überschneidet sich danach das zweite WS2811.

**Umsetzung.** `Ask_Same_Channels` entscheidet. Bleiben Kanäle und LM-Ausgang der Zeile gleich, kommt keine Frage und ein vorhandenes `^` bleibt stehen (bisher ging es ohne „Ja“ verloren). Bei mehr als drei Kanälen kommt nie eine Frage. Bei neuen Zeilen mit bis zu drei Kanälen (Sound Module) fragt das Programm wie bisher. Die Berechnung der LED-Nummern ist unverändert.

**Prüfung.** `test_baustellenlicht.py` mit zwei neuen Tests. **Nicht geprüft:** Hardware.

**Neuer Punkt für die Checkliste:** 867, schon eingetragen.

| Datei | Version | Änderung |
|---|---|---|
| `proggen/M09_Select_Macro.py` | 1.10 | `Ask_Same_Channels` |
| `test_baustellenlicht.py` | 1.01 | zwei neue Tests |
| `install/BETATEST_Checkliste.md` | 5.20 | Punkt 867 |
| `webmobaledlib.py` | 7.32 | VERSION, REQUIRED_FILES |

## 7.31 (2026-12-31): Baustellenlicht 3-15x

**Anlass.** Harold: Das Baustellenlicht 3-15x öffnet mit Kanal 7, vier LEDs und den Grundeinstellungen statt mit den Werten der Zeile, der Makrobaum steht auf einem anderen Makro, und beim Duplizieren fehlt die Adresse.

**Ursache.** In der Tabelle steht die Zahl der LEDs im Makronamen (`ConstrWarnLight12`, mit Pause zwischen den Lichtern `ConstrWarnLightFlash12`), in `Lib_Macros.csv` steht `ConstrWarnLight` mit dem Parameter `LEDcnt`. Die Suche verlangt den genauen Namen und fand die Zeile nicht. Dadurch fehlten auch LEDs, InCnt und LocInCh, wenn der Makrotext eingetragen oder kopiert wurde, und ohne InCnt löscht `Update_TestButtons` Adresse und Typ. Der Vergleich steht so schon in V0.1.0, der Fehler ist also so alt wie die Web-Version. Andere Makros betrifft er nicht: Nur `__Special_ConstrWarnLight` bildet Namen, die nicht in `Lib_Macros.csv` stehen.

**Umsetzung.** `library_name` und `library_call` in `headless_macro_edit.py` liefern Name und Aufruf wie in Lib_Macros. Beide Suchen, der Parameterdialog, die Prüfung von Hand eingetragener Makros und die Felder der Zeile benutzen sie. Außerdem ging die Pause zwischen zwei Lichtern (WaitT) beim Anlegen verloren, weil `val("50 ms")` 0 liefert.

**Hinweis.** 12 einzelne LEDs belegen 4 WS2811 (je drei Ausgänge). In der Spalte LEDs steht deshalb `C1-12`, die nächste Zeile beginnt vier LED-Nummern später. Das ist richtig so.

**Prüfung.** `test_baustellenlicht.py` (Anlegen, Öffnen, Ändern, Eintragen, Duplizieren), im Browser Eintragen, Öffnen, Duplizieren und Kopieren einer Zeile, Gesamtlauf aller Tests (ohne Firmware-Build). Die Muster für 3 bis 15 LEDs in `MobaLedLib.h` sprechen alle LEDs an. **Nicht geprüft:** Hardware.

**Neue Punkte für die Checkliste:** 864 bis 866, schon eingetragen.

| Datei | Version | Änderung |
|---|---|---|
| `headless/headless_macro_edit.py` | 1.04 | `library_name`, `library_argument_count`, `library_call`, LEDs `C1-n` |
| `fast_paths.py` | 1.03 | schnelle Suche findet das Makro |
| `proggen/M09_Select_Macro.py` | 1.09 | Suche findet das Makro, Pause mit Einheit bleibt erhalten |
| `_web/forms/macro_params.py` | 1.35 | Parameterdialog zeigt die Werte der Zeile |
| `_web/main/editing.py` | 1.05 | Parameterzahl von Hand eingetragener Makros |
| `test_baustellenlicht.py` | 1.00 | neu |
| `install/BETATEST_Checkliste.md` | 5.19 | Punkte 864 bis 866 |
| `webmobaledlib.py` | 7.31 | VERSION, REQUIRED_FILES |

## 7.30 (2026-12-31): Verwaltungszeilen ohne Warten

**Anlass.** Pull Request 577 von Jueff (Issue 535, 6.2), von ihm als Entwurf gekennzeichnet, bis der Test auf Hardware erfolgt ist. Deshalb eine eigene Version.

**Umsetzung.** `MllAdminReceive` wartete nach einem `~` bis zu 1 s auf das Zeilenende. In dieser Zeit standen LEDs und Muster, beim Pico auch die Auswertung des DCC-Signals. `MllAdminRead` sammelt die Zeichen jetzt je Verbindung in einer `MllAdminLine` und holt je Durchlauf nur, was schon da ist. Eine angefangene Zeile verfällt wie bisher nach 1 s ohne Zeichen mit `~MLLERR line`. Der Nano ist nicht betroffen.

**Hinweis.** Beim schnellen Update hat eine Datenzeile rund 210 Byte und muss in den Empfangspuffer von 256 Byte passen. Das ist gerechnet, nicht gemessen. Punkt 861 der Checkliste ist deshalb vor der Freigabe wichtig.

**Prüfung.** Gesamtlauf aller Tests ohne Fehler (ohne Firmware-Build). Firmware übersetzt: ESP32 und ESP32-S3 mit schnellem Update, Pico, Nano. **Nicht geprüft:** Hardware.

**Neue Punkte für die Checkliste:** 861 bis 863, schon eingetragen.

| Datei | Version | Änderung |
|---|---|---|
| `LEDs_AutoProg/MLLAdminCommunication.h` | 1.10 | Zeile ohne Warten sammeln |
| `LEDs_AutoProg/ESP32DeviceConnection.h` | 1.04 | neue Anmeldung verwirft eine angefangene Zeile |
| `LEDs_AutoProg/LEDs_AutoProg.ino` | – | Lesefunktion benutzt `MllAdminRead` |
| `test_millis_ueberlauf.py` | 1.01 | neue Prüfungen |
| `webmobaledlib.py` | 7.30 | VERSION |
| `install/BETATEST_Checkliste.md` | 5.18 | neue Punkte |

## 7.29 (2026-12-31): Pull Requests 567 bis 581

**Anlass.** Neue Pull Requests von Jueff und moosbewohner, auf Wunsch von Harold am 2026-12-31 noch für V4.1.0. Übernommen sind 567 bis 576, 578, 579 und 581. 577 folgt als 7.30, 109 bleibt für später.

**Umsetzung.**
- **Zellbereiche (567):** Ein Skript (`_web/cell_ranges.js`) für Programm Generator und Timeline Editor: Bereiche markieren, kopieren, einfügen, ausfüllen, löschen. Geschrieben wird gesammelt über die vorhandene Rückgängig-Verarbeitung, höchstens 50000 Zellen auf einmal.
- **Abweichung von 567:** Eine einzelne Zelle läuft im Programm Generator weiter über die Befehle der Tabelle, sonst gingen beim Kopieren die Feldfarben verloren. Zu große Bereiche werden gemeldet, der Text landet nicht mehr in einem einzelnen Feld. Das Blättern am Rand klappt auch mit AG Grid 35 (NiceGUI 4).
- **Geändertes Verhalten:** Strg oder Umschalt mit Klick auf eine Zelle markiert jetzt Zellen, nicht mehr ganze Zeilen. Ganze Zeilen markiert man über die Zeilennummer.
- **Timeline Editor (567):** Bilder an einer Spalte einfügen und gemeinsam verschieben, formatierte Beschreibungen (gespeichert als HTML), Muster-Ausgabe mit Zeilenumbruch, Zeitangaben werden vor der Blattberechnung in eine gültige Schreibweise gebracht.
- **Soundmodul Pro (572):** Makro `SOUND_PRO_DEFINITON` für ESP32, ESP32-S3 und Pico, beim Nano kommt eine Fehlermeldung. Je `FastLED.show()` geht ein Kommando über den LED-Bus. `SoundProcessorPro.h` ist entfallen.
- **DCC Arduino 1.63 (578, Issue 535, 6.7):** `AddToSendBuffer()` prüft den freien Platz, eine neue Meldung wird als Ganzes verworfen.
- **Bibliothek (568, 571, 579, Issue 535):** `toggle()` am Pico schaltet um. `random8` und `random16` rechnen am Pico und im Simulator wie FastLED, Werte über 255 werden wie auf dem Nano abgeschnitten. `Servo5` benutzt `ServoT`, `MobaLedLibPtr_Create` ruft den richtigen Namen auf.
- **Simulator (581, Issue 535):** Die Kopie der vorigen Konfiguration wird freigegeben, `Update_LED2Var` bleibt im LED-Feld. Die Windows-DLL (x64) ist mit den Änderungen aus 571 neu gebaut (MinGW 13.2, `build_snapshot.py`), sie ersetzt die aus dem Pull Request.
- **Hochladen (573, 574, 576):** `Compile_and_Upload_Prog_to_Arduino` ist in Teilfunktionen je Schritt aufgeteilt, `Create_HeaderFile` meldet ein gescheitertes Hochladen, die Prüfung der Schalter A bis D ist eine Schleife.
- **Aufräumen und Tests (569, 570, 575):** Ordner `LEDs_AutoConfig` entfernt (14 Dateien). `run_tests.py` baut die Firmware nur mit `--firmware`. Das Fake-Gerät prüft die Konfiguration selbst (Issue 539, N10.1 und N10.2).

**Hinweis.** `LEDs_AutoProg.ino`, `MLLDynConfig.h` und die Bibliothek sind geändert: Beim nächsten „Setup übertragen“ wird einmal das ganze Programm hochgeladen. Die Issues 535 und 539 bleiben offen (Sammel-Issues).

**Prüfung.** Im Container: Gesamtlauf aller Tests ohne Fehler (ohne Firmware-Build). Zellbereiche im Browser mit NiceGUI 4.1.0 und 3.19.0 (Programm Generator) und 4.1.0 (Timeline Editor). Firmware übersetzt: ESP32 und ESP32-S3 mit schnellem Update, Pico, jeweils mit Soundmodul Pro, dazu Nano; der Stand enthielt schon 577. Die drei HEX-Dateien des DCC Arduino nachgebaut: gleich. Die neue DLL lädt unter Wine und rechnet das Beispiel. **Nicht geprüft:** Hardware, Soundmodul Pro, DCC Arduino, Simulator unter Windows, iPad, der vollständige Firmware-Build-Test.

**Neue Punkte für die Checkliste:** 847 bis 860, schon eingetragen.

| Datei | Version | Änderung |
|---|---|---|
| `_web/cell_ranges.js` | 1.01 | neu: Zellbereiche (567, mit Abweichung) |
| `_web/main/editing.py`, `_web/main/table.py` | 1.04, 1.02 | Bereiche schreiben, Blattkennung (567) |
| `_web/timeline_editor.py`, `_web/timeline_bridge.py`, `_web/timeline_pictures.py`, `_web/web_timeline.py` | 1.17, 1.06, 1.02, 1.22 | 567 |
| `_web/forms/select_com_port.py`, `proggen/M02_Public.py`, `proggen/M12_Copy_Prog.py` | 1.84, 1.11, 1.03 | 572 |
| `proggen/M06_Write_Header.py` | 1.51 | 574, 572 |
| `proggen/M06_Write_Header_SW.py`, `proggen/M06_Write_Header_Sound.py` | 1.27, 1.03 | 576, 572 |
| `proggen/M08_ARDUINO.py` | 1.94 | 573 |
| `LEDs_AutoProg/LEDs_AutoProg.ino`, `SoundPlayer.h`, `SoundPlayerProTiny.h`, `SoundProcessor.h` | – | 572 |
| `LEDs_AutoProg/SoundProcessorPro.h` | – | gelöscht (572) |
| `LEDs_AutoProg/MLLDynConfig.h` | – | nur Kommentare (575) |
| `libraries/MobaLedLib/src/MobaLedLib.h`, `PicoFastLED.cpp`, `PicoFastLED.h`, `PicoFastpin.h` | – | 579, 571, 568 |
| `libraries/MobaLedLib/examples/23_A.DCC_Interface/23_A.DCC_Interface.ino`, `firmware/23_A.DCC_Interface*.hex` | DCC 1.63 | 578 |
| `simulator_linux/wrapper_linux.cpp`, `Arduino-stub/FastLEDStub.*` | 1.03, – | 581, 571 |
| `Configuration/default/x64/MobaLedLibWrapper.dll` | – | neu gebaut |
| `csv/Languages.csv`, `csv/Lib_Macros.csv`, `csv/Par_Description.csv` | – | neue Texte, Makro Soundmodul Pro |
| `LEDs_AutoConfig/` | – | gelöscht (569, 14 Dateien) |
| `release_tools.py`, `repair.py`, `run_tests.py` | 1.12, 1.07, 1.03 | 569, 570 |
| `fake_firmware.py`, `fake_geraete.py`, `fake_start.py`, `fakedevice.md` | – | 575, 578 |
| `test_*.py` | – | neue und angepasste Tests zu den Pull Requests |
| `webmobaledlib.py` | 7.29 | Skript einbinden, VERSION, REQUIRED_FILES |
| `install/BETATEST_Checkliste.md` | 5.17 | neue Punkte |
| `../wiki/webmobaledlib/pg_tabelle.txt`, `patterngenerator.txt`, `seiten_update.txt` | 1.28, 1.11, 1.63 | Zellbereiche, Bilder, Beschreibung |

## 7.28 (2026-12-31): Als App installieren

**Anlass.** Ein Anwender findet die Funktion seines Browsers nicht, mit der man MobaLedLib Studio als App speichert. Wunsch von Harold am 2026-12-31: Das Programm soll es ihm abnehmen.

**Umsetzung.**
- **Manifest:** Das Programm liefert `/mll-app.webmanifest` mit Namen und Symbolen (192 und 512 Pixel). Ohne diese Angaben meldet der Browser sein Angebot (`beforeinstallprompt`) nicht. `id` und `start_url` sind `/`, die Kennung der App bleibt damit wie bei einer Installation ohne Manifest (`http://localhost:8080/`).
- **Name:** Unter dem Port 8080 heißt die App „MobaLedLib Studio“, so findet `web_start.find_browser_app` sie beim Start. Unter einem anderen Port heißt sie „Studio 8090 (MobaLedLib)“, sonst würde das Programm die App einer Testkopie öffnen.
- **Knopf und Menü:** Der Knopf steht in der Kopfzeile neben „Vollbild“, der Eintrag im Menü „Hilfe“. Beide öffnen das Installationsfenster des Browsers. Ein Programm darf die App nicht ohne diese Rückfrage installieren.
- **Anleitung:** Hat der Browser kein Angebot gemeldet, erscheint die Anleitung für Chrome, Edge, Firefox, Safari, iPad oder Android. Chrome meldet es laut Dokumentation erst nach einem Klick und 30 Sekunden auf der Seite. Der Knopf „Installieren“ erscheint deshalb im offenen Fenster nachträglich.
- **Firefox unter Windows:** Knopf „In Edge öffnen“, weil Edge dort immer vorhanden ist (nur am eigenen Rechner).
- **Sichtbarkeit:** Der Knopf fehlt in der App, nach der Installation, nach „Knopf ausblenden“, auf schmalen Bildschirmen, auf iPad und Android und unter einer Netzadresse mit http. Der Menüeintrag ist immer da. Gemerkt wird das im Browser (`localStorage`, `mll-app-button`).

**Prüfung.** Chromium 159 unter Linux mit NiceGUI 4.1.0: Knopf, Installationsfenster, Abbrechen, zweiter Klick, Installation, Meldung, der Knopf verschwindet. Anleitung und nachträglicher Knopf mit NiceGUI 3.19.0, Firefox und iPad nur über die Browserkennung nachgebildet. Neue Tests in `test_app_install.py`. Gesamtlauf aller Tests: rot nur `test_dyn_config_ext` (im Container auch auf 7.27) und `test_sprachcode` (deutsche Locale fehlt im Container, ohne sie grün). **Nicht geprüft:** Windows mit Chrome und Edge, „In Edge öffnen“, echter Firefox, Safari, iPad, vorhandene App unter Windows nach dem Update.

**Neue Punkte für die Checkliste:** 843 bis 846, schon eingetragen.

| Datei | Version | Änderung |
|---|---|---|
| `_web/web_app_install.py` | 1.00 | neu: Manifest, Symbole, Anleitung je Browser |
| `_web/main/app_install.py` | 1.00 | neu: Knopf, Menübefehl und Fenster |
| `_web/mll_js/app_install.js` | 1.00 | neu: Angebot des Browsers |
| `_web/web_js.py`, `_web/main/main_page.py`, `_web/main/menu.py` | 1.04, 1.12, 1.01 | binden den Bereich ein |
| `csv/Languages.csv` | – | neue Texte in allen Sprachen |
| `install/mobaledlib_192.png`, `install/make_icons.py` | –, 1.04 | Symbol mit 192 Pixeln |
| `test_app_install.py`, `test_web_aufteilung.py`, `test_main_page.py` | 1.00, 1.07, 1.10 | neue Prüfungen |
| `webmobaledlib.py` | 7.28 | Einbau, VERSION, REQUIRED_FILES |
| `install/ANLEITUNG_Installation.md`, `install/BETATEST_Checkliste.md` | 7.28, 5.16 | Abschnitt, neue Punkte |
| `../wiki/webmobaledlib/app_einrichten.txt`, `seiten_update.txt` | 1.06, 1.62 | neuer Weg, Stand 7.28 |

## 7.27 (2026-12-30): Firmware

**Anlass.** Die Punkte 6.3, 6.8 und 6.9 aus dem Sammel-Issue 535, von Harold am 2026-12-30 freigegeben.

**Umsetzung.**
- **ESP32 im WLAN (6.3):** Verschwindet der PC, ohne die Verbindung zu schließen (Ruhezustand, WLAN weg), blieb Port 2323 bis zum Neustart des ESP32 belegt. Der ESP32 fragt jetzt nach 15 s ohne Daten alle 5 s nach (TCP-Keepalive) und trennt nach drei Fragen ohne Antwort. Der Vorschlag im Issue (nach 30 s ohne Daten trennen) hätte auch gesunde Verbindungen getrennt, auf denen gerade nichts gesendet wird.
- **Pico, Sound (6.8):** Die Interrupts sind schon beim Startbit gesperrt. Vorher konnte ein Interrupt das Startbit verlängern, der Soundbefehl kam dann falsch an.
- **Tag/Nacht-Uhr (6.9):** Nach einer Pause von mehr als einer Sekunde und mehr als einer Periode (zum Beispiel nach dem Farbtest) läuft die Uhr normal weiter. Vorher holte sie die Pause im Zeitraffer nach. Kleinere Rückstände holt sie weiter nach, damit sie bei kurzer Periode nicht nachgeht.

**Folge.** Die Änderungen wirken erst, wenn die Firmware einmal neu übertragen ist („Setup übertragen“, nicht nur das schnelle Update).

**Prüfung.** Drei neue Tests in `test_codereview_firmware.py` übersetzen die echten Funktionen mit g++. Gesamtlauf aller Tests: rot nur `test_dyn_config_ext` (schon vorher). Firmware-Build-Test im Container mit PlatformIO 6.1.19 und den festen Ständen aus 7.26: 17 von 17 (Nano, Pico, ESP32, ESP32-S3). **Nicht geprüft:** ESP32 und Pico an der Hardware.

**Neue Punkte für die Checkliste:** 838 bis 840, schon eingetragen.

| Datei | Version | Änderung |
|---|---|---|
| `LEDs_AutoProg/ESP32DeviceConnection.h` | 1.03 | TCP-Keepalive |
| `LEDs_AutoProg/SoftwareSerialTX.cpp` | 1.01 | Pico: Startbit in der Sperre der Interrupts |
| `LEDs_AutoProg/LEDs_AutoProg.ino` | 1.00 | Tag/Nacht-Uhr nach einer Pause |
| `test_codereview_firmware.py` | 1.03 | neue Prüfungen |
| `webmobaledlib.py` | 7.27 | VERSION, REQUIRED_FILES |
| `install/BETATEST_Checkliste.md` | 5.14 | neue Punkte |

**Test-Release V4.1.0-7.27 (2026-12-30, „Ja, testrelease“ von Harold).** Enthält 7.20 bis 7.27, kein neuer Programmcode. Harold hat unter Windows mit 7.27 geprüft: „Setup übertragen“ mit Nano, ESP32 und Pico, Spaltenbreiten (Ziehen, Maximieren), Farben und Rückgängig, Abziehen des USB-Kabels im Farbtest. Im veröffentlichten ZIP von 7.19 lagen zwei erzeugte Dateien aus `Configuration/dyn` von Harolds PC, `zip_erstellen.bat` lässt sie jetzt weg. Das Update löscht sie, das Programm schreibt sie beim nächsten schnellen Update neu.

**Prüfung des Pakets.** Gesamtlauf: alle 221 Testdateien bestanden, auch `test_dyn_config_ext`. Das ZIP ist unter Linux wie in `zip_erstellen.bat` gebaut und mit `release_tools.py check` gegen das veröffentlichte 7.19 geprüft. Eingespielt mit dem Update-Code der alten Version: auf 7.19, auf 7.19 mit Änderungs-ZIP 7.21 und auf V4.0.1 (244 Löschungen), dazu die Änderungs-ZIP von 7.19 auf 7.27. Das aktualisierte Programm startet. Firmware-Build-Test im Container mit PlatformIO 6.1.19: 17 von 17. **Nicht geprüft:** `zip_erstellen.bat` 1.13 unter Windows, Update am Raspberry Pi.

| Datei | Version | Änderung |
|---|---|---|
| `../zip_erstellen.bat` | 1.13 | ohne `dyn/MLLDynConfig.cpp` und `dyn/startmeldung.json` |
| `../.gitignore` | – | `startmeldung.json` |
| `install/BETATEST_Checkliste.md` | 5.15 | Prüfungen von Harold, Punkte 841 und 842 |
| `install/ANLEITUNG_Installation.md` | 7.27 | nur Stand |
| `../wiki/webmobaledlib/seiten_update.txt` | 1.61 | Stand 7.27, Test-Release |

## 7.26 (2026-12-30): Update-Tests und feste Versionen

**Anlass.** Issue 527 (Update-Weg ohne Tests für den Fehlerfall) und aus dem Sammel-Issue 538 die Punkte 9.2 und 9.3, von Harold am 2026-12-30 freigegeben.

**Umsetzung.**
- **Tests für das Update (527):** `test_update_sicherheit.py` spielt ein kleines vollständiges Release in ein eigenes Projekt ein. Geprüft sind: der Prozess endet mitten im Schreiben und `recover.py` stellt den alten Stand her, fehlende Sicherung, gesperrte Dateien beim Schreiben und Löschen, falsche Prüfsumme, Syntaxfehler im Release, ältere Version und viele Löschungen nur mit Bestätigung, `repair.py` (auch aus dem Zwischenspeicher und nach einem gescheiterten Zurücksetzen) und `release_tools.verify_zip`. Am Programm war dafür nichts zu ändern.
- **Feste Versionen (538, 9.2):** Die Plattformen `atmelavr` 5.3.0 und `platform-raspberrypi` (Commit b106a27, Version 1.20.0) und die Bibliothek `EspSoftwareSerial` 8.2.0 stehen oben in `headless/headless_pio.py`. Die Plattform des Pico nennt auch das Framework arduino-pico mit festem Commit. Die Installationsskripte installieren PlatformIO 6.1.19. Ein schon installiertes PlatformIO bleibt, wie es ist.
- **Arch und Manjaro (538, 9.3):** Die Gruppe der seriellen Anschlüsse heißt dort `uucp`. `install_linux.sh` und `install_pico_udev.sh` nehmen `dialout`, sonst `uucp`. Gibt es keine der beiden, kommt ein Hinweis statt eines Abbruchs.

**Folge für vorhandene Installationen.** PlatformIO lädt die Plattformen für Nano und Pico beim ersten Hochladen einmal neu, wenn dort ein anderer Stand liegt. Das braucht Internet und dauert einige Minuten.

**Prüfung.** Neue Tests und die Tests zu Update, PlatformIO und Hochladen. Der Firmware-Build-Test mit den neuen Ständen läuft zusammen mit 7.27. **Nicht geprüft:** Arch und Manjaro (nur mit einem Ersatz für `getent`), Installation unter Windows.

**Neue Punkte für die Checkliste:** 836 bis 837, schon eingetragen.

| Datei | Version | Änderung |
|---|---|---|
| `headless/headless_pio.py` | 1.02 | feste Stände der Plattformen |
| `proggen/M08_ARDUINO.py`, `headless/headless_hex_upload.py` | 1.93, 1.05 | benutzen die festen Stände |
| `install/install_windows.bat`, `install/install_platformio.sh` | 1.20, 1.02 | PlatformIO mit fester Version |
| `install/install_linux.sh`, `install/install_pico_udev.sh` | 1.15, 1.01 | Gruppe `dialout` oder `uucp` |
| `test_update_sicherheit.py` | 1.00 | neu |
| `test_issues_v41.py`, `test_esp32s3.py` | 1.03, 1.10 | neue Prüfungen, angepasst |
| `webmobaledlib.py` | 7.26 | VERSION, REQUIRED_FILES |
| `install/BETATEST_Checkliste.md` | 5.13 | neue Punkte |

## 7.25 (2026-12-30): Bedienung und Meldungen

**Anlass.** Issue 498 und einzelne Punkte aus den Sammel-Issues 530 (Dezimalkomma, Kachel Uno), 534 (5.5, 5.10) und 537 (8.7), von Harold am 2026-12-30 freigegeben.

**Umsetzung.**
- **Download von PlatformIO (498):** `headless/headless_certs.py` erkennt `HTTPClientError` und Zertifikatsfehler. Statt „In der Ausgabe wurde keine einzelne Fehlerzeile erkannt“ kommt eine Meldung zu Internetverbindung, Proxy und Zertifikat. Unter Windows folgt nach so einem Fehler ein zweiter Versuch: `REQUESTS_CA_BUNDLE` zeigt dann auf die Zertifikate aus certifi und die Stammzertifikate von Windows. Die Prüfung der Zertifikate bleibt an, eine eigene Einstellung des Anwenders geht vor. Die Umgebung steht in `headless_process.EXTRA_ENV` und gilt bis zum Beenden für alle Befehle.
- **Dezimalkomma (530):** „1,5 Sek“ kommt als `1.5 Sek` in das Makro, wie im Makrodialog.
- **Kachel Uno (530):** stellt den Uno ein statt des Nano.
- **LM-Ausgang (534, 5.5):** höchstens 9 (`LED_CHANNELS - 1`). Steht ein größerer Wert in der Tabelle, rechnet `Update_Start_LedNr` die übrigen Zeilen weiter, die Meldung kommt beim Hochladen. Kommazahlen in Feldern für ganze Zahlen werden gemeldet statt abzubrechen.
- **Zugzielanzeiger (534, 5.10):** Lässt sich eine Datei nicht lesen, zeigt der Reiter ihren Pfad und bietet die Sicherung an. `Stations.json` bekommt jetzt auch eine `.bak`. Die beschädigte Datei bleibt erhalten.
- **Update (537, 8.7):** Scheitert der Neustart, kommen die Knöpfe zurück.

**Prüfung.** `test_issues_v41.py` und die Tests zu Hochladen, Zugzielanzeiger, Update und Dialogen. **Nicht geprüft:** Windows mit einem Proxy, der HTTPS prüft (nur mit Ersatzobjekten). Kein Firmware-Code geändert.

**Neue Punkte für die Checkliste:** 830 bis 835, schon eingetragen.

| Datei | Version | Änderung |
|---|---|---|
| `headless/headless_certs.py` | 1.00 | neu: Download-Fehler, Zertifikate von Windows |
| `headless/headless_process.py` | 1.04 | `EXTRA_ENV` |
| `headless/headless_upload.py`, `headless/headless_esp32_ota.py` | 1.05, 1.37 | zweiter Versuch nach einem Download-Fehler |
| `proggen/M08_ARDUINO.py` | 1.92 | `Show_Download_Failed` |
| `_web/forms/pattern_params.py` | 1.01 | Dezimalkomma |
| `_web/main/startup.py` | 1.02 | Kachel Uno |
| `_web/forms/macro_params.py`, `proggen/M20_PageEvents_a_Functions.py` | 1.34, 1.25 | Obergrenze LM-Ausgang, Kommazahlen |
| `headless/headless_zugziel_stations.py`, `_web/main/tab_pages.py` | 1.01, 1.04 | beschädigte Dateien des Zugzielanzeigers |
| `_web/main/update.py` | 1.07 | Knöpfe nach gescheitertem Neustart |
| `csv/Languages.csv` | – | neue Texte |
| `test_issues_v41.py`, `test_build_upload_failure.py` | 1.02, 1.11 | neue Prüfungen, angepasst |
| `webmobaledlib.py` | 7.25 | VERSION, REQUIRED_FILES |
| `install/BETATEST_Checkliste.md` | 5.12 | neue Punkte |

## 7.24 (2026-12-30): Verbindung

**Anlass.** Punkte 2.3, 2.7 und 2.8 aus Issue 531 (Code-Review), von Harold am 2026-12-30 freigegeben.

**Umsetzung.**
- **Abriss beim Senden (2.3):** Bemerkte der Sendethread zuerst, dass das Gerät weg ist, stand nur „Nicht Verbunden“ da und niemand verband neu. Er geht jetzt denselben Weg wie der Empfangsthread (`_connection_lost`). Beim Verbinden und beim Schließen gilt das nicht. Bemerken beide den Abriss, kommt nur eine Meldung.
- **Hochladen (2.7):** `web_shared_jobs.upload_running` sagt, ob gerade gebaut oder hochgeladen wird. DCC-Keyboard, Z21-Simulator, Testtasten und serieller Monitor verbinden dann nicht, auch die automatische Neuverbindung wartet. Der Zähler `SHARED_JOBS["n"]` zählt dabei nicht mit, dort steht auch der Befehl, der gerade verbindet.
- **Testseiten (2.8):** Nach einem kurzen Abriss zum Browser (WLAN, Bildschirm aus) laufen Servo Test 1 und 2 und Sound Test weiter, wenn der Reiter noch offen ist. Beim Abriss geht wie bisher Wert 0 hinaus.

**Prüfung.** `test_issues_v41.py` und alle Tests zu Verbindung, Hochladen und Testseiten. **Nicht geprüft:** Hardware, iPad. Kein Firmware-Code geändert.

**Neue Punkte für die Checkliste:** 827 bis 829, schon eingetragen.

| Datei | Version | Änderung |
|---|---|---|
| `_web/web_serial.py` | 1.68 | Abriss beim Senden, kein Verbinden während des Hochladens |
| `_web/web_shared_jobs.py` | 1.01 | `upload_running` |
| `headless/headless_process.py` | 1.03 | `any_running` |
| `_web/web_dcckeyboard.py`, `_web/web_serial_page.py` | 1.08, 1.11 | Hinweis während des Hochladens |
| `_web/main/tab_pages.py` | 1.03 | Testseiten laufen nach einem Abriss weiter |
| `test_issues_v41.py` | 1.01 | neue Prüfungen |
| `webmobaledlib.py` | 7.24 | VERSION, REQUIRED_FILES |
| `install/BETATEST_Checkliste.md` | 5.11 | neue Punkte |

## 7.23 (2026-12-30): Speichern und Rückgängig

**Anlass.** Harold hat am 2026-12-30 die Auswahl der Issues freigegeben, die neben 560 noch in V4.1.0 kommen. Diese Version enthält die Punkte zum Speichern aus Issue 532 (3.8, 3.9, 3.10, Farben beim Verschieben, `Multiplexer.ini`) und Punkt 8.3 aus Issue 537. Nummern: 7.22 ist Issue 560.

**Umsetzung.**
- **Verschieben (532):** `move_rows` nimmt Farben, Zeilenhöhen und die Merker für von Hand gesetzte Farben mit.
- **Einstellungen (3.8):** Lassen sich die Einstellungen beim dauerhaften Speichern nicht schreiben, kommt der Fehler jetzt beim Anwender an. Die Tabellen werden vorher gespeichert und gehen nicht verloren.
- **Wiederherstellen (3.9, 3.10):** Vor dem Wiederherstellen wird die Musterdatei als `*.vor_wiederherstellen.json` aufgehoben. „Beenden ohne Speichern“ stellt sie zurück, dauerhaftes Speichern löscht sie. Verworfene Stände, die nur Muster enthalten, werden beim Start auch angeboten.
- **Rückgängig (532, 8.3):** Änderungen, die nach dem letzten Schritt ohne eigenen Schritt entstanden sind, werden vor dem Rückgängig als Schritt aufgenommen. Strg+Z und Strg+Y wirken nur im Reiter Programm Generator.
- **Multiplexer:** `Multiplexer.ini` wird erst mit „Übernehmen“ geschrieben.

**Nicht geändert (Harold):** Blätter, die in einer geladenen Sicherung fehlen, bleiben stehen (Issue 517).

**Prüfung.** `test_issues_v41.py` und die Tests zum Speichern, Wiederherstellen, Multiplexer und Beenden. Kein Firmware-Code geändert.

**Neue Punkte für die Checkliste:** 823 bis 826, schon eingetragen.

| Datei | Version | Änderung |
|---|---|---|
| `ExcelAPI/headless_sheet.py` | 1.06 | `move_rows` nimmt Farben und Höhen mit |
| `mlpyproggen/configfile.py` | 1.02 | `save(strict)` meldet Fehler |
| `headless/headless_app_controller.py` | 1.17 | Fehler beim Speichern der Einstellungen weitergeben |
| `_web/main/saving.py` | 1.09 | Musterdatei vor dem Wiederherstellen aufheben, Strg+Z nur im Programm Generator |
| `_web/main/quit.py` | 1.07 | aufgehobene Musterdatei nach dem Speichern löschen |
| `_web/main/editing.py` | 1.02 | Rückgängig behält spätere Änderungen |
| `headless/headless_multiplexer.py`, `_web/web_multiplexer.py` | 1.01, 1.01 | Datei erst mit „Übernehmen“ schreiben |
| `csv/Languages.csv` | – | neue Texte |
| `test_issues_v41.py` | 1.00 | neu |
| `test_quit_unchanged.py` | 1.07 | wiederhergestellte Muster |
| `webmobaledlib.py` | 7.23 | VERSION, REQUIRED_FILES |
| `install/BETATEST_Checkliste.md` | 5.10 | neue Punkte |

## 7.22 (2026-12-30): Spaltenbreiten folgen der Fenstergröße (Issue 560)

**Anlass.** Issue 560 (Jueff), von Harold für V4.1.0 gewünscht: Nach dem Ändern der Fenstergröße passten sich die Spalten erst beim Wechsel des Blatts an.

**Umsetzung.**
- `column_fit.js` ruft 120 ms nach der letzten Änderung der Breite `sizeColumnsToFit` auf. Eine Änderung nur der Höhe und das Aus- und Einblenden des Reiters lösen nichts aus.
- `sizeColumnsToFit` geht von den Breiten der Spaltendefinition aus und hätte von Hand gezogene Breiten verworfen. Nach dem Ziehen trägt das Skript die Breiten deshalb dort ein.
- Die verteilten Breiten werden nicht mehr am Blatt gespeichert, nur noch gezogene und vom Programm gesetzte. Vorher standen nach einem Blattwechsel im schmalen Fenster alle Spalten auf der Mindestbreite, auch wieder im breiten Fenster. Setzt ein Makro Breiten, verteilt `table.py` danach neu.

**Prüfung.** Ganze Oberfläche in Chromium unter Linux mit NiceGUI 4.1.0 und 3.19.0: 1500, 1900, 600 und zurück, Spalte ziehen, laufende Eingabe, Bildlauf, Vergleich mit dem Blattwechsel. Gesamtlauf ohne Firmware-Build, rot nur `test_dyn_config_ext` (wie vorher). **Nicht geprüft:** Windows, Safari, iPad, Vollbild und Maximieren (gleicher Weg über die Breite). Kein Firmware-Code geändert.

**Neuer Punkt für die Checkliste:** 822, schon eingetragen.

| Datei | Version | Änderung |
|---|---|---|
| `_web/mll_js/column_fit.js` | 1.00 | neu: Spalten bei neuer Fensterbreite verteilen |
| `_web/web_js.py` | 1.03 | lädt `column_fit.js` |
| `_web/main/selection.py` | 1.01 | verteilte Breiten nicht am Blatt speichern |
| `_web/main/table.py` | 1.01 | nach neuen Breiten verteilen |
| `webmobaledlib.py` | 7.22 | Einbau, VERSION, REQUIRED_FILES |
| `test_spaltenbreiten.py` | 1.00 | neu |
| `test_web_aufteilung.py` | 1.06 | prüft `JS_COLUMN_FIT` |
| `install/BETATEST_Checkliste.md` | 5.09 | Punkt 822 |

## 7.21 (2026-12-30): Fenster nach dem Beenden schließen

**Anlass.** Harold hat den Knopf „Starten“ aus 7.20 unter Windows geprüft („Funktioniert“) und wünscht sich, dass die Seite „Programm beendet“ in der App verschwindet oder einen Knopf „Diese Seite schließen“ hat.

**Umsetzung.** Im Fenster der App schließt sich die Seite nach 1,5 s, sonst erscheint der Knopf. Browser schließen nur Fenster ohne Vorgeschichte, deshalb ersetzt `quit.py` die Oberfläche mit `location.replace` statt weiterzublättern. Erlaubt der Browser das Schließen nicht (Reiter, in dem vorher eine andere Seite offen war), steht statt des Knopfs ein Hinweis da.

**Prüfung.** Gesamtlauf ohne Firmware-Build, rot nur `test_dyn_config_ext` (wie vorher). Chromium unter Linux: Das App-Fenster schließt sich, ein Reiter mit Vorgeschichte zeigt den Hinweis. **Nicht geprüft:** Windows, Edge, Safari.

**Neuer Punkt für die Checkliste:** 821, schon eingetragen.

| Datei | Version | Änderung |
|---|---|---|
| `_web/mll_js/close_page.js` | 1.00 | neu: Fenster schließen oder Knopf zeigen |
| `_web/web_js.py` | 1.02 | lädt `close_page.js` |
| `_web/main/quit.py` | 1.06 | Abschlussseite über `location.replace` |
| `webmobaledlib.py` | 7.21 | Seite `/beendet` mit Knopf, VERSION, REQUIRED_FILES |
| `csv/Languages.csv` | – | neue Texte |
| `test_quit_unchanged.py`, `test_web_aufteilung.py` | 1.06, 1.05 | angepasst |
| `install/ANLEITUNG_Installation.md` | 7.21 | Beenden |
| `install/BETATEST_Checkliste.md` | 5.08 | Punkt 821, Prüfung zu 818 |
| `../wiki/webmobaledlib/app_einrichten.txt` | 1.05 | Beenden |
| `../wiki/webmobaledlib/seiten_update.txt` | 1.59 | Stand 7.21 |

## 7.20 (2026-12-30): Angeheftetes Symbol der Browser-App, Kanalzahl beim Speichern (Issue 519)

**Anlass.** Harold: „Wenn man dieses Icon an die Taskleiste anheftet, funktioniert es nicht richtig, da es nur den Browser öffnet und nicht MobaLedLib Studio.“ Das Symbol gehört zu Chrome oder Edge und öffnet nur `http://localhost:8080`; ohne laufendes Programm kam „Website nicht erreichbar“. Harold hat den Vorschlag mit dem Knopf „Starten“ gewählt und entschieden, dass der Timeline Editor bei der Kanalzahl nur noch warnt (Issue 519).

**Umsetzung.**
- **Seite:** Ein Service Worker (`mll_js/app_offline.js`, Adresse `/mll-app-offline.js`) zeigt für `/` und `/beendet` eine eigene Seite, wenn der Server nicht antwortet. Alles andere lässt er unberührt. Die Seite fragt `/mll-version` ab und lädt dann die Oberfläche. Browser erlauben das nur unter localhost.
- **Knopf „Starten“ (Windows):** öffnet `mobaledlib://start`. Den Linktyp trägt `web_app_offline.register_link` beim Start in `HKEY_CURRENT_USER` ein. Der Befehl ist fest (`pythonw.exe webmobaledlib.py --open-if-running --no-browser`) und bekommt nichts aus dem Link. Nur bei Port 8080, ohne `MLL_DATA_DIR` und mit `venv_web`. Einen brauchbaren Eintrag einer anderen Installation ersetzt nur der Start über den Starter (`--open-if-running`), nicht der aus einer Entwicklungsumgebung.
- **Kein zweites Fenster:** Mit `--no-browser` öffnet ein zweiter Start den Browser nicht mehr.
- **Issue 519:** `reconcile_pcf_channels` ist entfallen. `channel_count_warnings` meldet nur noch Blätter mit Werten hinter der eingestellten Kanalzahl, gespeichert wird unverändert.

**Verworfen.** Die angeheftete Verknüpfung umschreiben: Chrome ändert angeheftete Verknüpfungen selbst.

**Prüfung.** Gesamtlauf ohne Firmware-Build, mit deutscher Systemsprache rot nur `test_dyn_config_ext` (wie vorher). Mit englischer Systemsprache scheitern sieben weitere Dateien, auf 7.19 genauso. In Chromium unter Linux geprüft: Programm beendet, Seite erscheint, nach dem Neustart kommt die Oberfläche von selbst. **Nicht geprüft:** Windows (Eintrag in der Registrierung, Rückfrage des Browsers, Start über den Knopf), Edge, Safari. Kein Firmware-Code geändert.

**Neue Punkte für die Checkliste:** 818 bis 820, schon eingetragen.

| Datei | Version | Änderung |
|---|---|---|
| `_web/web_app_offline.py` | 1.00 | neu: Seite, Service Worker, Linktyp |
| `_web/mll_js/app_offline.js` | 1.00 | neu: Service Worker |
| `_web/web_js.py` | 1.01 | lädt `app_offline.js` |
| `headless/headless_pattgen.py` | 1.29 | Issue 519: `channel_count_warnings` |
| `_web/web_pattgen.py`, `_web/web_timeline.py` | 1.34, 1.21 | Hinweis zur Kanalzahl nach dem Speichern |
| `csv/Languages.csv` | – | neue Texte |
| `webmobaledlib.py` | 7.20 | Einbau, `--no-browser` beim zweiten Start, VERSION, REQUIRED_FILES |
| `test_app_offline.py` | 1.00 | neu |
| `test_timeline_v37.py` | 1.09 | Issue 519 |
| `install/ANLEITUNG_Installation.md` | 7.20 | App an die Taskleiste anheften |
| `install/BETATEST_Checkliste.md` | 5.07 | Punkte 818 bis 820 |
| `../wiki/webmobaledlib/app_einrichten.txt` | 1.04 | App an die Taskleiste anheften |
| `../wiki/webmobaledlib/seiten_update.txt` | 1.58 | Stand 7.20 |

## 7.18 und 7.19 (2026-12-30): Pull Requests 557 und 559 (Jueff), Start als Browser-App

**Anlass.** Harold: „Diese PR bitte noch in den Test-Release einbauen.“ Beide sind übernommen, 559 baut auf 557 auf. Geändert ist nur der Test: `test_find_browser_app` lief nur unter Windows, jetzt auch unter Linux und macOS.

**Umsetzung.**
- **557 (7.18):** `MLL_BROWSER` und `BROWSER` gelten auch unter Windows, vor dem Standardbrowser. `_browser_command` liest Anführungszeichen und Pfade mit Leerzeichen.
- **559 (7.19):** Ohne diese Variablen sucht `find_browser_app` die als App installierte Oberfläche „MobaLedLib Studio“ (Windows: Verknüpfungen mit `--app-id`, macOS: App-Paket, Linux: `.desktop`-Datei). Nur für die Adresse `http://localhost:8080`. Ohne Fund bleibt es beim Standardbrowser.

**Prüfung.** Gesamtlauf, rot ist nur `test_dyn_config_ext` (wie vorher). Jürgen hat die Chrome-App unter Windows 11 geprüft. **Nicht geprüft:** Edge, macOS, Linux und Raspberry Pi. Kein Firmware-Code geändert, der Firmware-Build-Test von 7.17 gilt weiter.

**Neue Punkte für die Checkliste:**
- Windows, Chrome oder Edge: die Oberfläche als App mit dem Namen „MobaLedLib Studio“ installieren, das Programm beenden und neu starten. Es öffnet sich die App, kein normales Browserfenster.
- Raspberry Pi, Linux und Mac: dasselbe mit einer installierten App. Ohne installierte App öffnet sich wie bisher der Standardbrowser.
- Windows: in der Umgebungsvariable `MLL_BROWSER` einen anderen Browser oder eine andere App eintragen. Das Programm benutzt diesen Eintrag.

| Datei | Version | Änderung |
|---|---|---|
| `_web/web_start.py` | 1.02 | `MLL_BROWSER` unter Windows, Suche der installierten App |
| `test_web_aufteilung.py` | 1.04 | Tests dazu |
| `webmobaledlib.py` | 7.19 | VERSION, REQUIRED_FILES |
| `install/ANLEITUNG_Installation.md` | 7.19 | Als App öffnen, `MLL_BROWSER`, Start beim Anmelden |
| `install/BETATEST_Checkliste.md` | 5.06 | Punkte 815 bis 817, Prüfungen zu 7.17 eingetragen |
| `../wiki/webmobaledlib/seiten_update.txt` | 1.57 | Stand 7.19 |

**Nachtrag nach dem Test-Release (nur Wiki, keine neue Version):** Pull Request 558 (Jueff) übernommen: neue Seite `app_einrichten` (1.03, Einleitung an die automatische Suche angepasst), Link in `einfuehrung` (1.17).

## 7.17 (2026-12-30): Leicht zu behebende Issues aus dem Code-Review vom 29.12.

**Anlass.** Harold: „Von einem Code-Review sind viele neue Issues gekommen. Issues, die leicht korrigiert werden können, noch übernehmen und dann Testrelease bauen.“ Das Review von Jueff (Issues 506 bis 539) bezieht sich auf 7.13.

**Umsetzung.** Vollständig behoben: 506, 508 bis 516, 518, 520 bis 525 und 528. Die Tabelle nennt je Datei die Nummer.
- **510:** Der Timeline Editor speichert nur Einheiten, die auch `Convert_TimeStr_to_ms` versteht (`SHEET_UNITS`).
- **511:** Beim Import wird nur das angehängte `/16` entfernt, `Calc_TimesStr` setzt es beim Export wieder an.
- **512:** Der Vergleich der kopierten Bibliothek steht jetzt in `headless_pio.refresh_library_copy` und gilt auch für das Projekt der WLAN-Firmware.
- **516:** `deleterows` und `int_moveRows` arbeiten mit Datenindizes, nicht mit angezeigten Zeilen.
- **523, 524:** Der Namensanfang der Tabellen kommt nie aus der ZIP-Datei. Erweiterungen (Code für die LichtMaschine) werden nur mit eigenem Haken übernommen.
- **525:** Vor jedem Hochladen prüft `M08.Check_ComPort` den Anschluss gegen ein Muster, weil er in eine Befehlszeile kommt.
- **528:** Bei „Single LEDs“ rechnet `_shift_start` Adresse und Startkanal, `_stop_pattern` schaltet alle Kanäle aus. Bei 4 RGB-LEDs bleibt das Muster wie bisher.

**Teilweise behoben:** 507 (Einträge zu Eingängen ab 256 und Prüfungen), 517 (alte Zeilen beim Laden; Blätter, die in der Datei fehlen, bleiben wie bisher stehen), Sammel-Issues 530, 531 und 533 bis 537 (nur die Punkte in der Tabelle).

**Nicht umgesetzt:** 519 (widerspricht einem bewusst eingebauten Verhalten des Timeline Editors und `test_timeline_v37`, Entscheidung offen), 527 (Tests des Updaters), 532, 538, 539 und die übrigen Punkte der Sammel-Issues.

**Prüfung.** `test_codereview_717.py` prüft die meisten Korrekturen. Rot ist im Gesamtlauf nur `test_dyn_config_ext` (wie vorher, braucht P_Schedule). Firmware-Build-Test: 17 von 17 Varianten. **Nicht geprüft:** Hardware, Browser, Windows. Firmware geändert (`Counter.cpp`, `AnalogPattern.cpp`, `mcp_can_nd.cpp`): einmal „Setup übertragen“.

**Neue Punkte für die Checkliste:**
- Zeilen ausblenden, mitten in der Tabelle eine Zeile einfügen, danach mehrere Zeilen markieren und löschen oder verschieben. Die neue Zeile ist sichtbar, und genau die markierten Zeilen sind betroffen.
- Eine kleine MLL_pgf-Datei laden, während eine größere Tabelle offen ist. Unter den geladenen Zeilen bleiben keine alten Zeilen, Farben oder Symbole stehen.
- Timeline Editor: Zeiten wie `2s`, `1,5 min` und `500` eingeben, speichern und neu öffnen. Die Zeiten stimmen in der Tabelle und beim Testen, eine Meldung erscheint nicht.
- Timeline Editor: Ein Muster mit PF_SLOW und lange Zeiten exportieren und wieder importieren. Die Zeiten sind dieselben.
- Multiplexer mit einzelnen LEDs (Single LEDs) und zwei Gruppen, mit Hardware: Die zweite Gruppe schließt direkt an die erste an, beim Ausschalten sind alle LEDs aus.
- „Haus“ öffnen, Räume hinzufügen: Die Höchstzahl der beleuchteten Räume geht mit. Ein Mindestwert über dem Höchstwert wird gemeldet.
- Parameterdialog mit Farbbalken, „An LED zeigen“, mit Hardware: Die LED zeigt die Farbe, nach dem Schließen arbeitet die LichtMaschine normal weiter.
- Einstellungen sichern und auf einem anderen PC übernehmen: Enthält die ZIP-Datei Erweiterungen, erscheint ein Haken. Ohne Haken bleiben die Erweiterungen dieses PCs unverändert.
- Zugzielanzeiger: einen Bahnhof exportieren und wieder einspielen. WLAN-Name und Passwort bleiben eingetragen.
- Hardware Optionen öffnen, in der Suche nichts wählen und schließen. Das Board des Blatts bleibt gleich.
- „Setup übertragen“ auf Nano, ESP32 und Pico, auch über WLAN, mit Hardware: Übertragen klappt wie bisher. Zähler mit Zeitablauf arbeiten auch nach mehreren Minuten richtig.
- Mehr als 256 Eingänge mit Push-Button-Tastern (ESP32 oder Pico, mit Hardware): Die Taster schalten die richtigen Ausgänge.

| Datei | Version | Änderung |
|---|---|---|
| `ExcelAPI/XLA_Application.py` | 1.39 | Issues 516, 517, 530: Löschen und Verschieben mehrerer Zeilen trotz ausgeblendeter Zeilen, Laden leert die Datenblätter vorher, Selection.Rows und Match zählen ab 1 |
| `ExcelAPI/headless_sheet.py` | 1.05 | Issue 506: Neu eingefügte Zeilen bleiben sichtbar, wenn andere Zeilen ausgeblendet sind |
| `_web/forms/house.py` | 1.16 | Issue 514: Die Höchstzahl folgt wieder der Zahl der Räume, Mindestwerte über dem Höchstwert werden gemeldet |
| `_web/forms/macro_params.py` | 1.33 | Issue 515: „An LED zeigen“ schaltet die LichtMaschine in den Direktmodus und beim Ausschalten oder Schließen zurück |
| `_web/forms/options.py` | 1.115 | Issue 522: Schließen und Suchen ändern das Board nur, wenn wirklich eines gewählt wurde |
| `_web/main/quit.py` | 1.05 | Issue 531 (2.9): Herunterfahren und Neustart des Raspberry Pi erkennen auch Vorgänge in anderen Browserfenstern |
| `_web/main/saving.py` | 1.08 | Issues 523, 524: Einstellungen übernehmen fragt, ob auch Erweiterungen übernommen werden |
| `_web/main/update.py` | 1.06 | Issue 531 (2.5): Update anwenden fragt, wenn noch ein Vorgang läuft |
| `_web/timeline2/pattern_timeline_editor_gui_v37.py` | 1.02 | Issue 533 (4.4): Goto-Text wird maskiert |
| `_web/timeline_bridge.py` | 1.05 | Issue 530: Betriebsarten, die mit | verknüpft sind, werden erkannt |
| `_web/timeline_editor.py` | 1.15 | Issues 510, 533 (4.4): Zeiten werden mit einer Einheit gespeichert, die auch die Tabelle versteht (s wird Sec, Minute wird Min), Goto-Text wird maskiert |
| `_web/web_ansi.py` | 1.02 | Issue 536: Sprünge des Cursors sind begrenzt |
| `_web/web_colorcheck.py` | 1.18 | Issue 537 (8.9): Keine negativen LED-Nummern |
| `_web/web_dialogs.py` | 1.28 | Issue 537 (8.2): Angaben, die der eigene Vorgang nicht kennt, kommen aus dem gemeinsamen Bezug |
| `_web/web_graph.py` | 1.21 | Issue 533 (4.10): Der Browser errät den Typ des Hintergrundbilds nicht |
| `_web/web_log.py` | 1.30 | Issue 537: Die Einstellung „nie“ gilt auch nach einem Erfolg |
| `_web/web_params.py` | 1.23 | Issue 513: Vorgaben von Schaltern und Auswahllisten werden richtig angezeigt |
| `_web/web_settings_transfer.py` | 1.03 | Issues 523, 524: Der Namensanfang der Tabellen kommt nie aus der ZIP-Datei, Erweiterungen werden nur mit Haken übernommen |
| `_web/web_update.py` | 1.22 | Issue 523: Pfade mit „..“ und absolute Pfade in der gespeicherten Dateiliste werden nie gelöscht |
| `_web/web_usb_list.py` | 1.05 | Issue 537 (8.6): „Als Text kopieren“ geht auch ohne https |
| `_web/web_z21.py` | 1.09 | Issue 530: Auch eine Rückmeldung mit neun Modulen wird aufgefüllt |
| `_web/web_zugziel.py` | 1.03 | Issue 521: Beim Einspielen eines Bahnhofs bleiben WLAN-Zugang und Verbindungsdaten dieses Rechners erhalten |
| `headless/headless_esp32_ota.py` | 1.36 | Issue 512: Eine veraltete Kopie der Bibliothek im Build-Ordner der WLAN-Firmware wird erneuert |
| `headless/headless_extensions.py` | 1.07 | Issue 524: Namen eigener Erweiterungen werden auch beim Lesen der Datei geprüft, gelöscht wird nur im eigenen Ordner |
| `headless/headless_graph_layout.py` | 1.08 | Issue 533 (4.10): Der Bildtyp des Hintergrundbilds wird aus dem Bild gelesen, nicht aus der Datei übernommen |
| `headless/headless_pio.py` | 1.01 | Issue 512: refresh_library_copy vergleicht die kopierte Bibliothek MobaLedLib mit allen Unterordnern (aus M08_ARDUINO.py 1.90), auch für das Projekt der WLAN-Firmware |
| `headless/headless_zugziel.py` | 1.05 | Issue 521: import_project ergänzt fehlende WLAN- und Verbindungsdaten aus dem vorhandenen Bahnhof |
| `pattgen/M02_Main.py` | 1.01 | Issue 534 (5.3): Fehlermeldungen stürzen nicht mehr ab |
| `pattgen/M04_Column_With.py` | 1.01 | Issue 530: Normale Spaltenbreite nimmt die Zahl der LEDs statt der Zeilennummer, leere Dauer in der ersten Spalte ohne Absturz |
| `pattgen/M05_Goto_Gr_Calc_Height.py` | 1.01 | Issue 530: Die Höhe der Goto-Pfeile wird nicht mehr auf 0 oder 1 gerundet |
| `pattgen/M06_Goto_Graph.py` | 1.01 | Issue 530: Goto-Pfeile über das letzte Feld hinaus stürzen nicht mehr ab, die Höhe der Pfeile wird unterschieden |
| `pattgen/M08_Load_Sheet_Data.py` | 1.04 | Issue 520: Leere Felder in der Dauer-Zeile brechen das Laden nicht mehr ab, nach einem Fehler sind die Ereignisse wieder eingeschaltet |
| `pattgen/M13_Goto_Act.py` | 1.02 | Issue 534 (5.3): Falsche Parameterzahl bei Counter führt zur Meldung statt zum Absturz |
| `pattgen/M17_Import_a_Dec_Macro.py` | 1.04 | Issue 511: Zeiten mit /16 (PF_SLOW) kommen beim Import richtig an, Muster mit einem Zustand lassen sich importieren |
| `proggen/M01_Gen_Release_Version.py` | 1.02 | Issue 518 (5.4): Suche der ersten sichtbaren Zeile ist begrenzt, Breite der Filterspalte |
| `proggen/M06_Write_Header.py` | 1.49 | Issues 534 (5.3), 535 (6.5): Fehlermeldungen stürzen nicht mehr ab, CAN-Adressen nur bis 16383 |
| `proggen/M06_Write_Header_LED2Var.py` | 1.06 | Issue 534 (5.3): Falscher Typ in LED_to_Var führt zur Meldung statt zum Absturz |
| `proggen/M06_Write_Header_SW.py` | 1.26 | Issues 507, 508 (Code-Review): Eingänge ab 256 bei Push-Button-Tastern, Prüfung der Variablennamen und Sound-Pins, Meldungen stürzen nicht mehr ab |
| `proggen/M08_ARDUINO.py` | 1.91 | Issues 512, 525, 534 (5.8): Bibliothekskopie mit Unterordnern vergleichen, Anschluss vor dem Hochladen gegen ein Muster prüfen, alte Datei Start_Arduino_Result.txt vor dem Hochladen löschen |
| `proggen/M09_Select_Macro.py` | 1.08 | Issue 533 (4.9): Text aus der Tabelle wird nicht mehr mit eval ausgewertet |
| `proggen/M18_Save_Load.py` | 1.17 | Issue 518: Übernahme zwischen Selectrix und den anderen Protokollen verschiebt die Spalten richtig, Suche der ersten Zeile ist begrenzt |
| `proggen/M18a_Load_PicoConfig.py` | 1.04 | Issue 518: DeleteElementAt und InsertElementAt liefern das Feld zurück |
| `proggen/M20_PageEvents_a_Functions.py` | 1.24 | Issues 509, 530 (1.10): Erster Klick in eine LED-Spalte schaltet die Ereignisse nicht mehr ab, erster LED-Kanal bei mehreren Zeilen |
| `proggen/M30_Tools.py` | 1.07 | Issue 518: DeleteElementAt und InsertElementAt liefern das geänderte Feld, SplitEx kürzt das Ergebnis und verträgt einen leeren Text |
| `proggen/M38_Extensions.py` | 1.14 | Issue 534 (5.3): Meldung bei fehlerhafter Erweiterung stürzt nicht mehr ab, Issue 524: Name in der platformio.ini nur mit erlaubten Zeichen |
| `proggen/M80_Create_Multiplexer.py` | 1.23 | Issue 528: Bei „Single LEDs“ beginnt jede weitere Gruppe direkt hinter der vorigen, das Ausschalt-Muster umfasst alle LEDs der Gruppe |
| `test_codereview_717.py` | 1.00 | Neu: Korrekturen aus dem Code-Review vom 29.12. (Issues 506 bis 539), Version 7.17 |
| `test_timeline_duration_input.py` | 1.02 | Issue 510: gespeichert wird eine Einheit, die auch die Tabelle versteht |
| `vb2py/vbfunctions.py` | 1.02 | Issue 534: Val liest nan und inf nicht mehr als Zahl |
| `libraries/MobaLedLib/src/Counter.cpp` | | 535: Zeitvergleich mit 16 Bit |
| `libraries/MobaLedLib/src/AnalogPattern.cpp` | | 535: Startzustand auch bei ausgeschaltetem Eingang |
| `libraries/MobaLedLib/src/mcp_can_nd.cpp` | | 535: höchstens 8 Datenbytes |
| `csv/Languages.csv` | | drei neue Texte |
| `install/BETATEST_Checkliste.md` | 5.05 | Punkte 786 bis 814 |
| `install/ANLEITUNG_Installation.md` | 7.17 | Stand |
| `webmobaledlib.py` | 7.17 | VERSION, REQUIRED_FILES, Druckansicht begrenzt die Zeilenbereiche |
| `../wiki/webmobaledlib/pg_speichern.txt` | 1.17 | Erweiterungen beim Übernehmen der Einstellungen |
| `../wiki/webmobaledlib/seiten_update.txt` | 1.55 | Stand 7.17 |

## 7.16 (2026-12-30): Pull Requests 502 bis 505, 540 bis 551 und 553 (Jueff)

**Anlass.** Harold: „Neue PRs prüfen und wenn möglich umsetzen.“ Offen waren 19 Pull Requests von Jueff, alle sind übernommen. 503 bis 505, 543, 544 und 546 bis 549 kamen über den Sammel-Pull-Request 552. Der Entwurf 109 (Windows-Installer) bleibt offen.

**Umsetzung.**
- **501 (PR 503):** Vor dem Umstellen des Boards und vor dem Übersetzen fragt `Ask_Overwrite_Foreign_Device` (M08) den Gerätetyp auch bei Nano und Pico ab (`foreign_device` in `headless_firmware_identity`). Ein in der Geräteauswahl schon bestätigtes Gerät löst keine zweite Rückfrage aus. Ein Gerät ohne Antwort wird wie bisher beschrieben, bei einem stummen Nano dauert die Prüfung etwa 3 s länger.
- **PR 505:** `_Check_Step` (M08) schreibt die Prüfschritte ins Log-Fenster. Geleert wird es jetzt vor der Prüfung (`Begin_Upload_Log`).
- **500 (PR 504):** `open_error_kind` liest unter Windows die Fehlernummer. Nur 5, 32, 33 und 170 gelten als belegt, 2 und 3 wie bisher, andere Nummern sind ein Gerätefehler (`device`).
- **526 (PR 543):** `loaddll` gibt False zurück, statt das Programm mit `sys.exit()` zu beenden.
- **531 (PR 546 bis 549):** Verbindungssperre: `quiet` nur unter `_conn_lock`, Fehlschlag im Seriellen Monitor unter der Sperre freigeben, `connect_if_not_connected` verbindet außerhalb der Sperre, Reset während der Konfigurationsübertragung für alle Geräte abgelehnt.
- **PR 544:** Start-Firmware und Reset des Pico mit picotool, Wartefenster beim Schreiben.
- **530 (PR 545):** `SoundLines` wird nur beim ersten Blatt geleert.
- **529 (PR 541):** Board-Pakete und NmraDcc werden erst nach der Frage zur Seite geschoben (`Replace_Folders`, Ordner `mll_update_backup`) und bei gescheiterter Installation zurückgeholt.
- **PR 550:** `CRange` vergleicht mit `is None`, die Makrosuche liest die Zellen direkt.
- **PR 551:** Der Zeitstempel der Startmeldung bleibt bei unveränderter Kopfdatei gleich (`apply_start_stamp`, `startmeldung.json` im Ordner `Configuration/dyn`). `_LAST_SENT` und `stable_blob_crc` entfallen.
- **499 (PR 502):** `install_cp210x.ps1` lädt den Treiber von Microsoft (Prüfsumme und Signatur geprüft), Option `/nodriver`.
- **Nur Tests:** 540, 542 (`run_tests.py` startet die Dateien gleichzeitig, `--jobs`), 553 (Fake-Geräte: Farbtest, DCC, Eingänge, Anschlussfehler).

**Abweichungen von den Pull Requests.**
- 544 schrieb nur noch mit picotool. Ohne den Treiber WinUSB unter Windows oder ohne installiertes picotool wären Start-Firmware, „Firmware installieren“ und Reset ausgefallen. Jetzt kommt picotool zuerst, sonst wird wie bisher auf das Laufwerk kopiert. Nach Abbruch oder Zeitgrenze gibt es keinen zweiten Versuch.
- 551 merkte sich nur eine Kopfdatei. Bei zwei Blättern im Wechsel wäre jedes Mal neu übertragen worden (das konnte 6.52 schon). Jetzt merkt sich das Programm die letzten 50. Lässt sich die Merkdatei nicht schreiben, geht das Hochladen weiter.
- Versionsnummern an 7.15 angepasst (`web_serial`, `serial_transport`, `M07_COM_Port_New`, `M06`, `headless_dyn_config`, `headless_esp32_ota`), Kopf für `M06_Write_Header_Sound.py` ergänzt.
- `test_geraetefehler.py` lief nur unter Windows, jetzt auch unter Linux.

**Prüfung.** Gesamtlauf unter Linux ohne Firmware-Build-Test. Rot ist nur `test_dyn_config_ext` (wie vorher, braucht P_Schedule im Arduino-Ordner). **Nicht geprüft:** Hardware, Windows, Raspberry Pi, `install_windows.bat` als Ganzes. Kein Firmware-Code geändert.

**Neue Punkte für die Checkliste:**
- Anderes Gerät am COM Port (mit Hardware): Sicherungsverteiler PRO an den Anschluss aus dem Blatt stecken, „Setup übertragen“. Die Rückfrage erscheint, „Abbrechen“ lässt sein Programm unverändert, „Anderes Gerät wählen“ öffnet die Geräteauswahl.
- Prüfschritte im Log-Fenster: unbekannten oder leeren Nano anstecken, „Setup übertragen“. Die Schritte erscheinen nacheinander und bleiben beim Kompilieren stehen.
- Belegter Anschluss (Windows): Anschluss im Seriellen Monitor der ARDUINO IDE öffnen, dann die Geräteauswahl. Er steht weiter als „blockiert“ da.
- Start-Firmware des Pico: mit BOOTSEL einstecken und mit Ja antworten, unter Windows mit und ohne WinUSB-Treiber. Das Wartefenster bleibt, bis der Pico als serielles Gerät erscheint.
- Reset des Pico im Seriellen Monitor, und „Firmware installieren“: keine Fehlermeldung, die Verbindung kommt wieder.
- Schnelles Update (ESP32, Pico, USB und WLAN): zweimal ohne Änderung übertragen, dazwischen das Programm neu starten oder das Blatt wechseln. Es kommt „Schon übertragen“. Nach einer Änderung wird übertragen.
- Verbindung: USB-Kabel ziehen und wieder anstecken, die Verbindung kommt von selbst wieder.
- Große MLL_pgf laden und übertragen: Tabelle und LichtMaschine verhalten sich wie vorher.
- Sound-Kanal im Hauptblatt, ein Blatt mit include einbinden: Der Ton ist weiter da.
- Board-Update in der ARDUINO IDE ablehnen, und einmal ohne Internet ausführen: Das alte Board bleibt installiert.
- `install_windows.bat` auf einem PC ohne CP210x-Treiber: Windows fragt nach der Erlaubnis, danach hat eine Platine mit CP2102 einen COM Port.

| Datei | Version | Änderung |
|---|---|---|
| `proggen/M08_ARDUINO.py` | 1.90 | Rückfrage bei anderem Gerät, Prüfschritte |
| `proggen/M07_COM_Port.py` | 1.37 | Prüfschritte melden |
| `proggen/M07_COM_Port_New.py` | 1.61 | Gerätefehler, Start-Firmware mit Wartefenster |
| `proggen/M06_Write_Header.py` | 1.48 | Zeitstempel festhalten |
| `proggen/M06_Write_Header_Sound.py` | 1.01 | Sound-Kanäle bei include |
| `proggen/M09_Select_Macro.py` | 1.07 | schnellere Makrosuche |
| `proggen/M37_Inst_Libraries.py` | 1.11 | Boards erst nach der Frage ersetzen |
| `proggen/M39_Simulator.py` | 1.21 | fehlende Bibliothek |
| `proggen/M42_Dyn_Config.py` | 1.25 | Vergleich nur noch über die Prüfsumme |
| `ExcelAPI/XLA_Application.py` | 1.38 | Vergleiche mit `is None` |
| `_web/web_serial.py` | 1.67 | Verbindungssperre, Gerätefehler, Reset |
| `_web/forms/select_com_port.py` | 1.83 | Anzeige „Gerätefehler“ |
| `_web/forms/options.py` | 1.114 | Wartefenster |
| `serial_transport.py` | 1.10 | Windows-Fehlernummer |
| `headless/headless_firmware_identity.py` | 1.05 | Gerätetyp bei Nano und Pico |
| `headless/headless_upload.py` | 1.04 | eben geleerter Lauf |
| `headless/headless_ports.py` | 1.05 | Text zum Gerätefehler |
| `headless/headless_pico.py` | 1.14 | picotool, sonst Laufwerk |
| `headless/headless_pico_reset.py` | 1.01 | Reset über `flash_uf2` |
| `headless/headless_pio_cache.py` | 1.04 | gemeinsame Liste der Arduino15-Ordner |
| `headless/headless_dyn_config.py` | 1.23 | `apply_start_stamp` |
| `headless/headless_esp32_ota.py` | 1.35 | Vergleich ohne Datum entfällt |
| `install/install_cp210x.ps1` | 1.00 | neu |
| `install/install_windows.bat` | 1.19 | Treiber CP210x, `/nodriver` |
| `install/ANLEITUNG_Installation.md` | 7.16 | `/nodriver`, Start-Firmware |
| `csv/Languages.csv` | | 16 neue Texte |
| `run_tests.py`, `fake_*.py`, `fakedevice.md`, `test_*.py` | | Tests und Testwerkzeug |
| `webmobaledlib.py` | 7.16 | VERSION, REQUIRED_FILES |
| `../wiki/webmobaledlib/` | | fehlersuche 1.29, pg_arduino 1.36, windows 1.11, seiten_update 1.54 |

## 7.15 (2026-12-30): Änderungs-ZIPs über das Update-Menü

**Anlass.** Ein Tester (Raspberry Pi 400) hat `Aenderungen_seit_Stand_7.13_Stand_7.14.zip` von Hand entpackt. 7.14 lief danach, oben auf der Seite stand aber „Nicht alle Dateien passen zur Version 7.14“ mit „andere Größe“ für jede geänderte Datei. Harold: „Update Testversion“ mit eigenem Link soll auch die Änderungs-ZIPs annehmen.

**Ursache der Meldung.** `release_manifest.json` im Ordner `python` stammte noch vom Vollpaket 7.13. Der Vergleich beim Start meldete deshalb gerade die richtig eingespielten Dateien.

**Umsetzung.**
- Änderungs-ZIPs enthalten ab 7.15 `aenderungen_manifest.json` (Ausgangsversion, Version, Prüfsummen, entfallene Dateien). `tools/aenderungs_zips.py` schreibt sie, entfallene Dateien kommen über `--geloescht` dazu.
- Änderungs-ZIPs bis 7.14 haben keine Prüfliste. Bei ihnen kommt die Ausgangsversion aus dem Dateinamen oder dem Link. Ist sie nicht erkennbar, wird nichts eingespielt.
- Vor dem Einspielen: Die installierte Version muss mindestens die Ausgangsversion und darf nicht neuer als die ZIP sein. Zusätzlich müssen danach alle Dateien die Mindestversionen aus `REQUIRED_FILES` erreichen.
- Es läuft derselbe Weg wie beim vollständigen Release (Sicherung, Journal, alles oder nichts). HOC-Dateien und Wiki-Seiten werden nicht installiert. Gelöscht wird nur, was die ZIP nennt und ein früheres Update installiert hat.
- `release_manifest.json` der Installation wird nachgeführt, der Vergleich beim Start stimmt danach. In den Zwischenspeicher für `repair.py` kommt eine Änderungs-ZIP nicht, `repair.py` braucht ein vollständiges Release.
- Gehört `release_manifest.json` zu einer anderen Version als `webmobaledlib.py`, meldet der Start nur noch fehlende Dateien. Zu alte Dateien meldet weiter der Vergleich mit `REQUIRED_FILES`.

**Einschränkung.** Die Annahme steckt im Programm selbst: Erst ab 7.15 lässt sich eine Änderungs-ZIP über das Menü einspielen, 7.15 selbst noch nicht.

**Prüfung.** Unter Linux mit echten Ständen nachgestellt: die beiden ausgelieferten 7.14-ZIPs auf 7.13, die kumulative 7.14-ZIP auf 6.77, die 7.15-ZIPs auf 6.77, 7.13 und 7.14. Danach stimmen alle Dateien mit dem Repository überein, die Prüfliste passt, von 6.77 aus werden die 18 entfallenen Dateien gelöscht. Im Browser mit einer Test-ZIP (Datei auswählen) eingespielt. Gesamtlauf ohne Firmware-Build-Test: rot ist nur `test_dyn_config_ext` (braucht P_Schedule im Arduino-Ordner). **Nicht geprüft:** Windows, Raspberry Pi, Neustart nach dem Einspielen, Download über einen echten Link.

**Neue Punkte für die Checkliste:**
- Hilfe → Update Testversion, ZIP-Datei auf diesem Rechner: Eine passende Änderungs-ZIP zeigt die Liste der Dateien, lässt sich einspielen, und nach dem Neustart steht oben keine Meldung.
- Dasselbe mit einem eigenen Link auf eine Änderungs-ZIP.
- Eine Änderungs-ZIP, die auf einer neueren als der installierten Version aufsetzt: verständliche Meldung, nichts verändert.

| Datei | Version | Änderung |
|---|---|---|
| `_web/web_update.py` | 1.21 | Änderungs-ZIPs erkennen, prüfen, einspielen |
| `_web/main/update.py` | 1.05 | Texte, Name der eigenen Quelle weitergeben |
| `release_tools.py` | 1.11 | Prüfliste der Änderungs-ZIP, Vergleich beim Start |
| `csv/Languages.csv` | | sechs neue Texte |
| `test_update_aenderungs_zip.py` | 1.00 | neu |
| `webmobaledlib.py` | 7.15 | VERSION, REQUIRED_FILES |
| `install/ANLEITUNG_Installation.md` | 7.15 | Abschnitt 7.1a |
| `../tools/aenderungs_zips.py` | 1.03 | Prüfliste, `--geloescht` |
| `../wiki/webmobaledlib/aktualisieren.txt` | 1.08 | Änderungs-ZIP |

## 7.14 (2026-12-29): LichtMaschine Pro an USB unter Linux verbinden

**Anlass.** Fehlermeldung eines Testers zu 7.02 (Raspberry Pi 400): Verbinden mit der LM Pro über USB scheitert mit „Das Gerät antwortet, aber nicht mit der erwarteten Startmeldung“, Hochladen und WLAN gehen.

**Ursache.** Linux schaltet DTR und RTS beim Öffnen des Anschlusses kurz ein, der ESP32 startet dabei neu. Laut Protokoll beantwortet die Firmware Anfragen erst 2,1 bis 2,5 s nach dem Öffnen, `_open_and_handshake_core` gab nach 2,05 s auf. Empfangen waren genau 353 Bytes: die Meldung des Boot-ROM (304) und die Startmeldung ohne „#?“ (49). Die Konfiguration kommt an, weil `headless_dyn_config` länger fragt. Kein Rückschritt seit 6.94: Auch mit 6.94 scheitern im selben Protokoll alle vier Versuche über USB, verbunden war der Tester dort über WLAN. Mit 6.49 gelang ein Versuch nach 2,10 s.

**Umsetzung.**
- `serial_transport`: `RESET_ANSWER_TIMEOUT` (4 s), `boot_seen` (Bootmeldung im Empfang), `resets_on_open` (Linux und macOS, nicht beim Pico).
- Verbinden: Startet das Gerät beim Öffnen neu oder kommt eine Bootmeldung, fragt das Programm bis zu 4 s statt 2 s. Mit Antwort geht es sofort weiter. Unter Windows bleibt es ohne Bootmeldung bei 2 s.
- Geräteauswahl und Prüfung der Firmware (`_Exchange`, nur ESP32): Nach einer Bootmeldung gilt ebenfalls die Frist von 4 s, die Anfrage wird alle 0,3 s wiederholt. Vorher stand im Protokoll „keine Antwort“.

**Nebenwirkung.** Unter Linux und macOS dauert ein Versuch bei einem stummen Gerät an einem Anschluss für Nano oder ESP32 jetzt 4 s statt 2 s.

**Prüfung.** `test_esp32_linux_verbinden.py` bildet den Neustart mit den Zeiten aus dem Protokoll nach. Gesamtlauf ohne Firmware-Build-Test: rot ist nur `test_dyn_config_ext` (braucht P_Schedule im Arduino-Ordner). An Hardware noch nicht geprüft.

**Neue Punkte für die Checkliste:**
- Raspberry Pi oder Linux, LM Pro an USB: Verbinden gelingt, auch nach „Setup übertragen“ und beim automatischen Verbinden.
- Raspberry Pi oder Linux: Die Geräteauswahl zeigt die LM Pro mit Typ und Version.
- Raspberry Pi oder Linux: Nano und Pico verbinden sich wie bisher.

| Datei | Version | Änderung |
|---|---|---|
| `serial_transport.py` | 1.09 | Frist und Erkennung des Neustarts |
| `_web/web_serial.py` | 1.61 | länger auf die Startmeldung warten |
| `proggen/M07_COM_Port_New.py` | 1.57 | länger auf die Antwort des ESP32 warten |
| `test_esp32_linux_verbinden.py` | 1.00 | neu |
| `webmobaledlib.py` | 7.14 | VERSION, REQUIRED_FILES |

## 7.13 (2026-12-29): Issues 330, 479, 480, 487 und 490

**Anlass.** Harold: neue Issues vor dem Firmware-Test prüfen und lösen, was geht. 488 ist seit 7.10 und 290 seit 7.11 gelöst.

**Umsetzung.**
- **330:** `serial_transport.open_error_kind` nennt den Grund, warum sich ein Anschluss nicht öffnen lässt. Unter Linux und macOS heißt „Zugriff verweigert“ jetzt „keine Rechte“ statt „von einem anderen Programm benutzt“. Der Text mit dem Befehl für die Gruppe steht in `headless_ports.rights_text`, die Gruppe wird vom Gerät gelesen. Geräteauswahl, Verbinden und der Bootmodus des Pico benutzen dieselbe Funktion.
- **479:** Neuer Befehl `!MLLWIFI INFO` in `ESP32WifiUsb.h`. „WLAN über USB einrichten“ liest beim Öffnen und nach der Wahl des Anschlusses das gespeicherte WLAN. Ist der ESP32 verbunden, übernimmt das Programm die IP-Adresse, sonst trägt es den Namen ein und sucht die WLANs. **Abweichend vom Wunsch** wird das Passwort nicht vorbelegt: Sonst könnte jeder, der den ESP32 an USB anschließt, das WLAN-Passwort auslesen. Eine ältere Firmware beantwortet den Befehl nicht, dann wird gleich gesucht.
- **480:** Der Knopf „ESP32-Firmware über WLAN hochladen“ steht im Fenster „Firmware installieren“, im Reiter WLAN (OTA) entfällt er. Der Eintrag im Menü Werkzeuge bleibt.
- **487:** Nur noch 0xD0 beginnt eine Rückmeldung (mehr sendet die Firmware nicht). Eine Rückmeldung mit falscher Prüfsumme oder eine, die nicht innerhalb von 0,5 s vollständig ist, wird nicht weitergegeben, ihre Bytes werden als Text neu ausgewertet.
- **490:** Passt die Partitionstabelle auf dem ESP32 nicht zum Projekt, löscht `flash_usb` den Bereich des Dateisystems und überträgt Bootloader und Partitionstabelle mit. Nur ohne Bootloader im Build (alter ESP32-Kern der Arduino IDE) bleibt die bisherige Meldung.

**Nicht umgesetzt:** 93 (Signatur), 264 und 268 (Geräteauswahl und Menü zusammenführen), 461 (lange Funktionen teilen).

**Prüfung.** Gesamtlauf mit 204 Testdateien: rot ist nur `test_dyn_config_ext` (braucht P_Schedule im Arduino-Ordner), `test_sprachcode` ist einzeln in Ordnung. Firmware-Build-Test (nur Übersetzen, im Container): 15 von 17 im ersten Lauf in Ordnung, die beiden OTA-Varianten (ESP32, ESP32-S3) scheiterten an der neuen WLAN-Abfrage (Makro `sec` in `MobaLedLib.h` gegen `esp_wifi.h`) und laufen nach der Korrektur. Dazu die minimale ESP32-Firmware über `build_platformio_project`. Das Programm des DCC-Arduinos (`23_A.DCC_Interface.ino`) gehört nicht zu diesem Test, die Hex-Dateien stammen aus Pull Request 492. Harold hat am 2026-12-29 geprüft: Übertragen und Verbinden mit Nano, ESP32 und Pico, „WLAN über USB einrichten“ und das schnelle Update nach der ersten DCC-Adresse (ESP32, Pico). **Nicht geprüft:** rechter Arduino, ESP32-S3, Zugriff vom iPad.

**Test-Release V4.1.0-7.13.** Enthält 7.03 bis 7.13, kein neuer Programmcode. Gesamtlauf mit deutscher Spracheinstellung: rot ist nur `test_dyn_config_ext`. Update von V4.0.1 und 7.02 (die auf GitHub veröffentlichten ZIPs) mit dem Update-Code dieser Versionen unter Linux nachgestellt: 243 und 2 Dateien gelöscht, die Prüfliste stimmt danach.

**Neue Punkte für die Checkliste:**
- ESP32 mit neuer Firmware, WLAN eingerichtet: „WLAN über USB einrichten“ zeigt WLAN-Name und IP-Adresse. Ohne erreichbares WLAN erscheint die Liste der WLANs.
- ESP32 mit gelöschtem Flash: „Minimale WLAN Firmware per USB hochladen“ läuft durch, der ESP32 startet.
- Linux, Benutzer nicht in der Gruppe dialout: Die Geräteauswahl zeigt „keine Rechte“ und den Befehl.
- Rückmeldungen an den Z21-Simulator (Belegtmeldungen) kommen weiter an, an USB mit Nano, ESP32 und Pico.
- Menü Werkzeuge, Firmware installieren: Der Knopf „ESP32-Firmware über WLAN hochladen“ öffnet das Fenster.

| Datei | Version | Änderung |
|---|---|---|
| `serial_transport.py`, `headless/headless_ports.py`, `headless/headless_pico.py` | 1.08, 1.04, 1.09 | 330 |
| `proggen/M07_COM_Port_New.py`, `_web/forms/select_com_port.py` | 1.56, 1.82 | 330 |
| `_web/web_serial.py` | 1.60 | 330, 487 |
| `headless/headless_esp32_ota.py`, `proggen/M43_ESP32_OTA.py` | 1.34, 1.03 | 479, 490 |
| `_web/web_esp32_ota.py`, `LEDs_AutoProg/ESP32WifiUsb.h` | 1.14, 1.05 | 479 |
| `_web/forms/options.py` | 1.113 | 480 |
| `csv/Languages.csv` | | acht neue Texte |
| `test_issues_713.py` | 1.00 | neu |
| `test_esp32_ota_ablauf.py`, `test_esp32_build_directory.py`, `test_dyn_config_wlan.py`, `test_pico_driver.py` | 1.04, 1.02, 1.14, 1.05 | angepasst |
| `wiki/webmobaledlib/ota.txt`, `seiten_update.txt` | 1.17, 1.52 | 479, 480 |
| `install/BETATEST_Checkliste.md` | 5.04 | Punkte 750 bis 785 zu 7.03 bis 7.13 |
| `install/ANLEITUNG_Installation.md` | 7.13 | Version |
| `webmobaledlib.py` | 7.13 | VERSION, REQUIRED_FILES |

## 7.12 (2026-12-29): Version des rechten Arduino (Pull Request 492)

**Anlass.** Das Programm konnte bisher nicht sehen, welche Version auf dem rechten Arduino (DCC, Selectrix, LNet) läuft.

**Umsetzung.**
- Nach dem Verbinden sendet der PC 50 ms Break auf der Leitung zum LED-Arduino. Der rechte Arduino antwortet mit Kennung, Variante und Version (zum Beispiel `!DCCA1.62`), die LichtMaschine reicht die Zeile weiter. Am eigenen USB antwortet er auf `#?` und `~MLLINFO`. Auswertung in `headless/headless_right_arduino.py`, Firmware in `Right_Arduino_Serial.h`.
- Die Version steht in den Hardware Optionen. Ist sie älter oder passt „Taste losgelassen selbst erzeugen“ nicht zur Einstellung, fragt das Programm: Installieren oder Ignorieren.
- „Taste losgelassen selbst erzeugen“ hat drei Stufen: Aus, Automatisch, Immer. Dazu gibt es je eine Hex-Datei des DCC-Programms.
- **Geändertes Verhalten:** Bisher hat ohne eigene Einstellung der LED-Arduino das Loslassen nachgebildet. Jetzt ist die Vorgabe „Automatisch“ im DCC-Arduino. Läuft dort noch das alte Programm und meldet die Zentrale das Loslassen nicht, können Tasten gedrückt bleiben, bis das angebotene Update installiert ist. Das Angebot kommt nur bei PlatformIO, nicht mit der Arduino IDE.
- Die Quellen von Selectrix und LNet liegen nicht in diesem Repository, ihr Stand ist Hardi-St/MobaLedLib#38.
- **Geändert gegenüber 492:** nur Zusammenführung mit 7.03 bis 7.11 (Rangfolge in der Geräteauswahl, Versionsnummern) und eine unbenutzte Funktion in `M08_ARDUINO.py` entfernt.

**Prüfung.** Gesamtlauf mit 203 Testdateien (ohne `test_firmware_build.py` und `test_firmware_dblclick_page.py`): rot ist nur `test_dyn_config_ext` (braucht P_Schedule im Arduino-Ordner). `test_log_drag` scheiterte unter Last, `test_sprachcode` an der deutschen Spracheinstellung des Laufs, beide sind einzeln in Ordnung. Jürgen hat an zwei Nanos mit CH340 und DCC geprüft (Versionsabfrage, Hochladen beider Arduinos, Wechsel der Einstellung, Ignorieren), allerdings vor der Zusammenführung. **Nicht geprüft:** Übersetzen der Firmware auf diesem Stand (`test_firmware_build.py`), laufender DCC-Verkehr, Selectrix und LNet an Hardware, Pico, Nano mit FTDI, rechter Arduino ohne eigenes USB-Kabel.

**Neue Punkte für die Checkliste:**
- Nano mit DCC-Arduino, LichtMaschine neu übertragen: Nach dem Verbinden steht die Version des rechten Arduino in den Hardware Optionen.
- Alter Stand auf dem rechten Arduino: Es kommt die Frage nach dem Aktualisieren. Installieren lädt das Programm hoch, Ignorieren fragt erst wieder, wenn sich an den Versionen etwas ändert.
- „Taste losgelassen selbst erzeugen“ auf Aus, Automatisch und Immer stellen: Das Programm bietet jeweils die passende Fassung an.
- Laufender DCC-Verkehr beim Verbinden: Die Schaltbefehle kommen weiter an.
- Selectrix und LNet: Version wird angezeigt, Schalten geht wie bisher.
- Rechter Arduino ohne eigenes USB-Kabel: Das Programm führt durch das Umstecken.
- Nano ohne rechten Arduino, ESP32 und Pico: keine Frage nach dem rechten Arduino.

| Datei | Version | Änderung |
|---|---|---|
| `headless/headless_right_arduino.py` | 1.01 | neu |
| `serial_transport.py`, `_web/web_serial.py`, `_web/main/connection.py` | 1.07, 1.59, 1.09 | 492 |
| `_web/forms/options.py`, `_web/forms/select_com_port.py`, `_web/main/dcc_buttons.py` | 1.112, 1.81, 1.02 | 492 |
| `_web/web_device_rules.py`, `_web/web_startpage.py` | 1.04, 1.25 | 492 |
| `proggen/M06_Write_Header.py`, `M07_COM_Port_New.py`, `M08_ARDUINO.py`, `M28_Diverse.py`, `M32_DCC.py` | 1.47, 1.55, 1.88, 1.07, 1.07 | 492 |
| `csv/Lichtmaschinen_prop.json`, `csv/Languages.csv` | 1.23 | 492 |
| `LEDs_AutoProg/LEDs_AutoProg.ino`, `23_A.DCC_Interface.ino`, `Right_Arduino_Serial.h` | Rechter Arduino 1.00, 1.62, neu | 492 |
| `firmware/23_A.DCC_Interface.hex`, `.AUTOMATIC.hex`, `.ON.hex`, `23_A.LNet_Interface.hex`, `23_A.Selectrix_Interface.hex` | DCC 1.62 | 492 |
| `test_rechter_arduino.py` | 1.00 | neu |
| `test_codereview_firmware.py`, `test_dcc_geraeteauswahl.py`, `test_firmware_local_zip.py`, `test_geraete_identity.py`, `test_pico_device_dialog.py` | siehe Dateikopf | angepasst |
| `wiki/webmobaledlib/pg_arduino.txt`, `seiten_update.txt` | 1.35, 1.50 | rechter Arduino |
| `webmobaledlib.py` | 7.12 | 492, VERSION, REQUIRED_FILES |

## 7.11 (2026-12-29): ESP32 mit CH340 oder FTDI (Pull Request 486, Issue 290)

**Anlass.** Der USB-Chip CH340, CH341, CH9102 oder FTDI sitzt auf Nano- und auf ESP32-Platinen. Bisher galt er immer als Nano.

**Umsetzung.**
- Neuer Haken „ESP32 mit CH340 oder FTDI bei der Suche erkennen“ in den ESP32-Geräteoptionen, je Blatt gespeichert (`esp32_options["usb_serial"]`), Vorgabe aus.
- Mit Haken stehen solche Anschlüsse als „Nano oder ESP32 (nicht bestätigt)“ in der Liste. Sie werden nie von selbst gewählt. Vor der ESP32-Prüfung wird der Bootloader eines Nano angesprochen, ohne Nachweis fragt das Programm nach.
- Die Regeln stehen in `Lichtmaschinen_prop.json` (`possible`, `bridge`), ausgewertet in `headless_usb_detect.possible_platforms`.
- Unabhängig vom Haken: Während der Prüfung eines Anschlusses steht ein Wartefenster ohne Knöpfe, ein erkannter Nano oder ESP32 wird bis zum Abstecken gemerkt.
- **Geändert gegenüber 486:** Das Wartefenster (`web_dialogs.busy_window`) wartet nicht auf die Oberfläche. Die Prüfung läuft auch unter der Verbindungssperre und hätte sich mit einer Oberfläche, die auf diese Sperre wartet, gegenseitig blockieren können. Der Bezug zum Browserfenster beim automatischen Verbinden wird wieder freigegeben (Regel seit 7.05).

**Prüfung.** Gesamtlauf mit 202 Testdateien (ohne `test_firmware_build.py`): rot ist mit deutscher Spracheinstellung nur `test_dyn_config_ext` (braucht P_Schedule im Arduino-Ordner). `test_dcc_geraeteauswahl`, `test_esp32s3` und `test_hardware_type` scheiterten bisher im Container nur an der englischen Spracheinstellung, mit `LC_ALL=de_DE.UTF-8` laufen sie. **Nicht geprüft:** echte Platinen, auch nicht von Jürgen mit einem ESP32 mit CH340 oder FTDI.

**Neue Punkte für die Checkliste:**
- Nano mit CH340 ohne den Haken: Gerätesuche, Verbinden und Hochladen gehen wie bisher.
- ESP32 mit CP2102: Gerätesuche und Hochladen gehen wie bisher, während der Prüfung steht kurz ein Wartefenster.
- ESP32 mit CH340 oder FTDI, Haken an: Der Anschluss steht als „Nano oder ESP32 (nicht bestätigt)“ in der Liste, nach OK wird der Chip geprüft, Hochladen geht.
- Haken an und ein Nano am gewählten Anschluss: Es kommt „Nano erkannt“.

| Datei | Version | Änderung |
|---|---|---|
| `_web/forms/select_com_port.py`, `_web/forms/options.py` | 1.79, 1.109 | 486 |
| `_web/web_device_rules.py`, `_web/web_serial.py` | 1.03, 1.58 | 486 |
| `_web/web_dialogs.py`, `_web/main/connection.py` | 1.27, 1.07 | 486, geändert |
| `headless/headless_usb_detect.py`, `headless/headless_sheet_settings.py` | 1.13, 1.01 | 486 |
| `proggen/M07_COM_Port.py`, `proggen/M07_COM_Port_New.py`, `proggen/M08_ARDUINO.py` | 1.36, 1.52, 1.84 | 486 |
| `csv/Lichtmaschinen_prop.json`, `csv/Languages.csv` | 1.22 | 486 |
| `test_esp32_ch340.py` | 1.02 | neu |
| `test_build_upload_failure.py`, `test_hardware_type.py`, `test_sicherungsverteiler_pro.py`, `test_usb_detect.py` | 1.10, 1.14, 1.14, 1.07 | 486 |
| `wiki/webmobaledlib/fehlersuche.txt`, `seiten_update.txt` | 1.28, 1.49 | ESP32 mit CH340 oder FTDI |
| `webmobaledlib.py` | 7.11 | 486, VERSION, REQUIRED_FILES |

## 7.10 (2026-12-29): Pull Requests 481, 485, 489, 491, 493 und 494 (Jueff)

**Anlass.** Jürgen hat nach dem Test-Release 7.02 elf Pull Requests erstellt, alle auf Stand 7.02. 486 folgt mit 7.11, 492 mit 7.12.

**Umsetzung.**
- **489 (Issue 488):** `Mainboard_LED` nimmt Pin-Aliasse wie `KEY80_P1` an, auf ESP32 und Pico auch `GPIO17`. Ein Pin, der kein Ausgang sein kann oder schon anders benutzt wird, wird mit Meldung abgelehnt. Beim ESP32 stehen 34, 35, 36 und 39 nicht mehr in `O_Pins` (reine Eingänge).
- **493:** Schnelles Update: Der erste Speicherwert und die erste externe Adresse eines Blatts ändern die Signatur der Firmware nicht mehr. Ohne Adressen bleibt Pin A1 (Pico: GP27) frei. Ausnahme: CAN-Blatt mit ESP32-S3.
- **494:** Jedes PlatformIO-Projekt hat seinen eigenen Build-Ordner (`build_<PROJECT_HASH>`). Vorher löschten sich die Projekte den gemeinsamen Ordner, wenn `PLATFORMIO_WORKSPACE_DIR` gesetzt ist. Die Wege, die `firmware.bin` suchen, fragen PlatformIO nach dem Ordner und passen weiter.
- **491:** Mehrere Browserfenster: Gemeinsame Rückrufe (Anschluss des Blatts, WLAN-Ziel, Fenster aus den Optionen) gehen an das bediente Fenster, siehe `_web/web_active_window.py`.
- **Geändert gegenüber 491:** Seit 7.05 läuft ein Vorgang weiter, wenn sein Fenster geschlossen wird. Die Zuordnung zum Fenster wird deshalb im Worker gesetzt und gilt bis zum Ende des Vorgangs.
- **481 (Issue 442):** Übernommen ist nur der Zähler im Simulator. Die Firmware ist seit 7.07 berichtigt.
- **485:** Testwerkzeug: Der ESP32-Fake liefert eine Partitionstabelle.
- **Nicht übernommen:** 482 (Issue 440) und 483 (Issue 422) stecken seit 7.07 im Programm. 484 (Issue 443) bricht beim Nano mit mehr als 8 gespeicherten Eingängen je Zeile ab, seit 7.07 kommt stattdessen ein Hinweis.

**Prüfung.** Gesamtlauf mit 201 Testdateien (ohne `test_firmware_build.py`): rot sind dieselben vier wie in 7.09 (`test_dyn_config_ext`, `test_dcc_geraeteauswahl`, `test_esp32s3`, `test_hardware_type`, nur im Container). **Nicht geprüft:** Übersetzen der Firmware auf diesem Stand, echte Geräte, Windows.

**Neue Punkte für die Checkliste:**
- LichtMaschine Pro: `Mainboard_LED(KEY80_P1, …)` schaltet Pin 1 des KEY80-Steckers, mit und ohne schnelles Update.
- ESP32: `KEY80_P12` wird mit Meldung abgelehnt, `GPIO17` schaltet wie `KEY80_P1`. `GPIO34` und auf dem Nano `GPIO2` werden abgelehnt.
- ESP32 und Pico: Erste DCC-Adresse mit Typ AnAus eintragen und hochladen. Es wird nur die Konfiguration übertragen und der Eingang schaltet (nach dem Update einmal vollständig).
- Mit „Schaltzustände speichern“: Der Zustand ist nach einem Neustart wiederhergestellt.
- Pico mit zweitem Arduino: Die Befehle kommen weiter an.
- Zwei Browserfenster, in jedem ein Blatt mit anderem Anschluss: „Verbinden“ öffnet immer den Anschluss des Blatts in dem Fenster, in dem geklickt wurde.

| Datei | Version | Änderung |
|---|---|---|
| `LEDs_AutoProg/LEDs_AutoProg.ino` | PinAlias 1.00, Adressen 1.00 | 489, 493 |
| `proggen/M06_Write_Header.py` | 1.46 | 489 (1.44), 493 (1.45, 1.46) |
| `proggen/M06_Write_Header_SW.py` | 1.25 | 489 |
| `proggen/M08_ARDUINO.py`, `platformio.ini` | 1.83 | 494 |
| `headless/headless_hex_upload.py` | 1.04 | 494 |
| `headless/headless_dyn_config.py` | 1.21 | 489 |
| `_web/forms/macro_params.py` | 1.32 | 489 |
| `_web/web_active_window.py` | 1.00 | neu, 491 |
| `_web/main/main_page.py`, `_web/main/tab_pages.py` | 1.11, 1.02 | 491 |
| `_web/forms/exchange_banner.py` | 1.10 | 491 |
| `simulator_linux/wrapper_linux.cpp` | 1.02 | 481 |
| `csv/Platform_Parameters.csv`, `csv/Par_Description.csv`, `csv/Languages.csv` | | 489 |
| `fake_geraete.py`, `fakedevice.md` | 1.01, 1.02 | 485 |
| `test_mainboard_pin_alias.py`, `test_speicherwerte_dyn.py`, `test_bedientes_fenster.py` | 1.00, 1.01, 1.00 | neu |
| `test_esp32_build_directory.py`, `test_fake_geraete.py` | 1.01, 1.02 | 494, 485 |
| `webmobaledlib.py` | 7.10 | 491, VERSION, REQUIRED_FILES |

## 7.09 (2026-12-29): Bibliotheken für PlatformIO mit festem Stand (Issue 454)

**Anlass.** Rest von Issue 454 aus dem Code-Review von Jürgen. Harold hat dafür den Firmware-Build-Test beauftragt (2026-12-29).

**Umsetzung.**
- `WiFiManager`, `LocoNet2` und `AnalogScanner` stehen mit einem festen Commit in der `platformio.ini`, in allen Umgebungen. Es sind die Stände, die PlatformIO am 2026-12-29 ohne Angabe geladen hat, der Inhalt ist verglichen und gleich.
- `NmraDcc` hat seit 7.08 die feste Version 2.0.17.
- Die Stände stehen oben in `M08_ARDUINO.py` (`NMRADCC_VERSION`, `WIFIMANAGER_LIB`, `LOCONET2_LIB`, `ANALOGSCANNER_LIB`).
- PlatformIO lädt die drei Bibliotheken beim ersten Hochladen einmal neu.

**Prüfung.** `test_firmware_build.py` mit PlatformIO 6.1.18: 17 von 17 Varianten bauen (Nano 3, Pico 2, ESP32 8, ESP32-S3 4), damit sind auch die Firmware-Änderungen aus 7.07 übersetzt. Gesamtlauf mit 194 Testdateien: rot sind dieselben vier wie in 7.03 (nur im Container). **Nicht geprüft:** Hochladen und Betrieb an Hardware.

**Neue Punkte für die Checkliste:**
- Mit PlatformIO auf ESP32 und Pico hochladen (Internet nötig): Die Bibliotheken werden einmal neu geladen, danach geht alles wie bisher.
- ESP32: WLAN über das Einrichtungsportal einrichten, geht wie bisher.

| Datei | Version | Änderung |
|---|---|---|
| `proggen/M08_ARDUINO.py` | 1.82 | 454 |
| `test_codereview_aufraeumen.py` | 1.01 | 454 |
| `webmobaledlib.py` | 7.09 | VERSION, REQUIRED_FILES |

## 7.08 (2026-12-28): Aufräumen im Upload und im übersetzten VBA-Code (Issues 454, 458 bis 461)

**Anlass.** Letzte Punkte aus dem Code-Review von Jürgen.

**Umsetzung.**
- **459:** Die PlatformIO-Umgebung zur Platine steht nur noch in `M08_ARDUINO.PIO_Environment`. Für eine unbekannte Platine kommt eine Meldung, bisher wurde still für `nano_new` gebaut.
- **458:** Die DCC-Automatik „Taste losgelassen“ steht weiter in der Firmware der LichtMaschine und im Programm des DCC Arduinos. Ein neuer Test lässt beide dieselben 480 Befehle verarbeiten und verlangt dasselbe Ergebnis. Ein gemeinsamer Header ist nicht gebaut: Dafür müsste die fertige Firmware des DCC Arduinos neu übersetzt und an Hardware geprüft werden.
- **460:** Nicht benutzte Funktionen in M23, M24, M33, M60 und `Tabelle2.py` gelöscht. `ParseJSONFile` liefert bei fehlender Datei ein leeres Ergebnis statt eines Fehlers.
- **454, zum Teil:** `NmraDcc` hat die feste Version 2.0.17, das ist die neueste im PlatformIO-Verzeichnis (August 2024). Offen: WiFiManager, LocoNet2 und AnalogScanner, dafür braucht es den Firmware-Build-Test.
- **461, zum Teil:** `Create_Start_ESP32_Sub_Linux` war ohne Aufruf und ist gelöscht (über 320 Zeilen). `Compile_and_Upload_Prog_to_Arduino` ist nicht aufgeteilt, das ist ein großer Umbau im zentralen Ablauf.
- In 7.07 stand ein Text doppelt in `Languages.csv`, das ist berichtigt.

**Prüfung.** 6 neue Tests. Gesamtlauf für 7.07 und 7.08 mit 194 Testdateien: rot sind dieselben vier wie in 7.03 (nur im Container). **Nicht geprüft:** Übersetzen der Firmware mit der festen Version von NmraDcc, Hochladen an Hardware.

**Neue Punkte für die Checkliste:**
- Mit PlatformIO nacheinander auf Nano, ESP32 und Pico hochladen: geht wie bisher.
- DCC Arduino in den Optionen neu programmieren: geht wie bisher.
- Zeilen verschieben und duplizieren, Farbtest öffnen, „Importieren v. altem Programm“: geht wie bisher.

| Datei | Version | Änderung |
|---|---|---|
| `proggen/M08_ARDUINO.py` | 1.81 | 454, 459, 461 |
| `proggen/M23_Add_Move_Del_Row.py`, `proggen/M24_Mouse_Insert_Pos.py` | 1.01, 1.01 | 460 |
| `proggen/M33_WebApi.py`, `proggen/M60_CheckColors.py` | 1.01, 1.04 | 460 |
| `proggen/Tabelle2.py` | 1.00 | 460, Kopf |
| `csv/Languages.csv` | | neue Texte |
| `test_codereview_aufraeumen.py` | 1.00 | neu |
| `test_codereview_firmware.py`, `test_esp32s3.py` | 1.01, 1.09 | 458, 454 |
| `webmobaledlib.py` | 7.08 | VERSION, REQUIRED_FILES |

## 7.07 (2026-12-28): Grenzen in der Firmware (Issues 422, 439 bis 443)

**Anlass.** Fortsetzung der Punkte aus dem Code-Review von Jürgen: Firmware der LichtMaschine.

**Umsetzung.**
- **422:** `Send_Inputs()` zählt mit 16 Bit. Ab 253 gemeldeten Eingängen lief die Schleife endlos. Das Programm meldet jetzt, wenn mehr als 1778 Eingänge gemeldet werden sollen: Mehr passt nicht in eine Nachricht.
- **442:** `Update_LED2Var()` zählt auf ESP32 und Pico mit 16 Bit. Ab 256 Einträgen lief die Schleife endlos. Der Nano bleibt unverändert.
- **441:** CAN: Die Länge ist auf 8 Byte begrenzt (Längenangabe 9 bis 15 schrieb über den Puffer hinaus). Anforderungen ohne Daten (RTR) und Nachrichten unter 6 Byte schalten nichts mehr.
- **439:** Tonbefehle: Lesen, Entfernen und Eintragen laufen unter derselben Sperre, gesendet wird außerhalb. Bei vollem Puffer stimmt die gemeldete Länge auch auf ESP32 und Pico, vorher wurde die Konfiguration danach falsch gelesen.
- **440:** DCC, Automatik „Taste losgelassen“: Die Einstellung und der ermittelte Zustand sind getrennt. Eine falsche Erkennung wird beim nächsten echten Loslassen berichtigt, auch nach einem Neustart.
- **443:** Der Nano speichert je Zeile ein Byte, also 8 Ein/Aus-Eingänge. Das bleibt so, weil der Flash dort knapp ist. Das Programm weist jetzt beim Übertragen darauf hin, je Blatt und Zeilen einmal pro Programmlauf, nur wenn „Schaltzustände speichern“ an ist.

**Prüfung.** 6 neue Tests: Sie übersetzen die echten Funktionen mit g++ und spielen die Grenzfälle durch. Mit dem alten Stand schlagen 5 davon fehl. Der Gesamtlauf steht bei 7.08 (beide Versionen zusammen). **Nicht geprüft:** Übersetzen der ganzen Firmware (`test_firmware_build.py`, nur auf Wunsch) und Betrieb an Hardware.

**Neue Punkte für die Checkliste:**
- Firmware für Nano, ESP32 und Pico neu übertragen: DCC-Schalter, Töne und Testtasten gehen wie bisher.
- ESP32 mit DCC und einer Zentrale, die das Loslassen meldet: Einen Schalter mehrmals drücken und loslassen, er bleibt im gewählten Zustand.
- Sound-Modul: mehrere Töne schnell nacheinander auslösen, sie werden der Reihe nach gespielt.
- Nano mit „Schaltzustände speichern“ und einer Zeile mit 9 Ein/Aus-Eingängen: Beim Übertragen kommt einmal der Hinweis. Mit ESP32 kommt er nicht.
- Falls vorhanden: Weichen über CAN (Märklin) schalten wie bisher.

| Datei | Version | Änderung |
|---|---|---|
| `LEDs_AutoProg/LEDs_AutoProg.ino` | Grenzen 1.00 | 422, 441, 442 |
| `LEDs_AutoProg/SoundProcessor.h` | | 439 |
| `libraries/MobaLedLib/src/DCCInterface.h`, `.cpp` | | 440 |
| `libraries/MobaLedLib/src/MLL_CAN/ESP32SJA1000.cpp` | | 441 |
| `proggen/M06_Write_Header.py` | 1.43 | 443 |
| `proggen/M06_Write_Header_SW.py` | 1.24 | 422 |
| `csv/Languages.csv` | | neue Texte |
| `test_codereview_firmware.py` | 1.00 | neu |
| `webmobaledlib.py` | 7.07 | VERSION, REQUIRED_FILES |

## 7.06 (2026-12-28): Dateien, Netz und Einstellungen (Issues 421, 431, 432, 434, 435, 447)

**Anlass.** Fortsetzung der Punkte aus dem Code-Review von Jürgen: Schutz der Oberfläche und der Dateien.

**Umsetzung.**
- **421:** Die Oberfläche antwortet nur unter IP-Adressen, dem Rechnernamen, Namen ohne Punkt und Namen im Heimnetz (`.local`, `.fritz.box`, …). WebSocket und schreibende Anfragen brauchen eine passende Herkunft (`Origin`). Die Prüfung liegt vor der Anmeldung (`web_hosts.HostMiddleware`). Andere Namen, zum Beispiel für einen Reverse Proxy: Einstellungen → Netzzugriff → Weitere Namen (`network.json`) oder `MLL_ALLOWED_HOSTS`.
- **431:** Ein zweites Programm mit demselben Datenordner startet nicht mehr, auch nicht auf einem anderen Port. Mit eigenem `MLL_DATA_DIR` geht es.
- **432:** Scheitert die Übernahme gesicherter Einstellungen, kommt der alte Stand vollständig zurück. Eine Startmeldung nennt den Grund, das Programm versucht es insgesamt dreimal.
- **434:** Abgelegte Dateien und Hintergrundbilder werden nur bis zur Grenze gelesen. `/mll_drop` verlangt den Dateinamen, nicht abgeholte Dateien verfallen nach zwei Minuten.
- **435:** OTA-Passwörter kommen nur mit einem Haken in die ZIP der Einstellungen. Beim Übernehmen bleiben Passwörter erhalten, die es auf dem PC schon gibt.
- **447:** Adresse und temporäre Datei eines Downloads verschwinden eine Minute nach dem Schließen des Dialogs.

**Prüfung.** 13 neue Tests. Gesamtlauf mit 192 Testdateien: rot sind dieselben vier wie in 7.03 (nur im Container). Am laufenden Programm geprüft: fremder Name 403, fremde Herkunft 403, 51 MB 413, zweites Programm auf anderem Port abgelehnt, Feld „Weitere Namen“. **Nicht geprüft:** Zugriff vom iPad und über einen Reverse Proxy, Sperre des Datenordners unter Windows.

**Neue Punkte für die Checkliste:**
- Oberfläche vom zweiten Gerät über IP-Adresse und über den Namen (`…local`, `….fritz.box`) öffnen: Beides geht wie bisher.
- Reverse Proxy oder eigener Name: Es kommt die Meldung „nicht zugelassen“. Den Namen unter Einstellungen → Netzzugriff → Weitere Namen eintragen, danach geht es.
- Programm läuft, ein zweites mit `--port 8081` starten: Es meldet, dass der Datenordner schon benutzt wird.
- Einstellungen sichern ohne und mit Haken bei den OTA-Passwörtern, auf einem anderen PC übernehmen: Vorhandene Passwörter bleiben.
- Protokoll herunterladen und eine MLL_PGF-Datei auf die Tabelle ziehen: Beides geht wie bisher.

| Datei | Version | Änderung |
|---|---|---|
| `_web/web_hosts.py` | 1.00 | neu, 421 |
| `_web/web_auth.py`, `_web/web_network.py`, `_web/web_access.py` | 1.07, 1.03, 1.16 | 421 |
| `_web/web_instance.py` | 1.01 | 431 |
| `_web/web_settings_transfer.py` | 1.02 | 432, 435 |
| `_web/web_file_problems.py` | 1.02 | 432 |
| `_web/web_body.py` | 1.00 | neu, 434 |
| `_web/web_graph.py` | 1.20 | 434 |
| `_web/main/saving.py` | 1.07 | 434, 435 |
| `_web/main/main_page.py`, `headless/headless_tempdir.py` | 1.10, 1.02 | 447 |
| `csv/Languages.csv` | | neue Texte |
| `test_codereview_dateien_netz.py` | 1.00 | neu |
| `webmobaledlib.py` | 7.06 | 431, 434, VERSION, REQUIRED_FILES |
| Wiki `pg_speichern`, `wz_netzwerk`, `fehlersuche`, `seiten_update` | 1.16, 1.09, 1.27, 1.48 | angepasst |

## 7.05 (2026-12-28): Vorgänge, Verbinden und Beenden (Issues 423, 426 bis 430, 433, 444 bis 446)

**Anlass.** Fortsetzung der Punkte aus dem Code-Review von Jürgen: Abläufe, die sich gegenseitig stören konnten.

**Umsetzung.**
- **423:** Beenden, Neustart, Update und Wechsel des Arbeitsbereichs fragen nach, wenn noch ein Vorgang läuft, auch in einem anderen Browserfenster (`Quit.may_interrupt`).
- **426:** Wird das Fenster während eines Vorgangs geschlossen, bleibt die Sperre bis zum Ende des Threads (`run_in_worker` mit `asyncio.shield`). Vorher war während eines Uploads ein zweiter möglich.
- **427:** Tabellenabgleich: Übernehmen und Rückgängig sind während eines Vorgangs gesperrt, die Freigabe wartet.
- **428:** Dialoge erscheinen immer im Fenster ihres Vorgangs. `set_bridge` gibt einen Bezug zurück, den Worker mit `in_own_context` starten, danach `clear_bridge(bezug)`.
- **429:** Eine Nachricht gilt erst als gesendet, wenn sie geschrieben ist (`_tx_pending`). Vorher konnte sie zwischen Entnehmen und Schreiben verloren gehen.
- **430:** `connect` zeigt Meldungen und die Geräteauswahl erst nach dem Freigeben der Sperre.
- **433:** Der Tabellenabgleich führt den Import in einer Hilfsdatei zusammen. Scheitert er, bleibt die Hauptdatei wie zuletzt gespeichert.
- **444:** Die Freigabe des Tabellenabgleichs arbeitet nur nach einer Änderung und schreibt keine Datei mehr alle 3 Sekunden.
- **445:** Trennen und Speichern beim Beenden laufen im Worker, die Oberfläche zeigt „Das Programm wird beendet …“.
- **446:** Speichern ohne zweite Kopie der Daten, Zwischensicherung ohne Einrückung.

**Prüfung.** 11 neue Tests. Gesamtlauf mit 191 Testdateien: rot sind dieselben vier wie in 7.03 (nur im Container). Beenden im Browser geprüft. **Nicht geprüft:** Verbinden, Senden und Beenden mit einer echten LichtMaschine, Tabellenabgleich zwischen zwei PCs.

**Neue Punkte für die Checkliste:**
- Während „Zum Arduino schicken“ in einem zweiten Browserfenster „Beenden“ wählen: Das Programm fragt nach, mit „Warten“ läuft das Hochladen weiter.
- Während „Zum Arduino schicken“ das Browserfenster schließen und neu öffnen: Ein zweites Hochladen ist gesperrt, bis das erste fertig ist.
- LichtMaschine abziehen, „Verbinden“ wählen, die Geräteauswahl offen lassen: Die übrige Oberfläche antwortet weiter.
- Verbunden beenden und neu starten: Die LichtMaschine lässt sich wieder verbinden, die letzte Einstellung ist gespeichert.
- Tabellenabgleich zwischen zwei PCs: Eine Änderung am Quell-PC ist nach einigen Sekunden am Ziel übernehmbar, „Rückgängig“ stellt den alten Stand her.

| Datei | Version | Änderung |
|---|---|---|
| `_web/main/main_page.py` | 1.09 | 426, 428 |
| `_web/web_dialogs.py`, `_web/web_pattgen.py` | 1.26, 1.33 | 428 |
| `_web/web_serial.py` | 1.57 | 429, 430 |
| `_web/main/quit.py`, `_web/main/update.py` | 1.04, 1.04 | 423, 445 |
| `_web/web_table_sync.py` | 1.14 | 427, 433, 444 |
| `ExcelAPI/XLA_Application.py` | 1.37 | 444 (`saved_text`), 446 |
| `headless/headless_safe_file.py` | 1.02 | 446 |
| `csv/Languages.csv` | | neue Texte |
| `test_codereview_ablaeufe.py` | 1.00 | neu |
| `test_datenverlust.py`, `test_quit_unchanged.py`, `test_main_page.py`, `test_connect_open_error.py` | 1.01, 1.05, 1.09, 1.01 | angepasst |
| `webmobaledlib.py` | 7.05 | VERSION, REQUIRED_FILES |

## 7.04 (2026-12-28): Kleine Punkte aus dem Code-Review (Issues 420, 424, 425, 436 bis 438, 448 bis 452, 455 bis 457)

**Anlass.** Harold möchte alle Punkte aus dem Code-Review von Jürgen umgesetzt haben, soweit sie keine Rückfrage brauchen. Diese Version enthält die kleinen, voneinander unabhängigen Punkte.

**Umsetzung.**
- **420:** `install_pi.sh` behält die Optionen, wenn es ohne `sudo` gestartet wird.
- **424:** Fehlt das Ino-Programm, endet das Hochladen nach der Meldung. Beim Durchsehen der übrigen Stellen gefunden: „Abbrechen“ bei der Frage zum rechten Arduino merkte ihn als installiert und lud trotzdem weiter hoch. Jetzt endet das Hochladen.
- **425:** Der rechte Arduino heißt in Meldungen „DCC Arduino“, „Selectrix Arduino“ oder „LNet Arduino“.
- **436, 438:** Erweiterungen: höchstens 200 MB und 5000 Dateien entpackt. Die alte Fassung bleibt, bis die neue an ihrem Platz ist.
- **437:** Eine unlesbare `tabellenabgleich.json` wird aufgehoben und gemeldet, das Programm startet mit den Vorgaben.
- **448, 449, 450, 452:** Meldungen zu fehlenden Dateien, zum gescheiterten Neustart, zum belegten Anschluss, zur Bibliothek des Multiplexers und zum Update erscheinen in der eingestellten Sprache. „Tk-Version“ steht nicht mehr im Dialog zum Beenden.
- **451:** Die Prüfung der Übersetzungen liest auch `_web/forms` und die `tr`-Texte aus `headless` und `proggen`. Ein Test meldet Texte ohne Eintrag.
- **455:** `run_tests.py` warnt bei anderen Paketversionen als beim Anwender.
- **456:** `mobaledlib-web.service` und `mobaledlib-web.env.example` im Ordner `python` gelöscht, gültig sind die Dateien in `python/pi`.
- **457:** `REQUIRED_FILES` hat je Datei genau einen Eintrag, alphabetisch. `test_required_files.py` prüft das und die Versionen in den Dateiköpfen.

**Prüfung.** 15 neue Tests. Gesamtlauf mit 190 Testdateien: rot sind dieselben vier wie in 7.03 (`test_dyn_config_ext`, `test_dcc_geraeteauswahl`, `test_esp32s3`, `test_hardware_type`, nur im Container). **Nicht geprüft:** Installation auf einem echten Raspberry Pi, Hochladen zum rechten Arduino mit Hardware.

**Neue Punkte für die Checkliste:**
- LichtMaschine mit Nano: Bei der Frage „Ist das Programm für den rechten Arduino installiert?“ auf „Abbrechen“ klicken: Es wird nichts hochgeladen, beim nächsten Mal kommt die Frage wieder.
- Eine Erweiterung in den Hardware Optionen neu laden: Sie funktioniert danach wie vorher.
- Programm auf Englisch, „Beenden“ mit ungespeicherten Änderungen: Der Dialog ist englisch.

| Datei | Version | Änderung |
|---|---|---|
| `proggen/M08_ARDUINO.py` | 1.80 | 424, 425, Abbrechen beim rechten Arduino |
| `headless/headless_extensions.py` | 1.06 | 436, 438 |
| `headless/headless_table_sync.py` | 1.07 | 437 |
| `headless/headless_safe_file.py`, `_web/web_file_problems.py` | 1.01, 1.01 | Meldung zum Tabellenabgleich |
| `_web/web_i18n.py` | 1.16 | 451 |
| `_web/main/update.py`, `_web/main/quit.py` | 1.03, 1.03 | 449, 452 |
| `_web/web_update.py`, `_web/web_serial.py`, `_web/multiplexer_app.py` | 1.20, 1.56, 1.02 | 450, 452 |
| `csv/Languages.csv` | | 16 neue Texte, 4 geändert |
| `run_tests.py`, `install/constraints-web.txt` | 1.01, 1.01 | 455 |
| `pi/install_pi.sh` | 1.17 | 420 |
| `webmobaledlib.py` | 7.04 | 448, 457, VERSION |
| `test_required_files.py`, `test_codereview_kleine_punkte.py` | 1.00, 1.00 | neu |
| `mobaledlib-web.service`, `mobaledlib-web.env.example` | | gelöscht |

## 7.03 (2026-12-28): Datenverlust beim Speichern und Laden (Issues 416 bis 419)

**Anlass.** Vier Punkte aus dem Code-Review von Jürgen (gegen 6.95), bei denen Anwender Daten verlieren können. Harold hat sie am 2026-12-28 freigegeben.

**Umsetzung.**
- **416:** `SaveWorkbook` gibt Fehler weiter, statt sie nur ins Protokoll zu schreiben. Beim Beenden werden alle Mappen versucht, danach wird der erste Fehler gemeldet, das Programm bleibt offen und der Stand gilt als nicht gespeichert.
- **417:** Eine unlesbare Tabellendatei wird in `<Datei>.defekt_<Zeit>` umbenannt (höchstens fünf je Datei) und gemeldet, beim Start im Fenster der Startmeldungen, beim Timeline Editor als Hinweis beim Öffnen des Reiters. Gelingt das Umbenennen nicht, holt `write_json` es vor dem Überschreiben nach. Eine vom Anwender gewählte Datei bleibt unverändert, dort kommt nur der Fehler.
- **418:** Einstellungen werden in eine Hilfsdatei geschrieben, die dann die alte ersetzt. Unlesbare Einstellungen werden wie bei 417 aufgehoben. Das Programm hält den Rechner dann nicht für eine Neuinstallation.
- **419:** Strg+S, Zwischensicherung, verworfener Stand und Wiederherstellen umfassen auch die Mappe `PatternWorkbook`. Nur Öffnen des Reiters gilt nicht als Änderung.
- **Grenze:** „Inkrementell speichern“ sichert weiter nur die Blätter des Programm Generators.

**Prüfung.** 14 neue Tests. 188 Testdateien: rot sind dieselben vier wie in 7.02 (`test_dyn_config_ext`, `test_dcc_geraeteauswahl`, `test_esp32s3`, `test_hardware_type`). Im Browser (Chromium, Linux) geprüft: Strg+S schreibt die Muster, nach einem harten Abbruch kommt ein geändertes Muster aus der Zwischensicherung zurück, abgeschnittene Tabellen- und Musterdateien werden gemeldet und aufgehoben. **Nicht geprüft:** Windows, macOS, voller Datenträger am echten Gerät.

**Neue Punkte für die Checkliste:**
- Timeline Editor: Muster ändern, Strg+S, „Beenden ohne Speichern“, neu starten: Die Änderung ist noch da.
- Timeline Editor: Muster ändern, „Zwischengespeichert“ abwarten, Programm hart beenden, neu starten, wiederherstellen: Die Änderung ist wieder da.
- In einem Testordner die Datei `temp_workbook.table_ProgGenerator.json` kürzen und starten: Das Programm meldet sie, im Datenordner liegt die Datei mit `.defekt_`.
- Update von 7.02: Tabellen, Muster und Einstellungen sind unverändert.

| Datei | Version | Änderung |
|---|---|---|
| `headless/headless_safe_file.py` | 1.00 | neu: sicher schreiben, unlesbare Dateien aufheben |
| `_web/web_file_problems.py` | 1.00 | neu: Meldungen dazu |
| `ExcelAPI/XLA_Application.py` | 1.36 | Fehler beim Speichern weitergeben, unlesbare Mappen aufheben |
| `mlpyproggen/configfile.py` | 1.01 | Einstellungen sicher schreiben |
| `headless/headless_app_controller.py` | 1.16 | Beenden: alle Mappen speichern, Fehler melden |
| `headless/headless_proggen.py` | 1.16 | keine Neuinstallation bei aufgehobener Datei |
| `_web/main/saving.py` | 1.06 | Muster des Timeline Editors mitsichern |
| `_web/main/quit.py` | 1.02 | nach gescheitertem Speichern gilt der Stand als ungespeichert |
| `_web/main/tab_pages.py` | 1.01 | Hinweis bei unlesbaren Mustern |
| `csv/Languages.csv` | | fünf neue Texte |
| `test_datenverlust.py` | 1.00 | neu, 14 Tests |
| `test_quit_unchanged.py`, `test_timeline_standard.py` | 1.04, 1.05 | angepasst |
| `webmobaledlib.py` | 7.03 | VERSION, REQUIRED_FILES, Startmeldungen |
| `CLAUDE.md` (Projektordner) | 1.33 | Regel für Dateien der Anwender |
| Wiki: `pg_speichern` 1.15, `seiten_update` 1.47 | | Speichern, Seitenstände auf Paket 7.02 umgestellt |

## 7.02 (2026-12-28): Pull Requests 462 bis 464 und 466 bis 468 (Jueff)

**Anlass.** Jürgen hat die sechs Pull Requests vor dem Umbau des Upload-Wegs (6.96 bis 7.01) auf Stand 6.95 erstellt. Harold wollte sie übernehmen, wenn sie noch passen. Kollidiert haben nur Kopfzeilen (462 und 463), die Dateien sind umnummeriert.

**Umsetzung.**
- **462:** Nach dem Hochladen per USB wartet das Programm 0,3 s statt 2 s, bevor es verbindet, und versucht es mindestens dreimal im Abstand von 0,5 s.
- **Geändert gegenüber 462:** Fehlt der Anschluss noch (der Pico meldet sich nach dem Neustart neu am USB an), schlägt jeder Versuch sofort fehl. Die drei Versuche wären nach gut 1 s vorbei gewesen, bisher waren es 4 s. Deshalb geht es bis `USB_RETRY_SECONDS` (4 s) weiter.
- **466:** `serial_transport.list_com_ports` zählt die Anschlüsse nie zweimal gleichzeitig auf. Ist die Sperre nach 3 s nicht frei, wird wie bisher ohne Sperre gelesen.
- **468:** Der Hilfetext zum Steuereingang (Selectrix) wird in `Languages.csv` wieder gefunden.
- **463, 464, 467:** nur Tests.

**Prüfung.** 189 Testdateien: rot sind dieselben vier wie in 7.01 (`test_dyn_config_ext`, `test_dcc_geraeteauswahl`, `test_esp32s3`, `test_hardware_type`), mit denselben Fehlern wie auf dem unveränderten Stand 7.01. `test_log_drag` läuft jetzt auch hier, unter voller Last des Rechners kann er scheitern. Der Firmware-Build-Test lief nicht, C++-Code ist nicht geändert. Nachgeholt beim Test-Release: Harold hat „Setup übertragen“ über USB mit Nano, Pico und ESP32 und das automatische Verbinden am 2026-12-28 geprüft. `test_firmware_build` im Container mit PlatformIO 6.1.18 auf Stand 7.02: 17 von 17 (nur Übersetzen).

**Test-Release V4.1.0-7.02.** Enthält 6.95 bis 7.02, kein neuer Programmcode. Update von V4.0.1, 6.81 und 6.94 (die auf GitHub veröffentlichten ZIPs) mit dem Update-Code dieser Versionen unter Linux nachgestellt: 241, 16 und 13 Dateien gelöscht, die Prüfliste stimmt danach. Von den 241 unterscheiden sich 31 nur in der Schreibweise, unter Windows und macOS löscht das Update sie nicht (berechnet: 210). Die 183 in den Texten zu 6.94 waren gegen den Stand in Git gezählt, das veröffentlichte V4.0.1 enthält 58 weitere Dateien, die entfallen.

**Neue Punkte für die Checkliste:**
- „Setup übertragen“ per USB mit Nano, ESP32 und Pico: Danach verbindet sich das Programm von selbst, beim Nano und ESP32 schneller als bisher.
- Geräteauswahl und Hardware Optionen unter Windows: Die Anschlussliste stimmt, auch nach dem An- und Abstecken.
- Englische Oberfläche, Auswahl des Steuereingangs (Selectrix): Der Hilfetext ist übersetzt.

| Datei | Version | Änderung |
|---|---|---|
| `_web/main/connection.py` | 1.06 | kürzer warten nach dem Hochladen per USB |
| `serial_transport.py` | 1.06 | eine Aufzählung der Anschlüsse zur Zeit |
| `csv/Languages.csv` | | Hilfetext Selectrix |
| `test_sheet_connection.py` | 1.08 | drei neue Tests zu 462 |
| `test_comports_shared.py` | 1.01 | neu |
| `test_sprachtexte_steuereingang.py` | 1.00 | neu |
| `test_build_upload_failure.py` | 1.09 | ohne Testports des Rechners |
| `test_monitor_connect.py` | 1.13 | hängt unter Windows nicht mehr |
| `test_log_drag.py`, `test_main_page.py`, `test_tabellen_csv.py` | 1.01, 1.08, 1.03 | laufen unter pytest und unabhängig vom Rechner |
| `webmobaledlib.py` | 7.02 | VERSION, REQUIRED_FILES |
| `install/BETATEST_Checkliste.md` | 5.03 | Punkte 732 bis 749 zu 6.95 bis 7.02 |
| `install/ANLEITUNG_Installation.md` | 7.02 | Version |
| Wiki: `pg_arduino` 1.34, `pg_werkzeugleiste` 1.21, `seiten_update` 1.46 | | USB oder WLAN je Blatt, Prüfung über WLAN, Seitenstände |

## 7.01 (2026-12-28): USB oder WLAN je Blatt (Issue 65, Schritt 6)

**Anlass.** Bei jedem Verbinden und Hochladen fragte das Programm nach WLAN oder USB. Harold und Jürgen haben entschieden, dass die Wahl bei den WLAN-Einstellungen des Blatts steht.

**Umsetzung.**
- `esp32_wlan["transport"]` ist `usb`, `wlan` oder leer. Gewählt wird im Reiter „WLAN (OTA)“, WLAN nur mit OTA. Leer heißt: vorhandenes Blatt mit WLAN und OTA, das noch nicht gefragt wurde (`choose_transport` fragt einmal). Neue Blätter bekommen `usb`.
- **Hochladen über WLAN:** Die Prüfung mit `wlan_state` (seit 6.99) läuft schon in der Oberfläche. Nicht erreichbar: Meldung, kein Wechsel auf USB. Anderes Passwort im Gerät: Frage nach dem alten Passwort, das vorher im entfallenen Dialog stand. Ältere Firmware ohne Gerätekanal gilt als erreichbar.
- **Verbinden:** nach derselben Wahl. Ist noch nichts gewählt, versuchen die Testseiten wie bisher zuerst WLAN, dann USB. Ist WLAN gewählt und antwortet der ESP32 nicht, versuchen sie weiter auch USB; der Knopf „Mit LichtMaschine verbinden“ meldet es nur.
- **Schließen der Hardware Optionen** (Wunsch von Harold beim Test): Sind im Reiter WLAN (OTA) Werte geändert und nicht gespeichert, kommt die Frage „Einstellungen speichern?“ mit „Speichern“, „Nicht speichern“ und „Zurück“. Das gilt für alle Knöpfe, die das Fenster schließen, und für den Wechsel der LichtMaschine. Bei ungültigen Werten bleibt das Fenster offen.
- `transports` in `Lichtmaschinen_prop.json` gibt WLAN für die LichtMaschine Pro frei. Der ESP32-S3 geht weiter nur über USB.
- Das Konzept wollte die Entscheidung über den Ablauf in M08 legen. Sie bleibt in `_web/main/upload.py`: „Setup übertragen“, F5 und die Übertragung aus den Editoren laufen alle dort durch, und die Fragen brauchen die Oberfläche.

**Prüfung.** 10 neue Tests. Reiter, Frage und Meldung im Browser angesehen (Chromium, einzelne Testseite). 186 Testdateien: rot sind dieselben vier wie in 6.99. Drei davon scheitern nur an der englischen Systemsprache im Container und laufen mit `LC_ALL=de_DE.UTF-8` durch. **Nicht geprüft:** echte Geräte, Windows, macOS, NiceGUI 3.

**Neue Punkte für die Checkliste:**
- Vorhandenes Blatt mit WLAN und OTA: „Setup übertragen“ fragt einmal nach USB oder WLAN, beim zweiten Mal nicht mehr. Nach Speichern und Neustart auch nicht.
- Reiter „WLAN (OTA)“ auf USB und auf WLAN stellen: „Mit LichtMaschine verbinden“ und „Setup übertragen“ benutzen den gewählten Weg.
- WLAN gewählt, ESP32 ausgeschaltet: Meldung vor dem Kompilieren, nichts geht über USB.
- OTA-Passwort im Reiter ändern und über WLAN übertragen: Frage nach dem alten Passwort, danach gilt das neue.
- Im Reiter „WLAN (OTA)“ etwas ändern und „Schließen“ klicken: Die Frage kommt, alle drei Antworten prüfen. Ohne Änderung kommt keine Frage.
- Blattwechsel zwischen einem Blatt mit WLAN und einem mit Nano und zurück.

| Datei | Version | Änderung |
|---|---|---|
| `_web/web_esp32_ota.py` | 1.13 | Wahl im Reiter, einmalige Frage, Passwort des Geräts; `ask_target` entfällt |
| `_web/forms/options.py` | 1.108 | Frage beim Schließen |
| `_web/main/upload.py` | 1.07 | Hochladen nach der Wahl |
| `_web/main/connection.py` | 1.05 | Verbinden nach der Wahl |
| `_web/web_startpage.py` | 1.24 | `wlan_allowed` |
| `headless/headless_esp32_ota.py` | 1.33 | `transport` |
| `csv/Lichtmaschinen_prop.json` | 1.21 | `transports` |
| `csv/Languages.csv` | | neue Texte |
| `wiki/webmobaledlib/ota.txt` | 1.16 | Wahl USB oder WLAN |
| `test_esp32_ota_ablauf.py`, `test_esp32_wlan_bereich.py`, `test_geraete_identity.py`, `test_sheet_connection.py`, `test_dcc_geraeteauswahl.py` | | neue Tests |
| `webmobaledlib.py` | 7.01 | VERSION, REQUIRED_FILES |
| `CLAUDE.md` | 1.31 | Regel zur Wahl |

## 7.00 (2026-12-28): Mehrere LichtMaschinen im WLAN (Issue 65, Schritt 5, Issue 288)

**Anlass.** Alle ESP32 hießen im WLAN `mobaledlib`. Bei zwei Geräten konnte die Firmware auf dem falschen landen, und die Passwörter überschrieben sich. Den Vorschlag hat Harold am 2026-12-28 bestätigt.

**Umsetzung.**
- **Namen:** „Neue Tabelle“ bekommt die Vorgaben des Arbeitsbereichs mit einem eigenen Namen (`mobaledlib-` und vier Hexziffern) und dem bisherigen Passwort. Das gilt auch für Blätter in einem Arbeitsbereich, in dem noch nie WLAN-Einstellungen gespeichert wurden. Vorhandene Namen bleiben, auch bei Blättern ohne eigene Einstellungen in einem Bereich mit Vorgabe. „Blatt duplizieren“ übernimmt den Namen wie bisher. Der Name entsteht am PC und nicht aus der MAC-Adresse, weil er vor der ersten Verbindung feststehen muss.
- **Kennung:** Die Firmware des ESP32 meldet in `~MLLINFO` zusätzlich `id=<MAC-Adresse>`. Nach dem Hochladen merkt sich das Blatt die Kennung, über WLAN aus dieser Antwort und über USB aus der Ausgabe von esptool.
- **Rückfrage:** Vor dem Hochladen über WLAN (auch vor dem schnellen Update) wird die Kennung verglichen. Bei Abweichung fragt das Programm, die Vorgabe ist „Nein“. Über USB fragt es nicht, dort hat der Anwender das Gerät selbst angeschlossen.
- Ändert der Anwender Name oder Adresse, vergisst das Blatt die Kennung.

**Grenzen.** Ältere Firmware meldet keine Kennung, dann kommt wie bisher keine Rückfrage. „Verbinden“ über WLAN und der Dialog „Firmware-Datei übertragen“ prüfen die Kennung nicht. Ein schnelles Update über USB merkt sich die Kennung nicht.

**Prüfung.** 7 neue Tests. Minimale Firmware im Container mit PlatformIO 6.1.18 übersetzt, `id=%s` ist im Programm enthalten. 186 Testdateien: rot sind dieselben vier wie in 6.99. **Nicht geprüft:** echte Geräte, ESP32-S3, zwei LichtMaschinen im selben Netz.

**Neue Punkte für die Checkliste:**
- ESP32 mit WLAN: nach dem Update einmal die ganze Firmware übertragen (USB oder WLAN), danach schnelles Update.
- „Neue Tabelle“: Im Reiter WLAN (OTA) steht ein Name wie `mobaledlib-3F2A`. In einem vorhandenen Blatt bleibt der alte Name.
- Mit zwei ESP32: In den Einstellungen des Blatts bleibt die Adresse gleich, unter ihr antwortet das andere Gerät (zum Beispiel Name im Router getauscht). Die Rückfrage erscheint, „Nein“ überträgt nichts.

| Datei | Version | Änderung |
|---|---|---|
| `LEDs_AutoProg/MLLAdminCommunication.h` | 1.09 | `id=` in `~MLLINFO` (nur ESP32) |
| `headless/headless_esp32_ota.py` | 1.32 | Namen und gemerkte Kennung |
| `headless/headless_firmware_identity.py` | 1.03 | Kennung über WLAN abfragen |
| `proggen/M43_ESP32_OTA.py` | 1.02 | Rückfrage |
| `proggen/F00_mainbuttons.py` | 1.09 | Name für „Neue Tabelle“ |
| `fake_firmware.py`, `fakedevice.md` | 1.01 | `id=` am Fake |
| `csv/Languages.csv` | | sechs neue Texte |
| `wiki/webmobaledlib/ota.txt` | 1.15 | Hostname, mehrere LichtMaschinen |
| `test_esp32_ota_ablauf.py`, `test_esp32_wlan_bereich.py`, `test_fake_firmware.py`, `test_fake_geraete.py` | | neue Tests und angepasst |
| `webmobaledlib.py` | 7.00 | VERSION, REQUIRED_FILES |
| `CLAUDE.md` | 1.30 | Regel zu Namen und Kennung |

## 6.99 (2026-12-28): Gemeinsame Vor- und Nacharbeit beim Hochladen (Issue 65, Schritt 4)

**Anlass.** Konzept „Gemeinsamer Upload-Weg“, Schritt 4. Harold hat am 2026-12-28 die Schritte 4 bis 6 vorgezogen. Schritt 7 entfällt: Der Zugzielanzeiger bleibt getrennt (Harold in Issue 65).

**Umsetzung.** Diese Funktionen in `M08_ARDUINO.py` gelten jetzt für den normalen Weg und für den ESP32 mit WLAN, `Report_Failure` und `Show_Upload_Done` auch für den Sicherungsverteiler:
- `Run_Fast_Update`: schnelles Update mit „Schon übertragen“ und der Meldung „Konfiguration nicht übertragen“.
- `Report_Failure`: Meldung nach der Ausgabe des Laufs. Hat der Anwender abgebrochen, kommt keine Meldung.
- `Send_Config_After_Flash`: Konfiguration nach dem Hochladen, mit Meldung, wenn sie nicht ankommt.
- `Show_Upload_Done`: Statuszeile mit der Dauer.
- `Show_Upload_Failed` kennt Hinweise zum WLAN. `BuildFailed` und `FlashFailed` in `headless_esp32_ota.py` zeigen M43, welcher Schritt scheiterte. Andere Fehler (falsches Gerät, Adresse nicht erreichbar, falsche Partitionen, Zeitgrenze) kommen mit ihrem Text als Meldung.

- **ESP32 über WLAN nicht erreichbar:** Harold hat beim Test mit ausgeschaltetem ESP32 gesehen, dass nach drei Versuchen („timed out“) trotzdem kompiliert wurde. Ursache: Die Zielprüfung aus 6.98 meldet nur ein falsches Gerät oder einen unbekannten Namen. Eine IP-Adresse gilt immer als bekannt, und eine Zeitüberschreitung zählte als ältere Firmware ohne Gerätekanal. Jetzt prüft `wlan_state` vor dem schnellen Update die Verbindung und das Passwort. Lehnt der ESP32 die Verbindung auf Port 2323 ab, ist es weiter eine ältere Firmware, und das Hochladen läuft. Kurz nach dem Trennen lehnt der ESP32 die erste Anmeldung auch mit richtigem Passwort ab (Harolds zweiter Test; im Protokoll um 17:25:12 und 17:25:39 war jeweils erst der zweite Versuch erfolgreich). Deshalb wartet `wlan_state` 1 s und versucht es dreimal, wie `M42._wlan_attempts`. Als falsches Passwort zählt nur eine sofortige Ablehnung, nicht der Ablauf der Frist von 5 s im ESP32. Warum der ESP32 die erste Anmeldung ablehnt, ist nicht geklärt. Dieselbe Prüfung läuft nach dem Kompilieren noch einmal: `espota.py` wartet sonst 100 s (zehnmal 10 s), ohne eine Zeile ins Fenster zu schreiben, und das Programm scheint zu hängen (Harolds Protokoll, 17:30:20 bis zum Abbruch 17:31:27).

**Absichtlich nicht geändert.**
- Bibliotheken und Simulator prüfen (stand im Konzept): `Check_Required_Libs` liefert immer „nichts fehlt“, und der Simulator wird bei „Setup übertragen“ nicht gebaut. Beim ESP32 mit WLAN fehlt hier also nichts.
- Der ESP32 mit WLAN löscht das alte Dateisystem weiter nicht: `flash_usb` verlangt dieselbe Partitionstabelle, der Bereich liegt also an derselben Stelle.
- Der Upload des Zugzielanzeigers.

**Prüfung.** 12 neue Tests. Die minimale Firmware mit einem absichtlichen Fehler im Container mit PlatformIO 6.1.18 übersetzt: Die Meldung nennt Datei, Zeile und Fehler. 186 Testdateien: rot sind `test_dyn_config_ext`, `test_dcc_geraeteauswahl`, `test_esp32s3` und `test_hardware_type`, mit derselben Zahl an Fehlern wie in 6.98. **Nicht geprüft:** echte Geräte, Windows, macOS, Arduino Builder.

**Neue Punkte für die Checkliste:**
- Nano, Pico, ESP32 mit und ohne WLAN: Setup übertragen, einmal schnell und einmal mit ganzer Firmware.
- ESP32 mit WLAN: Fehler beim Kompilieren (zum Beispiel ein ungültiger Befehl im Blatt), ausgeschalteter ESP32 bei WLAN, abgezogenes USB-Kabel. Jeweils eine Meldung mit der Ursache.
- „Vorgang abbrechen“ beim Kompilieren: keine Fehlermeldung.

| Datei | Version | Änderung |
|---|---|---|
| `proggen/M08_ARDUINO.py` | 1.79 | gemeinsame Funktionen |
| `proggen/M43_ESP32_OTA.py` | 1.01 | benutzt sie, Fehler auch als Meldung |
| `headless/headless_esp32_ota.py` | 1.31 | `BuildFailed`, `FlashFailed` |
| `headless/headless_process.py` | 1.02 | `Cancelled` |
| `headless/headless_firmware_identity.py` | 1.02 | `wlan_state` |
| `headless/headless_dyn_config.py` | 1.20 | `LoginError` |
| `csv/Languages.csv` | | vier neue Texte zum WLAN |
| `test_esp32_ota_ablauf.py` | 1.01 | neue Tests |
| `test_firmware_identity.py` | 1.02 | Test für `wlan_state` |
| `test_build_upload_failure.py` | 1.08 | angepasst |
| `test_dyn_config_wlan.py` | 1.13 | angepasst |
| `test_schon_uebertragen.py` | 1.03 | angepasst |
| `test_ota_log_zeilen.py` | 1.03 | angepasst |
| `test_pico_driver.py` | 1.04 | angepasst |
| `test_startmeldung_fuse.py` | | angepasst |
| `webmobaledlib.py` | 6.99 | VERSION, REQUIRED_FILES |
| `CLAUDE.md` | 1.29 | Regel zu den gemeinsamen Funktionen |

## 6.98 (2026-12-28): Eigener Ablauf für ESP32 mit WLAN (Issue 65, Schritt 3)

**Anlass.** Konzept „Gemeinsamer Upload-Weg“, Schritt 3. Harold hat ihn am 2026-12-28 vorgezogen, vorgesehen war er nach V4.1.0.

**Umsetzung.**
- `proggen/M43_ESP32_OTA.py` enthält „Setup übertragen“ für den ESP32 mit WLAN (vorher in M08) und die minimale Firmware (vorher in `_web/main/upload.py`). Beide bauen über dieselbe Funktion.
- **Zielprüfung vor dem Kompilieren:** Die Gerätekennung (`ensure_target`) wird nach dem schnellen Update und vor dem Build abgefragt, bei WLAN auch die Adresse. `flash_usb` und `upload` prüfen vor dem Schreiben weiter ein zweites Mal, weil während des Builds umgesteckt werden kann. Über USB prüft jetzt auch hier `Check_Device_Type_For_Sheet` den Gerätetyp; ein unbekannter USB-Wandler fragt nicht nach.
- **ESP32-S3:** Wählt der Anwender in der Geräteauswahl ein anderes Board oder stellt sich beim Schreiben der Kopfdatei ein ESP32-S3 heraus, übernimmt der normale Weg (`Restart_With_New_Board`). Bei der Übertragung über WLAN kommt stattdessen eine Meldung, und das Blatt bleibt beim ESP32: Die Kopfdatei hätte sonst die Pins des S3. Die minimale Firmware lehnt den S3 ab.
- Die Verbindung wird jetzt vor dem Kompilieren getrennt, weil die Prüfung den Anschluss braucht. Nach einem Fehler verbindet „Setup übertragen“ wieder wie bisher, die minimale Firmware nicht.
- Der normale Weg für Nano, Pico und ESP32 ohne WLAN ist unverändert.

**Prüfung.** 14 neue Tests. Die minimale Firmware im Container mit PlatformIO 6.1.18 über den neuen Ablauf übersetzt (ohne LocoNet2, Paket im Container nicht erreichbar), das Flashen war ersetzt. 186 Testdateien ohne `test_firmware_build`, `test_firmware_dblclick_page` und `test_log_drag` im Container: rot sind vier (`test_dcc_geraeteauswahl`, `test_dyn_config_ext`, `test_esp32s3`, `test_hardware_type`), mit denselben Fehlern wie in 6.97. **Nicht geprüft:** echte Geräte, Windows, macOS, Arduino Builder.

**Neue Punkte für die Checkliste:**
- ESP32 mit WLAN: Setup übertragen über USB und über WLAN, je einmal als schnelles Update und einmal mit ganzer Firmware.
- Ein falsches Gerät im Blatt (zum Beispiel Zugzielanzeiger): Meldung kommt vor dem Kompilieren.
- Minimale Firmware über USB, danach Setup übertragen.
- ESP32-S3 an einem Blatt mit eingeschaltetem WLAN: Der normale Weg überträgt die Firmware.

| Datei | Version | Änderung |
|---|---|---|
| `proggen/M43_ESP32_OTA.py` | 1.00 (neu) | Ablauf für ESP32 mit WLAN und minimale Firmware |
| `proggen/M08_ARDUINO.py` | 1.78 | `Compile_and_Upload_ESP32_Setup` verschoben |
| `headless/headless_esp32_ota.py` | 1.30 | `resolve_host` |
| `_web/main/upload.py` | 1.06 | ruft M43 auf |
| `csv/Languages.csv` | | zwei neue Meldungen |
| `test_esp32_ota_ablauf.py` | 1.00 (neu) | Tests |
| `test_dyn_config_wlan.py` | 1.12 | an M43 angepasst |
| `test_schon_uebertragen.py` | 1.02 | an M43 angepasst |
| `test_ota_log_zeilen.py` | 1.02 | an M43 angepasst |
| `webmobaledlib.py` | 6.98 | VERSION, REQUIRED_FILES |
| `CLAUDE.md` | 1.28 | Regel zu M43 |

## 6.97 (2026-12-28): Eine Stelle für PlatformIO (Issue 65, Schritt 2)

**Anlass.** Konzept „Gemeinsamer Upload-Weg“ (Fassung 3.01), Schritt 2. LichtMaschine und Zugzielanzeiger suchten PlatformIO, seine Pakete und den Build-Ordner nach je eigenen Regeln.

**Umsetzung.**
- `headless/headless_pio.py` findet pio, liefert den Befehl, den Ordner der Pakete, den Build-Ordner, esptool und espota. `M08.Find_PIO`, `headless_esp32_ota`, `headless_zugziel`, der Simulator unter Linux und die Prüfung beim Start benutzen es.
- **Arbeitsbereich:** Mit gesetztem `PLATFORMIO_WORKSPACE_DIR`, `PLATFORMIO_BUILD_DIR` oder `PLATFORMIO_LIBDEPS_DIR` baut der Zugzielanzeiger im Unterordner `zugzielanzeiger` davon. Vorher teilte er sich die Bibliotheken mit der LichtMaschine, und der WLAN-Upload suchte die Firmware an der falschen Stelle. Anders als in Pull Request 267 bleibt der Ordner des Anwenders gültig, weil er oft wegen Umlauten im Benutzernamen gewählt ist. Ohne diese Einstellung ändert sich nichts.
- pio wird auch in `<Kernordner>/penv` gefunden (`C:\.platformio`, `PLATFORMIO_CORE_DIR`), die Pakete auch mit `PLATFORMIO_PACKAGES_DIR`.
- ESP32 mit WLAN startet PlatformIO unter Windows über python.exe statt `pio.cmd`, wie bisher schon der Zugzielanzeiger.
- Der normale Weg für Nano, Pico und ESP32 (`cd .. && pio run …`) ist unverändert, nur die Suche nach pio ist gemeinsam.

**Prüfung.** 12 neue Tests. Zugzielanzeiger im Container mit PlatformIO 6.1.18 und gesetztem `PLATFORMIO_WORKSPACE_DIR` übersetzt: Die Firmware liegt im eigenen Unterordner. esptool und espota aus den echten Paketen gefunden und gestartet. 185 Testdateien ohne `test_firmware_build`, `test_firmware_dblclick_page` und `test_log_drag` im Container: rot sind vier (`test_dcc_geraeteauswahl`, `test_dyn_config_ext`, `test_esp32s3`, `test_hardware_type`), mit denselben Fehlern wie in 6.96. **Nicht geprüft:** Windows, macOS, echte Geräte, LichtMaschine mit PlatformIO übersetzen.

**Offen, nicht geändert:** `M08.Refresh_Lib_Copy` und „Zwischenspeicher löschen“ sehen nur in den Ordner `.pio` des Projekts, nicht in einen mit `PLATFORMIO_WORKSPACE_DIR` eingestellten.

**Neue Punkte für die Checkliste:**
- Windows: Nano, Pico und ESP32 (mit und ohne WLAN) je einmal übersetzen und hochladen.
- Zugzielanzeiger und LichtMaschine ESP32 nacheinander übersetzen, möglichst mit gesetztem `PLATFORMIO_WORKSPACE_DIR`: Beide gelingen, auch beim zweiten Mal.

| Datei | Version | Änderung |
|---|---|---|
| `headless/headless_pio.py` | 1.00 (neu) | PlatformIO finden und aufrufen |
| `headless/headless_process.py` | 1.01 | eigene Umgebung (`env`) |
| `headless/headless_esp32_ota.py` | 1.29 | benutzt `headless_pio` |
| `headless/headless_zugziel.py` | 1.04 | benutzt `headless_pio`, eigener Arbeitsbereich |
| `headless/headless_app_controller.py` | 1.15 | Prüfung beim Start benutzt `headless_pio` |
| `proggen/M08_ARDUINO.py` | 1.77 | `Find_PIO` benutzt `headless_pio`, Ordner im Hinweis zum beschädigten ESP32-Paket |
| `proggen/M39_Simulator.py` | 1.20 | Ordner der Pakete aus `headless_pio` |
| `test_headless_pio.py` | 1.00 (neu) | Tests |
| `webmobaledlib.py` | 6.97 | VERSION, REQUIRED_FILES |
| `CLAUDE.md` | 1.27 | Regel zu `headless_pio` |

## 6.96 (2026-12-28): Eine Ausführung für alle Upload-Wege (Issue 65, Schritt 1)

**Anlass.** Konzept „Gemeinsamer Upload-Weg“ (Fassung 3.01), Schritt 1, von Harold am 2026-12-28 freigegeben. Befehle zum Kompilieren und Hochladen liefen über zwei verschiedene Funktionen: Nano, Pico und Bibliotheken über `execute_shell_cmd`, ESP32 mit WLAN und Zugzielanzeiger über `run_streaming`. Korrekturen wirkten deshalb nur auf einem der beiden Wege.

**Umsetzung.**
- `headless/headless_process.py` startet alle Befehle: UTF-8, Prozessgruppe, Zeitgrenze, Maskierung der Passwörter, Abbrechen. `execute_shell_cmd`, `run_streaming` und `cancel_running` heißen weiter so und benutzen es.
- Abweichend vom Konzept ein eigenes Modul statt `headless_upload.py`: Dieses lädt den ganzen Programm Generator, den der Zugzielanzeiger und `headless_esp32_ota` nicht brauchen.
- **WLAN-Upload:** espota läuft auch darüber und meldet den Fortschritt (`--progress`). Die Ausgabe erscheint sofort im Fenster. Der Dialog „ESP32-Firmware über WLAN hochladen“ hat einen Balken und den Knopf Abbrechen.
- **Abbrechen:** wirkt auch zwischen zwei Befehlen, in der Pause vor einem neuen WLAN-Versuch und vor dem zweiten Versuch nach `UnknownPackageError`. Unter Linux und macOS enden beim ESP32 auch die Kindprozesse. Zwei gleichzeitige Vorgänge stören sich nicht mehr, abgebrochen wird der neueste.
- **Zugzielanzeiger:** PlatformIO schreibt dort weiter ohne Farben (`ansi=False`), sein Fenster ist kein Terminal.
- Eine Zeitüberschreitung beim WLAN-Upload meldet jetzt „Der Vorgang hat zu lange gedauert und wurde beendet.“

**Prüfung.** 18 neue Tests mit echten Prozessen. espota.py aus dem ESP32-Paket 2.0.17 und 3.0.7 gegen einen nachgebildeten ESP32: Übertragung, Wiederholung nach einem Abriss, Abbrechen. Dialog im Browser: Fortschritt, Abbrechen, neuer Versuch. 186 Testdateien ohne `test_firmware_build` im Container: rot sind dieselben acht wie in 6.95, bei sieben davon ist die Zahl der Fehler mit 6.95 verglichen und gleich, `test_firmware_dblclick_page` läuft hier nicht. **Nicht geprüft:** Windows, macOS, echte Geräte, Übersetzen mit PlatformIO.

**Neue Punkte für die Checkliste:**
- Je ein Programm an Nano und Pico schicken: Es wird übersetzt und hochgeladen wie bisher.
- Beim Übersetzen und beim Hochladen „Vorgang abbrechen“ drücken (Nano und ESP32, Windows und Linux): Der Vorgang endet, danach klappt ein neuer Versuch am selben Anschluss.
- ESP32 mit WLAN über USB und über WLAN übertragen: Über WLAN läuft der Fortschritt mit, „Vorgang abbrechen“ beendet die Übertragung, danach klappt ein neuer Versuch.
- Hardware Optionen, WLAN (OTA), „ESP32-Firmware über WLAN hochladen …“: Balken und Abbrechen.
- Zugzielanzeiger über USB und WLAN übertragen: wie bisher.

| Datei | Version | Änderung |
|---|---|---|
| `headless/headless_process.py` | 1.00 (neu) | gemeinsame Ausführung |
| `headless/headless_upload.py` | 1.03 | `execute_shell_cmd` und `terminate_process` benutzen sie |
| `headless/headless_esp32_ota.py` | 1.28 | `run_streaming`, `cancel_running`, `upload`, `flash_usb` benutzen sie |
| `headless/headless_zugziel.py` | 1.03 | Ausgabe ohne Farben |
| `headless/headless_ports.py` | 1.03 | laufende Uploads von `headless_process.busy` |
| `proggen/M08_ARDUINO.py` | 1.76 | Ausgabe des WLAN-Uploads sofort im Fenster |
| `_web/web_esp32_ota.py` | 1.12 | Fortschritt und Abbrechen im Dialog |
| `csv/Languages.csv` | | 2 neue Texte |
| `test_headless_process.py` | 1.00 (neu) | Tests |
| `test_build_upload_failure.py`, `test_geraete_vergessen.py`, `test_ota_log_zeilen.py`, `test_pio_ausgabe.py`, `test_wlan_verlust.py` | 1.07, 1.01, 1.01, 1.01, 1.01 | angepasst |
| `webmobaledlib.py` | 6.96 | VERSION, REQUIRED_FILES |
| `CLAUDE.md` | 1.26 | Regel zu `headless_process` |
| Wiki: `ota` 1.14, `seiten_update` 1.45 | | Fortschritt und Abbrechen über WLAN |

## 6.95 (2026-12-28): Testwerkzeug Fake-Geräte

**Anlass.** Pull Request 407 von Jueff. Geräteauswahl und Hochladen ließen sich nur mit echter Hardware prüfen, alte Firmwarestände und falsche Antworten oft gar nicht.

**Umsetzung.**
- `fake_start.py` spielt unter Windows an einem com0com-Anschluss ein Gerät vor (LichtMaschinen, Pico-Module, S88 Gateway, Zugzielanzeiger, Sicherungsverteiler PRO, rechter Arduino, Tiny-UniProg) und trägt den Anschluss der Gegenseite im Datenordner ein (`com0com_test_*.json`, `com0com_fake_offen.json`). Anleitung: `fakedevice.md`.
- pyserial zählt com0com-Anschlüsse nicht auf. `serial_transport.list_com_ports` ergänzt sie aus der Registry, aber nur, wenn ein Fake eingetragen ist. Als Fake gilt nur ein Anschluss, der in der Registry zu com0com gehört.
- `headless_ports` bleibt die gemeinsame Stelle für Liste und Einordnung.
- Gegenüber dem Pull Request geändert: Dateiversionen neu vergeben, Text in `Languages.csv` statt `Web_Languages.csv`, zwei Tests ohne die inzwischen entfallene Funktion `Detect_Bootloader_Enabled`.

**Prüfung.** 149 neue Tests laufen durch (3 übersprungen). 185 Testdateien ohne `test_firmware_build` im Container: 177 grün, die übrigen acht scheitern auch auf 6.94 (`test_dcc_geraeteauswahl`, `test_dyn_config_ext`, `test_esp32s3`, `test_firmware_dblclick_page`, `test_hardware_type`, `test_header_abbruch`, `test_led_bereiche`, `test_log_drag`). Jueff hat Uploads mit avrdude und esptool über com0com unter Windows geprüft. **Nicht geprüft:** Oberfläche mit den Fakes, Linux, macOS.

**Neue Punkte für die Checkliste:**
- Hardware Optionen mit angeschlossenem Nano, ESP32 oder Pico öffnen: dieselben Anschlüsse und Gerätetypen wie vorher.

| Datei | Version | Änderung |
|---|---|---|
| `fake_firmware.py`, `fake_geraete.py`, `fake_start.py` | 1.00 (neu) | Katalog der Geräte, das Gerät, Start an einem COM-Port |
| `fakedevice.md` | 1.00 (neu) | Anleitung |
| `test_fake_geraete.py`, `test_fake_firmware.py`, `test_com0com_ports.py` | 1.00 (neu) | Tests |
| `serial_transport.py` | 1.05 | `list_com_ports` und Erkennung der Fakes |
| `headless/headless_ports.py` | 1.02 | Liste aus `list_com_ports`, Plattform eines Fake ohne USB-Kennung |
| `headless/headless_esp32_ota.py` | 1.27 | Dateisystem eines Fake wird nicht gelöscht |
| `proggen/M07_COM_Port.py` | 1.35 | Baudrate eines Fake (Nano, Uno) aus seiner Art |
| `proggen/M08_ARDUINO.py` | 1.75 | Am Fake-Pico nie das ganze Programm hochladen |
| `_web/forms/select_com_port.py` | 1.78 | Anschluss eines laufenden Fake steht gesperrt in der Liste |
| `test_headless_ports.py`, `test_hardware_dialog.py` | 1.02, 1.08 | angepasst |
| `csv/Languages.csv` | | 1 neuer Text |
| `webmobaledlib.py` | 6.95 | VERSION, REQUIRED_FILES |
| `CLAUDE.md` | 1.25 | Regel zu `comports()`, Testwerkzeug |

## 6.94 (2026-12-28): Erzeugen der Kopfdatei in kleinere Funktionen geteilt

**Anlass.** Pull Request 411 von Jueff (Issue 380). `Write_Header_File_and_Upload_to_Arduino` war mit rund 490 Zeilen die längste Funktion des Projekts.

**Umsetzung.**
- Die Funktion steuert nur noch den Ablauf. Vorbereitung, Prüfungen, die Abschnitte der Kopfdatei, Speichern und Hochladen sind eigene Funktionen (`_Prepare_Target` bis `_Finish_and_Upload`).
- Name, Parameter und Verhalten sind unverändert. Nie gelesene VB-Deklarationen entfallen.
- Unverändert aus dem Pull Request übernommen, ergänzt sind nur Version und Mindestversion.

**Prüfung.** 92 Durchläufe auf 6.93 ohne und mit der Änderung (Nano, Pico, ESP32, ESP32-S3; DCC, Selectrix, LNet, CAN; mit und ohne schnelles Update; die beiden Konfigurationen aus `testConfigurations`): Kopfdateien, Meldungen und Upload-Aufrufe sind gleich, das Hochladen selbst war nachgestellt. 181 Testdateien ohne `test_firmware_build` und `test_firmware_dblclick_page`: rot sind sechs, und zwar im Container auch ohne die Änderung (`test_dcc_geraeteauswahl`, `test_dyn_config_ext`, `test_esp32s3`, `test_hardware_type`, `test_log_drag`, `test_main_page`). Nachgeholt beim Test-Release: `test_firmware_build` im Container auf Stand 6.94, 17 von 17 (nur Übersetzen). Hochladen auf Nano und ESP32 von Harold am 2026-12-28 geprüft. `test_tabellen_csv` ist mit deutscher Systemsprache in einem Fall rot, weil das Programm beim Start sechs Texte im Blatt Languages ergänzt und der Test die Zeilenzahl vergleicht; mit `LC_ALL=C.UTF-8` ist er grün.

**Test-Release V4.1.0-6.94.** Enthält 6.82 bis 6.94. Update von 6.81 und V4.0.1 mit dem Update-Code dieser Versionen unter Linux nachgestellt: 16 und 183 Dateien gelöscht, die Prüfliste stimmt danach, das Programm startet im Browser.

**Neue Punkte für die Checkliste:**
- Je ein Programm an Nano und ESP32 schicken: Es wird übersetzt und hochgeladen wie bisher.

| Datei | Version | Änderung |
|---|---|---|
| `proggen/M06_Write_Header.py` | 1.42 | Funktion geteilt (Pull Request 411) |
| `webmobaledlib.py` | 6.94 | VERSION, REQUIRED_FILES |
| `install/BETATEST_Checkliste.md` | 5.02 | Punkte 692 bis 731 zu 6.83 bis 6.94 |
| `install/ANLEITUNG_Installation.md` | 6.94 | Version |
| Wiki: `pg_arduino` 1.33, `pg_werkzeugleiste` 1.20, `seiten_update` 1.44 | | schnelles Update mit Erweiterungen, rechter Arduino, Seitenstände |

## 6.93 (2026-12-28): Eine Datei für Makros, eine für Sprachen

**Anlass.** Harold (2026-12-28): `Lib_Macros.csv` und `Lib_Macros_ext.csv` sowie `Languages.csv` und `Web_Languages.csv` zusammenführen. Die Trennung war nur wegen der Excel-Datei nötig, die in 6.92 entfallen ist.

**Umsetzung.**
- **Makros:** Die vier Zeilen aus `Lib_Macros_ext.csv` (Pattern, ServoAnim, ServoAnim2B, LEDColorAnim) stehen am Ende von `Lib_Macros.csv`. Das Nachladen einer zweiten Datei (`Filename2`) entfällt. `Lib_Macros_ext2.csv` wurde nirgends gelesen und ist gelöscht.
- **Sprachen:** Die 2901 Texte aus `Web_Languages.csv` stehen in `Languages.csv` hinter der Tabelle, mit `Web` in der Spalte Type. `web_i18n` liest nur diese Zeilen, das Blatt Languages nur die übrigen (`SkipType`).
- **Doppelte Texte bleiben:** 100 Zeilen der Tabelle haben einen Text, der auch bei den Web-Texten vorkommt, 90 davon mit anderer Übersetzung (zum Beispiel „Typ“ italienisch: Tabelle „English“, Web „Tipo“). Welche gilt, hängt wie bisher von der Stelle ab.
- **Zeilenenden:** `Languages.csv` hatte CRLF, CR und LF gemischt und hat jetzt nur LF.

**Für offene Pull Requests:** 407 und 125 ändern noch `Web_Languages.csv`. Beim Übernehmen die neuen Zeilen mit `Web;;` davor an `Languages.csv` anhängen.

**Prüfung.** Vergleich mit 6.92 unter Linux: alle zwölf Tabellen nach dem Start, der Katalog und die Übersetzungen aller 3941 Texte in allen sieben Sprachen (`tr`) sind gleich, `Get_Language_Str` als Stichprobe (jeder vierte Text, English und Francais) ebenso. 181 Testdateien ohne `test_firmware_build` und `test_firmware_dblclick_page`: rot sind dieselben fünf wie auf 6.92 im Container (`test_dcc_geraeteauswahl`, `test_dyn_config_ext`, `test_esp32s3`, `test_hardware_type`, `test_log_drag`); `test_header_abbruch` und `test_led_bereiche` waren im Gesamtlauf rot, weil im Container die `preferences.txt` der ARDUINO IDE fehlte, und sind einzeln auf beiden Ständen grün. Nicht geprüft: Update von 6.92, Windows, Firmware-Build, Hardware.

**Neue Punkte für die Checkliste:**
- Update von einer älteren Version: Das Programm startet, `csv/Web_Languages.csv` und `csv/Lib_Macros_ext.csv` sind weg.
- Sprache auf English und eine weitere stellen: Menüs, Knöpfe, Meldungen und Spaltenköpfe erscheinen in der Sprache.
- Makroauswahl: Individuelle Pattern, Servo Animation, Servo Animation mit 2 Button und LED Farb-Animation sind da und lassen sich öffnen.

| Datei | Version | Änderung |
|---|---|---|
| `csv/Lib_Macros.csv` | | vier Zeilen aus `Lib_Macros_ext.csv` |
| `csv/Languages.csv` | | Texte aus `Web_Languages.csv` (Typ `Web`) |
| `csv/Web_Languages.csv`, `csv/Lib_Macros_ext.csv`, `csv/Lib_Macros_ext2.csv` | | gelöscht |
| `_web/web_i18n.py` | 1.15 | Katalog aus `Languages.csv`, neu `catalog_rows` |
| `ExcelAPI/XLA_Application.py` | 1.35 | `SkipType` statt zweiter Datei |
| `mlpyproggen/Prog_Generator.py` | 1.19 | Beschreibung der Blätter Languages und Lib_Macros |
| `test_web_languages.py`, `test_tabellen_csv.py` | 1.01, 1.02 | neue Prüfungen: eine Datei, Schreiben des Katalogs, `SkipType` |
| 16 weitere Testdateien | je +0.01 | lesen die Texte über `catalog_rows` |
| `install/ANLEITUNG_Installation.md`, `install/UEBERSETZEN.md`, `KI_prompt/KI_ENTWICKLUNG_Prompt.md` | 6.93, 1.07, 1.10 | neue Dateinamen |
| `wiki/webmobaledlib/mitentwickeln.txt` | 1.05 | neue Dateinamen |
| `webmobaledlib.py` | 6.93 | `VERSION`, `REQUIRED_FILES` |

## 6.92 (2026-12-28): Excel-Datei Prog_Generator_MobaLedLib.xlsm abgelöst

**Anlass.** Harold will auf die Excel-Datei komplett verzichten (2026-12-28), nach den Issues 400 bis 404 in 6.91. Das Programm las daraus bei jedem Start noch DCC, Selectrix, CAN, LNet, Examples, Config und die benannten Bereiche.

**Umsetzung.**
- **CSV:** Die sieben Tabellen sind neu aus der Excel-Datei erzeugt, mit den Zellkommentaren (Tooltips der Kopfzeile). Die vorhandenen `Config.csv` und `Named_Ranges.csv` waren um Zeilen verschoben und ohne `GEN_BUTTON_RELEASE_COM`; mit ihnen wären gespeicherte Einstellungen falsch zugeordnet worden. `LNet.csv` fehlte, `Selectrix.csv` ersetzt `xSelectrix.csv`.
- **Entfernt:** die Excel-Datei samt VBA-Code (letzter Stand in der Git-Historie, 6.91), `tools/Export_Code.xlsm`, `Restart_ProgGen.cmd` und `Create_Restart_Cmd` (Neustart von Excel, wirkungslos). Das Update löscht die Dateien auch beim Anwender.
- **Bleibt:** `LoadSheetfromExcelWorkbook` und `openpyxl` für „Importieren v. altem Programm“.

**Prüfung.** Vergleich mit 6.91: alle zwölf Tabellen nach dem Start, nach dem Anlegen neuer Seiten und nach dem Import einer alten Excel-Datei inhaltlich gleich (bei Selectrix und Config entfallen nur leere Spalten am Ende). Eine mit 6.91 gespeicherte Mappe liefert in 6.92 dieselben Config-Werte. Update von 6.91 mit dem Update-Code nachgestellt: die vier Dateien werden gelöscht, die neuen angelegt, das Programm startet danach im Browser mit der Tabelle DCC. Alle Testdateien unter Linux ohne `test_firmware_build`: rot sind dieselben wie auf 6.91 im Container (`test_dcc_geraeteauswahl`, `test_dyn_config_ext`, `test_esp32s3`, `test_hardware_type`, `test_log_drag`); `test_firmware_dblclick_page` endet dort auf beiden Ständen nicht. Nicht geprüft: Firmware-Build, Hardware, Windows.

**Neue Punkte für die Checkliste:**
- Neue Installation und Update von einer älteren Version: Das Programm startet, die Reiter DCC, Selectrix, CAN und LNet sind da, die eigenen Daten und Einstellungen (Config) unverändert.
- Neue Tabelle für jeden Typ anlegen, Beispiele öffnen, Tooltips der Kopfzeile lesen.
- „Importieren v. altem Programm“ mit einer eigenen Excel-Datei.

| Datei | Version | Änderung |
|---|---|---|
| `mlpyproggen/Prog_Generator.py` | 1.18 | sieben Tabellen aus CSV |
| `ExcelAPI/XLA_Application.py` | 1.34 | Laden der Blätter aus .xlsm beim Anlegen entfernt |
| `proggen/M17_Import_old_Data.py` | 1.09 | Zwischenspeicher der eigenen Excel-Datei entfernt |
| `proggen/M37_Inst_Libraries.py` | 1.10 | `Create_Restart_Cmd` entfernt |
| `csv/DCC.csv`, `CAN.csv`, `Examples.csv`, `Config.csv`, `Named_Ranges.csv` | | neu aus der Excel-Datei erzeugt |
| `csv/LNet.csv`, `csv/Selectrix.csv` | | neu |
| `csv/Prog_Generator_MobaLedLib.xlsm`, `csv/xSelectrix.csv`, `Restart_ProgGen.cmd`, `tools/Export_Code.xlsm` | | gelöscht |
| `test_tabellen_csv.py` | 1.01 | alle Tabellen, benannte Bereiche, Import |
| `install/ANLEITUNG_Installation.md`, `install/BETATEST_Checkliste.md`, `install/UEBERSETZEN.md`, `KI_prompt/KI_ENTWICKLUNG_Prompt.md` | 6.92, 5.01, 1.06, 1.09 | Hinweise auf die Excel-Datei |
| `webmobaledlib.py` | 6.92 | `VERSION`, `REQUIRED_FILES` |

## 6.91 (2026-12-28): Fünf Tabellen aus CSV statt aus der Excel-Datei (Issues 400 bis 404)

**Anlass.** Issues 400 bis 404 (Jueff), von Harold am 2026-12-28 als eine Version beauftragt. Ziel ist, auf `Prog_Generator_MobaLedLib.xlsm` ganz zu verzichten. Das Programm las `Platform_Parameters`, `Languages`, `Par_Description`, `Lib_Macros` und `Libraries` aus der Excel-Datei, Änderungen in den CSV-Dateien blieben ohne Wirkung.

**Umsetzung.**
- **CSV-Leser:** kein BOM in der ersten Zelle, fehlende Zellen sind leer statt `None`, Spalten über `Fieldnames` hinaus bleiben erhalten, `Filename2` (`Lib_Macros_ext.csv`) wird angehängt. Der Leser gilt auch für die Tabellen des Pattern Generators, deren Inhalt gleich bleibt.
- **400:** `Get_Platform_String` liest alle Plattformen aus der CSV, mit der Vererbung über `Parent`. Zwölf Parameter, die nur in der CSV stehen (zum Beispiel `TxCharPauseUs`), wirken damit für AM328, ESP32 und PICO; ihre Werte sind gleich wie die bisherigen festen Werte. Nebenbei entfällt der Zellkommentar („§SPI Pins are added …“), der bisher an vier Pin-Listen des AM328 hing.
- **401:** Drei Meldungen aus `Languages.csv` erscheinen übersetzt. 21 Texte ohne Übersetzung stehen jetzt in `Web_Languages.csv` (Vorschläge von Claude, nicht von Muttersprachlern geprüft). Vier alte Texte zur SPI-Kommunikation entfallen, der Code benutzt sie nicht.
- **402:** `Fieldnames` auf 24 Spalten erweitert. 24 Parameter von Extensions am Ende der CSV entfernt (Reste, das Programm trägt sie zur Laufzeit ein).
- **403:** Die 11 Reste von Extensions in der Excel-Datei sind weg.
- **404:** `Libraries.csv` aus der Excel-Datei erzeugt, Sketchbook-Pfad und Zeitpunkt leer. `xLibraries.csv` gelöscht.
- **Dabei gefunden:** `RemoveExistingExtensions` löschte beim Laden der Extensions immer die Zeile unter der gemeinten und übersprang jede zweite. Dadurch blieben alte Extensions stehen, beim erneuten Laden doppelt, und das Makro `Pattern` aus `Lib_Macros_ext.csv` verschwand aus der Tabelle.

**Prüfung.** Alle Testdateien unter Linux ohne `test_firmware_build`, `test_firmware_dblclick_page` und `test_monitor_connect`. Rot sind nur vier, die auf 6.90 im Container genauso scheitern: `test_dcc_geraeteauswahl`, `test_esp32s3`, `test_hardware_type` (englische Oberfläche) und `test_log_drag`. Die erzeugte Kopfdatei ist in 22 Fällen (fünf Seiten mit Nano, ESP32, ESP32-S3, Pico und die beiden Dateien aus `testConfigurations`) bis auf den Zeitstempel gleich wie mit 6.90. Im Browser wurde nur geprüft, dass das Programm startet und die Startseite erscheint. Nicht geprüft: Makroauswahl im Browser, Firmware-Build, Hardware.

**Neue Punkte für die Checkliste:**
- Makroauswahl öffnen: `Pattern`, `ServoAnim`, `ServoAnim2B` und `LEDColorAnim` sind vorhanden, Testmakros wie `HLMakro` nicht.
- Erweiterungen aus- und wieder einschalten: P_Schedule steht genau einmal in der Makroauswahl.
- Oberfläche auf Englisch, Makro mit `DstVarN` und `HSVColor` öffnen: Beschreibungen vorhanden.
- Hochladen und Farb Test mit Nano, ESP32, ESP32-S3 und Pico wie bisher.

| Datei | Version | Änderung |
|---|---|---|
| `ExcelAPI/XLA_Application.py` | 1.33 | CSV-Leser, `CEntireRow.Delete` |
| `mlpyproggen/Prog_Generator.py` | 1.17 | fünf Tabellen aus CSV |
| `proggen/M30_Tools.py` | 1.06 | `Get_Platform_String` aus der CSV |
| `proggen/M38_Extensions.py` | 1.13 | Entfernen der Extensions |
| `proggen/M37_Inst_Libraries.py` | 1.09 | Schreibfehler im Titel |
| `csv/Libraries.csv` | | neu |
| `csv/xLibraries.csv` | | gelöscht |
| `csv/Languages.csv`, `Par_Description.csv`, `Web_Languages.csv` | | Leerzeichen in der Meldung zum Blinken, Reste entfernt, 21 neue Texte |
| `test_tabellen_csv.py` | 1.00 | neu |
| `test_pinbereiche.py` | 1.02 | Werte aus der CSV |
| `webmobaledlib.py` | 6.91 | `VERSION`, `REQUIRED_FILES` |
| `CLAUDE.md`, `tools/entfernt_seit_4.93.txt` | 1.22, 1.10 | Regel zu den Tabellen, entfernte Datei |

## 6.90 (2026-12-28): Pull Request 406 (moosbewohner), Editoren

**Anlass.** Dritter Teil der von Harold am 2026-12-28 freigegebenen Pull Requests, mit Korrektur der Zeitprüfung.

**Umsetzung.**
- **Schneller:** Eine Änderung in der Timeline berechnet die Ausgabe einmal statt mehrfach. Die Kompatibilitätsgrafik entsteht bei Bedarf, die Kontextmenüs der Zellen erst beim Öffnen.
- **Kanalanzahl:** Übernahme mit Enter oder beim Verlassen des Felds, bei Mauspfeilen zwei Sekunden nach dem letzten Klick. Würden belegte Kanalzeilen entfernt, fragt das Programm: „Duplizieren und reduzieren“, „Trotzdem reduzieren“, „Abbrechen“. Die Kopie ist eine weitere Timeline in derselben Arbeitsmappe.
- **Zeiten:** Neue Eingaben werden geprüft, höchstens 17 Minuten. Ungültige Eingaben überschreiben den letzten gültigen Wert nicht.
- **Multiplexer:** PF_SLOW wird mit Faktor 16 ausgewertet, auch bei numerischen Flags (`pattern_timebase.py`).
- **Anzeige:** Gemeinsame Meldung „Bitte warten …“ (`web_busy.py`) in Timeline Editor, Multiplexer und Zugzielanzeiger. Beschreibung unter den Einstellungen neben der Pattern-Ausgabe, Erklärungen in der Goto-Auswahl, eingerückte Übergangsoptionen.
- **Beim Übernehmen geändert:** Der Pull Request verlangte immer eine Einheit und nahm nur ms, sec, sek und min an. Bisher gültige Eingaben wie `500`, `2 s` und `1 Minute` wurden damit abgelehnt. Jetzt gelten dieselben Einheiten wie in `parse_duration`, eine Zahl ohne Einheit gilt als ms. Fehlertext, Tooltip und Standardhilfe sind in allen sieben Sprachen angepasst.

**Prüfung.** Alle Testdateien unter Linux ohne `test_firmware_build`, `test_firmware_dblclick_page` und `test_monitor_connect`: Rot sind nur `test_log_drag` (wie auf 6.87) und `test_sprachcode` (im Container fehlt die deutsche Systemsprache). Timeline Editor im Browser (Chromium, englische Oberfläche) mit NiceGUI 4.1.0 geprüft: `500` wird zu `500 ms`, `2 s` und `1 Minute` werden angenommen, `18 Min` wird mit Meldung abgelehnt; Rückfrage beim Verringern der Kanäle, Abbrechen lässt die Kanalzahl stehen. Eingabe und Rückfrage auch mit NiceGUI 3.19.0 (Python 3.10) im Browser geprüft. Fünf Tests laufen nur mit NiceGUI 4 (`test_editor_waiting`, `test_timeline_channel_reduction`, `test_timeline_description_layout`, `test_timeline_performance`, `test_zugziel_toolbar`), weil NiceGUI 3 im Test eine laufende Ereignisschleife verlangt. `test_firmware_build` am 2026-12-28 im Container auf Stand 6.90: 17 von 17 (nur Übersetzen, enthält auch die Firmware-Änderungen aus 6.88 und 6.89). Nicht geprüft: Hardware, Linux-Desktop, macOS, iPad, Übersetzungen durch Muttersprachler.

**Neue Punkte für die Checkliste:**
- Mehrstellige Kanalanzahl eintippen: Übernahme erst mit Enter oder beim Verlassen, bei Mauspfeilen zwei Sekunden nach dem letzten Klick.
- Kanalanzahl verringern, wenn die unteren Zeilen belegt sind: Rückfrage mit drei Möglichkeiten. Abbrechen erhält alles, Duplizieren legt eine vollständige Kopie an.
- Zeiten `500`, `100ms`, `2 s`, `2Sek`, `1 Minute` und `17 Min` eingeben: alle gültig. `17.1 Min` wird mit Erklärung abgelehnt.
- Pattern mit langen Schritten in den Multiplexer übernehmen: Die Ablaufdauer bleibt erhalten.
- Eigene Beschreibung bearbeiten, Blatt wechseln und wieder öffnen: genau ein Editor, eigene Notizen bleiben.
- Bei ausgeschaltetem Übergang eine graue Unteroption anklicken: Der weiche Übergang wird eingeschaltet.
- Beispiele laden, Multiplexer-Import und Geräteabfrage des Zugzielanzeigers starten: „Bitte warten“ erscheint und verschwindet danach wieder.

| Datei | Version | Änderung |
|---|---|---|
| `_web/timeline_editor.py` | 1.14 | Kanalanzahl, Zeitprüfung, Goto-Hilfen, Anordnung; 1.14 = Korrektur der Zeitprüfung |
| `_web/web_timeline.py` | 1.20 | Ladeanzeige, Beschreibung, Sicherungskopie, Standardhilfe |
| `_web/timeline_bridge.py`, `timeline_cells.py` | 1.04, 1.03 | einmalige Berechnung, Kontextmenüs bei Bedarf |
| `_web/web_busy.py` | 1.00 | neu: „Bitte warten …“ |
| `_web/multiplexer_app.py`, `multiplexer_core.py` | 1.01, 1.01 | Ladeanzeige, PF_SLOW |
| `pattern_timebase.py` | 1.00 | neu: gemeinsame Zeitbasis |
| `_web/web_zugziel.py`, `web_zugziel_tools.py` | 1.02, 1.01 | Ladeanzeige, Symbolleiste |
| `headless/headless_pattgen.py` | 1.28 | Grafik bei Bedarf |
| `ExcelAPI/P01_Worksheetcalc.py` | 1.01 | Eingangsparameter im ersten Durchlauf |
| `csv/Web_Languages.csv` | | neue Texte |
| `images_btn/Timeline_import.png`, `Timeline_export.png` | | neue Symbole |
| Wiki: `patterngenerator` 1.10, `seiten_update` 1.43 | | Kanalanzahl, Zeiten, Beschreibung |
| `webmobaledlib.py` | 6.90 | `VERSION`, `REQUIRED_FILES` |
| Tests | | zehn neue Testdateien zu Timeline, Zeitbasis und Ladeanzeige; angepasst: `test_multiplexer`, `test_zugziel_toolbar` |

## 6.89 (2026-12-28): Pull Requests 388, 396, 398, 399, 405 (Jueff)

**Anlass.** Zweiter Teil der von Harold am 2026-12-28 freigegebenen Pull Requests: Firmware und Generator.

**Umsetzung.**
- **388 (Issue 383):** ESP32 und Pico: Die Argumente der Extensions (zum Beispiel die Uhrzeiten von P_Schedule) stehen in der Konfigurationsdatei (`Ext_Par_Tab`, höchstens 64). Die Firmware legt die Extensions mit `SETUP_EXTENSIONS()` nach dem Laden der Datei an. Bei den Typen Var, InpVar und # kommen Zahlen und Namen in die Datei, bei leerem Typ und PinNr nur Zahlen. Ausdrücke wie `14+1` und Pin-Namen bleiben im Programm und brauchen weiter den vollen Upload.
- **398:** `LED2Var_Tab_T.Var_Nr` hat auf ESP32 und Pico 16 Bit. Vorher brach der normale Build bei Variablen über 255 ab, beim schnellen Upload wurde die falsche Variable geschaltet.
- **Dateiformat 11, `SIG_SALT` mlldyn-7** (388 und 398 zusammen): ESP32 und Pico brauchen nach dem Update einmal einen vollen Upload.
- **405 (Issue 324):** ESP32 und Pico merken geänderte Schaltzustände vor und schreiben sie gesammelt: nach 2 s ohne Änderung, spätestens nach 10 s, mit mindestens 10 s Abstand. `persistence_flush()` schreibt sofort vor jedem gewollten Neustart und vor `EEPROM.begin()`. Bei Stromausfall oder Reset von außen können die letzten 2 s fehlen, bei häufigem Schalten bis zu 10 s. Der Nano schreibt nur geänderte Bytes.
- **396:** Der Haken „Bootloader des Nano beim Prüfen erkennen“ entfällt, der Bootloader wird immer geprüft.
- **399:** `M06_LED_Range.py` prüft für jedes Makro, ob es LEDs außerhalb von `leds[]` liest oder schreibt, auch `LED_to_Var`. Meldung mit Zeile, dann keine Kopfdatei. Zeilen mit mehr als 6 Einzelkanälen (`ConstrWarnLight9`) zählen jetzt 3 statt 2 LEDs (nur die Gesamtzahl, LED-Nummern verschieben sich nicht).
- **Beim Übernehmen geändert:** Dateiversionen und Markierungen, wo sie doppelt vergeben waren (`M06_Write_Header.py`: 388 = 1.40, 399 = 1.41; `headless_dyn_config.py`: 398 = 1.19; `MLLDynConfig.h`: 398 = 1.12, 405 = 1.13; `MLLAdminCommunication.h`: 405 = 1.08; `select_com_port.py`, `M07_COM_Port.py`, `M07_COM_Port_New.py`: 396 = 1.77, 1.34, 1.51). Zwei Tests an den gemeinsamen Stand angeglichen. Wiki und Checkliste (Punkte 162 bis 164, 166) ohne den Haken.

**Bekannte Grenzen.**
- `Herz_BiRelais_V1_CD` und `Herz_BiRelais_I_V1_CD` schreiben in die folgende LED, gezählt wird eine. Als letzte Zeile kommt jetzt die Fehlermeldung, Abhilfe ist eine Reserve-LED dahinter.
- Steht ein Kanal-Name in einem Ausdruck (`Var1+1`) und ändert sich nur seine Nummer, kann die Firmware den alten Wert behalten (wie bisher).
- `Update_LED2Var()` zählt mit 8 Bit: mehr als 255 Zeilen mit `LED_to_Var` sind nicht möglich (wie bisher).

**Prüfung.** Alle Testdateien unter Linux ohne `test_firmware_build`, `test_firmware_dblclick_page` und `test_monitor_connect`: Rot sind nur `test_log_drag` (wie auf 6.87) und `test_sprachcode` (im Container fehlt die deutsche Systemsprache). Prüflauf von 399 über 154 Makros aus `Lib_Macros.csv` ohne unberechtigte Meldung außer bei CopyLED mit eingesetzten Maximalwerten. Angaben von Jueff: 388 an Nano, Pico und ESP32 geprüft. Nicht geprüft: Hardware für 398, 405 und den gemeinsamen Stand.

**Neue Punkte für die Checkliste:**
- ESP32 oder Pico: Zeitplan (P_Schedule) hochladen, dann nur eine Uhrzeit ändern und wieder hochladen: Nur die Konfiguration wird übertragen, die LichtMaschine schaltet zur neuen Uhrzeit. Mit `14+1` statt `15` wird die ganze Firmware übertragen.
- Zeitplan am Nano: Der Upload läuft wie bisher.
- `LED_to_Var` mit einer Variable über 255 auf ESP32 oder Pico, normal und mit schnellem Upload: Die Zeile, die auf die Variable reagiert, schaltet beide Male.
- Schaltzustände speichern, ESP32 und Pico: 10 s nichts schalten, einen Ausgang schalten, 3 s warten, Strom aus und an: Der Zustand ist wieder da. Mit und ohne DCC.
- Ausgang schalten und sofort eine Konfiguration mit dem schnellen Upload laden: Der Zustand bleibt erhalten.
- Schaltzustände speichern, Nano: Der Zustand ist nach Strom aus und an wieder da.
- Makro mit mehreren LEDs über das Ende der LEDs hinaus eintragen: Meldung mit Zeile, es wird nicht hochgeladen.
- Nano mit altem und neuem Bootloader: Beide werden erkannt, den Haken in den Spezialeinstellungen gibt es nicht mehr.

| Datei | Version | Änderung |
|---|---|---|
| `LEDs_AutoProg/LEDs_AutoProg.ino` | // v6.89 | 388, 398, 405 |
| `LEDs_AutoProg/LEDs_AutoProg.h` | // v6.89 | mitgelieferte Kopfdatei (398) |
| `LEDs_AutoProg/MLLDynConfig.h` | 1.13 | Argumente der Extensions (388), Format 11 (398), Speichern vor dem Neustart (405) |
| `LEDs_AutoProg/persistence.h` | 1.01 | gesammelt schreiben (405) |
| `LEDs_AutoProg/MLLAdminCommunication.h`, `ESP32Extensions.h` | 1.08, 1.05 | Speichern vor dem Neustart (405) |
| `headless/headless_dyn_config.py` | 1.19 | Format 11 (388, 398) |
| `proggen/M38_Extensions.py` | 1.12 | `SETUP_EXTENSIONS()`, `Ext_Par_Tab` (388) |
| `proggen/M10_Par_Description.py` | 1.04 | `Get_Par_Type` (388) |
| `proggen/M06_Write_Header.py` | 1.41 | 388, 399 |
| `proggen/M06_Write_Header_LED2Var.py` | 1.05 | `inch_t` (398) |
| `proggen/M06_LED_Range.py` | 1.00 | neu (399) |
| `proggen/M07_COM_Port.py`, `M07_COM_Port_New.py`, `M08_ARDUINO.py` | 1.34, 1.51, 1.74 | Haken entfällt (396) |
| `_web/forms/select_com_port.py`, `_web/web_tabs.py` | 1.77, 1.54 | ebenso (396) |
| `csv/Languages.csv`, `csv/Web_Languages.csv` | | Texte zu 396 und 399 |
| `install/ANLEITUNG_Installation.md` | 6.89 | ohne den Haken |
| `install/BETATEST_Checkliste.md` | 5.00 | ohne den Haken |
| Wiki: `wz_programm_einstellungen` 1.33, `pg_arduino` 1.32, `fehlersuche` 1.26, `erstes_programm` 1.20, `seiten_update` 1.42 | | ohne den Haken |
| `webmobaledlib.py` | 6.89 | `VERSION`, `REQUIRED_FILES` |
| Tests | | neu: `test_dyn_config_ext`, `test_led2var_varnr`, `test_led_bereiche` (ersetzt `test_copynleds`), `test_status_gesammelt_speichern`; angepasst: `test_dyn_config`, `test_dyn_config_stromausfall`, `test_detect_baudrate_platform` und die Tests zu 396 |

## 6.88 (2026-12-28): Pull Requests 385 bis 387, 389 bis 393, 395, 397 (Jueff)

**Anlass.** Harold, 2026-12-28: alle neuen Pull Requests außer 407 in drei Versionen übernehmen. 6.88 enthält die Korrekturen. 407 (Fake-Geräte) bleibt offen.

**Umsetzung.**
- **385 (Issue 373):** Zeitvergleiche der Form `millis() >= Ziel` waren nach dem Überlauf von `millis()` (49,7 Tage) falsch. Jetzt `millis() - Start >= Dauer`. Der Tag/Nacht-Zeitgeber rechnet mit ganzen Millisekunden.
- **386:** `ShowDialog` benutzte im alten Dialog `tr`, das es nur im neuen Dialog gibt (`UnboundLocalError`, seit 1.70). Betroffen war die Meldung zum Umstecken nach dem Upload auf den rechten Arduino.
- **387:** Nano: Der gespeicherte Wert wird je Typ geprüft (Taster kleiner `InCnt`, Ein/Aus ohne Bits außerhalb der Eingänge). Vorher konnte ein zu großer Tasterwert eine andere Gruppe überschreiben, ab 15 Eingängen wurde nichts wiederhergestellt.
- **389 (Issue 326):** DMX am ESP32: UART vollständig eingerichtet, ab Core 2.x mit Sendepuffer über `Serial1.setTxBufferSize()`. Das nächste Telegramm wartet auf das Ende des vorigen, ohne zu blockieren.
- **390 (Issue 382):** Die Kopfdatei entsteht im Speicher (`VBFiles.openMemory`, `saveMemory`) und ersetzt die alte in einem Schritt. Bei einem Schreibfehler kommt die Meldung, die alte Datei bleibt, es wird nicht hochgeladen.
- **391 (Issue 381):** `M30.EndProg()` bricht in Python nicht ab. Nach Fehlern bei Haus-Zeiten, Eingangskanälen und InCnt wird jetzt nicht mehr hochgeladen.
- **392:** `Get_RM_Addr` und `Write_ATTINY_GBM_H_if_used` brachen bei Adressen `RM Modul.Port` mit `ValueError` und `TypeError` ab.
- **393 (Issue 329):** macOS: Die feste Baudrate 19200 bei der Erkennung des Bootloaders ist entfernt.
- **395 (Issue 334):** Gemerktes zu einem Anschluss (Chip, Prüfung mit esptool, Bestätigung eines anderen Geräts) wird beim Abziehen vergessen. Das Betriebssystem meldet das An- und Abstecken (`headless_port_events.py`), ohne Abfragen in Zeitabständen.
- **397:** ESP32 und Pico: `Get_Input()` und `Set_Input()` prüfen die Kanalgrenze.
- **Beim Übernehmen geändert:** Dateiversionen und Markierungen, wo sie doppelt vergeben waren (`M06_Write_Header.py`: 390 = 1.37, 391 = 1.38, 392 = 1.39; `select_com_port.py`: 386 = 1.75, 395 = 1.76). History dort auf 30 Einträge begrenzt.

**Prüfung.** Alle Testdateien unter Linux ohne `test_firmware_build`, `test_firmware_dblclick_page` und `test_monitor_connect`: Rot sind nur `test_log_drag` (wie auf 6.87) und `test_sprachcode` (im Container fehlt die deutsche Systemsprache). Die Meldung beim An- und Abstecken lässt sich unter Linux einrichten. Angaben von Jueff: 387 am Nano geprüft, 389 am ESP32 und ESP32-S3 gemessen, 395 unter Windows am Gerät geprüft. Nicht geprüft: Übersetzen der Firmware (385, 389, 397), macOS (393, 395), Hardware.

**Neue Punkte für die Checkliste:**
- Konfiguration mit Sound-Modul und Tag/Nacht-Zeitgeber hochladen: Die Töne kommen wie bisher, ein Modelltag dauert so lange wie eingestellt.
- DMX am ESP32 mit 512 Kanälen, DMX-Gerät auf einer der letzten Adressen (zum Beispiel 510): kein Flackern, richtige Werte.
- Programm für den rechten Arduino hochladen: Danach kommt die Meldung zum Umstecken, dann wird die LichtMaschine übertragen.
- Minimale Zeit größer als maximale Zeit bei den Haus-Zeiten eintragen und hochladen: Fehlermeldung, es wird nicht hochgeladen.
- ESP32 abziehen und ein anderes Gerät am selben Anschluss anstecken, dann Setup übertragen: Das neue Gerät wird geprüft (Windows, Linux, macOS).
- macOS mit Nano (alter und neuer Bootloader): „Board und USB Port erkennen“ stellt die richtige Variante ein.

| Datei | Version | Änderung |
|---|---|---|
| `LEDs_AutoProg/LEDs_AutoProg.ino` | // v6.88 | Tag/Nacht-Zeitgeber (385), gespeicherte Werte am Nano (387) |
| `LEDs_AutoProg/SoundPlayer.h`, `JQ6500SoundPlayer.h`, `MP3TF16PSoundPlayer.h` | // v6.88 | `setWait()` statt `waitUntil` (385) |
| `LEDs_AutoProg/MLLAdminCommunication.h` | 1.07 | Zeitgrenze beim Empfang (385) |
| `libraries/MobaLedLib/src/CommInterface.cpp`, `Check_UpdateTime.h`, `examples/23_A.DCC_Interface` | // v6.88 | Status-LED, Messintervall (385) |
| `libraries/MobaLedLib/src/DMXInterface.cpp` | 27.12.26 | UART und Telegrammabstand (389) |
| `libraries/MobaLedLib/src/MobaLedLib.cpp` | 27.12.26 | Kanalgrenze (397) |
| `sicherungsverteiler/firmware/src/main.cpp` | // v6.88 | Farbleiste (385) |
| `simulator_linux/sim_ext_gen.py` | 1.03 | Zeitgeber wie in der `.ino` (385) |
| `proggen/M06_Write_Header.py` | 1.39 | 390, 391, 392 |
| `vb2py/vbclasses.py` | 1.07 | `openMemory`, `saveMemory` (390) |
| `proggen/M07_COM_Port.py` | 1.33 | Baudrate unter macOS (393) |
| `proggen/M07_COM_Port_New.py` | 1.50 | `Forget_Stale_Confirmed` (395) |
| `_web/forms/select_com_port.py` | 1.76 | Absturz (386), Bestätigung erst nach der Typfrage (395) |
| `headless/headless_port_events.py` | 1.00 | neu (395) |
| `headless/headless_ports.py`, `headless_usb_detect.py` | 1.01, 1.11 | Gemerktes vergessen (395) |
| `_web/main/main_page.py`, `upload.py`, `_web/web_serial.py` | 1.08, 1.05, 1.55 | ebenso (395) |
| `webmobaledlib.py` | 6.88 | Start der Meldungen (395), `VERSION`, `REQUIRED_FILES` |
| Tests | 1.00 | neu: `test_millis_ueberlauf`, `test_dmx_interface`, `test_header_schreibfehler`, `test_header_abbruch`, `test_attiny_gbm_filter`, `test_detect_baudrate_platform`, `test_geraete_vergessen`; geändert: `test_dcc_geraeteauswahl`, `test_status_speichern`, `test_headless_ports` |

## 6.87 (2026-12-27): Pull Requests 376 bis 379 (Jueff), Issue 282

**Anlass.** Harold, 2026-12-27: die Pull Requests 379, 376, 377 und 378 übernehmen, 378 mit Korrektur. 374 (Tiny-UniProg) ist nicht übernommen: Der Weg ist nicht erreichbar, `pattgen/M65_Special_Modules.py` wird nirgends importiert.

**Umsetzung.**
- **376:** Die erste Abfrage eines Anschlusses in der Geräteauswahl wird bis zu fünfmal im Abstand von 300 ms wiederholt (höchstens 1,5 s). Gemeinsamer Code: `_Exchange`, `_Port_Or_Main`, `_Port_Session`, `_Match_Reply`. Antworten mit gestörten Zeichen werden verworfen.
- **377, Issue 282:** Der rechte Arduino (DCC, Selectrix, LNet) benutzt die generische Geräteauswahl (Schlüssel `DCC`). Der Reiter hat nur noch den Knopf „<Protokoll> Programm installieren“. Erkannt wird der rechte Arduino an seiner Startmeldung (`Query_Start_Message`, Reset per DTR). `Display_Connect_to_Left_Arduino` wertet OK richtig aus, vorher wurde die LichtMaschine im automatischen Ablauf nicht hochgeladen.
- **378:** `ensure_target` sperrt ein Gerät nicht mehr, das in der Geräteauswahl bestätigt wurde.
- **379:** Hat die WLAN-Suche über USB die Verbindung getrennt, verbindet sich der ESP32 danach wieder (`WiFi.reconnect()`).
- **Beim Übernehmen geändert:**
  - 378: Die Bestätigung merkt sich das Gerät, für das sie gegeben wurde (`targets`), und ist nach dem gelungenen Hochladen verbraucht (`Foreign_Upload_Done`). Im Original galt sie für jedes Ziel: Ein Zugzielanzeiger wird als LichtMaschine bestätigt und hochgeladen, danach hätte der Zugzielanzeiger-Upload am selben Anschluss die LichtMaschine ohne Meldung überschrieben.
  - 376 und 377 bauen beide `Query_Info` und `_Nano_Ask` um. Es gilt die Fassung aus 376, die Startmeldung des rechten Arduino wird in `_Parse_Hash_Line` ausgewertet.
  - 377: ein doppelt stehendes `self.Show()` in `options.py` entfernt.
  - Dateiversionen und Markierungen neu nummeriert (`M07_COM_Port_New.py`: 376 = 1.47, 377 = 1.48, 378 = 1.49; `select_com_port.py`: 1.72, 1.73, 1.74).

**Prüfung.** Alle Testdateien unter Linux mit deutscher Systemsprache, ohne `test_firmware_build`, `test_firmware_dblclick_page` und `test_monitor_connect`: Nur `test_log_drag` schlägt in einem Fall fehl, auf 6.86 ebenso. Die bisher bekannten Fehler in `test_esp32s3` und `test_hardware_type` kommen von der englischen Systemsprache im Container (Texte werden übersetzt), mit `LC_ALL=de_DE.UTF-8` laufen beide durch. Neu in `test_firmware_identity`: Die Bestätigung gilt nur für ihr Ziel und nur bis zum Hochladen. Firmware-Build-Test unter Linux: 17 von 17 Varianten übersetzt, darunter ESP32 und ESP32-S3 mit OTA (dort ist die Änderung aus 379 enthalten). Nicht geprüft: Oberfläche im Browser, alles an Hardware.

**Neue Punkte für die Checkliste:**
- Geräteauswahl mit Nano, ESP32 und Pico öffnen: Die Typen erscheinen nach höchstens etwa 2 s.
- Nano als LichtMaschine, Reiter DCC Arduino: USB-Kabel an den rechten Arduino, „DCC Programm installieren“, Anschluss wählen, OK. Das Programm wird sofort hochgeladen, danach kommt der Hinweis zum Umstecken. Ebenso mit Selectrix und LNet.
- Rechter Arduino mit altem und mit neuem Bootloader: Das Hochladen gelingt.
- Geräteauswahl der LichtMaschine, während das Kabel am rechten Arduino steckt: Nach OK kommt die Sicherheitsabfrage.
- Automatischer Ablauf (Programm des rechten Arduino noch nicht installiert): Nach dem Umstecken und OK wird die LichtMaschine hochgeladen.
- ESP32 mit Zugzielanzeiger-Firmware in der Geräteauswahl der LichtMaschine wählen und bestätigen, hochladen: keine Meldung „Übertragung gesperrt“.
- Danach am selben Anschluss (LichtMaschine getrennt) im Reiter Zugzielanzeiger übertragen: Die Meldung „Übertragung gesperrt“ kommt.
- ESP32 mit WLAN verbunden, per USB nach WLAN-Netzen suchen: Die Liste erscheint, danach ist die LichtMaschine wieder im WLAN erreichbar.

| Datei | Version | Änderung |
|---|---|---|
| `LEDs_AutoProg/ESP32WifiUsb.h` | 1.04 | nach der WLAN-Suche wieder verbinden (379) |
| `proggen/M07_COM_Port_New.py` | 1.49 | erste Abfrage wiederholen (376), rechter Arduino (377), Bestätigung je Zielgerät (378) |
| `_web/forms/select_com_port.py` | 1.74 | ebenso (376, 377, 378) |
| `_web/forms/options.py` | 1.107 | Reiter des rechten Arduino mit einem Knopf (377) |
| `proggen/M07_COM_Port.py` | 1.32 | `Force_Port_Dialog` auch bei einem Hinweis im Blatt (377) |
| `proggen/M08_ARDUINO.py` | 1.73 | Ablauf rechter Arduino (377), Bestätigung nach dem Hochladen verbraucht |
| `proggen/M08_Install_FastBootLoader.py` | 1.06 | Geräteauswahl erscheint immer (377) |
| `headless/headless_firmware_identity.py` | 1.01 | bestätigtes Gerät nicht sperren (378) |
| `headless/headless_esp32_ota.py` | 1.26 | Bestätigung nach dem Hochladen verbraucht |
| `csv/Lichtmaschinen_prop.json` | 1.20 | Gerät `DCC` (377) |
| `csv/Web_Languages.csv` | – | 2 neue Texte (377) |
| `images/LED_USB_Image.png` | – | neu (377) |
| `install/ANLEITUNG_Installation.md` | 6.87 | Abschnitt 2.9d (377) |
| `webmobaledlib.py` | 6.87 | `VERSION`, `REQUIRED_FILES` |
| `test_dcc_geraeteauswahl.py` | 1.00 | neu (377) |
| weitere Tests | – | `test_firmware_identity`, `test_geraetesuche_info`, `test_serial_transport`, `test_sicherungsverteiler_pro`, `test_geraete_identity`, `test_hardware_type`, `test_pico_device_dialog`, `test_wlan_scan_mode` |

## 6.86 (2026-12-27): Pull Request 371 (Jueff), Sicherungsverteiler PRO

**Anlass.** Rückmeldung von Theo (6.81, Raspberry Pi 400): Der Gesamtstrom überschreibt im Display das Ende von Zeile 1 des Netzteil-Namens.

**Ursache.** `Helvetica_Bold6pt7b` ist breiter als die Schrift des Beispiels V1.2. „KNIEL CP 5.32“ reicht bis Pixel 87, ab Pixel 78 wird der Gesamtstrom gezeichnet.

**Umsetzung.**
- Die Texte benutzen wieder `helvB08` aus Ucglib, umgewandelt in das Format von Adafruit GFX (`Helvetica_Bold8px.h`). `Helvetica_Bold6pt7b.h` entfällt und steht in `tools/entfernt_seit_4.93.txt`. Koordinaten und große Ziffern sind unverändert.
- Vorgabe beim Displaytyp ist „Standard (ST7735)“ statt „mit Pixelversatz (ST7735)“. Gespeicherte Einstellungen behalten ihren Wert. „Werte zurücksetzen“ stellt jetzt auf Standard.
- **Beim Übernehmen geändert:** Markierungen von `v6.85` auf `v6.86`, weil 6.85 vergeben war.

**Prüfung.** Display nachgezeichnet (alte und neue Schrift, Pixel gezählt): „KNIEL CP 5.32“ endet jetzt bei Pixel 72 statt 87, „12V Netzteil“ bei 65 statt 71. 13 mal „M“ passt weiterhin nicht. Nano-Build unter Linux: 24184 Byte (mit beiden Namen) und 25260 Byte (mit Farbleiste) von 30720. `test_sicherungsverteiler_pro.py`: 41 Tests grün. Übrige Testdateien ohne `test_firmware_build`, `test_firmware_dblclick_page` und `test_monitor_connect`: `test_esp32s3`, `test_hardware_type` und `test_log_drag` schlagen in je einem Fall fehl, wie schon bei 6.85. Nicht geprüft: Anzeige am Gerät.

**Neue Punkte für die Checkliste:**
- Sicherungsverteiler PRO: als Namen „KNIEL CP 5.32“ und „12V Netzteil“ eintragen und übertragen. Beide Zeilen sind ganz lesbar, der Gesamtstrom steht rechts daneben.
- Sicherungsverteiler PRO ohne gespeicherte Einstellungen öffnen: Displaytyp ist „Standard (ST7735)“. Ist das Bild am Rand versetzt, hilft „mit Pixelversatz (ST7735)“.

| Datei | Version | Änderung |
|---|---|---|
| `sicherungsverteiler/firmware/src/Helvetica_Bold8px.h` | v6.86 | neu, schmalere Textschrift |
| `sicherungsverteiler/firmware/src/Helvetica_Bold6pt7b.h` | – | entfernt |
| `sicherungsverteiler/firmware/src/main.cpp` | v6.86 | benutzt die neue Schrift |
| `headless/headless_sicherungsverteiler.py` | 1.05 | Vorgabe Displaytyp Standard |
| `webmobaledlib.py` | 6.86 | `VERSION`, `REQUIRED_FILES` |

## 6.85 (2026-12-27): Pull Requests 366 bis 370 (Jueff), Issue 335

**Anlass.** Protokoll einer 6.81-Installation: Die Firmware war übertragen, die Konfiguration nicht (ESP32 und Pico). Harold hat den Befund an Jürgen weitergegeben, seine fünf Pull Requests vom 2026-12-27 sind hier übernommen.

**Umsetzung.**
- **366, ESP32:** Kommt die erste Abfrage `~MLLCFG INFO` während des Startens an, antwortet das Gerät mit `~MLLERR`. Jetzt wird bis zu 5-mal gefragt, vorher werden Reste verworfen. Nur `MLLCFG not supported` bricht sofort ab.
- **366, Pico:** Bricht picotool erst nach Prüfung (100 %) und Neustart mit `picoboot::connection_error` ab, gilt das Hochladen als gelungen und die Konfiguration wird übertragen.
- **367, Issue 335:** Auf ESP32 und Pico belegt eine Ein/Aus-Zeile im EEPROM ein Byte je 8 Eingänge, der Kanal in `Store_Values` hat 16 Bit. Die Konfigurationsdatei hat Format 9 (`MLL_CFG_VERSION`, `BLOB_VERSION`). Nano unverändert. Nach dem Update ist einmal ein vollständiges Übertragen nötig; gibt es eine Zeile mit mehr als 8 Eingängen, sind die gespeicherten Zustände der folgenden Zeilen einmal falsch.
- **368:** Das Protokoll nennt den Grund, wenn nicht automatisch verbunden wird.
- **369:** `state["busy"]` ist wahr, sobald in irgendeinem Browserfenster ein Vorgang läuft (`SharedState`, `SHARED_JOBS` in `_web/web_shared_jobs.py`). Das Fenster Kompilieren und Hochladen ist modal und in der Größe veränderbar. Startet ein Lauf in einem anderen Browserfenster, wird das alte Log-Fenster geschlossen.
- **370:** Verbinden, Prüfungen, Startseite, Erweiterungen und Zwischenspeichern warten auf die Antwort zu „Gesicherter Stand gefunden“. Nach dem Neuladen oder Schließen kommt die Frage wieder.
- **Beim Übernehmen ergänzt:** Dateiköpfe und History in `connection.py`, `main_page.py` und `upload.py`; Mindestbreite des Log-Fensters auf schmalen Bildschirmen (`web_log.py` 1.29).

**Prüfung.** Firmware-Build-Test unter Linux: 17 von 17 Varianten übersetzt (ein ESP32-Fall erst im zweiten Lauf, im ersten brach der Download des ESP32-Pakets ab). Alle übrigen Testdateien ohne `test_firmware_dblclick_page` und `test_monitor_connect`: `test_esp32s3`, `test_hardware_type`, `test_log_drag` und `TwoWindowsTest` in `test_main_page` schlagen in je einem Fall fehl, auf 6.84 ohne die Änderungen ebenso. Im Browser: Programmstart ohne Fehler, Log-Fenster bei 1200 und 390 Pixel Breite, altes Log-Fenster schließt beim Lauf in einem zweiten Browserfenster, Frage nach dem gesicherten Stand kommt nach dem Neuladen wieder (Laden der Mappe nur nachgebildet). Jürgen hat 366 mit ESP32, Pico und Nano unter Windows hochgeladen. Nicht geprüft: 367 am Gerät.

**Neue Punkte für die Checkliste:**
- ESP32 und Pico am USB vollständig übertragen, mehrmals: Danach wird jedes Mal auch die Konfiguration übertragen.
- ESP32 oder Pico, Zeile mit mehr als 8 Eingängen und `ENABLE_STORE_STATUS`: Eingang 9 oder höher einschalten, neu starten. Der Zustand ist wieder da, die anderen Eingänge bleiben aus.
- Dasselbe mit einem Eingangskanal über 255.
- Nano mit gespeicherten Zuständen: wie bisher.
- Zwei Browserfenster: Während im ersten übertragen wird, meldet das zweite bei Setup übertragen „Es läuft noch ein Vorgang“.
- Fenster Kompilieren und Hochladen: verschieben, Größe an der Ecke ändern, nach dem Ende schließen; auch auf iPad oder Handy.
- Programm hart beenden, neu starten: Bis zur Wahl Wiederherstellen oder Verwerfen wird nicht verbunden. Nach Neuladen der Seite kommt die Frage wieder, Wiederherstellen lädt den gesicherten Stand.
- Start ohne angeschlossene LichtMaschine: Das Protokoll nennt den Grund, warum nicht verbunden wurde.

| Datei | Version | Änderung |
|---|---|---|
| `proggen/M08_ARDUINO.py` | 1.71 | `Pico_Upload_Completed` (366) |
| `proggen/M42_Dyn_Config.py` | 1.24 | Abfrage nach dem Flashen wiederholen (366) |
| `LEDs_AutoProg/LEDs_AutoProg.ino` | Status 1.00 | Speichern und Wiederherstellen auf ESP32 und Pico (367) |
| `LEDs_AutoProg/LEDs_AutoProg.h` | – | `inch_t Channel` (367) |
| `LEDs_AutoProg/MLLDynConfig.h` | 1.10 | Format 9 (367) |
| `headless/headless_dyn_config.py` | 1.17 | Format 9 (367) |
| `proggen/M06_Write_Header.py` | 1.36 | erzeugt `inch_t Channel` (367) |
| `_web/main/connection.py` | 1.04 | Grund im Protokoll (368) |
| `_web/web_shared_jobs.py` | 1.00 | neu (369) |
| `_web/main/main_page.py` | 1.07 | gemeinsamer Zähler (369) |
| `_web/main/upload.py` | 1.04 | gemeinsame Sperre (369) |
| `_web/web_log.py` | 1.29 | modal, Größe, zwei Browserfenster (369), schmale Bildschirme |
| `_web/main/startup.py` | 1.01 | Start wartet auf die Wahl (370) |
| `webmobaledlib.py` | 6.85 | `SharedState`, `VERSION`, `REQUIRED_FILES` |
| `test_dyn_config_neustart.py`, `test_status_speichern.py`, `test_start_wiederherstellen.py` | 1.00 | neu |
| `test_dyn_config.py`, `test_main_page.py` | 1.09, 1.07 | angepasst |

## 6.84 (2026-12-27): WLAN-Pico entfernt (Issue 332)

**Anlass.** Ohne das Paket `zeroconf` bot die Anschlussliste einen Anschluss „Fehler“ an. Harold, 2026-12-27: Der Weg wird nicht mehr benutzt, er gehörte zum Projekt WLAN-Pico mit Eckhart. Das Projekt ist beendet, der Code kann entfernt werden.

**Umsetzung.**
- **Gelöscht:** Suche über mDNS, Auswahl „Raspberry Pico-WLAN-mDNS“ in den Hardware Optionen, IP-Adresse suchen und eingeben, WLAN-Pico Konfig, Erzeugen und Hochladen der Konfiguration (`M06_Write_MLLConfig.py`, `M06b_Read_MLLConfig.py`, zusammen rund 3100 Zeilen), Knopf Patch im Haus- und im Parameterdialog, Einstellung IP Upload Timeout, 12 Texte.
- **Alte Dateien:** `M28.Replace_WLAN_Pico` läuft nach dem Laden eines Workbooks (auch beim Programmstart) und einer PGF-Datei. Blätter mit `WLAN=…` in den Build Optionen stehen danach auf dem normalen Pico, ein Anschluss `IP:…` wird zu `COM?`. Ein Hinweis nennt die Blätter. Er kommt beim nächsten Start noch einmal, wenn das Blatt nicht gespeichert wurde.
- **Bleibt:** ESP32 über WLAN (OTA, Port 2323) und `TcpPort`. In `web_serial.connectIP` steht noch der Zweig ohne ESP32-Passwort (Port 23). Er stammt vom WLAN-Pico, liegt aber in der zentralen Verbindung und wird von keinem Fenster mehr aufgerufen. Die Prüfungen auf `IP:` in der Verbindung schützen vor alten Einträgen. `M18a_Load_PicoConfig.py` bleibt, weil `test_firmware_build.py` es benutzt.
- In der Liste der Build Optionen bleibt Platz 8 leer, sonst verschieben sich die Werte der ESP32-S3.

**Prüfung.** Neuer Test `test_wlan_pico_entfernt.py` (Workbook und PGF mit `WLAN=Yes`, Anschlussliste ohne `zeroconf`, andere Boards unverändert). Alle Testdateien unter Linux ohne die Testseite `test_firmware_dblclick_page` und ohne Firmware-Build: nur `test_esp32s3` und `test_hardware_type` schlagen in je einem Fall fehl, wie vorher. `test_log_drag` (Zeitmessung) schlug im Lauf mit vier Tests gleichzeitig einmal fehl, einzeln nicht. Programmstart mit einer alten Datei: Der Hinweis erscheint im Browser. Nicht geprüft: Hardware, Windows.

**Neue Punkte für die Checkliste:**
- Pico am USB: Suchen, Verbinden, Setup übertragen wie bisher.
- ESP32 über WLAN: Verbinden und Übertragen (OTA) wie bisher.
- Hardware Optionen öffnen, alle Boards der Reihe nach wählen (auch ESP32-S3): Auswahl und Anzeige stimmen.
- Makros Haus und Straßenlaternen und ein Makro mit Parametern bearbeiten: Die Fenster haben keinen Knopf Patch, OK übernimmt die Werte.

| Datei | Version | Änderung |
|---|---|---|
| `proggen/M07_COM_Port.py` | 1.31 | mDNS-Suche und WLAN-Zweig in `EnumComPorts` gelöscht |
| `proggen/M07_COM_Port_New.py` | 1.45 | Meldung, Bild und Verbinden über IP gelöscht |
| `proggen/M08_ARDUINO.py` | 1.70 | Hochladen der Konfiguration zum WLAN-Pico gelöscht |
| `proggen/F00_mainbuttons.py` | 1.08 | Sonderweg des Knopfs Setup übertragen gelöscht |
| `proggen/M06_Write_Header.py` | 1.35 | Aufrufe von `M06_Write_MLLConfig` gelöscht |
| `proggen/M42_Dyn_Config.py` | 1.23 | `_is_ip` gelöscht |
| `proggen/M09_Select_Macro.py` | 1.06 | Parameter `CV_Adress`, `CV_used` gelöscht |
| `proggen/M02_Public.py` | 1.10 | `BOARD_PICO_WL` gelöscht |
| `proggen/M28_Diverse.py` | 1.06 | neu `Replace_WLAN_Pico` |
| `proggen/M18_Save_Load.py` | 1.16 | `Read_PGF` stellt alte Dateien um; Meldung „Unbekannter Zeilentyp“ brach mit einem Fehler ab |
| `ExcelAPI/XLA_Application.py` | 1.32 | `LoadWorkbook` stellt alte Dateien um |
| `_web/forms/options.py` | 1.106 | Auswahl und Knöpfe des WLAN-Picos gelöscht |
| `_web/forms/select_com_port.py` | 1.71 | WLAN-Fall gelöscht |
| `_web/forms/house.py` | 1.15 | Knopf Patch gelöscht |
| `_web/forms/macro_params.py` | 1.31 | Knopf Patch gelöscht |
| `_web/web_tabs.py` | 1.53 | Einstellung IP Upload Timeout |
| `headless/headless_app_controller.py` | 1.14 | `IPUploadTimeout`, `UseConfig` |
| `headless/headless_controller.py` | 1.03 | `IPUploadTimeout` |
| `headless/headless_proggen.py` | 1.15 | `IPUploadTimeout` |
| `mlpyproggen/Prog_Generator.py` | 1.16 | `IPUploadTimeout` |
| `mlpyproggen/DefaultConstants.py` | 1.02 | `IPUploadTimeout` |
| `test_wlan_pico_entfernt.py` | 1.00 | neu |
| `test_fenster_dateien.py` | 1.02 | Test zum WLAN-Pico gelöscht |
| `test_geraetetyp.py` | 1.06 | Test zum WLAN-Pico gelöscht |
| `webmobaledlib.py` | 6.84 | `VERSION`, `REQUIRED_FILES` |
| `proggen/M06_Write_MLLConfig.py`, `proggen/M06b_Read_MLLConfig.py`, `images/PICOWL_image.png` | – | gelöscht |
| `csv/Web_Languages.csv`, `MobaLedTest_macrodef.json`, `MobaLedTest_macroparamdef.json` | – | Texte und Einstellung |
| `wiki/webmobaledlib/pg_werkzeugleiste.txt`, `wz_programm_einstellungen.txt`, `seiten_update.txt` | 1.19, 1.32, 1.41 | WLAN-Pico und IP Upload Timeout entfallen |

## 6.83 (2026-12-27): Pull Requests 361 bis 363 (Jueff), Issues 321, 327, 331, 356, 360

**Anlass.** Durchsicht aller offenen Issues. Harold, 2026-12-27: die drei Pull Requests von Jueff und die fünf einfachen Issues umsetzen.

**Umsetzung.**
- **AnalogScanner (PR 361, Issues 322, 323):** Am Pico bekam der LDR hinter den Analogtastern keine Werte, weil nur der Callback mit Index 0 aufgerufen wurde. Ein unbekannter Pin schrieb außerhalb von `pCallback`. Am ESP32 wird die Pinliste unter der Sperre des Timers übernommen.
- **RandMux (PR 362, Issue 319):** `RF_NOT_SAME` prüfte die Kanäle 1..n statt `DstVar1 + Act` und konnte endlos laufen. Der aktive Ausgang wird jetzt vorher gesucht und beim Würfeln ausgelassen. `_CHECK_MODE_RF_NOT_SAME` ist außen geklammert. Bei nur zwei Kanälen gibt es nur einen wählbaren Ausgang, er bleibt an. Marken von `v6.82` auf `v6.83` geändert.
- **Ausgabe von PlatformIO (PR 363):** `PYTHONIOENCODING=utf-8`, Umlaute in Pfaden werden richtig angezeigt.
- **Fire (Issue 321):** Die Schleife begann bei `LED_cnt - 3`, ab 9 LEDs blieben die letzten beiden dunkel. Sie läuft jetzt von der letzten LED bis LED 2, liest nicht mehr vor dem Feld und schreibt bei weniger als 3 LEDs nicht mehr in fremden Speicher. Bestehende Feuer sehen dadurch etwas anders aus.
- **Schnittstellen (Issue 327):** Die Kabelerkennung von LNet benutzt den eingestellten Empfangspin statt fest Pin 4. Die Startmeldung von Selectrix zeigt beide Pins. `InMemoryStream::write(char)` ist gelöscht: Sie wurde nirgends benutzt und gab die Sperre nicht frei.
- **Übersetzungen (Issue 331):** 13 Texte in allen Sprachen ergänzt, „LED Kanal Auswahl“ gelöscht (nicht mehr benutzt), „Unbekannte Ports anzeigen“ ohne Schreibfehler und übersetzt. „LichtMaschine Classic“ usw. heißen in allen Sprachen gleich. Vorschläge von Jueff, von Muttersprachlern prüfen lassen. Ältere Einträge mit „Light machine“ sind nicht angeglichen.
- **Temp-Ordner (Issue 356):** Anlagenansicht, Logdateien und Drag and Drop benutzen `headless_tempdir`, alte Ordner `mll_view_`, `mll_log_`, `mll_drop_` werden aufgeräumt. Sechs Tests umgestellt; `test_nano_speicher` und `test_erkennung_plattform` löschen ihren Ordner schon selbst.
- **Bootloader-Dateien (Issue 360):** Die vier Dateien `*.with_bootloader.hex` sind gelöscht. Der Updater entfernt sie beim nächsten Release auch aus vorhandenen Installationen.

**Prüfung.** Alle Testdateien unter Linux ohne die Testseite `test_firmware_dblclick_page`: nur `test_esp32s3` und `test_hardware_type` schlagen in je einem Fall fehl, mit 6.82 genauso. Der neue Fire-Test schlägt mit dem alten Code fehl. Firmware-Build-Test (Harold, 2026-12-27): 17 von 17 Varianten bestanden (Nano, Pico, ESP32, ESP32-S3, 10 min, nur Übersetzen). Nicht geprüft: Hardware, Windows.

**Neue Punkte für die Checkliste:**
- Setup einmal vollständig neu übertragen (Nano, ESP32, Pico), sonst wirken die Korrekturen der Firmware nicht.
- RandMux mit `RF_NOT_SAME`, mindestens 3 Zielkanäle, zusätzlich Kanäle 1 bis 4 einschalten: Die LichtMaschine läuft weiter, der Ausgang wechselt bei jedem Schritt.
- Pico mit Analogtastern und LDR: Tag/Nacht-Erkennung und Taster reagieren. Pico nur mit LDR. ESP32 mit Analogtastern und LDR, mehrmals neu starten.
- Fire mit 3, 8, 9 und 30 LEDs: Alle LEDs leuchten zeitweise, das Bild gefällt noch.
- ESP32 mit LNet an einem anderen Empfangspin als 4: Kabel abziehen und anstecken, die Meldung stimmt. ESP32 mit Selectrix: Die Startmeldung nennt beide Pins.
- Windows mit Umlaut im Benutzernamen: Im Fenster „Kompilieren und Hochladen“ steht der Pfad richtig.
- Sprache umstellen: Die Geräteauswahl zeigt „Unbekannte Ports anzeigen“ übersetzt.
- Anlagenansicht speichern, die letzten 3 Logdateien herunterladen, eine Datei auf die Tabelle ziehen: funktioniert wie bisher.

| Datei | Version | Änderung |
|---|---|---|
| `libraries/MobaLedLib/src/AnalogScannerESP32.cpp`, `.h`, `AnalogScannerPico.cpp` | – | PR 361 |
| `libraries/MobaLedLib/src/RandFunc.cpp`, `MobaLedLib.h`, `LEDs_AutoConfig/include_dir/MobaLedLib.h` | Zeilen v6.83 | PR 362 |
| `libraries/MobaLedLib/src/MobaLedLib.cpp` | Zeilen v6.83 | Fire |
| `libraries/MobaLedLib/src/LNetInterface.cpp`, `.h`, `SXInterface.cpp` | Zeilen v6.83 | Empfangspin, Startmeldung |
| `libraries/MobaLedLib/src/InMemoryStream.cpp`, `.h` | – | `write(char)` gelöscht |
| `libraries/MobaLedLib/firmware/*.with_bootloader.hex` | – | gelöscht (4 Dateien) |
| `headless/headless_upload.py` | 1.02 | 1.01 UTF-8 (PR 363), 1.02 Schreibfehler |
| `headless/headless_tempdir.py` | 1.01 | räumt weitere alte Ordner auf |
| `_web/main/graphics.py` | 1.03 | Temp-Ordner |
| `_web/main/update.py` | 1.02 | Temp-Ordner |
| `_web/forms/select_com_port.py` | 1.70 | „Unbekannte Ports anzeigen“ |
| `proggen/M08_ARDUINO.py` | 1.69 | Schreibfehler |
| `csv/Web_Languages.csv` | – | Übersetzungen |
| `webmobaledlib.py` | 6.83 | VERSION, REQUIRED_FILES, Temp-Ordner bei Drag and Drop |
| Tests | – | neu: `test_randmux_not_same.py`, `test_pio_ausgabe.py`, `test_fire_leds.py`, `test_web_languages.py`; sechs angepasst |

## 6.82 (2026-12-26): Wiki-Seite mit Änderungen für Anwender

**Anlass.** Harold, 2026-12-26: Das Wiki soll eine Seite mit Änderungshinweisen für Endanwender bekommen, beginnend mit V4.0.0 und den Änderungen in V4.0.1.

**Umsetzung.** Neue Seite `aenderungen` („Was ist neu?“), neueste Version oben, nur freigegebene Versionen (keine Test-Releases). Grundlage sind die Forumsbeiträge zur Freigabe von V4.0.0 und V4.0.1 und `HOC_Anwender.md`. Bei jedem freigegebenen Release oben einen Abschnitt und eine Tabellenzeile ergänzen. Kein geänderter Programmcode.

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.82 | VERSION |
| `../wiki/webmobaledlib/aenderungen.txt` | 1.00 | neu |
| `../wiki/webmobaledlib/einfuehrung.txt` | 1.16 | Verweis auf die neue Seite; der Multiplexer steht nicht mehr unter „Was gibt es noch nicht?“ |
| `../wiki/webmobaledlib/aktualisieren.txt` | 1.07 | Verweis auf die neue Seite |
| `../wiki/webmobaledlib/patterngenerator.txt` | 1.09 | neu geschrieben: beschrieb noch den alten Editor (bis 6.27) und den Reiter Timeline Editor2 |
| `../wiki/webmobaledlib/programmgenerator.txt` | 1.15 | Reiter Timeline Editor2 entfällt |
| `../wiki/webmobaledlib/seiten_update.txt` | 1.40 | neue Seite und geänderte Seitenstände |

## 6.81 (2026-12-26): Uno unter Windows: COM4 blockiert

**Anlass.** Harold, 2026-12-26, Test von 6.80: Uno an COM4 ist verbunden, die Testtasten gehen, beim Hochladen und Suchen kommt „COM4 blockiert“, obwohl kein anderes Programm läuft.

**Ursache.** Das Studio hielt COM4 selbst offen. Im Protokoll steht bei jedem Trennen vom Uno „Schließen: ein Thread hängt noch im Treiber (Lesen), der Anschluss wird erst danach geschlossen“, die Meldung über das spätere Schließen kommt nie. Der Empfangsthread wartet in `read()`, und Windows beendet dieses Lesen beim Uno (Kennung 2341:0043) weder nach dem Zeitlimit von 2 s noch durch `cancel_read`. Bis 6.78 schloss das Studio nach 3 s trotzdem (Absturzgefahr, Issue 333), seit 6.79 (Pull Request 338) wartet es auf das Ende des Lesens. Warum der Treiber das Lesen nicht beendet, ist nicht geklärt.

**Umsetzung.** Unter Windows liest der Empfangsthread nur noch Bytes, die schon im Empfangspuffer liegen (`_read_byte`, Blick alle 10 ms). Er wartet nie im Treiber und endet beim Trennen sofort. Der Schutz aus Issue 333 bleibt. Linux, macOS und WLAN sind unverändert.

**Prüfung.** Alle Testdateien unter Linux; neue Tests mit einem nachgebildeten Anschluss, dessen `read()` nie endet: mit 6.80 bleibt er belegt, mit 6.81 wird er frei. Nicht geprüft: Uno und andere LichtMaschinen unter Windows.

**Neue Punkte für die Checkliste:** Windows mit Uno: verbinden, Setup übertragen, danach wieder verbunden; Geräteauswahl bei offener Verbindung; dasselbe mit Nano, ESP32 und Pico; USB-Kabel abziehen und anstecken; Rückmeldungen im Seriellen Monitor.

| Datei | Version | Änderung |
|---|---|---|
| `_web/web_serial.py` | 1.54 | Empfang unter Windows ohne wartendes Lesen |
| `webmobaledlib.py` | 6.81 | VERSION und REQUIRED_FILES |
| Tests | – | erweitert: `test_serial_sperre.py` 1.01 |

**Zweites Test-Release V4.1.0 (Stand 6.81, enthält 6.78 bis 6.81)** (2026-12-26): `Release_Stand_6.81.zip` mit `tools/release_bauen.py`, Vorpaket Test-Release 6.77, `--offiziell 6.61`. Checkliste 4.99 (Punkte 677 bis 691), Anleitung 6.81, Release-Texte, Wiki pg_arduino 1.31, wz_monitor 1.11, seiten_update 1.39. Kein neuer Programmcode. Harold hat 6.81 mit dem Uno unter Windows geprüft (Hochladen und Suchen).

Geprüft für das Test-Release (Cloud-Container, Linux): Von 150 Testdateien schlägt nur `test_zugziel_toolbar.py` fehl (wie bei 6.61 und 6.77). `test_log_drag.py` schlug einmal unter Last fehl, einzeln wiederholt besteht er. `test_firmware_build.py`: 17 von 17 Varianten übersetzt. Update mit dem Update-Code der alten Version: von 6.61 167 Dateien gelöscht, 83 neu; von 6.77 keine gelöscht, 12 neu; danach ist die Prüfung der Installation beide Male in Ordnung, das von 6.77 aktualisierte Programm startet im Browser. `release_tools.py check --previous` gegen 6.77 ist in Ordnung. Offen: Nano, ESP32, ESP32-S3, Pico und Sicherungsverteiler PRO mit der neuen Firmware, Installationsskripte unter Windows, Linux und Mac.

## 6.80 (2026-12-26): Pull Request 355 (Jueff): eine gemeinsame Anschlussliste (Issue 328)

**Anlass.** Letzter Teil der von Harold am 2026-12-26 freigegebenen Pull Requests. Die Liste der seriellen Anschlüsse wurde an vielen Stellen einzeln gelesen, der Filter für leere Linux-Schnittstellen stand in mehreren Kopien, der Gerätetyp wurde an vier Stellen umgerechnet.

**Umsetzung.** Neues Modul `headless/headless_ports.py` mit `list_ports`, `find_port`, `is_present`, `other_device` und `classify`. Die bisherigen Funktionen (`Classify_Port`, `port_type`, `_classify_group`, `_port_present`) bleiben als Hüllen. Die Regeln (`detectionRules`) sind unverändert. Nur `pi_check.py` liest die Anschlüsse weiter selbst.

**Geändertes Verhalten.**
- Leere `/dev/ttyS…` fehlen unter Linux jetzt in jeder Auswahl.
- Ob vor dem Hochladen auf einen Nano ein ESP32 am Anschluss steckt, entscheiden die Regeln der Geräteerkennung und nicht mehr der Text „Silicon Labs CP210x“.
- Ist die Anschlussliste nicht lesbar, zeigt der Reiter LichtMaschine den gespeicherten Anschluss als offline an.

**Beim Übernehmen geändert.** Die Abfrage des Chips aus PR 345 (`Query_ESP32_Chip`, `Adapt_ESP32_Chip_To_Port`) benutzt jetzt auch die gemeinsame Liste. Doppelte Dateiversionen neu nummeriert.

**Prüfung.** Alle Testdateien unter Linux, Ergebnis wie bei 6.79. Das Programm startet im Browser ohne Fehler. Nicht geprüft: Hardware, Windows.

**Neue Punkte für die Checkliste:** Nano, ESP32 und Pico erscheinen in Geräteauswahl, Seriellem Monitor und Liste der USB Geräte mit demselben Typ; Verbinden, Trennen und Hochladen mit jeder LichtMaschine; automatisch neu verbinden nach Abziehen des USB-Kabels; unter Linux kein `/dev/ttyS…` ohne Gerät in der Auswahl.

| Datei | Version | Änderung |
|---|---|---|
| `headless/headless_ports.py` | 1.00 | neu: gemeinsame Anschlussliste und Einordnung |
| `headless/headless_usb_detect.py` | 1.10 | `chip_for_device` über `headless_ports` |
| `headless/headless_dyn_config.py` | 1.16 | Anschlussliste über `headless_ports` |
| `headless/headless_pico.py` | 1.08 | Anschlussliste über `headless_ports` |
| `headless/headless_zugziel.py` | 1.02 | Anschlussliste über `headless_ports` |
| `proggen/M07_COM_Port.py` | 1.30 | alle Anschlusslisten, `Classify_Port` als Hülle |
| `proggen/M07_COM_Port_New.py` | 1.44 | `Query_ESP32_Chip` über `headless_ports` |
| `proggen/M08_ARDUINO.py` | 1.68 | Anschlusslisten, Typ des Geräts statt Text |
| `_web/web_serial.py` | 1.53 | Anschlusslisten, `port_type` als Hülle |
| `_web/web_usb_list.py` | 1.04 | Liste und Filter |
| `_web/main/connection.py` | 1.03 | `is_present`, `list_ports` |
| `_web/forms/options.py` | 1.105 | Anzeige „offline“ |
| `_web/forms/select_com_port.py` | 1.69 | Liste, Gruppe und Chip |
| `webmobaledlib.py` | 6.80 | VERSION und REQUIRED_FILES |
| `../tools/aenderungs_zips.py` | 1.02 | kumulatives ZIP setzt auf Stand 6.77 auf (Harold, 2026-12-26) |
| Tests | – | neu: `test_headless_ports.py`; angepasst: `test_mini_bootloader.py`, `test_hardware_dialog.py`, `test_geraetetyp.py`, `test_build_upload_failure.py` |

## 6.79 (2026-12-26): Pull Requests 338 bis 340, 346, 347, 351 bis 353 (Jueff): Abstürze und Störungen beim Hochladen

**Anlass.** Zweiter Teil der von Harold am 2026-12-26 freigegebenen Pull Requests, nur PC-Programm.

**Inhalt.**
- **346** (Issue 333, Teil A) Windows: Die Diagnose nach 25 s brachte Python zum Absturz (`faulthandler.dump_traceback_later` liest die Aufrufe ohne GIL). Jetzt `web_logging.start_hang_dump` mit `threading.Timer`.
- **338** (Issue 333, Teil B) Ein Anschluss wird nie geschlossen, solange ein Thread liest oder schreibt (`close_when_idle`, `release_for_detect`, `close_for_exit`).
- **351** Bootloader-Abfrage meldete fälschlich „Verbindung verloren“. Dieselbe Stelle ist durch 338 gelöst, deshalb ist nur der Test übernommen.
- **352** Ein zweiter Aufruf von „Setup übertragen“ wird ganz abgewiesen; kein Verbinden, solange noch ein Vorgang läuft.
- **353** Das Blinken der Geräteauswahl öffnet nach dem Schließen keinen leeren Anschluss mehr.
- **340** `Parse_Kv`: ein Feld ohne Wert verschluckt das nächste nicht.
- **339** Der USB-Treiber des Pico wird nur noch für einen Pico geprüft.
- **347** Geräteauswahl: Spalte Typ zeigt „LichtMaschine“ statt der Hardware.

**Beim Übernehmen geändert.** `release_for_detect` setzt zusätzlich die Anzeige auf „Nicht Verbunden“ (wie in 351), sonst bliebe nach der Erkennung die alte Anzeige stehen. Doppelte Dateiversionen neu nummeriert.

**Prüfung.** Alle Testdateien unter Linux; `test_esp32s3` und `test_hardware_type` schlagen im Container je in einem Fall fehl, weil dort englische Texte erscheinen (mit 6.77 genauso). Nicht geprüft: Hardware, Windows.

**Neue Punkte für die Checkliste:** Hochladen bei offener Verbindung mit Nano, ESP32 und Pico (keine Meldung „Verbindung verloren“, danach wieder verbunden); Beenden bei offener Verbindung und sofort neu starten; USB-Kabel abziehen und anstecken; Gerät ohne Antwort; Vorgang über 25 Sekunden; Doppelklick auf „Setup übertragen“; Geräteauswahl während des Blinkens schließen; Treiberprüfung nur beim Pico; Spalte Typ in der Geräteauswahl.

| Datei | Version | Änderung |
|---|---|---|
| `_web/web_serial.py` | 1.52 | Schließen erst, wenn kein Thread mehr liest oder schreibt |
| `headless/headless_shutdown.py` | 1.01 | Beenden über `close_for_exit` |
| `proggen/M07_COM_Port.py` | 1.29 | Erkennung über `release_for_detect` |
| `proggen/M07_COM_Port_New.py` | 1.43 | 1.42 Blinken, 1.43 `Parse_Kv` |
| `proggen/M08_ARDUINO.py` | 1.67 | Treiberprüfung nur für den Pico |
| `_web/web_logging.py` | 1.09 | `start_hang_dump`, `stop_hang_dump` |
| `_web/main/commands.py` | 1.02 | neue Hänger-Diagnose |
| `_web/main/upload.py` | 1.03 | 1.02 Hänger-Diagnose, 1.03 zweiter Aufruf abgewiesen |
| `_web/main/connection.py` | 1.02 | `_wait_until_idle` |
| `_web/forms/select_com_port.py` | 1.68 | Spalte Typ |
| `csv/Web_Languages.csv` | – | 1 neuer Text |
| `webmobaledlib.py` | 6.79 | VERSION und REQUIRED_FILES |
| Tests | – | neu: `test_serial_sperre.py`, `test_hang_dump.py`, `test_bootloader_abfrage_trennt.py`, `test_blinken_nach_dialogende.py`; angepasst: `test_serial_transport.py`, `test_sheet_connection.py`, `test_pico_driver.py`, `test_pico_device_dialog.py`, `test_hardware_type.py` |

## 6.78 (2026-12-26): Pull Requests 341 bis 345, 348 bis 350, 354 (Jueff): Firmware

**Anlass.** Harold, 2026-12-26: Alle offenen Pull Requests von Jueff (338 bis 355) werden in V4.1.0 übernommen, außer 109 und 125. Diese Version enthält alle mit geänderter Firmware, damit die Anwender nur einmal neu übertragen.

**Inhalt.**
- **344** Nano und Sicherungsverteiler PRO melden ihren Bootloader selbst (`AM328(DE)`, `AM328(DA:O)`, `AM328(DA:N)`), die Abfrage über den Reset entfällt. Ohne eindeutige Kennung und nach einem gescheiterten Hochladen bleibt es beim bisherigen Weg.
- **343** Nano: rund 1 kByte weniger Flash (MobaLedLib-Objekt in festem Speicher, Heartbeat-LED und Pin A1 direkt geschaltet).
- **345** ESP32 oder ESP32-S3 aus der Antwort auf `~MLLINFO` statt über `esptool` und Reset. Die Firmware meldet `platform=PRO hw=ESP32|ESP32S3` und `platform=PICO hw=RP2040`. Ältere Studio-Versionen kennen `platform=PRO` nicht.
- **349** Serieller Monitor: „Reset auslösen“ auch beim Pico (`~MLLRESET`, bei älterer Firmware über den Bootmodus mit einer `reset.uf2` im RAM).
- **348** (Issue 320) XPattern mit Enable: `rp` wird vor der Auswertung von Enable weitergestellt.
- **350** (Issue 325) Schnelle Konfiguration: `rename()` ersetzt `/mllcfg.bin` in einem Schritt.
- **354** (Issue 336) ESP32 und Pico: Startwert des Zufallsgenerators aus dem Hardware-Zufall.
- **341, 342** Sicherungsverteiler PRO: LEDs nach dem Identifizieren neu setzen; rund 4,5 kByte weniger Flash.

**Beim Übernehmen geändert.** Doppelt vergebene Dateiversionen neu nummeriert (Kopf, History und Zeilenmarken), Kopfzeilen zusammengeführt. Kein geänderter Ablauf gegenüber den Pull Requests.

**Prüfung.** Firmware-Build-Test im Container: 17 von 17 Varianten bestanden (Nano, Pico, ESP32, ESP32-S3). Sicherungsverteiler PRO mit allen Optionen übersetzt: 25930 von 30720 Byte Flash, 724 von 2048 Byte RAM. Nicht geprüft: Hardware, vor allem Nano mit neuem Bootloader (`DA:N`), DCC am Nano (Pin A1), Sicherungsverteiler PRO.

**Neue Punkte für die Checkliste:** Nano mit altem und neuem Bootloader: Zusatz sofort in der Geräteauswahl, auch nach Aus- und Einstecken; Excel mit neuer Nano-Firmware (Farbtest, Servo Test); DCC am Nano; ESP32 und ESP32-S3 erkennen, auch leeres Board; Pico mit neuer und alter Firmware zurücksetzen, zwei Pico; XPattern mit Enable; schnelles Update zweimal nacheinander; Zufallseffekte nach dem Einschalten, auch ohne WLAN; Sicherungsverteiler PRO: Anzeige, Kalibrieren, Identifizieren.

| Datei | Version | Änderung |
|---|---|---|
| `LEDs_AutoProg/LEDs_AutoProg.ino` | Speicher 1.01, Fuse 1.00 | weniger Flash am Nano; Bootloader in der Startmeldung |
| `LEDs_AutoProg/MLLAdminCommunication.h` | 1.06 | 1.05 Chip in `hw=`, 1.06 `~MLLRESET` |
| `LEDs_AutoProg/MLLDynConfig.h` | 1.09 | kein Löschen vor dem Umbenennen |
| `libraries/MobaLedLib/src/AnalogPattern.cpp` | Zeile v6.78 | XPattern mit Enable |
| `libraries/MobaLedLib/src/MobaLedLib.cpp` | Zeilen v6.78 | Startwert Zufall |
| `sicherungsverteiler/firmware/src/SV_Boot.h` | 2.02 | LED-Ausgabe direkt über den Treiber |
| `sicherungsverteiler/firmware/src/SV_Identity.h` | 1.03 | 1.02 Bootloader in `hw=`, 1.03 LED-Ausgabe |
| `sicherungsverteiler/firmware/src/main.cpp`, `TftMll.*`, `TftMllBar.*` | Zeilen v6.78 | weniger Flash, LEDs nach dem Identifizieren |
| `proggen/M07_COM_Port_New.py` | 1.41 | 1.40 Kennung des Nano, 1.41 Chip des ESP32 |
| `proggen/M07_COM_Port.py` | 1.28 | Bootloader zuerst aus der Startmeldung |
| `proggen/M08_ARDUINO.py` | 1.66 | 1.65 Kennung nach Fehlschlag nicht mehr verwenden, 1.66 Chip vor dem Hochladen erfragen |
| `proggen/M06_Write_Header.py` | 1.34 | Aufruf mit `AskFirmware` |
| `_web/web_serial.py` | 1.51 | 1.50 Chip-Prüfung über die Firmware, 1.51 Reset des Pico |
| `_web/web_serial_page.py` | 1.10 | Knopf auch beim Pico |
| `headless/headless_pico_reset.py` | 1.00 | neu: `reset.uf2` |
| `_web/forms/select_com_port.py` | 1.67 | Zusatz alt/neu/full sofort |
| `_web/web_sicherungsverteiler.py` | 1.02 | „full“ kleingeschrieben |
| `csv/Web_Languages.csv` | – | 3 neue Texte, 1 entfernt, 1 geändert |
| `webmobaledlib.py` | 6.78 | VERSION und REQUIRED_FILES |
| Tests | – | neu: `test_startmeldung_fuse.py`, `test_esp32_chip_firmware.py`, `test_xpattern_enable.py`, `test_zufallsstart.py`, `test_dyn_config_stromausfall.py`; angepasst: `test_chip_lock.py`, `test_esp32s3.py`, `test_hardware_type.py`, `test_minimal_header.py`, `test_monitor_reset.py` |

## 6.77 (2026-12-25): Farbkreis im Farb Test staut sich nicht mehr

**Anlass.** Harold, 2026-12-25, erster Test nach 6.76: Der Farb Test wird nach etwa zwei Minuten langsam und reagiert dann nicht mehr. Später mit 6.76 nicht mehr nachstellbar; das Protokoll von 6.76 zeigt keine Blockaden der Ereignisschleife und gleich bleibende Sendezeiten.

**Ursache (im Container nachgestellt).** Das Farbrad war als `data:`-Adresse eingebettet. NiceGUI sendet bei jeder Änderung alle Eigenschaften eines Elements, also rund 60 kB je Mausbewegung, und die Mausbewegungen waren nicht begrenzt. Ein langsamer Browser kommt nicht nach und arbeitet die Meldungen erst später ab. Besteht seit Einführung der Seite.

**Umsetzung.** Das Farbrad kommt über die Adresse `/mll-farbrad/…png` (`wheel_url`) und wird vom Browser zwischengespeichert. Der Browser meldet nur Klicks und Bewegungen mit gedrückter linker Taste, höchstens alle 60 ms, die letzte Position immer (`wheel_image`, auch für den Mini-Farbtest). Das Farbrad wird nicht mehr beim Aufbau der Seite berechnet.

**Prüfung.** Dauertest im Browser mit allen Reitern, 5-fach gebremster Browser, je Runde 4 s Ziehen: Nachlauf 3,5 bis 8,2 s mit 6.76, höchstens 0,17 s mit 6.77; übertragen 38 MB gegen 0,5 MB je Runde (ungebremst). Mini-Farbtest: Klick im Farbrad und OK. Nicht geprüft: Hardware, iPad.

| Datei | Version | Änderung |
|---|---|---|
| `_web/web_colorcheck.py` | 1.17 | Farbrad über eigene Adresse, Mausbewegungen gedrosselt |
| `webmobaledlib.py` | 6.77 | VERSION und REQUIRED_FILES |
| `test_farbrad.py` | 1.00 | neu: Adresse des Farbrads, Drosselung |

**Test-Release V4.1.0 (Stand 6.77, enthält 6.62 bis 6.77)** (2026-12-26): `Release_Stand_6.77.zip` mit `tools/release_bauen.py`, Vorpaket Release 6.61 (V4.0.1). Checkliste 4.98 (Punkte 665 bis 676), Anleitung 6.77, Release-Texte, Wiki seiten_update 1.38. Kein neuer Programmcode. Python 3.10 wird weiter unterstützt (Harold, 2026-12-26), die Mindestversion 3.11 kommt erst nach V4.1.0.

Geprüft für das Test-Release (Cloud-Container, Linux): Von 141 Testdateien schlägt `test_zugziel_toolbar.py` fehl (Fehler beim Aufräumen des Tests, mit 6.61 genauso); `test_firmware_dblclick_page.py` ist eine Seite zum Ansehen, kein Test. Update von 6.61 auf 6.77 mit dem Update-Code von 6.61: 167 Dateien gelöscht, Prüfung der Installation in Ordnung, das Programm startet. Firmware-Quellen (`.h`, `.ino`, `.cpp`) unverändert seit 6.61. Harold hat Windows mit LichtMaschine und den Raspberry Pi (ESP32 über USB und WLAN, Pico Zero) geprüft. Offen: `test_firmware_build.py` (läuft auf Harolds PC), Installationsskripte unter Windows, Linux und Mac.

`release_tools.py check --previous` meldet gegenüber 6.61 den Fehler „167 Dateien des vorherigen Releases fehlen (mehr als 5 Prozent)“. Das ist erwartet und nicht geändert, damit der geprüfte Stand 6.77 bleibt: `webmobaledlib_vorheriges.zip` bei diesem Release nicht neben `zip_erstellen.bat` legen.

## 6.76 (2026-12-25): Farb Test und Reiterwechsel mit verbundener LichtMaschine beschleunigt

**Anlass.** Harold, 2026-12-25: Der Wechsel zum Farb Test und das Verschieben der Farbe im Farbkreis sind sehr langsam; ohne verbundene LichtMaschine ist es schneller, in 6.74 ist es genauso.

**Ursache.** Kein Fehler der Aufteilung, er besteht seit 6.32 (auch in V4.0.1). Vor jedem Senden liest `serial_transport` die Sendeparameter der Plattform (`TxRepeat`, `TxQueueMax` usw.). Elf davon fehlen im Blatt `Platform_Parameters`. `M30.Get_Platform_String` merkte sich nur gefundene Werte, die fehlenden wurden bei jedem Senden neu im ganzen Blatt gesucht, bei Farben zweimal. In Harolds Protokoll dauerte das 0,65 s je Farbe und blockierte die Ereignisschleife.

**Umsetzung.** `Get_Platform_String` merkt sich auch fehlende und leere Parameter (Schlüssel mit `?` in `PlatformParams`, wird von `Clear_Platform_Parameter_Cache` mit geleert). Es gelten wie bisher die Werte aus `PLATFORM_FALLBACK`. Aufrufe ohne `Silent` suchen weiter und zeigen die Fehlermeldung.

**Prüfung.** Im Container je Farbe 110 ms (6.61 und 6.74) auf unter 1 ms, im Browser mit nachgebildeter Verbindung zweiter Wechsel zum Farb Test 0,3 s auf 0,12 s, zurück 0,34 s auf 0,07 s. Nicht geprüft: Hardware.

**Offen.** Harold meldet 6.69 als schnell. Der Sendeweg ist in 6.69 und 6.74 gleich, im Container sind Ruhelast und Farbtest beider Versionen gleich. In Harolds Protokoll wechselt dieselbe Suche in einem Lauf (6.75) zwischen etwa 0,13 s und 0,65 s je Farbe, Grund unbekannt.

| Datei | Version | Änderung |
|---|---|---|
| `proggen/M30_Tools.py` | 1.05 | `Get_Platform_String` merkt sich fehlende Parameter |
| `webmobaledlib.py` | 6.76 | VERSION und REQUIRED_FILES |
| `test_pinbereiche.py` | 1.01 | fehlender Parameter wird nur einmal gesucht |

## 6.75 (2026-12-25): Reiter, Einstellungen, Menü und Startablauf aus build_page() herausgelöst (Issue 234, Paket 7)

**Anlass.** Letztes der sieben Pakete, von Harold am 2026-12-25 freigegeben. Damit ist die Aufteilung von `build_page()` abgeschlossen.

**Umsetzung.**
- Vier neue Klassen in `_web/main/`, Aufbau wie in 6.68. 38 Funktionen sind verschoben, `area_snapshot` nach `Saving`, `update_lib_version` nach `Update`.
- `TabPages.build()` legt die Karten der Reiter an, `Menu.build()` die Menüleiste, `Settings.build()` die Einstellungsseiten, `Startup.build()` die Zeitgeber für den Start.
- `open_settings` ist gelöscht: Es wurde seit 4.56 (Einstellungen als Fenster) nirgends mehr aufgerufen.
- In `build_page()` bleiben Kopfzeile, Reiterleiste, Suchfeld, Tabelle und das Verbinden der Bereiche (378 Zeilen, vor Paket 1: 6.179). `webmobaledlib.py` hat noch 1.644 statt 2.407 Zeilen.

**Prüfung.** Alle 38 Funktionen haben bis auf `self` und `self.page` denselben Syntaxbaum wie in 6.74. Vergleich mit 6.74 im Browser, Anzeige und Meldungen gleich: jeder Reiter (auch die mit Option), alle Menüs und fast alle Einträge (nicht „Workbook von Datei lesen“ und „Beenden“), Adressen wie `/Farbtest?vollbild=1`, Rückfrage beim Verlassen geänderter Einstellungen, Sprachwechsel, Tabelle färben, Arbeitsbereich duplizieren, Startseite, Wiederherstellen nach Absturz. Nicht geprüft: Hardware.

**Aufgefallen, nicht geändert.** Die Prüfung der Übersetzungen (`web_i18n.extract`) liest `_web/forms/` seit 6.65 nicht. Dort fehlt genau ein Text im Katalog: „Unbekante Ports anzeigen“ (`select_com_port.py`, mit Schreibfehler).

| Datei | Version | Änderung |
|---|---|---|
| `_web/main/tab_pages.py` | 1.00 | neu: Klasse `TabPages` (Karten der Reiter, Aufbau beim ersten Öffnen, Wechsel des Reiters, Reiter mit Option, Reiter aus der Adresse) |
| `_web/main/settings.py` | 1.00 | neu: Klasse `Settings` (Seiten und Fenster der Einstellungen, gespeicherte Einstellungen wirksam machen, Zeilenfarben anwenden) |
| `_web/main/menu.py` | 1.00 | neu: Klasse `Menu` (Menüleiste, Hilfe, Über, Firmware installieren, Wartung, Zugzielanzeiger ein- und ausblenden) |
| `_web/main/startup.py` | 1.00 | neu: Klasse `Startup` (Zwischenspeichern im Takt, Wiederherstellen, Meldungen vom Start, automatisch verbinden, Startseite) |
| `_web/main/main_page.py` | 1.06 | vier neue Bereiche; Einträge für Sprache, Darstellung und Version der MobaLedLib |
| `_web/main/saving.py` | 1.05 | `area_snapshot` aus `build_page()` |
| `_web/main/update.py` | 1.01 | `update_lib_version` aus `build_page()` |
| `_web/main/commands.py` | 1.01 | ruft `update_lib_version` im Bereich Update auf |
| `_web/web_i18n.py` | 1.14 | Prüfung der Übersetzungen liest auch `_web/main/` |
| `webmobaledlib.py` | 6.75 | benutzt die neuen Bereiche; VERSION und REQUIRED_FILES; nicht mehr benutzte Importe entfernt |
| `test_main_page.py` | 1.06 | neue Bereiche: Reiterwechsel, Rückfrage beim Verlassen der Einstellungen, Sprachwechsel, Startablauf, Startseite |
| `test_timeline_standard.py` | 1.04 | `build_patt` aus `TabPages`, nichts mehr aus dem Quelltext herausgeschnitten |
| `test_issue187_space.py` | 1.03 | Menü in `menu.py` |
| `test_monitor_connect.py` | 1.12 | Funktionen aus `web_logic.py` |
| `test_verbindungstyp_s3.py` | 1.02 | Funktionen aus `web_logic.py` |

## 6.74 (2026-12-25): Tabelle und Werkzeugleiste aus build_page() herausgelöst (Issue 234, Paket 6)

**Anlass.** Sechstes der sieben Pakete, von Harold am 2026-12-25 freigegeben. Paket 7 (Reiter, Einstellungen, Startablauf, Rest) ist noch nicht freigegeben.

**Umsetzung.**
- Fünf neue Klassen in `_web/main/`, Aufbau wie in 6.68. 47 Funktionen sind verschoben, drei davon nach `MainPage`.
- Die Tabelle ist auf drei Dateien verteilt (Anzeige, Spalten, Auswahl), damit keine zu groß wird.
- `Toolbar.build()` legt die Knöpfe an, `Commands.build()` merkt sich die Befehle, die `run_command` erkennt.
- `activate`, `show`, `run_command` und die Spaltenfunktionen werden direkt im Bereich aufgerufen und nicht mehr in `main_page` eingetragen.
- `webmobaledlib.py` hat noch 2.407 statt 3.517 Zeilen.

**Prüfung.** Alle 47 Funktionen haben bis auf `self` und `self.page` denselben Syntaxbaum wie in 6.73. Vergleich mit 6.73 im Browser, Anzeige und Meldungen gleich: Zeile einfügen, löschen, duplizieren und verschieben (auch mit Escape), je mit Rückgängig, aus- und einblenden, Dialog Wizard öffnen, Hardware Optionen, neue Tabelle und Tabelle löschen bis zur Rückfrage, geschützte Kopfzeilen, Klick und Doppelklick auf Symbol, Name und Aktiv, Zeilen mit der Maus markieren, Spaltenbreite ziehen, Blattwechsel, Tabelle neu berechnen und reparieren, Haken in Libraries, PGF speichern bis „Datei bereit“, Alle Spalten, Einfügen nach dem Scrollen, Suche, Programm Einstellungen übernehmen, dazu die Vergleiche aus Paket 4 und 5. Nicht geprüft: Windows, Raspberry Pi, iPad, Setup übertragen und simulieren.

| Datei | Version | Änderung |
|---|---|---|
| `_web/main/table.py` | 1.00 | neu: Klasse `Table` (Blatt anzeigen und wechseln, Schaltflächen des Blatts, Zelle markieren, Tabelle neu berechnen und reparieren, Anzeige nachziehen) |
| `_web/main/columns.py` | 1.00 | neu: Klasse `Columns` (Bedeutung der Spalten, letzte Spalte und Zeile, Start LedNr neu berechnen) |
| `_web/main/selection.py` | 1.00 | neu: Klasse `Selection` (Klicks, markierte Zeilen, Verschieben, Escape, Spaltenbreite, Haken in Libraries) |
| `_web/main/commands.py` | 1.00 | neu: Klasse `Commands` (`run_command` mit Rückgängig für Zeilenbefehle, Diagnose bei Hängern) |
| `_web/main/toolbar.py` | 1.00 | neu: Klasse `Toolbar` (Knöpfe anlegen, Größe der Symbole, Anfänger Modus, Knopf Alle Spalten) |
| `_web/main/main_page.py` | 1.05 | fünf neue Bereiche; `run_in_worker`, `offer_download` und `flush_downloads` stehen jetzt hier; 17 Einträge für Funktionen aus `build_page()` entfallen |
| `_web/main/connection.py` | 1.01 | ruft die neuen Bereiche direkt auf |
| `_web/main/dcc_buttons.py` | 1.01 | ruft die neuen Bereiche direkt auf |
| `_web/main/editing.py` | 1.01 | ruft die neuen Bereiche direkt auf |
| `_web/main/graphics.py` | 1.02 | ruft die neuen Bereiche direkt auf |
| `_web/main/printing.py` | 1.01 | ruft die neuen Bereiche direkt auf |
| `_web/main/quit.py` | 1.01 | ruft die neuen Bereiche direkt auf |
| `_web/main/saving.py` | 1.04 | ruft die neuen Bereiche direkt auf |
| `_web/main/search.py` | 1.01 | ruft die neuen Bereiche direkt auf |
| `_web/main/sheet_tabs.py` | 1.01 | ruft die neuen Bereiche direkt auf |
| `_web/main/upload.py` | 1.01 | ruft die neuen Bereiche direkt auf |
| `webmobaledlib.py` | 6.74 | benutzt die neuen Bereiche; VERSION und REQUIRED_FILES |
| `test_main_page.py` | 1.05 | neue Bereiche; Blattwechsel, Zeilenklick, Escape, Zeilenbefehle, geschützte Zeilen, Fehlermeldung, `run_in_worker` |
| `test_symbol_doppelklick.py` | 1.06 | `on_cell_clicked` aus `Selection`, nichts mehr aus dem Quelltext herausgeschnitten |
| `test_sheet_connection.py` | 1.05 | `_start_sheet_conn` aus `Table` |
| `test_macro_edit.py` | 1.06 | Ersatz für die Hauptseite angepasst |
| `test_issue187_space.py` | 1.02 | Werkzeugleiste in `toolbar.py` |
| `test_timeline_standard.py` | 1.03 | `offer_download` aus `MainPage` |

## 6.73 (2026-12-25): Bearbeiten und Testtasten aus build_page() herausgelöst (Issue 234, Paket 5)

**Anlass.** Fünftes der sieben Pakete, von Harold am 2026-12-25 freigegeben. Paket 6 und 7 sind noch nicht freigegeben.

**Umsetzung.**
- Zwei neue Klassen in `_web/main/`, Aufbau wie in 6.68. 62 Funktionen sind verschoben.
- `Editing.build()` legt das Kontextmenü an und meldet die Ereignisse der Tabelle an. `grid_wrap` wird deshalb schon vorher in `main_page` eingetragen.
- `validate_macro_text` ist damit einzeln testbar (Schritt 4 aus Issue 234).
- Die Datei der Testtasten heißt `dcc_buttons.py`, weil `test_…` im Projekt für Testdateien steht.
- Grafik und Speichern rufen den Bereich Bearbeiten direkt auf (`self.page.editing.…`).
- `webmobaledlib.py` hat noch 3.517 statt 4.624 Zeilen.

**Prüfung.** Alle 62 Funktionen haben bis auf `self` und `self.page` denselben Syntaxbaum wie in 6.72. Vergleich mit 6.72 im Browser, Anzeige und Meldungen gleich: Zelle bearbeiten, Rückgängig und Wiederholen, Kopieren, Ausschneiden, Einfügen (auch nur Text), Löschen, nach unten ausfüllen, Reihe fortsetzen, ganze Zeilen kopieren, einfügen, ersetzen und leeren, Aktiv über Menü und Leertaste, Farbe setzen, mitkopieren und entfernen, falschen Makrotext berichtigen oder verwerfen, Doppelklick auf Typ, Symbol und Name, Adresse mit Typauswahl, Testtaste ohne LichtMaschine, Mini-Farbtest öffnen. Nicht geprüft: Windows, Raspberry Pi, iPad, Testtasten und Mini-Farbtest mit LichtMaschine.

| Datei | Version | Änderung |
|---|---|---|
| `_web/main/editing.py` | 1.00 | neu: Klasse `Editing` (Eingabe in Zellen, Prüfung des Makrotexts, Rückgängig und Wiederholen, Kontextmenü, Kopieren, Einfügen, Ausfüllen, Löschen, Feldfarben, Mini-Farbtest, Aktiv, Doppelklick auf Typ, Name und Makro) |
| `_web/main/dcc_buttons.py` | 1.00 | neu: Klasse `DccButtons` (Testtasten drücken und loslassen) |
| `_web/main/main_page.py` | 1.04 | zwei neue Bereiche, dazu die Funktionen, die sie brauchen; fünf Einträge entfallen |
| `_web/main/graphics.py` | 1.01 | ruft den Bereich Bearbeiten direkt auf |
| `_web/main/saving.py` | 1.03 | Rückgängig und Wiederholen über den Bereich Bearbeiten |
| `webmobaledlib.py` | 6.73 | benutzt die neuen Bereiche; VERSION und REQUIRED_FILES |
| `test_main_page.py` | 1.04 | neue Bereiche; Reihe fortsetzen, Rückgängig und Wiederholen, Einfügen, Ausschneiden, ConstRGB, Testtasten |
| `test_macro_edit.py` | 1.05 | lädt `Editing` statt Funktionen aus dem Quelltext herauszuschneiden |
| `test_symbol_doppelklick.py` | 1.05 | `on_dblmacro` und `quick_edit_macro` aus `Editing` |
| `test_zugziel.py` | 1.01 | `on_dblmacro` aus `Editing` |

## 6.72 (2026-12-25): Tabelle nach „Blatt duplizieren“ nicht aktualisiert

**Anlass.** Harold beim Test von 6.71: „Blatt duplizieren“ endet mit `RuntimeError: The parent element this slot belongs to has been deleted`.

**Ursache.** „Duplizieren“ wartet auf das Fenster mit dem Namen, baut dann die Reiter neu auf und zeigt danach die Kopie an. Beim Neuaufbau wird das Kontextmenü gelöscht, in dem der Befehl läuft. Der nächste Aufruf von `ui.run_javascript` scheitert, die Anzeige bricht ab: Der Reiter der Kopie ist gewählt, die Tabelle zeigt noch das vorige Blatt. Sichtbar wird es, wenn das vorige Blatt andere Spalten hat (zum Beispiel Selectrix aktiv, DCC duplizieren), sonst fällt der Aufruf weg. Der Fehler steckt auch in 6.70 und in V4.0.1-6.61 und hängt nicht am Aufräumen und nicht an der NiceGUI-Version (nachgestellt mit 4.1.0).

**Umsetzung.** `web_sheet_tabs.beside_tabs`: Befehle des Kontextmenüs, die auf ein Fenster warten, laufen an der Stelle der Reiterleiste statt im Menü. Das gilt auch für die Reiter der Timeline.

**Hänger.** Das Protokoll endet mit „Die Ereignisschleife haengt seit 5 s“. Ursache war laut Harold ein Stopp im Wing-Debugger, kein Fehler im Programm.

**Prüfung.** Im Browser mit wechselnden Spalten: vorher in V4.0.1-6.61, 6.70 und 6.71 falsch, jetzt richtig. Der neue Test schlägt ohne die Korrektur fehl.

| Datei | Version | Änderung |
|---|---|---|
| `_web/web_sheet_tabs.py` | 1.09 | `beside_tabs` für die Befehle des Kontextmenüs |
| `webmobaledlib.py` | 6.72 | nur VERSION und REQUIRED_FILES |
| `test_sheet_tabs_hide.py` | 1.01 | Befehl läuft nach dem Neuaufbau der Reiter weiter |

## 6.71 (2026-12-25): Blattreiter und Grafik aus build_page() herausgelöst (Issue 234, Paket 4)

**Anlass.** Viertes der sieben Pakete, von Harold am 2026-12-25 freigegeben. Paket 3 (6.70) hat Harold an Hardware getestet. Paket 5 bis 7 sind noch nicht freigegeben.

**Umsetzung.**
- Zwei neue Klassen in `_web/main/`, Aufbau wie in 6.68. 55 Funktionen sind verschoben.
- Beide Klassen haben eine Funktion `build()`, die ihre Elemente an der bisherigen Stelle der Seite anlegt (Leiste der Reiter, Fläche der Grafik).
- `load_sheet_dict` und `activate` werden schon während des Aufbaus in `main_page` eingetragen, weil die Reiter sie dann brauchen.
- `collect_icons`, `graph_test_buttons` und `icon_large_url` bleiben in `webmobaledlib.py` (auch die Tabelle benutzt die Symbole) und werden in `main_page` eingetragen.
- `webmobaledlib.py` hat noch 4.623 statt 5.558 Zeilen.

**Prüfung.** Alle 55 Funktionen haben bis auf `self` und `self.page` denselben Syntaxbaum wie in 6.70. Vergleich mit 6.70 im Browser, Anzeige und Meldungen gleich: Reiter duplizieren, umbenennen, mit Menü und Alt + Maus verschieben, färben, verstecken, einblenden, Spaltenbreiten übertragen; Ansichten umschalten, Klick und Doppelklick in der Grafik, Alle Zeilen, Zeilen verschieben (einzeln und mehrere) und löschen, Makrobaum mit Filter, Makro anhängen und ablegen mit Abbrechen; Anlagenansicht mit Verschieben, Raster, Ausrichten, Größe, Rückgängig, Bild laden und entfernen, speichern und laden (gespeicherte Dateien gleich). Nicht geprüft: Windows, Raspberry Pi, iPad, Rückfrage nach ausgeschalteten Erweiterungen, Mini-Farbtest mit LichtMaschine.

| Datei | Version | Änderung |
|---|---|---|
| `_web/main/sheet_tabs.py` | 1.00 | neu: Klasse `SheetTabs` (Reiter der Blätter: umbenennen, duplizieren, Farbe, verschieben, verstecken, einblenden, Spaltenbreiten übertragen) |
| `_web/main/graphics.py` | 1.00 | neu: Klasse `Graphics` (Umschalter Tabelle, Grafik, Beides; Ketten, Makrobaum, Anlagenansicht, Rückfrage nach ausgeschalteten Erweiterungen) |
| `_web/main/main_page.py` | 1.03 | zwei neue Bereiche, dazu die Elemente und Funktionen, die sie brauchen |
| `webmobaledlib.py` | 6.71 | benutzt die neuen Bereiche; VERSION und REQUIRED_FILES |
| `test_main_page.py` | 1.03 | neue Bereiche, Reihenfolge beim Aufbau; Reiter verstecken und umbenennen, Ansicht umschalten, Rückgängig der Anlagenansicht |
| `test_symbol_doppelklick.py` | 1.04 | `graph_follow` kommt aus `main_page.graphics` |

## 6.70 (2026-12-25): Verbindung und Hochladen aus build_page() herausgelöst (Issue 234, Paket 3)

**Anlass.** Drittes der sieben Pakete, von Harold am 2026-12-25 freigegeben. Paket 4 bis 7 sind noch nicht freigegeben.

**Umsetzung.**
- Zwei neue Klassen in `_web/main/`, Aufbau wie in 6.68. 38 Funktionen sind verschoben.
- Die Knöpfe und Texte der Kopfzeile werden gleich nach dem Anlegen in `main_page` eingetragen, weil `refresh_status` schon beim Aufbau der Seite läuft.
- In `refresh_status` und `minimal_done` entfällt die Abfrage auf `NameError`: Der Zustand der minimalen Firmware (`minimal_state`) steht jetzt von Anfang an in `Upload`.
- Die Anmeldungen bei anderen Modulen (`wifi_target_provider`, `sheet_port_provider`, `minimal_firmware_handler` und weitere) bleiben in `build_page()`.
- `webmobaledlib.py` hat noch 5.558 statt 6.300 Zeilen.

**Prüfung.** 36 der 38 Funktionen haben bis auf `self` und `self.page` denselben Syntaxbaum wie in 6.69, die beiden anderen sind oben genannt. Vergleich mit 6.69 im Browser mit nachgebildeten Geräten (Nano, Pico, ESP32 an seriellen Pseudo-Anschlüssen), Meldungen und Ablauf gleich: automatisch verbinden, Knopf und Menü der Kopfzeile, Blattwechsel mit anderem Gerät, falschem Typ und ohne Anschluss, Verbinden nach gelungenem und fehlgeschlagenem Übertragen, Blattwechsel währenddessen, Fenster für ESP32 (WLAN, USB, fehlendes Passwort), minimale Firmware, Verbindung nach dem Wiederherstellen. Kompilieren und Hochladen waren dabei durch Ersatzfunktionen ersetzt. Nicht geprüft: echte Hardware, Windows, Raspberry Pi, „Setup simulieren“ im Browser.

**Test an Hardware.** Verbinden und Hochladen mit Nano, ESP32 (USB und WLAN) und Pico, Blattwechsel zwischen Blättern mit verschiedenen Geräten, minimale ESP32-Firmware, Setup simulieren.

| Datei | Version | Änderung |
|---|---|---|
| `_web/main/connection.py` | 1.00 | neu: Klasse `Connection` (Verbinden, Trennen, automatisch verbinden, Verbindung zum Blatt, Verbinden nach dem Hochladen, Kopfzeile) |
| `_web/main/upload.py` | 1.00 | neu: Klasse `Upload` (Setup übertragen, Setup simulieren, minimale ESP32-Firmware) |
| `_web/main/main_page.py` | 1.02 | zwei neue Bereiche, dazu `generator` (Seite des Programm Generators) und die Elemente der Kopfzeile |
| `_web/main/saving.py` | 1.02 | ruft Verbindung und Hochladen über die neuen Bereiche auf |
| `webmobaledlib.py` | 6.70 | benutzt die neuen Bereiche; VERSION und REQUIRED_FILES |
| `test_sheet_connection.py` | 1.04 | lädt `Connection` statt des Quelltexts; neu: Kopfzeile, Verbinden, Verbindung nach fehlgeschlagenem Übertragen |
| `test_main_page.py` | 1.02 | neue Bereiche, Reihenfolge beim Aufbau |
| `test_autoconnect_busy.py` | 1.01 | lädt die Funktion aus `web_logic.py` |

## 6.69 (2026-12-25): Update, Drucken und Suche aus build_page() herausgelöst (Issue 234, Paket 2)

**Anlass.** Zweites der sieben Pakete, von Harold am 2026-12-25 freigegeben. Paket 1 (6.68) hat Harold unter Windows getestet. Paket 3 bis 7 sind noch nicht freigegeben.

**Umsetzung.**
- Drei neue Klassen in `_web/main/`, Aufbau wie in 6.68. 14 Funktionen sind verschoben, nicht verbessert.
- `main_page.grid` wird gleich nach dem Anlegen der Tabelle eingetragen, nicht erst am Ende: Schon beim Aufbau der Seite werden die Treffer der Suche markiert, und ein Fehler dort stünde nur im Protokoll.
- `PRINT_JOBS` steht in `printing.py`. Die Seite `/mll-print` bleibt in `webmobaledlib.py`.
- `webmobaledlib.py` hat noch 6.300 statt 6.894 Zeilen.

**Prüfung.** Die verschobenen Funktionen haben bis auf `self` und `self.page` denselben Syntaxbaum wie in 6.68. Vergleich mit 6.68 im Browser, Ergebnis gleich: Suche (Weiter, Zurück, Wort, Alle, Blattwechsel, Esc), Druckfenster und Druckansicht, Logfile anzeigen und herunterladen, Update suchen, Testversion auswählen, Update aus einer ZIP-Datei mit Neustart (6.68 auf eine Probeversion). Nicht geprüft: Windows, Raspberry Pi (Neustart über systemd).

| Datei | Version | Änderung |
|---|---|---|
| `_web/main/update.py` | 1.00 | neu: Klasse `Update` (Update, Testversion, Neustart, Logfile anzeigen) |
| `_web/main/printing.py` | 1.00 | neu: Klasse `Printing` (Tabelle drucken) und `PRINT_JOBS` für die Seite `/mll-print` |
| `_web/main/search.py` | 1.00 | neu: Klasse `Search` (Suchfeld, Strg+F) |
| `_web/main/main_page.py` | 1.01 | drei neue Bereiche, dazu `here`, `log_info` und die Elemente der Suche |
| `_web/main/saving.py` | 1.01 | Neustart über `self.page.update.restart_program()` |
| `webmobaledlib.py` | 6.69 | benutzt die neuen Bereiche; VERSION und REQUIRED_FILES |
| `test_main_page.py` | 1.01 | alle Bereiche, Suche und Druckseite |

## 6.68 (2026-12-25): Speichern und Beenden aus build_page() herausgelöst (Issue 234, Paket 1)

**Anlass.** `build_page()` wird in sieben Paketen aufgeteilt. Paket 1 und 2 hat Harold am 2026-12-25 freigegeben, Paket 3 bis 7 noch nicht.

**Umsetzung.**
- Neuer Ordner `_web/main/`: je Bereich eine Klasse in einer eigenen Datei. `build_page()` legt bei jedem Seitenaufbau ein neues `MainPage` an, jedes Browserfenster hat also eigene Objekte.
- Ein Bereich erreicht Elemente und andere Bereiche erst beim Aufruf über `self.page`, zum Beispiel `self.page.saving.save_now()`. Was noch in `build_page()` steht, trägt `build_page()` am Ende des Aufbaus in `main_page` ein.
- 33 Funktionen sind verschoben, nicht verbessert. Die Marker `# vX.YY` sind mitgezogen und nennen die Version von `webmobaledlib.py`. Auskommentierte Zeilen mit „(entfallen)“ sind in den neuen Dateien nicht mehr enthalten.
- `webmobaledlib.py` hat noch 6.894 statt 7.523 Zeilen.
- Der Zustand der Zwischensicherung (`_AUTOSAVE`) gilt wie bisher für alle Browserfenster gemeinsam und steht jetzt in `saving.py`.

**Prüfung.** Die verschobenen Funktionen haben bis auf `self` und `self.page` denselben Syntaxbaum wie in 6.67. Vergleich mit 6.67 im Browser über fünf Programmstarts, Ergebnis gleich: Zelle ändern, Strg+S, inkrementell speichern, Absturz nach der Zwischensicherung und Wiederherstellen, Beenden ohne Speichern und Wiederherstellen, Beenden mit Speichern, Beenden ohne Änderung (keine Rückfrage). Ebenso PGF-Datei laden wie beim Ziehen auf die Tabelle, Sicherungsdatei öffnen, Einstellungen sichern, ZIP der Einstellungen prüfen. Nicht geprüft: Windows, Raspberry Pi (Herunterfahren, neu starten), Neustart nach „Übernehmen und neu starten“.

| Datei | Version | Änderung |
|---|---|---|
| `_web/main/__init__.py` | 1.00 | neu: Ordner der Bereiche, gibt `MainPage` weiter |
| `_web/main/main_page.py` | 1.00 | neu: `MainPage`, gemeinsames Objekt der Hauptseite je Browserfenster |
| `_web/main/saving.py` | 1.00 | neu: Klasse `Saving` (Strg+S, Zwischenspeichern, Wiederherstellen, inkrementelles Speichern, Sicherungsdatei öffnen, Einstellungen sichern und übernehmen, PGF-Datei ziehen) |
| `_web/main/quit.py` | 1.00 | neu: Klasse `Quit` (Beenden, Raspberry Pi herunterfahren und neu starten), `safe_shutdown` |
| `webmobaledlib.py` | 6.68 | legt `MainPage` an und benutzt die Bereiche; VERSION und REQUIRED_FILES |
| `test_main_page.py` | 1.00 | neu: Namen der Bereiche, zwei Browserfenster mit eigenen Objekten |
| `test_quit_unchanged.py` | 1.02 | lädt `Quit` und `Saving` statt des Quelltexts |
| `test_zugziel_studio_save.py` | 1.01 | lädt `Saving` statt des Quelltexts |

## 6.67 (2026-12-24): webmobaledlib.py aufgeteilt (Issue 234, Schritt E)

**Anlass.** Schritt E des Konzepts zum Aufräumen (Issue 234, Schritte 1 bis 3), von Harold am 2026-12-24 freigegeben.

**Umsetzung.**
- `webmobaledlib.py` hat noch 7.523 statt 8.756 Zeilen. Herausgelöst sind die Logik ohne Oberfläche (`_web/web_logic.py`), JavaScript und CSS (`_web/web_js.py` mit 18 Dateien in `_web/mll_js/`) und der Start (`_web/web_start.py`). `main()` bleibt in `webmobaledlib.py` und steuert den Ablauf.
- `webmobaledlib.py` übernimmt alle benutzten Namen per Import. Andere Dateien müssen nicht geändert werden.
- Jede Datei in `_web/mll_js/` hat einen Kopf. Er endet mit der ersten Leerzeile und geht nicht an den Browser. Neue Skripte bekommen eine Zeile in `web_js.py` und einen Eintrag in REQUIRED_FILES.
- In den fünf Funktionen für die Tabelle (`cell_style`, `cell_context`, `edit_cell`, `cell_keydown`, `cell_renderer`) stehen die Anweisungen jetzt auf eigenen Zeilen, die übrigen 13 Texte sind zeichengleich.
- Offen (Issue 234, Schritte 4 und 5): `build_page()` mit rund 6.200 Zeilen, erst nach Rücksprache mit Harold.

**Prüfung.** Die 13 Texte sind zeichengleich mit 6.66, die fünf umbrochenen Funktionen haben denselben Syntaxbaum. Vergleich mit 6.66 im Browser: Zeilen und Farben, Leertaste, Suche, Kopieren, Kontextmenü, Zelle bearbeiten, Zeilen mit der Maus markieren, Doppelklick, Esc und F5 liefern dasselbe, keine Fehler im Browser. Start bei belegtem Port, mit `--open-if-running` und der Neustart (`--restart`) geprüft. Nicht geprüft: Windows, Raspberry Pi, Ziehen einer Datei auf die Tabelle, Testtasten in der Tabelle.

| Datei | Version | Änderung |
|---|---|---|
| `_web/web_logic.py` | 1.00 | neu: Verbindungstexte, Haken der Spalte Aktiv, Tastenkombinationen, Spalten der Tabelle, Darstellung |
| `_web/web_js.py` | 1.00 | neu: lädt die Dateien aus `_web/mll_js/`, dazu Schriftgrößen und Darstellung |
| `_web/web_start.py` | 1.00 | neu: Startparameter, Port, Browser, Neustart |
| `_web/mll_js/cell_context.js` | 1.00 | neu: Rechtsklick auf eine Zelle |
| `_web/mll_js/cell_keydown.js` | 1.00 | neu: Tastenkuerzel in der Tabelle |
| `_web/mll_js/cell_renderer.js` | 1.00 | neu: Inhalt der Zellen mit Symbol und Testtasten |
| `_web/mll_js/cell_style.js` | 1.00 | neu: Hintergrund- und Schriftfarbe der Zellen (Feld _st), Treffer der Suche |
| `_web/mll_js/clipboard.js` | 1.00 | neu: Zwischenablage |
| `_web/mll_js/copy_helper.js` | 1.00 | neu: Kopieren, Einfuegen, Fokus und Pfeiltasten der Tabelle |
| `_web/mll_js/dblclick.js` | 1.00 | neu: Doppelklick auf Name, Beleuchtung, Typ und Symbol |
| `_web/mll_js/dialog_keys.js` | 1.00 | neu: Tasten in Dialogen (Enter, Esc, Pfeile, Buchstaben) |
| `_web/mll_js/drop.js` | 1.00 | neu: MLL_PGF-Datei auf die Tabelle ziehen |
| `_web/mll_js/edit_cell.js` | 1.00 | neu: Kontextmenue "Zelle bearbeiten" |
| `_web/mll_js/find.js` | 1.00 | neu: Strg+F, Enter und Esc im Suchfeld |
| `_web/mll_js/grid.css` | 1.00 | neu: Aussehen der Hauptseite und der Tabelle. */ |
| `_web/mll_js/hotkeys.js` | 1.00 | neu: Tastenkuerzel der ganzen Seite |
| `_web/mll_js/incr_save.js` | 1.00 | neu: Tastenkombination fuers inkrementelle Speichern (Issue 21): einstellbar in den Programm Einstellungen (IncrSaveKey), Vorgabe Strg+Umschalt+S |
| `_web/mll_js/menu_fit.js` | 1.00 | neu: Menues im sichtbaren Bereich halten |
| `_web/mll_js/row_drag.js` | 1.00 | neu: mehrere Zeilen mit der Maus auf der Zeilennummer markieren |
| `_web/mll_js/scroll.js` | 1.00 | neu: Bildlaufposition der Tabelle, Fehler im Browser melden |
| `_web/mll_js/space_key.js` | 1.00 | neu: Leertaste schaltet die Haken |
| `webmobaledlib.py` | 6.67 | übernimmt die Namen aus den drei neuen Dateien; VERSION und REQUIRED_FILES |
| `test_web_aufteilung.py` | 1.00 | neu: Aufteilung, Köpfe und Gültigkeit der JavaScript-Dateien, Startparameter, Neustart |
| `test_hotkey_f5.py` | 1.01 | liest `JS_HOTKEYS` aus `web_js` |
| `test_issue187_space.py` | 1.01 | benutzt `web_logic.plan_active_toggle` |
| `test_symbol_doppelklick.py` | 1.03 | liest `JS_DBLCLICK` aus `web_js` |

## 6.66 (2026-12-24): Letzte Reste von Tk entfernt (Issue 241, Schritt D)

**Anlass.** Schritt D des Konzepts zum Aufräumen und die Korrektur des Fensters „Firmware installieren“ im Anfänger Modus, beides von Harold am 2026-12-24 beauftragt.

**Umsetzung.**
- `no_tk.py` (Ersatz für `tkinter`), der Formular-Generator `ExcelAPI/XLF_FormGenerator.py`, `tkcolorpicker/`, `scrolledFrame/` und die alten Tk-Seiten in `mlpyproggen/` sind gelöscht (15 Dateien, siehe `tools/entfernt_seit_4.93.txt`). Die Farbumrechnungen stehen in `_web/web_colorcheck.py`.
- Die Umgebungsvariable `MLL_TK_ROOT` entfällt. Steht sie noch in einer Startdatei oder im Dienst, wird sie nicht beachtet.
- `test_ohne_tk_grundlage.py` meldet jeden neuen Import von Tk in einer Python-Datei und startet das Programm mit gesperrtem `tkinter`.
- Einzige Ausnahme: `simulator_linux/compiler_install.pick_path_dialog` (Simulator, Knopf „Pfad angeben“ für `g++`) öffnet weiter ein Tk-Auswahlfenster in einem eigenen Python-Prozess. Das Programm braucht den Pfad auf dem Rechner; der Dateidialog im Browser liefert nur eine Kopie der Datei.
- `tools/csv_to_json_macro.py` und `csv_to_json_param.py` bekommen die CSV-Datei als Parameter.
- Korrektur: Die Fenster Wartung und Firmware installieren haben auch im Anfänger Modus ihre Reiter. Der Fehler ist auch in 6.61 enthalten. Anwender erreichen ihn dort nicht, weil das Menü Werkzeuge im Anfänger Modus ausgeblendet ist.
- Korrektur: Die Übertragung an den Pico über WLAN (experimentell) schreibt ihre Meldungen ins Fenster Kompilieren und Hochladen. Vorher brach sie ab, weil sie die alte Tk-Seite suchte.

**Prüfung.** Vergleich mit 6.65 (301 Makros, Optionen und Geräteauswahl für acht Boards, 1486 Fälle): gleich, bis auf die beiden korrigierten Fenster. Farbumrechnungen: 30.000 Zufallswerte und alle Farbtemperaturen gleich. Im Browser: Programmseiten, Farbtest, Wartung und Firmware installieren (Anfänger Modus und Experten Modus). 136 von 138 Testdateien bestehen; `test_esp32s3` und `test_hardware_type` scheitern im Container an englischen Texten wie vorher. Nicht geprüft: Hardware, Windows, Raspberry Pi, Pico über WLAN, `test_firmware_build.py`.

**Schon vorher vorhanden, nicht geändert.** Pico über WLAN (`M06_Write_MLLConfig.create_MLL_PGF_and_call_WEBapp`): Den Aufruf `addtoclipboard` gibt es in der Weboberfläche nicht, die Funktion bricht dort ab. `webbrowser.open` öffnet die Seite außerdem auf dem Rechner, auf dem das Programm läuft.

| Datei | Version | Änderung |
|---|---|---|
| `_web/forms/options.py` | 1.104 | die Fenster Wartung und Firmware installieren haben auch im Anfänger Modus ihre Reiter (vorher IndexError, kein Fenster) |
| `_web/web_colorcheck.py` | 1.16 | Farbumrechnungen stehen nur noch hier, tkcolorpicker entfällt (gleiche Ergebnisse) |
| `_web/web_logging.py` | 1.08 | Zeilen zu tkinter und MLL_TK_ROOT entfallen |
| `headless/headless_app_controller.py` | 1.13 | Übergang zur Tk-Wurzel (attach_tk_root) entfällt |
| `headless/headless_controller.py` | 1.02 | Kommentar angepasst |
| `headless/headless_ledcoloranim.py` | 1.01 | Kommentar angepasst |
| `headless/headless_start.py` | 1.04 | kein Ersatz für tkinter (no_tk) mehr |
| `headless/headless_startup.py` | 1.02 | Beschreibung angepasst (record_message kommt aus web_dialogs) |
| `install/ANLEITUNG_Installation.md` | 6.66 | Hinweise zu Tk und `MLL_TK_ROOT` angepasst |
| `install/install_linux.sh` | 1.14 | `MLL_TK_ROOT` entfällt |
| `install/install_mac.command` | 1.18 | `MLL_TK_ROOT` entfällt |
| `install/install_windows.bat` | 1.18 | `MLL_TK_ROOT` entfällt |
| `mlpyproggen/__init__.py` | 1.00 | Importe der alten Tk-Seiten entfernt |
| `mobaledlib-web.service` | – | `MLL_TK_ROOT` entfällt |
| `pi/install_pi.sh` | 1.16 | `MLL_TK_ROOT` entfällt |
| `pi/mobaledlib-web.service` | 1.04 | `MLL_TK_ROOT` entfällt |
| `pi/requirements-pi.txt` | 1.03 | Hinweis auf Tk angepasst |
| `pi_check.py` | 1.06 | Prüfung auf den tkinter-Ersatz entfällt |
| `proggen/M06_Write_MLLConfig.py` | 1.04 | Meldungen der Übertragung an den Pico über WLAN gehen ins Fenster Kompilieren und Hochladen (vorher Abbruch, weil es die alte Tk-Seite nicht gibt) |
| `proggen/M06b_Read_MLLConfig.py` | 1.02 | nicht benutzter Import der alten Tk-Seite entfernt |
| `test_chip_lock.py` | 1.02 | ohne no_tk |
| `test_dyn_config_zeitstempel.py` | 1.01 | ohne no_tk |
| `test_esp32s3.py` | 1.06 | ohne no_tk |
| `test_fenster_dateien.py` | 1.01 | Hardware Optionen, Wartung und Firmware installieren im Anfänger Modus; Meldefenster des WLAN-Pico |
| `test_firmware_build.py` | 1.02 | ohne no_tk |
| `test_geraete_identity.py` | 1.03 | ohne no_tk |
| `test_geraetetyp.py` | 1.04 | ohne no_tk |
| `test_goto_act_workbook.py` | 1.01 | ohne no_tk |
| `test_hardware_type.py` | 1.11 | ohne no_tk |
| `test_headless_contract.py` | 1.03 | nur noch der Selbsttest; der Vergleich mit tksheet (Tk) entfällt |
| `test_monitor_connect.py` | 1.11 | ohne no_tk |
| `test_monitor_reset.py` | 1.01 | ohne no_tk |
| `test_multiplexer_original.py` | 1.01 | ohne no_tk |
| `test_ohne_tk_grundlage.py` | 1.01 | kein Modul des Programms darf Tk importieren; das Programm startet ohne tkinter |
| `test_other_device_connect.py` | 1.01 | ohne no_tk |
| `test_pico_device_dialog.py` | 1.08 | ohne no_tk |
| `test_port_hint.py` | 1.04 | ohne no_tk |
| `test_port_type_check.py` | 1.02 | ohne no_tk |
| `test_protocol_switch.py` | 1.03 | ohne no_tk |
| `test_schon_uebertragen.py` | 1.01 | ohne no_tk |
| `test_timeline_flash_v38.py` | 1.01 | ohne no_tk |
| `test_timeline_standard.py` | 1.02 | ohne no_tk |
| `test_timeline_toolbar.py` | 1.08 | ohne no_tk |
| `test_timeline_transfer.py` | 1.03 | ohne no_tk |
| `test_timeline_v37.py` | 1.07 | ohne no_tk |
| `tools/csv_to_json_macro.py` | 1.00 | die CSV-Datei wird als Parameter angegeben statt über ein Tk-Fenster |
| `tools/csv_to_json_param.py` | 1.00 | die CSV-Datei wird als Parameter angegeben statt über ein Tk-Fenster |
| `webmobaledlib.py` | 6.66 | kein Ersatz für tkinter (no_tk) mehr, MLL_TK_ROOT entfällt |

## 6.65 (2026-12-24): Je Fenster eine Datei (Issue 241, Schritt C)

**Anlass.** Schritt C des Konzepts zum Aufräumen, von Harold am 2026-12-24 beauftragt. Bisher legte das Programm zuerst die alten Tk-Fenster an und ersetzte sie danach durch die Fenster im Browser; Texte und Knöpfe wurden dafür zur Laufzeit aus dem Quelltext der alten Dateien gelesen.

**Umsetzung.**
- Jedes Fenster ist eine Datei in `_web/forms/`. `proggen/F00_mainbuttons.init_UserForms` und `pattgen/D00_Forms.init_UserForms` legen die Fenster direkt an, mit denselben Namen und Rückgabewerten wie bisher. Texte stehen fest in der Datei des Fensters.
- Die alten Tk-Fenster und die `install`-Funktionen entfallen (41 Dateien, darunter die verschobenen `_web/web_form_*.py`). Sie stehen in `tools/entfernt_seit_4.93.txt`.
- Ohne Browser gilt jedes Fenster als abgebrochen (`web_dialogs.call_in_loop`), die Meldung steht im Protokoll.
- `python/release_manifest.json` steht nicht mehr in Git (sie war vom Stand 3.42). `zip_erstellen.bat` schreibt sie beim Bauen in das ZIP. Ohne die Datei prüft das Programm beim Start nichts, die Meldung „Dateien fehlen“ erscheint bei einem ZIP des Zweigs also nicht mehr.
- Korrektur: Abbrechen nach einer Fehlermeldung in der Zeilenauswahl für den Export aus dem Timeline Editor blendet das Hinweisband aus (vorher wurde das falsche Fenster geschlossen).

**Prüfung.** Vergleich mit 6.64: alle 301 Makros der Makroauswahl mit Vorgaben, falschen Werten, geänderten Werten, Abbrechen und erneutem Öffnen, dazu Optionen und Geräteauswahl für acht Boards: gleiche Texte, Vorgaben, Meldungen und Ergebnisse. Im Browser 25 Fälle geöffnet, abgebrochen und mit OK bestätigt: gleiche Anzeige und gleiches Ergebnis. Nicht geprüft: Hardware, Windows, Raspberry Pi.

**Schon vorher vorhanden, nicht geändert.** Im Anfänger Modus öffnet sich das Fenster „Firmware installieren“ nicht (`forms/options.py`, keine Reiter übrig).

**Beim nächsten Release.**
- `release_tools.py check` erlaubt höchstens 5 % fehlende Dateien gegenüber dem vorigen ZIP; mit diesem Schritt ist die Grenze überschritten. Vor dem Release anpassen.
- Checkliste: jedes Fenster öffnen, etwas ändern, abbrechen, mit OK bestätigen (Assistent, Makroauswahl, Parameter, Haus, Straßenlaternen, Servo Animation, LED Farb-Animation, Hardware Optionen, Geräteauswahl, Wartung, Firmware installieren, Export und Import des Timeline Editors, Goto Aktivierung, Spezial Mode).

| Datei | Version | Änderung |
|---|---|---|
| `_web/forms/__init__.py` | 1.00 | Paketdatei |
| `_web/forms/confirm_license.py` | 1.00 | Neu: Fenster aus web_dialogs.py und dem Tk-Formular zusammengeführt |
| `_web/forms/connector.py` | 1.00 | Neu: Fenster aus web_dialogs.py und dem Tk-Formular zusammengeführt |
| `_web/forms/description.py` | 1.00 | Neu: Fenster aus web_dialogs.py und dem Tk-Formular zusammengeführt |
| `_web/forms/dialog_guide.py` | 1.00 | Neu: Fenster aus web_dialogs.py und dem Tk-Formular zusammengeführt |
| `_web/forms/exchange_banner.py` | 1.09 | aus web_form_exchange.py; die Formulare stehen in select_dest.py und select_src.py, das Band liest und setzt ihre Attribute SendToArduino und GoBack |
| `_web/forms/house.py` | 1.14 | Umzug von _web/web_form_house.py: Texte und Kanaltabelle stehen hier, das Tk-Formular Userform_House.py entfällt |
| `_web/forms/led_color_anim.py` | 1.05 | Umzug von _web/web_form_ledcoloranim.py: Texte und Listen stehen hier, das Tk-Formular Userform_LEDColorAnim.py entfällt |
| `_web/forms/macro_params.py` | 1.30 | Umzug von _web/web_form_other.py: Prüfungen und Ergebnis aus Userform_Other.py stehen hier, das Tk-Formular entfällt |
| `_web/forms/macro_tree.py` | 1.18 | Umzug von _web/web_macro_tree.py: M09_Select_Macro ruft SelectMacro_TreeView direkt auf, SelectMacrosTreeForm.py und M09_SelectMacro_Treeview.py entfallen |
| `_web/forms/options.py` | 1.103 | aus web_form_options.py und proggen/UserForm_Options.py zu einer Datei zusammengefasst (Klasse CUserForm_Options, Knoepfe und Texte fest im Modul, kein Tk-Formular mehr) |
| `_web/forms/pattern_params.py` | 1.00 | Neu: aus web_form_select.py (params_dialog) und headless_pattgen.py (HeadlessUserFormOther, check_param_value) |
| `_web/forms/pattern_select.py` | 1.02 | Aus web_form_select.py und headless_pattgen.py zusammengeführt: Dialog und Formular in einer Datei, HeadlessPresenters und install() entfallen |
| `_web/forms/select_com_port.py` | 1.66 | aus web_form_comport.py und proggen/Select_COM_Port_Userform.py zu einer Datei zusammengefasst (Klasse CSelect_COM_Port_UserForm, Texte fest im Modul, kein Tk-Formular mehr) |
| `_web/forms/select_dest.py` | 1.00 | Neu: aus web_form_exchange.py und Select_ProgGen_Dest_Form.py |
| `_web/forms/select_row.py` | 1.00 | Neu: gemeinsame Grundlage von select_dest.py und select_src.py aus web_form_exchange.py und den Tk-Formularen |
| `_web/forms/select_src.py` | 1.00 | Neu: aus web_form_exchange.py und Select_ProgGen_Src_Form.py |
| `_web/forms/select_typ_dcc.py` | 1.00 | Neu: Fenster aus web_dialogs.py und dem Tk-Formular zusammengeführt |
| `_web/forms/select_typ_sx.py` | 1.00 | Neu: Fenster aus web_dialogs.py und dem Tk-Formular zusammengeführt |
| `_web/forms/servo_anim.py` | 1.10 | Umzug von _web/web_form_servoanim.py: Texte und Listen stehen hier, das Tk-Formular Userform_ServoAnim.py entfällt |
| `_web/forms/status_msg.py` | 1.00 | Neu: Statusanzeige aus headless_proggen.py (HeadlessStatusForm) mit festen Methoden |
| `_web/timeline_bridge.py` | 1.03 | TIME_UNITS aus forms/pattern_params.py |
| `_web/web_device_rules.py` | 1.01 | Verweis auf forms/select_com_port.py |
| `_web/web_dialogs.py` | 1.25 | die Fenster des geführten Dialogs stehen je in einer Datei in _web/forms/ (install_forms entfällt). Neu: pre_line; call_in_loop liefert ohne Browser das Standardergebnis |
| `_web/web_graph.py` | 1.19 | Verweis auf forms/macro_tree.py |
| `_web/web_pattgen.py` | 1.32 | Fenster aus forms/pattern_select.py werden in pattgen/D00_Forms.py angelegt, kein install mehr |
| `_web/web_sicherungsverteiler.py` | 1.01 | Verweis auf forms/select_com_port.py |
| `_web/web_timeline.py` | 1.18 | kein install der Fenster mehr nötig |
| `headless/headless_pattgen.py` | 1.27 | Fenster des Patterngenerators nach _web/forms/ (pattern_select, pattern_params, status_msg) verschoben |
| `headless/headless_proggen.py` | 1.14 | HeadlessStatusForm nach _web/forms/status_msg.py, F00.init_UserForms wird nicht mehr ersetzt |
| `headless/headless_servoanim.py` | 1.04 | Verweis auf forms/servo_anim.py |
| `headless/headless_usb_detect.py` | 1.09 | Verweis auf forms/select_com_port.py |
| `pattgen/D00_Forms.py` | 1.00 | init_UserForms legt die Fenster aus _web/forms/ an |
| `pattgen/M14_Select_GotoAct.py` | 1.00 | Parameterfenster aus _web/forms/pattern_params.py |
| `pattgen/M60_Select_LED.py` | 1.00 | Eingabe der LED Nummer aus _web/forms/pattern_select.py |
| `proggen/F00_mainbuttons.py` | 1.07 | init_UserForms legt die Fenster aus _web/forms/ direkt an; unbenutzte Formulare entfallen |
| `proggen/M01_Gen_Release_Version.py` | 1.01 | Importe gelöschter Formulare entfernt |
| `proggen/M03_Dialog.py` | 1.05 | Importe gelöschter Formulare entfernt |
| `proggen/M06_Write_Header_LED2Var.py` | 1.04 | Import des gelöschten Moduls M09_SelectMacro_Treeview entfernt |
| `proggen/M07_COM_Port_New.py` | 1.39 | Verweis auf _web/forms/select_com_port.py |
| `proggen/M09_Select_Macro.py` | 1.05 | Fenster aus _web/forms/ (macro_tree, macro_params, house, servo_anim, led_color_anim); Zweige LEDAnim und MultiLEDColorAnim entfernt (diese Makros gibt es nicht) |
| `proggen/M17_Import_old_Data.py` | 1.08 | Import des gelöschten Moduls M09_SelectMacro_Treeview entfernt |
| `proggen/M18_Save_Load.py` | 1.15 | Import des gelöschten Moduls M09_SelectMacro_Treeview entfernt |
| `proggen/M18a_Load_PicoConfig.py` | 1.03 | Import des gelöschten Moduls M09_SelectMacro_Treeview entfernt |
| `proggen/M22_Hide_UnHide.py` | 1.00 | Import des gelöschten Moduls M09_SelectMacro_Treeview entfernt |
| `proggen/M23_Add_Move_Del_Row.py` | 1.00 | Import des gelöschten Moduls M09_SelectMacro_Treeview entfernt |
| `proggen/M24_Mouse_Insert_Pos.py` | 1.00 | Import des gelöschten Moduls M09_SelectMacro_Treeview entfernt |
| `proggen/M33_WebApi.py` | 1.00 | Import des gelöschten Moduls M09_SelectMacro_Treeview entfernt |
| `proggen/M37_Inst_Libraries.py` | 1.08 | Importe gelöschter Formulare entfernt |
| `proggen/M38_Extensions.py` | 1.11 | Import des gelöschten Moduls M09_SelectMacro_Treeview entfernt |
| `proggen/M39_Simulator.py` | 1.19 | Import des gelöschten Moduls M09_SelectMacro_Treeview entfernt |
| `proggen/M60_CheckColors.py` | 1.03 | Import des gelöschten Moduls M09_SelectMacro_Treeview entfernt |
| `test_erkennung_plattform.py` | 1.01 | an _web/forms/ angepasst |
| `test_esp32s3.py` | 1.05 | an _web/forms/ angepasst |
| `test_fenster_dateien.py` | 1.00 | Neu: je Fenster eine Datei in _web/forms/ |
| `test_geraete_identity.py` | 1.02 | an _web/forms/ angepasst |
| `test_geraeteauswahl_typwechsel.py` | 1.01 | an _web/forms/ angepasst |
| `test_hardware_dialog.py` | 1.06 | an _web/forms/ angepasst |
| `test_hardware_type.py` | 1.10 | an _web/forms/ angepasst |
| `test_hue_led.py` | 1.02 | an _web/forms/ angepasst |
| `test_macro_tree_dblclick.py` | 1.05 | an _web/forms/ angepasst |
| `test_sicherungsverteiler_pro.py` | 1.11 | an _web/forms/ angepasst |
| `test_symbol_doppelklick.py` | 1.02 | an _web/forms/ angepasst |
| `test_timeline_transfer.py` | 1.02 | an _web/forms/ angepasst |
| `test_timeline_v37.py` | 1.06 | an _web/forms/ angepasst |
| `webmobaledlib.py` | 6.65 | Fenster aus _web/forms/; die Aufrufe der install-Funktionen entfallen; VERSION, REQUIRED_FILES |
| `HOC_intern.md`, `HOC_Anwender.md` | 1.267, 1.265 | Version 6.65 |
| `CLAUDE.md` | 1.05 | Orte der Fenster |
| `.gitignore` | | `release_manifest.json` |

---

## 6.64 (2026-12-24): Alte Zeilen und lange Historien entfernt (Issue 241)

**Anlass.** Arbeitsanweisung von Harold für das Aufräumen (2026-12-24).

**Umsetzung.**
- Auskommentierte Zeilen mit „(entfallen)“ oder „(ersetzt)“, die schon in Version 6.19 so im Code standen, sind ganz entfernt (rund 3.000 Zeilen in 113 Dateien). Zeilen, die ab 6.20 auskommentiert wurden, bleiben stehen.
- Die History im Kopf der Dateien enthält höchstens die 30 neuesten Einträge (10 Dateien waren länger).
- `HOC_intern.md` und `HOC_Anwender.md` enthalten nur noch die Versionen 6.xx.
- Ältere Stände: Git-Verlauf oder Release-Stand 6.61.

**Prüfung.** Der ausführbare Python-Code ist vor und nach dem Entfernen gleich (Vergleich der Syntaxbäume je Datei). Einzige Abweichung: sieben Kommentarzeilen in den CSS- und JavaScript-Texten von `webmobaledlib.py`.

**Checkliste beim nächsten Release.** Kein eigener Punkt, die Funktionen sind unverändert.

| Datei | Version | Änderung |
|---|---|---|
| `ExcelAPI/XLA_Application.py` | 1.31 | alte Zeilen entfernt, History auf 30 Einträge begrenzt |
| `_web/mll_graph.js` | 1.18 | alte Zeilen entfernt |
| `_web/timeline2/pattern_timeline_editor_gui_v37.py` | 1.01 | alte Zeilen entfernt |
| `_web/timeline_editor.py` | 1.12 | alte Zeilen entfernt |
| `_web/web_access.py` | 1.15 | alte Zeilen entfernt |
| `_web/web_auth.py` | 1.06 | alte Zeilen entfernt |
| `_web/web_colorcheck.py` | 1.15 | alte Zeilen entfernt |
| `_web/web_dcckeyboard.py` | 1.07 | alte Zeilen entfernt |
| `_web/web_dialogs.py` | 1.24 | alte Zeilen entfernt |
| `_web/web_esp32_ota.py` | 1.11 | alte Zeilen entfernt |
| `_web/web_firewall.py` | 1.05 | alte Zeilen entfernt |
| `_web/web_form_comport.py` | 1.65 | alte Zeilen entfernt, History auf 30 Einträge begrenzt |
| `_web/web_form_exchange.py` | 1.08 | alte Zeilen entfernt |
| `_web/web_form_firmware.py` | 1.08 | alte Zeilen entfernt |
| `_web/web_form_firmware_download.py` | 1.04 | alte Zeilen entfernt |
| `_web/web_form_house.py` | 1.13 | alte Zeilen entfernt |
| `_web/web_form_ledcoloranim.py` | 1.04 | alte Zeilen entfernt |
| `_web/web_form_options.py` | 1.102 | alte Zeilen entfernt, History auf 30 Einträge begrenzt |
| `_web/web_form_other.py` | 1.29 | alte Zeilen entfernt |
| `_web/web_form_servoanim.py` | 1.09 | alte Zeilen entfernt |
| `_web/web_graph.py` | 1.18 | alte Zeilen entfernt |
| `_web/web_house_tips.py` | 1.03 | alte Zeilen entfernt |
| `_web/web_i18n.py` | 1.13 | alte Zeilen entfernt |
| `_web/web_layout.py` | 1.24 | alte Zeilen entfernt |
| `_web/web_log.py` | 1.24 | alte Zeilen entfernt |
| `_web/web_macro_tree.py` | 1.17 | alte Zeilen entfernt |
| `_web/web_network.py` | 1.02 | alte Zeilen entfernt |
| `_web/web_params.py` | 1.22 | alte Zeilen entfernt |
| `_web/web_pattgen.py` | 1.31 | alte Zeilen entfernt, History auf 30 Einträge begrenzt |
| `_web/web_serial.py` | 1.49 | History auf 30 Einträge begrenzt |
| `_web/web_servotest.py` | 2.22 | alte Zeilen entfernt |
| `_web/web_servotest2.py` | 1.08 | alte Zeilen entfernt |
| `_web/web_sheet_tabs.py` | 1.08 | alte Zeilen entfernt |
| `_web/web_soundtest.py` | 1.08 | alte Zeilen entfernt |
| `_web/web_startpage.py` | 1.23 | alte Zeilen entfernt |
| `_web/web_table_sync.py` | 1.13 | alte Zeilen entfernt |
| `_web/web_tabs.py` | 1.52 | alte Zeilen entfernt, History auf 30 Einträge begrenzt |
| `_web/web_timeline.py` | 1.17 | alte Zeilen entfernt |
| `_web/web_timeline2.py` | 1.02 | alte Zeilen entfernt |
| `_web/web_toolbar.py` | 1.06 | alte Zeilen entfernt |
| `_web/web_update.py` | 1.19 | alte Zeilen entfernt |
| `_web/web_viewswitch.py` | 1.03 | alte Zeilen entfernt |
| `_web/web_z21.py` | 1.08 | alte Zeilen entfernt |
| `headless/headless_app_controller.py` | 1.12 | alte Zeilen entfernt |
| `headless/headless_dyn_config.py` | 1.15 | alte Zeilen entfernt |
| `headless/headless_esp32_ota.py` | 1.25 | alte Zeilen entfernt |
| `headless/headless_git.py` | 1.02 | alte Zeilen entfernt |
| `headless/headless_graph.py` | 1.08 | alte Zeilen entfernt |
| `headless/headless_graph_layout.py` | 1.07 | alte Zeilen entfernt |
| `headless/headless_graph_ops.py` | 1.09 | alte Zeilen entfernt |
| `headless/headless_gridmodel.py` | 1.08 | alte Zeilen entfernt |
| `headless/headless_hex_upload.py` | 1.03 | alte Zeilen entfernt |
| `headless/headless_macro_edit.py` | 1.03 | alte Zeilen entfernt |
| `headless/headless_pattgen.py` | 1.26 | alte Zeilen entfernt |
| `headless/headless_pico.py` | 1.07 | alte Zeilen entfernt |
| `headless/headless_pio_cache.py` | 1.03 | alte Zeilen entfernt |
| `headless/headless_proggen.py` | 1.13 | alte Zeilen entfernt |
| `headless/headless_servoanim.py` | 1.03 | alte Zeilen entfernt |
| `headless/headless_table_sync.py` | 1.06 | alte Zeilen entfernt |
| `headless/headless_usb_detect.py` | 1.08 | alte Zeilen entfernt |
| `pattgen/M08_Load_Sheet_Data.py` | 1.03 | alte Zeilen entfernt |
| `pattgen/M55_PWM_Data_Send.py` | 1.02 | alte Zeilen entfernt |
| `pattgen/Select_COM_Port_UserForm.py` | 1.01 | alte Zeilen entfernt |
| `proggen/DieseArbeitsmappe.py` | 1.05 | alte Zeilen entfernt |
| `proggen/F00_mainbuttons.py` | 1.06 | alte Zeilen entfernt |
| `proggen/M01_Gen_Release_Version.py` | 1.00 | alte Zeilen entfernt, Kopf ergänzt |
| `proggen/M02_Public.py` | 1.09 | alte Zeilen entfernt |
| `proggen/M02a_Public.py` | 1.04 | alte Zeilen entfernt |
| `proggen/M03_Dialog.py` | 1.04 | alte Zeilen entfernt |
| `proggen/M06_Write_Header.py` | 1.33 | alte Zeilen entfernt, History auf 30 Einträge begrenzt |
| `proggen/M06_Write_Header_LED2Var.py` | 1.03 | alte Zeilen entfernt |
| `proggen/M06_Write_Header_SW.py` | 1.23 | alte Zeilen entfernt |
| `proggen/M06_Write_MLLConfig.py` | 1.03 | alte Zeilen entfernt |
| `proggen/M07_COM_Port.py` | 1.27 | alte Zeilen entfernt |
| `proggen/M07_COM_Port_New.py` | 1.38 | History auf 30 Einträge begrenzt |
| `proggen/M08_ARDUINO.py` | 1.64 | alte Zeilen entfernt, History auf 30 Einträge begrenzt |
| `proggen/M08_Fast_ARDUINO.py` | 1.02 | alte Zeilen entfernt |
| `proggen/M08_Install_FastBootLoader.py` | 1.05 | alte Zeilen entfernt |
| `proggen/M09_Language.py` | 1.11 | alte Zeilen entfernt |
| `proggen/M09_Select_Macro.py` | 1.04 | alte Zeilen entfernt |
| `proggen/M10_Par_Description.py` | 1.03 | alte Zeilen entfernt |
| `proggen/M12_Copy_Prog.py` | 1.02 | alte Zeilen entfernt |
| `proggen/M17_Import_old_Data.py` | 1.07 | alte Zeilen entfernt |
| `proggen/M18_Save_Load.py` | 1.14 | alte Zeilen entfernt |
| `proggen/M18a_Load_PicoConfig.py` | 1.02 | alte Zeilen entfernt |
| `proggen/M20_PageEvents_a_Functions.py` | 1.23 | alte Zeilen entfernt |
| `proggen/M28_Diverse.py` | 1.05 | alte Zeilen entfernt |
| `proggen/M32_DCC.py` | 1.06 | alte Zeilen entfernt |
| `proggen/M37_Inst_Libraries.py` | 1.07 | alte Zeilen entfernt |
| `proggen/M38_Extensions.py` | 1.10 | alte Zeilen entfernt |
| `proggen/M39_Simulator.py` | 1.18 | alte Zeilen entfernt |
| `proggen/M42_Dyn_Config.py` | 1.22 | alte Zeilen entfernt |
| `proggen/M50_Exchange.py` | 1.03 | alte Zeilen entfernt |
| `proggen/M60_CheckColors.py` | 1.02 | alte Zeilen entfernt |
| `proggen/M70_Exp_Libraries.py` | 1.02 | alte Zeilen entfernt |
| `proggen/Select_COM_Port_Userform.py` | 1.01 | alte Zeilen entfernt |
| `proggen/UserForm_Options.py` | 1.09 | alte Zeilen entfernt |
| `proggen/Userform_House.py` | 1.02 | alte Zeilen entfernt |
| `proggen/Userform_Other.py` | 1.06 | alte Zeilen entfernt |
| `proggen/clsExtension.py` | 1.03 | alte Zeilen entfernt |
| `release_tools.py` | 1.10 | alte Zeilen entfernt |
| `repair.py` | 1.06 | alte Zeilen entfernt |
| `test_dyn_config.py` | 1.08 | alte Zeilen entfernt |
| `test_dyn_config_wlan.py` | 1.11 | alte Zeilen entfernt |
| `test_hardware_dialog.py` | 1.05 | alte Zeilen entfernt |
| `test_macro_edit.py` | 1.04 | alte Zeilen entfernt |
| `test_pico_device_dialog.py` | 1.07 | alte Zeilen entfernt |
| `test_table_sync.py` | 1.07 | alte Zeilen entfernt |
| `test_timeline2.py` | 1.01 | alte Zeilen entfernt |
| `test_timeline_toolbar.py` | 1.07 | alte Zeilen entfernt |
| `test_timeline_v37.py` | 1.05 | alte Zeilen entfernt |
| `vb2py/vbclasses.py` | 1.06 | alte Zeilen entfernt |
| `webmobaledlib.py` | 6.64 | alte Zeilen entfernt, History auf 30 Einträge begrenzt, VERSION, REQUIRED_FILES |
| `HOC_intern.md`, `HOC_Anwender.md` | 1.266, 1.264 | nur noch 6.xx |
| `CLAUDE.md` | 1.04 | neue Regeln zu gelöschtem Code und History |

---

## 6.63 (2026-12-24): Grundlage ohne Tk, Schritt B (Issue 241)

**Anlass.** Issue 241, Schritt B des Konzepts: Meldungen, Hochladen und die Excel-Schicht hingen noch an Tk-Klassen, die im Web nur als Hülle liefen.

**Umsetzung.** Gelöschter Code ist ganz gelöscht und nicht auskommentiert (Harold, 2026-12-24). Letzter Stand mit diesem Code: Version 6.62.
- Kompilieren und Hochladen: Die Methoden stehen unverändert in `headless/headless_upload.py`, der Zugriff auf die Einstellungen in `headless/headless_page.py`. Die Seiten erben sie, statt sie beim Start aus den Tk-Seiten zu kopieren (`_BORROWED`).
- `Prog_Generator.py` und `Pattern_Generator.py` enthalten nur noch die gemeinsamen Variablen, die Beschreibung der Arbeitsmappe und die Rückrufe.
- `MsgBox`, `InputBox`, `Shell` und die Dateidialoge führen fest zu `_web/web_dialogs.py`. `install()`, `install_filedialogs()` und `redirect_messagebox()` entfallen.
- `XLA_Application.py`: Notebook, Reitermenü, Zeichnen von Formen und Rahmenlinien, Tk-Farbauswahl und der Schalter `HEADLESS` entfernt.
- Nicht mehr aufgerufene Methoden entfernt: `upload_to_ARDUINO` (alter Start der ARDUINO IDE), `start_ARDUINO_program_Popen`, `start_ARDUINO_program_Run`, `write_stdout_to_text_window`, `upload_to_ARDUINO_end`, `EndProg`, `ClearStatusbar` und `Show_Status_for_a_while` der Seite.

**Anderes Verhalten ohne Browser.** Eine reine Meldung liefert jetzt OK statt Nein. `InputBox` liefert einen leeren Text, vorher brach sie mit einem Fehler ab. Fragen gelten weiter als Nein oder Abbrechen, Meldungen vom Start erscheinen weiter beim ersten Verbinden.

| Datei | Version | Änderung |
|---|---|---|
| `ExcelAPI/XLA_Application.py` | 1.30 | Tk-Zeichencode entfernt, Meldungen und Dateidialoge fest verbunden |
| `_web/web_dialogs.py` | 1.23 | fest verbunden, Verhalten ohne Browser (`no_browser_msgbox`) |
| `_web/web_pattgen.py` | 1.30 | Umleitung von `tk.messagebox` entfernt |
| `headless/headless_page.py` | 1.00 | neu: gemeinsame Basis der beiden Seiten |
| `headless/headless_upload.py` | 1.00 | neu: Kompilieren und Hochladen |
| `headless/headless_proggen.py` | 1.12 | erbt die Methoden |
| `headless/headless_pattgen.py` | 1.25 | erbt die Methoden |
| `headless/headless_smoke.py` | 1.02 | Ausgabe von `HEADLESS` entfernt |
| `mlpyproggen/Prog_Generator.py` | 1.15 | Tk-Seite entfernt |
| `mlpyproggen/Pattern_Generator.py` | 1.02 | Tk-Seite entfernt |
| `pattgen/M65_Special_Modules.py` | 1.01 | Dateiauswahl über Web-Dialog |
| `pgcommon/G00_common.py` | 1.01 | `InputBox` fest verbunden |
| `proggen/F00_mainbuttons.py` | 1.05 | `notimplemented` über `MsgBox`, Tk-Import entfernt |
| `proggen/M06_Write_Header.py` | 1.32 | Tk-Import entfernt |
| `proggen/M06_Write_MLLConfig.py` | 1.02 | Tk-Import entfernt |
| `proggen/M06b_Read_MLLConfig.py` | 1.01 | Tk-Import entfernt |
| `proggen/M08_ARDUINO.py` | 1.63 | Tk-Import entfernt |
| `proggen/UserForm_Options.py` | 1.08 | Pico WLAN: Dateiauswahl und Rückfrage über Web-Dialoge |
| `proggen/Userform_RowFormat.py`, `proggen/Userform_Testgrafik.py` | - | gelöscht (nur von der Tk-Seite benutzt) |
| `test_ohne_tk_grundlage.py` | 1.00 | neu |
| `test_build_upload_failure.py`, `test_upload_output.py` | 1.04 | neuer Ort der Methoden |
| `webmobaledlib.py` | 6.63 | VERSION, REQUIRED_FILES, `web_dialogs.install()` entfällt |

Geprüft (Cloud-Container, Python 3.12), 6.62 und 6.63 im Vergleich: Der gespeicherte Inhalt aller Blätter beider Arbeitsmappen ist gleich, ebenso Kopieren, Umbenennen und Löschen eines Blatts und das Log-Fenster bei Erfolg und Fehler für alle fünf Startbilder (Ersatzbefehl statt Compiler). 135 von 137 Testdateien bestehen, `test_esp32s3.py` und `test_hardware_type.py` schlagen wie mit 6.62 fehl. Im Browser ohne Fehler: Startmeldung, Hardware-Optionen, Dialog-Assistent, Makroauswahl, Tabelle löschen, Neue Tabelle, Setup übertragen bis zur Prüfung des Anschlusses. `test_firmware_build.py` lief nicht. Nicht geprüft: echtes Kompilieren und Hochladen, Windows, Raspberry Pi, die Dateiauswahl bei Pico WLAN und ATtiny.

Für das nächste Release in die Checkliste:
- Setup auf Nano, ESP32 und Pico übertragen, je einmal mit Erfolg und einmal ohne angeschlossenes Gerät: Meldungen und Log-Fenster wie bisher.
- Während des Kompilierens „Vorgang abbrechen“: Der Vorgang endet, der Anschluss ist wieder frei.
- Konfiguration speichern und laden, neue Tabelle anlegen, Tabelle löschen: Dialoge wie bisher.
- Timeline Editor: Beispiel laden und zum Programm Generator übertragen.

## 6.62 (2026-12-23): Alten Tk-Code entfernen, Schritt A (Issue 241)

**Anlass.** Issue 241: Der Tk-Code des alten Programms wird nicht mehr gebraucht. Schritt A des Konzepts entfernt nur Dateien, die `webmobaledlib.py` auf keinem Weg mehr lädt. Die Formulare, die das Web noch als Vorlage benutzt, bleiben (Schritte B bis D).

**Umsetzung.** 109 Dateien mit 50.425 Zeilen gelöscht. Sie stehen einzeln in `tools/entfernt_seit_4.93.txt`. Letzter Stand mit diesen Dateien: Version 6.61, Commit 1f456f3.
- `pyMobaLedLib.py` und `pyProg_Generator_MobaLedLib.py` (Start des Tk-Programms), `canvas_image_zoom.py`, `Dxx_Form_template.py`, `update2.py`
- `tksheet` (16 Dateien): Die Tabellen liegen in `ExcelAPI/headless_sheet.py`. `XLA_Application.py` importierte `tksheet` und `tkinter` im selben `try`; `Sheet` ist dort jetzt immer `None`.
- `mlpyproggen` (13 alte Seiten), `vb2py` (11 Dateien des Umwandlers), `scrolledFrame` (2), `tkcolorpicker` (3)
- `proggen` (30) und `pattgen` (29): leere Tabellen-Module, nicht benutzte Formulare, Sicherungskopien

**Beim nächsten Release beachten.** Das Update löscht mehr als 20 Dateien. Der Anwender muss das mit „Ja, … Dateien löschen und aktualisieren“ bestätigen, „Abbrechen“ ist vorgewählt. Bitte in Forum und Release-Hinweise aufnehmen. Die Änderungs-ZIPs löschen nichts, die alten Dateien stören dort nicht.

Geprüft (Cloud-Container, Python 3.12): Kein verbliebenes Modul importiert eine gelöschte Datei, außer dem Vertragstest `test_headless_contract.py`, der Teil 2 ohne `tksheet` überspringt. 134 von 136 Testdateien bestehen, `test_esp32s3.py` und `test_hardware_type.py` schlagen wie mit 6.61 fehl. Programmstart, Hardware-Optionen, Dialog-Assistent und Makroauswahl im Browser ohne Fehler. `test_firmware_build.py` lief nicht. Nicht geprüft: Windows, Raspberry Pi, Update über die Oberfläche, Hardware.

Für das nächste Release in die Checkliste:
- Update von der vorigen Version: Die Rückfrage zum Löschen erscheint, nach „Ja“ startet das Programm normal.
- Programm starten, Hardware Optionen, Dialog und Makroauswahl öffnen: alles wie bisher.
- Eine gespeicherte Konfiguration laden und zur LichtMaschine schicken: wie bisher.

| Datei | Version | Änderung |
|---|---|---|
| `ExcelAPI/XLA_Application.py` | 1.29 | Import von `tksheet` entfernt |
| `webmobaledlib.py` | 6.62 | VERSION, REQUIRED_FILES |
| `install/ANLEITUNG_Installation.md` | 6.62 | `pyMobaLedLib.py` nicht mehr genannt |
| `install/ANLEITUNG_Windows_Mac.md` | 1.05 | `webmobaledlib.py` statt der alten Dateinamen |
| `tools/entfernt_seit_4.93.txt` | 1.02 | 109 entfernte Dateien ergänzt |

## 6.61 (2026-12-23): Weniger Speicher auf dem Nano (PR 297 von Jueff)

**Anlass.** Auf dem Nano ist der Flash-Speicher bei größeren Konfigurationen knapp. `sscanf` wurde nur für den Farbbefehl `#L` und die Meldungen `@` und `$` benutzt, zieht aber etwa 1,8 kByte Bibliothek mit.

**Umsetzung.** `Read_Numbers(Text, Basis, Werte, Max)` liest durch Leerzeichen getrennte Zahlen (dezimal oder hexadezimal) und liefert ihre Anzahl. `Proc_Color_Cmd` und `Proc_Buffer` benutzen sie. Drei Texte liegen mit `F()` im Flash statt im RAM. Mit schnellem Update ist `LEDS_PER_CHANNEL` eine Funktion, dort bleibt die Ausgabe ohne `F()`.

**Fehler behoben.** Die Werte sind jetzt vorzeichenlos: Die Anzahl `FFFF` („Alle LEDs aus“ im Farbtest) war auf dem Nano vorher -1, die Schleife lief gar nicht.

Bei der Übernahme: Zeilenmarken von v6.59 auf v6.61 geändert, ersetzte Zeilen als Kommentar nachgetragen, der Test beachtet Kommentarzeilen deshalb nicht.

Geprüft: Mit einer minimalen Konfiguration (DCC, 2 LEDs) für Nano, ESP32 und Pico übersetzt (PlatformIO 6.1.18), ohne Fehler. Nano: Flash 20750 statt 22636 Byte, RAM 488 statt 546 Byte. `test_nano_speicher.py`: 40020 Vergleiche mit `sscanf` ohne Abweichung. Von 135 Testdateien schlagen im Cloud-Container 2 fehl (`test_esp32s3.py`, `test_hardware_type.py`: englische Texte), mit Stand 6.60 genauso. `test_firmware_build.py` lief nicht. Nicht geprüft: echte Hardware, schnelles Update beim ESP32 (hat Jueff übersetzt), Windows, macOS.

**Test-Release V4.0.1 (Stand 6.61, enthält 6.55 bis 6.61):** Checkliste 4.97 (Punkte 661 bis 664), Anleitung 6.61, Release-Texte, Wiki seiten_update 1.36. Harold hat am 2026-12-23 Farbtest und DCC am Nano sowie ESP32 und Pico geprüft: funktioniert. Offen ist der Servo Test am Nano.

Geprüft für das Test-Release (Cloud-Container, Linux, PlatformIO 6.1.18): `test_firmware_build.py` 17 von 17 Varianten ohne Fehler (Nano, Pico, ESP32, ESP32-S3). Von 135 Testdateien schlagen 4 fehl, keine wegen einer Änderung von 6.61: `test_esp32s3.py` und `test_hardware_type.py` (englische Texte), `test_headless_contract.py` (bekannte Abweichung zu tksheet, nur mit Display), `test_zugziel_toolbar.py` (Fehler beim Aufräumen des Tests, die Prüfungen selbst laufen durch). `test_firmware_dblclick_page.py` ist eine Seite zum Ansehen, kein Test.

**Release V4.0.1-6.61** (2026-12-25): `Release_Stand_6.61.zip` mit `tools/release_bauen.py`, Vorpaket Release 6.54 (V4.0.0). Enthält 6.55 bis 6.61. Ersetzt das gleichnamige Paket des Test-Release. Der Ordner `python` ist unverändert gegenüber dem Test-Release `test_V4.0.1-6.61`, das Harold am 2026-12-25 als getestet und in Ordnung gemeldet hat; deshalb kein neuer Testlauf. Neu sind nur Release-Hinweise, Forum-Text, Versionsliste und Wiki seiten_update 1.37. Die Aufräum-Versionen ab 6.62 gehören zu V4.1.0 und sind nicht enthalten.

In die Checkliste aufgenommen:
- Farbtest am Nano: Programm zum Nano schicken, Farbtest öffnen, eine LED einfärben, danach „Alle LEDs aus“. Die LED zeigt die Farbe, danach sind alle LEDs aus.
- Servo Test am Nano: Servo Test öffnen und einen Servo bewegen. Der Servo folgt wie bisher.
- DCC am Nano: Mit angeschlossenem DCC-Arduino eine Weiche oder einen Taster schalten. Die LichtMaschine reagiert wie bisher.
- ESP32 und Pico: Farbtest und DCC-Testtasten reagieren wie bisher.

| Datei | Version | Änderung |
|---|---|---|
| `LEDs_AutoProg/LEDs_AutoProg.ino` | Speicher 1.00 | `Read_Numbers()` statt `sscanf`, Texte mit `F()` |
| `test_nano_speicher.py` | 1.01 | neu, vergleicht `Read_Numbers()` mit `sscanf` |
| `webmobaledlib.py` | 6.61 | VERSION |

## 6.60 (2026-12-23): Sicherungsverteiler PRO (PR 293 von Jueff)

**Reiter Sicherungsverteiler PRO.** Neuer Reiter, Einstellung `ShowSicherungsverteilerPro`, Vorgabe aus. ACS712-Strommessung mit Display auf einem Arduino Nano: Namen, Grenzen und Farben eingeben, „Setup übertragen“ erzeugt Name.h, Colors.h und Settings.h, übersetzt die Firmware und lädt sie hoch. Die Oberfläche steht in `_web/web_sicherungsverteiler.py`, die Daten in `headless/headless_sicherungsverteiler.py`. Geräteauswahl, Build und Fenster „Kompilieren und Hochladen“ sind dieselben wie beim Programm Generator (`M08_ARDUINO.Compile_and_Upload_Source_Project`). Wählbar sind das Drehen des Displays mit den Tasten und ein Bildschirmschoner.

**Erkennungsregeln bei den Plattformen.** `detectionRules` stehen in `csv/Lichtmaschinen_prop.json` jetzt je Plattform, `devices.detect` entfällt. `platforms.group` ordnet Uno der Gruppe AM328 zu. Das betrifft die Erkennung aller Geräte.

Bei der Übernahme: Zeilenmarken in `webmobaledlib.py` von v6.55 auf v6.60 geändert, zwei Testdateien neu nummeriert.

Der Flash des Nano ist laut Jueff fast voll: 29688 bis 30210 von 30720 Bytes. Jueff hat den Stand am Gerät getestet.

Geprüft: 134 Testdateien im Cloud-Container, 3 schlagen dort wie bisher fehl (englische Texte, tkinter). Die Firmware des Sicherungsverteilers wurde in drei Varianten für den Nano (alter Bootloader) gebaut: 28700, 29686 und 30208 von 30720 Bytes. Reiter, Gerätewahl und Sicherheitsabfrage liefen im Browser mit nachgebildeten Geräten. Nicht geprüft: Hochladen, echte Hardware, Windows, macOS.

Für das nächste Release in die Checkliste:
- Programm Einstellungen: „Sicherungsverteiler PRO anzeigen“ setzen. Der Reiter erscheint, ohne Haken verschwindet er.
- Setup übertragen: Namen und Grenzen eintragen, übertragen, den Nano wählen. Danach zeigt das Display die Namen.
- Nano mit LichtMaschine in dieser Geräteauswahl wählen: Vor dem Überschreiben kommt eine Sicherheitsabfrage.
- Zeile 2 leer lassen: Regenbogen auf den LEDs, unten im Display läuft die Farbanimation.
- Display mit den Tasten drehen: Das Bild dreht sich, sitzt nicht versetzt und behält die Lage nach dem Ausschalten.
- Bildschirmschoner: Nach einer Minute ist das Display dunkel. Eine Taste, ein Kurzschluss oder ein Strom über Grenze 2 wecken es.
- Farbe nach Netzteil: wenig Last mit 5 V grün, mit 12 V blau.
- Nano, Uno, ESP32 und Pico: Jedes Gerät wird nach dem Umbau der Erkennungsregeln noch richtig erkannt.

**Test-Release V4.0.1 (Stand 6.60, enthält 6.55 bis 6.60):** Checkliste 4.96 (Punkte 635 bis 660), Anleitung 6.60, Release-Texte. Harold hat ESP32 und Uno am 2026-12-23 an der Hardware geprüft: erfolgreich. Wiki: pg_arduino 1.30, wz_monitor 1.10, ota 1.13, werkzeuge 1.18, wz_programm_einstellungen 1.31, seiten_update 1.35.

| Datei | Version | Änderung |
|---|---|---|
| `_web/web_sicherungsverteiler.py` | 1.00 | neu, der Reiter |
| `headless/headless_sicherungsverteiler.py` | 1.04 | neu, Einstellungen und Kopfdateien |
| `sicherungsverteiler/firmware/` | – | neu, Firmware für den Nano |
| `proggen/M08_ARDUINO.py` | 1.62 | eigenes PlatformIO-Programm für einen Nano |
| `headless/headless_hex_upload.py` | 1.02 | Projekt aus Quelltexten |
| `headless/headless_usb_detect.py` | 1.07 | Regeln aus den Plattformen |
| `_web/web_toolbar.py` | 1.05 | gemeinsame Klasse `Toolbar` |
| `_web/web_tabs.py` | 1.51 | Reiter und Einstellung |
| `_web/web_form_comport.py` | 1.64 | Typname „Sicherungsverteiler“ |
| `_web/web_startpage.py`, `_web/web_form_options.py`, `_web/web_usb_list.py` | 1.22, 1.101, 1.03 | Plattform statt `detect` |
| `csv/Lichtmaschinen_prop.json` | 1.19 | Gerät SVP, Plattform Uno, Regeln bei den Plattformen |
| `csv/Web_Languages.csv` | – | Texte zum Reiter in 7 Sprachen, „Werte zurücksetzen“ ergänzt |
| `images/`, `images_btn/` | – | `SVP_image.jpg`, `Btn_SV_Setup.png`, `Btn_SV_Reset.png` |
| Tests | – | neu: `test_sicherungsverteiler_pro.py`, `test_erkennung_plattform.py`; angepasst: `test_hardware_type.py` 1.09, `test_pico_device_dialog.py` 1.06 und weitere |
| `webmobaledlib.py` | 6.60 | Reiter eingehängt, VERSION, REQUIRED_FILES, History |

## 6.59 (2026-12-23): Neue Geräteauswahl (PR 292 von Jueff)

**Eine generische Regel.** Die Auswahl hatte Sonderfälle je Gerät (LichtMaschine, Pico-Firmware, Zugzielanzeiger) und fragte jeden Anschluss mehrfach ab. Jetzt entscheidet `web_device_rules.evaluate_port` je Anschluss, ob er in der Liste steht, ob er wählbar ist und ob eine Sicherheitsabfrage folgt. Maßgeblich sind das gesuchte Gerät (`key`), das Kontrollkästchen „Unbekannte Ports anzeigen“, der gespeicherte Anschluss (gilt immer) und die Schalter `allowIdentityChange` und `allowDeviceKeyChange`. Sound/Servo, S88 Gateway und Zugzielanzeiger stehen als `devices` in `Lichtmaschinen_prop.json`.

**Abfrage.** Die Geräteliste fragt nur `~MLLINFO`, einen Nano nur mit `#?`. Der Nano blinkt mit 50 Baud ohne DTR-Puls. Die Bootloader-Abfrage (Reset) läuft erst bei OK.

**Identitätswechsel.** Eine bestätigte Wahl eines anderen MobaLedLib-Geräts sperrt beim Hochladen nicht noch einmal.

**Bei der Übernahme geändert (M07_COM_Port_New 1.37):**
- Die Frist von 100 ms für die Antwort des Nano gilt nur unter Windows. Unter Linux und macOS setzt der Treiber DTR beim Öffnen kurz selbst, der Nano startet neu und antwortet erst nach dem Bootloader. Dort gelten wieder 1,5 s wie bisher.
- Die Bestätigung gilt nur, solange das Blatt dasselbe Board hat.

Geprüft: 132 Testdateien im Cloud-Container, 3 schlagen dort wie bisher fehl (englische Texte, tkinter). Die Auswahl lief im Browser unter Linux mit sechs nachgebildeten Geräten (Nano, ESP32, Pico, Servo, Zugzielanzeiger, unbekannt): Liste, „Unbekannte Ports anzeigen“, Umstellen auf ESP32, Sicherheitsabfrage und `~MLLIDENT`. Nicht geprüft: echte Hardware, Windows, macOS.

Für das nächste Release in die Checkliste:
- Nano, Windows und Raspberry Pi/Linux: Geräteauswahl öffnen. Der Nano steht mit Typ und Version in der Liste und blinkt. Unter Windows startet er dabei nicht neu.
- Nano, OK: Der Bootloader wird erst jetzt geprüft, das Ergebnis steht im Protokoll, das Hochladen gelingt.
- ESP32 und Pico: Das Gerät steht mit Typ und Version in der Liste, die LEDs des gewählten Geräts blinken.
- „Unbekannte Ports anzeigen“: Geräte anderer Hardware erscheinen in ihrer Gruppe. Bei OK fragt das Programm nach dem Gerät und stellt das Blatt um.
- Sound/Servo-Modul bei Blatt Pico oder Zugzielanzeiger bei Blatt ESP32 wählen: Die Sicherheitsabfrage nennt das gesuchte Gerät, danach folgt keine zweite Sperre „Gerätetyp passt nicht zum Blatt“.
- „Pico Firmware installieren“: Pico-Geräte stehen in der Liste, das gewählte blinkt.

| Datei | Version | Änderung |
|---|---|---|
| `_web/web_device_rules.py` | 1.00 | neu, die Regel der Geräteauswahl |
| `_web/web_form_comport.py` | 1.63 | `SelectDevice`, Bootloader-Abfrage erst bei OK, Bild und Blinken nach dem gewählten Gerät |
| `_web/web_startpage.py` | 1.21 | `load_devices`, `device_for_identity`, `hardware_platform_of` |
| `proggen/M07_COM_Port_New.py` | 1.37 | schonende Abfrage; Frist je Betriebssystem, Bestätigung je Board |
| `proggen/M08_ARDUINO.py` | 1.61 | bestätigter Identitätswechsel sperrt nicht noch einmal |
| `csv/Lichtmaschinen_prop.json` | 1.18 | andere Geräte als `devices` |
| `csv/Web_Languages.csv` | – | 1 neuer Text in 7 Sprachen |
| Tests | – | neu: `test_geraete_auswahl.py`, `test_geraete_identity.py`, `test_geraetesuche_info.py` 1.01; angepasst: `test_geraetetyp.py` 1.03, `test_hardware_type.py` 1.08, `test_pico_device_dialog.py` 1.05, `test_hardware_dialog.py`, `test_firmware_local_zip.py` |
| `webmobaledlib.py` | 6.59 | VERSION, REQUIRED_FILES, History |

## 6.58 (2026-12-23): WLAN und OTA für V4.0.1 (Issue 245, zurückgestellte Punkte aus der Pi-Analyse)

- **Ausgeschaltete LichtMaschine im WLAN (Issue 245):** Beim Ausschalten kommt weder FIN noch RST an, der Verbindungsknopf blieb grün. `watch_socket` schaltet TCP-Keep-Alive ein (nach 5 s, alle 2 s, 5 Versuche) und setzt eine Frist von 15 s für unbestätigte Daten (`TCP_USER_TIMEOUT` unter Linux, `TCP_MAXRT` unter Windows, `TCP_RXT_CONNDROPTIME` unter macOS), denn das Keep-Alive ruht, solange gesendete Daten (Testtasten) offen sind. Danach greift der vorhandene Weg `_connection_lost`. Der Pico-Weg über `telnetlib` meldet den Verlust jetzt ebenfalls. Es wird nicht automatisch neu verbunden.
- **Abgebrochene OTA-Übertragung:** Im Log eines Testers (Pi 4B, 6.49) brachen 7 von 9 Übertragungen mittendrin ab. `headless_esp32_ota.upload` wiederholt nur bei „Error Uploading“, höchstens zweimal, nach 5 s Pause. Falsches Passwort oder keine Antwort werden nicht wiederholt. Ist Port 32323 unter Linux noch belegt (TIME_WAIT), nimmt `back_port` 32324 oder 32325.
- **Firmware:** `ArduinoOTA.setTimeout(3000)` statt 1 s je Block. Wirkt erst, wenn die neue Firmware einmal auf dem ESP32 ist.

Geprüft: Verlust der Verbindung unter Linux mit gesperrtem Port nachgestellt, erkannt nach 15 s im Leerlauf und beim Senden. 129 Testdateien im Cloud-Container, 3 schlagen dort fehl, genauso auf 6.55. `setTimeout` steht in ArduinoOTA von Arduino-ESP32 2.0.17 und 3.0.7. Nicht geprüft: Windows, macOS, Firmware-Build, Hardware.

Für das nächste Release in die Checkliste:
- ESP32 oder Pico über WLAN verbinden und ausschalten, einmal ohne und einmal mit gedrückten Testtasten: Nach etwa 15 s erscheint „Verbindung verloren“ und der Knopf wird rot (Windows und Linux).
- WLAN-Verbindung 10 Minuten ohne Bedienung offen lassen: Sie bleibt bestehen.
- ESP32 über WLAN bei schwachem Empfang übertragen: Nach einem Abbruch startet ein neuer Versuch von selbst.
- ESP32 über WLAN mit falschem Passwort übertragen: Es gibt nur einen Versuch.

| Datei | Version | Änderung |
|---|---|---|
| `_web/web_serial.py` | 1.48 | `watch_socket`, Verlust beim Telnet-Empfang |
| `headless/headless_esp32_ota.py` | 1.24 | Wiederholung, `back_port` |
| `LEDs_AutoProg/ESP32Extensions.h` | 1.04 | `setTimeout(3000)` |
| `csv/Web_Languages.csv` | – | 1 neuer Text in 7 Sprachen |
| `test_wlan_verlust.py` | 1.00 | neu, 8 Tests |
| `webmobaledlib.py` | 6.58 | VERSION, REQUIRED_FILES, History |

## 6.57 (2026-12-23): Bedienung für V4.0.1 (Pull Requests 279, 280 von Jueff, 289, 291 von moosbewohner, Issue 258)

- **Fortschrittsleiste (PR 280):** Das Fenster „Kompilieren und Hochladen“ liest den Fortschritt aus der Ausgabe von esptool, avrdude und espota und zeigt ihn als Leiste, am Ende grün oder rot. Bei der Übernahme neben PR 284 umnummeriert (`web_log.py` 1.23); die Leiste einer neu geladenen Seite wird nicht mehr angefasst.
- **Serieller Monitor (PR 279, Issue 258):** Knopf „Reset auslösen“ für Nano/Uno (DTR) und ESP32 (RTS), nur bei USB. Neu der Haken „Automatisch scrollen“ (Vorgabe an). `ui.log` folgt nur, wenn die Anzeige genau am Ende steht, und lässt sich nicht abschalten; deshalb die eigene Anzeige `MonitorLog`.
- **Timeline Editor (PR 291):** Der Simulator rechnet die 16-ms-Schritte von `PF_SLOW` in Millisekunden zurück. Das Häkchen „¼ Geschwindigkeit“ entfällt, die automatische Zeitbasis bleibt. Farbige Schrittköpfe, lesbare Tabellen in beiden Dunkelmodi, Löschen von Main aus.
- **„Bitte warten“ (Ergänzung zu PR 291):** Der Hinweis erscheint bei gewöhnlichen Aktionen erst nach 0,5 s, sonst würde er bei jedem Klick auf eine Zelle aufblitzen. Wartet ein Dialog auf den Anwender, tritt er zurück (`web_dialogs.dialogs_waiting`).
- **Zugzielanzeiger (PR 289, Issue 272):** gemeinsame Werkzeugleiste, Suchfeld neben den Bahnhofsreitern, beide Dunkelmodi, Spaltenbreiten mit Nachkommastellen.

Geprüft: 128 Testdateien unter Linux im Cloud-Container; 3 schlagen dort fehl, genauso auf 6.55. Serieller Monitor im Browser (Chromium) mit NiceGUI 4.2.0 und 3.19.0: Scrollen an und aus, Reset-Meldung. Nicht geprüft: Hardware, Firmware-Build, Timeline Editor und Zugzielanzeiger im Browser.

Für das nächste Release in die Checkliste:
- Setup übertragen mit vollem Upload (Pico, ESP32, Nano): Die Leiste läuft bis 100 % und wird grün, bei einem Fehler rot. Beim schnellen Update und bei „Schon übertragen“ erscheint keine Leiste.
- Serieller Monitor an Nano und ESP32: „Reset auslösen“ startet das Gerät neu, die Startmeldung erscheint. Bei Pico und WLAN fehlt der Knopf.
- Serieller Monitor: Mit „Automatisch scrollen“ bleibt die neueste Meldung sichtbar, ohne Haken bleibt die Anzeige stehen.
- Timeline: Schritte mit 1.000, 60.000, 70.000 und 1.048.560 ms simulieren, die Dauer stimmt. Ein Muster mit `PF_SLOW` importieren und simulieren.
- Timeline in „Dunkel“ und „Dunkel mit Tabelle“: Werte und Farbverläufe sind lesbar.
- Timeline: Beispiele und ZIP laden, auch abbrechen: „Bitte warten“ verschwindet danach und liegt nicht über einem Dialog.
- Zugzielanzeiger: Werkzeugleiste wie im Programm Generator, Suche neben den Bahnhofsreitern, Spaltenbreiten bleiben nach Neustart erhalten.

| Datei | Version | Änderung |
|---|---|---|
| `_web/web_log.py` | 1.23 | Fortschrittsleiste |
| `_web/web_serial.py` | 1.47 | `reset_kind`, `reset_device` |
| `_web/web_serial_page.py` | 1.09 | Reset-Knopf, automatisches Scrollen |
| `_web/timeline_editor.py` | 1.11 | Schrittköpfe, Dunkelmodi, Häkchen entfernt |
| `_web/web_pattgen.py` | 1.29 | Ladeanzeige |
| `_web/web_timeline.py` | 1.16 | Löschen von Main aus |
| `_web/web_dialogs.py` | 1.22 | `dialogs_waiting` |
| `_web/web_zugziel.py` | 1.01 | Werkzeugleiste, Dunkelmodi |
| `headless/headless_zugziel.py` | 1.01 | Spaltenbreiten |
| `headless/headless_pattern_test.py` | 1.01 | Zeitbasis `PF_SLOW` |
| `csv/Web_Languages.csv` | – | 7 neue Texte in 7 Sprachen |
| `images_btn/Examples_load.png` | – | neues Symbol |
| `test_*.py` | – | neu: `test_log_progress`, `test_monitor_reset`, `test_pattern_test_timebase`, `test_timeline_delete_main`, `test_timeline_import_loading`, `test_zugziel_toolbar`; 3 angepasst |
| `webmobaledlib.py` | 6.57 | VERSION, REQUIRED_FILES, History |

## 6.56 (2026-12-23): Korrekturen für V4.0.1 (Pull Requests 275, 276, 277, 278, 281, 284, 287 von Jueff)

Anlass: erste Version für V4.0.1 (Umfang von Harold am 2026-12-23 festgelegt).

- **Log-Fenster (PR 284):** `WebLog` behielt nach dem Neuladen der Seite Dialog und Zeilen der gelöschten Seite, das Fenster „Kompilieren und Hochladen“ blieb unsichtbar. `_show_async` legt es jetzt für die neue Seite neu an.
- **Blattwechsel nach dem Hochladen (PR 281):** `connect_after_upload` merkt sich das Blatt. Wurde es während des Wartens gewechselt, verbindet es mit dem Gerät des neuen Blatts (`_connect_for_sheet`). `_start_sheet_conn` führt die Anpassung im Kontext der Seite aus (vorher „The current slot cannot be determined“). Die Zeilenmarken des PR (v6.53) sind auf v6.56 umgestellt.
- **Simulator (PR 287, Forum PeterVT11):** Der Tag/Nacht-Zeitgeber zählte ungefähr ab PC-Start und holte dauernd auf; er zählt jetzt ab Simulatorstart. Erneutes Öffnen setzt Uhrzeit und Extensions zurück. P_Schedule beendet eine Phase auch dann, wenn keine LED zu schalten war (`EndPhase`).
- **WLAN-Suche über USB (PR 278):** Vor dem Scan STA-Modus, bei Fehler `WiFi.disconnect()` und zweiter Versuch. Danach verbindet sich der ESP32 nicht von selbst neu, die Zugangsdaten bleiben gespeichert.
- **Schnelles Update (PR 277):** Die Startmeldung mit Datum und Uhrzeit steht in der Konfigurationsdatei. `stable_blob_crc` und `_LAST_SENT` vergleichen ohne den Zeitstempel. Der Speicher gilt nur bis zum Programmende.
- **Temp-Ordner (PR 275):** `headless_tempdir` legt einen Ordner je Programmlauf an und löscht ihn beim Beenden, Reste nach 24 Stunden.
- **Firmware-Build-Test (PR 276):** Jede Konfiguration wird nur mit der passenden Platine gebaut. `Test_102b` heißt jetzt `ESP32S3_Test_102b`, neu `ESP32_Test_102b`.

Geprüft: 122 Testdateien unter Linux im Cloud-Container (ohne Firmware-Build). 3 schlagen dort fehl, genauso auf 6.55 (englische Texte, `tkinter`). Der Simulator-Test baut mit g++ wirklich. Nicht geprüft: Firmware-Build, Hardware, Browser.

Für das nächste Release in die Checkliste:
- Setup übertragen, Seite neu laden, erneut übertragen: Das Fenster „Kompilieren und Hochladen“ erscheint beide Male.
- ESP32-Blatt mit WLAN-Ziel übertragen und innerhalb von 10 s auf ein Pico-Blatt wechseln: Verbindung mit dem Pico, keine Typwarnung.
- Simulator mit DayAndNightTimer 2 Minuten und P_Schedule: Ein Tag dauert rund 2 Minuten, nach erneutem Öffnen beginnt die Zeit um 12:00.
- P_Schedule auf Hardware einen Tag durchlaufen lassen: Alle LEDs schalten zu ihren Zeiten.
- WLAN-Suche über USB an einem ESP32, der schon mit dem WLAN verbunden ist: Die Netzwerke erscheinen.
- Setup übertragen, eine Minute warten, ohne Änderung erneut übertragen (ESP32, Pico): Meldung „schon aktuell“. Danach eine Zeile ändern: Es wird übertragen.
- Nach Download, Upload und Timeline-Export das Programm beenden: Im Temp-Ordner bleibt kein `mll_run_…`.

| Datei | Version | Änderung |
|---|---|---|
| `_web/web_log.py` | 1.22 | Fenster nach dem Neuladen neu anlegen |
| `_web/web_dialogs.py` | 1.21 | Temp-Ordner über `headless_tempdir` |
| `headless/headless_tempdir.py` | 1.00 | neu |
| `headless/headless_pattgen.py` | 1.24 | Temp-Ordner über `headless_tempdir` |
| `headless/headless_dyn_config.py` | 1.14 | `stable_blob_crc` |
| `proggen/M42_Dyn_Config.py` | 1.21 | `_LAST_SENT` |
| `simulator_linux/sim_ext_gen.py` | 1.02 | Zeitgeber, Zurücksetzen |
| `libraries/P_ScheduleMLX` | 0.35 | Phasenwechsel, `setup()` |
| `libraries/P_ScheduleDuoMLX` | 0.28 | `setup()` |
| `LEDs_AutoProg/ESP32WifiUsb.h` | 1.03 | WLAN-Scan |
| `test_firmware_build.py` | 1.01 | Konfigurationen je Platine |
| `testConfigurations/` | – | `ESP32S3_Test_102b`, `ESP32_Test_102b` statt `Test_102b` |
| `test_*.py` | – | neu: `test_web_log_reload`, `test_simulator_zeit`, `test_wlan_scan_mode`, `test_dyn_config_zeitstempel`, `test_tempdir`; 15 angepasst |
| `webmobaledlib.py` | 6.56 | Verbindung beim Blattwechsel, VERSION, REQUIRED_FILES, History |

## 6.55 (2026-12-23): Funktionserklärung auf kleinem Bildschirm lesbar

Anlass: Meldung eines Anwenders (Laptop mit 1366 x 768): Bei der Parametereingabe von `P_ScheduleDuoExtension` war die Funktionserklärung auf eine angeschnittene Zeile zusammengedrückt.

Ursache: Das Erklärungsfeld hat `overflow: auto` und durfte deshalb als einziges Element des Dialogs schrumpfen, sobald die Eingabefelder nicht mehr in die Fensterhöhe passten (von 140 auf 14 Pixel). Betroffen waren mindestens 36 Funktionen, zum Beispiel `PushButton_RGB_0_2`, `Servo5` und `Set_ColTab`. Mit `flex: none` behält das Feld seine Höhe (höchstens 14em), der Dialog scrollt als Ganzes.

Nebenbei: Bezeichnung „Letze Zielvariable“ in „Letzte Zielvariable“ korrigiert.

Geprüft: Dialog im Browser (Chromium) bei 1366 x 625, 1366 x 768 und 1920 x 950, normales und kompaktes Layout, NiceGUI 4.1.0 und 3.19.0. Nicht geprüft: auf einem echten Laptop.

Für das nächste Release in die Checkliste: Parametereingabe von `P_ScheduleDuoExtension` bei 1366 x 768 öffnen, die Erklärung ist lesbar und „Ok“ durch Scrollen erreichbar.

| Datei | Version | Änderung |
|---|---|---|
| `_web/web_form_other.py` | 1.28 | Funktionserklärung wird nicht mehr zusammengedrückt |
| `csv/Par_Description.csv` | – | „Letzte Zielvariable“ statt „Letze Zielvariable“ |
| `webmobaledlib.py` | 6.55 | VERSION, REQUIRED_FILES, History |

## 6.54 (2026-12-22): Meldung „Hochladen fehlgeschlagen“ nennt weitere ESP32-Anschlüsse und die Taste BOOT

Anlass: Meldung im Forum (Log eines Anwenders mit Version 4.67): „ESP32 lässt sich nicht verbinden“. Am PC steckten zwei Geräte mit CP210x-Chip. Im Blatt stand COM7, dort antwortete kein ESP32 („Failed to connect to ESP32: No serial data received“), die LichtMaschine hing an COM4. Die Prüfung des Gerätetyps kennt nur den USB-Chip und kann beide nicht unterscheiden.

Meldet esptool „Failed to connect to ESP32“, stehen in der Meldung „Hochladen fehlgeschlagen“ jetzt zusätzlich die weiteren Anschlüsse, die nach dem USB-Chip ein ESP32 sind (nur wenn es welche gibt), und der Hinweis auf die Taste BOOT. Der Ablauf des Hochladens ist unverändert, es wird kein Anschluss geöffnet und nichts umgestellt. Der benutzte Anschluss kommt aus der Ausgabe von esptool („Serial port COM7“). ESP32-Platinen mit CH340 oder FTDI gelten in der Erkennung als Nano und werden nicht genannt.

Geprüft: Test mit Beispielausgaben von esptool, Übersetzungen in allen Sprachen. Nicht geprüft: Dialog im Browser, Hardware.

| Datei | Version | Änderung |
|---|---|---|
| `proggen/M08_ARDUINO.py` | 1.60 | `ESP32_Connect_Failed`, `Upload_Port_From_Output`, `Other_ESP32_Ports`, `ESP32_Connect_Hints`; `Show_Upload_Failed` fügt die Hinweise ein |
| `csv/Web_Languages.csv` | – | 2 neue Texte in 7 Sprachen |
| `test_build_upload_failure.py` | 1.03 | 4 neue Tests zu den Hinweisen |
| `webmobaledlib.py` | 6.54 | VERSION, REQUIRED_FILES, History |
| `install/BETATEST_Checkliste.md` | 4.95 | Release V4.0.0: Punkte 632 bis 634 (6.53 und 6.54) |
| `install/ANLEITUNG_Installation.md` | 6.54 | Release V4.0.0: Datei-Version |
| `wiki/webmobaledlib/fehlersuche.txt` | 1.25 | „Failed to connect to ESP32“: falscher Anschluss bei mehreren Geräten |
| `wiki/webmobaledlib/seiten_update.txt` | 1.34 | Stand 6.54, Spalte bleibt „Seit Paket 6.35“ (12 von 42 Seiten) |

Checklistenpunkte beim nächsten Release:
- Zwei ESP32 (CP210x) anschließen, am eingetragenen Anschluss antwortet das Gerät nicht (zum Beispiel ein anderes Gerät mit CP210x). Setup übertragen. Erwartung: Die Meldung „Hochladen fehlgeschlagen“ nennt den anderen Anschluss und die Taste BOOT.
- Dasselbe mit nur einem Gerät. Erwartung: Die Meldung nennt nur die Taste BOOT, keinen weiteren Anschluss.

Erledigt mit Release V4.0.0 (Punkte 633 und 634, Wiki-Seite `fehlersuche.txt` ergänzt).

**Release V4.0.0-6.54** (2026-12-22): `Release_Stand_6.54.zip` mit `tools/release_bauen.py`, Vorpaket Release 6.52. Enthält 6.53 und 6.54. Der Name wechselt von „V3.6.0-…“ zu „V4.0.0-…“ (Harold). Die Bibliothek MobaLedLib und die Startmeldung der Firmware bleiben auf Harolds Wahl bei 3.6.0. Der Forum-Text fasst alles seit 6.44 zusammen, weil 6.46, 6.49 und 6.52 auf GitHub nur als Test-Release stehen. Gebaut im Cloud-Container (pandoc, wkhtmltopdf). Nicht enthalten: die offenen Pull Requests 275 bis 281 und 284 von Jueff.

---

## 6.53 (2026-12-21): ESP32 antwortet nach dem OTA-Ende nicht mehr über WLAN bis zum Neustart (Pull Request 273)

Pull Request 273 (Jueff). Anlass: Nach einem OTA-Upload auf einen ESP32, der zuvor mit klassischer Firmware lief, brach die Übertragung der Konfiguration mit „Fehler vom Geraet: MLLCFG not supported“ ab; der zweite Upload funktionierte. Ursache: Die neue Firmware war schon im Flash, das Gerät aber noch nicht neu gestartet (Neustart 250 ms nach dem OTA-Ende), es antwortete also noch die alte Firmware. Seit Issue 239 (6.46) gilt „MLLCFG not supported“ als endgültig und wird nicht mehr wiederholt; vorher verdeckten die drei Versuche mit 1 s Pause den Fehler. Technisch: `MllDevicePoll()` läuft in `MLLMainLoop()` auf dem `MLLTask`, das OTA-Ende (`delay(250)`, `ESP.restart()`) in `loopESP32Extensions()` auf dem anderen Kern; `isInOTA` und `otaRestartPending` hielten nur diesen Kern an. Derselbe Wettlauf steht im Tester-Log zu 6.51 („passt nicht, ganzes Programm“). Umsetzung: `MLLMainLoop()` schließt während eines OTA-Updates und bis zum Neustart die WLAN-Verbindung (Port 2323) und beantwortet keine Anfragen; `otaRestartPending` ist `std::atomic<bool>`. Das Studio versucht nach dem Flashen ohnehin 30 s lang neu zu verbinden (`M42_Dyn_Config._send_config`), die Sperre führt dort nur zu weiteren Versuchen. Keine Änderung an Python-Abläufen.

Einschränkung: Die Korrektur wirkt erst, wenn die neue Firmware im Gerät ist. Beim ersten OTA von einer älteren Firmware kann der Fehler noch einmal auftreten. Eine Wiederholung nach dem Flashen im Studio (M42) ist bewusst nicht enthalten (Harold: nur PR 273). Geprüft von Harold am 2026-12-22: Firmware-Build und ESP32 mit zwei OTA-Durchgängen, beides erfolgreich.

| Datei | Version | Änderung |
|---|---|---|
| `LEDs_AutoProg/LEDs_AutoProg.ino` | OTAEnde 1.00 | `MLLMainLoop()` schließt den Client und ruft `MllDevicePoll()` nicht auf, solange `isInOTA \|\| otaRestartPending` gilt (Zeilen mit `// v6.53`) |
| `LEDs_AutoProg/ESP32Extensions.h` | 1.03 | `otaRestartPending` ist `std::atomic<bool>`; alte Zeile als Kommentar `(entfallen)` |
| `webmobaledlib.py` | 6.53 | VERSION, History |

Checklistenpunkte beim nächsten Release (erledigt mit Release V4.0.0, Punkt 632):
- ESP32 OTA, Programm und Konfiguration: Firmware mit diesem Stand einmal hochladen, danach eine geänderte Konfiguration über WLAN hochladen, bei der das Programm neu übertragen wird (zum Beispiel anderes Display oder andere Optionen). Erwartung: Das Programm wird hochgeladen und die Konfiguration anschließend ohne Fehlermeldung übertragen, auch beim ersten Versuch.

---

## 6.52 (2026-12-21): Nano/Mini-Bootloader beim Hochladen, Erst-Firmware antwortet auf ~MLLINFO, Typ-Spalte der Geräteauswahl (Pull Requests 263, 265, 266)

Pull Request 263 (Jueff). Anlass: Mit einer LichtMaschine Mini und einem Arduino Nano schlug das Hochladen mit „avrdude: not in sync“ fehl (derselbe Befund steht im Tester-Log aus 6.51 für den Classic). Ursache: Beim Wechsel von Classic auf Mini bleibt die Board-Option der alten Nano-Variante erhalten (57600 Baud, alter Bootloader). Beim Hochladen wurde der Bootloader nicht geprüft, weil AutoDetect seit `M08_ARDUINO` 1.21 immer aus ist. Die Abfrage des Bootloaders wurde außerdem übersprungen, solange das Hauptprogramm den Anschluss offen hielt. Umsetzung: M08 prüft beim Hochladen für Nano (Classic, Mini) den Bootloader (57600 Baud alt, 115200 Baud neu, Full) und stellt die Board-Option passend ein (`Nano_Bootloader_Check_Needed`). Ein Uno wird nicht umgestellt, auch „Erkennen“ behält den Uno. „Suchen“ und ein Wechsel des LichtMaschinen-Typs trennen eine offene Verbindung, bevor die Geräteauswahl aufgeht (`_web_disconnect`). Die Meldungen nennen den Knopf „Suchen“ unter Hardware Optionen statt des entfallenen Schalters alt/neu (3 Texte in `Web_Languages.csv` neu gefasst). Nicht geprüft: echte Hardware (Nano, Mini, Uno). Offen: Ob es Unos mit altem Bootloader (57600 Baud) gibt; der Uno-Hinweis in `Web_Languages.csv` nennt noch „im Reiter LichtMaschine der Optionen“.

Pull Request 265 (Jueff). Anlass: Die minimale WLAN-Firmware (Erst-Firmware per USB, Reiter OTA) beantwortete `~MLLINFO` nicht, die Geräteauswahl zeigte „keine Antwort“. Ursache: `MllAdminReceive` und `MllInfoReply` sind nur mit `MLL_DYNAMIC_CONFIG` oder `MLL_IDENTIFY` aktiv, der Minimal-Header enthielt beides nicht. Umsetzung: Der Header enthält `MLL_FW_VERSION` (Programmversion, von `webmobaledlib.py` übergeben) und `MLL_IDENTIFY`. Für `~MLLIDENT` liegt auf LED-Kanal 7 ein zweites Pixel (Pin 0, ESP32-S3: Pin 13) mit `MLL_STATUS_LED_OFFSET 1`, `NUM_LEDS 2`. Nicht geprüft: Firmware-Build, Antwort und Blinken am echten ESP32 und ESP32-S3. Hinweis: Pin 0 ist am ESP32 ein Boot-Strapping-Pin (der Generator belegt ihn genauso); die Heartbeat-LED bleibt auch beim ESP32-S3 auf Pin 27 (wie bisher).

Pull Request 266 (Jueff). In der Geräteauswahl war die Spalte „Typ“ 90 px breit, lange Typnamen (ESP32-S3, ZUGZIELANZEIGER) überdeckten die Portnummer. Die Spalte ist jetzt 160 px breit (Kopf- und Datenzeilen gleiches Raster).

Nicht übernommen: Pull Request 267 (einheitliche Geräteauswahl, Teil von Issue 264), auf Harolds Wahl bis nach V4.0.0 zurückgestellt.

| Datei | Version | Änderung |
|---|---|---|
| `proggen/M08_ARDUINO.py` | 1.59 | Bootloader-Prüfung beim Hochladen für Nano (Classic, Mini), Hinweistexte, `Nano_Bootloader_Check_Needed` (PR 263) |
| `_web/web_form_options.py` | 1.100 | Erkennen behält den Uno; Suchen und Typwechsel trennen eine offene Verbindung (`_web_disconnect`) (PR 263) |
| `_web/web_tabs.py` | 1.50 | Hinweis zur Einstellung „Bootloader des Nano beim Prüfen erkennen“ neu formuliert (PR 263) |
| `csv/Web_Languages.csv` | – | 3 Texte neu gefasst (PR 263) |
| `test_mini_bootloader.py` | 1.00 | Neu: Tests der Bootloader-Prüfung ohne Hardware (PR 263) |
| `headless/headless_esp32_ota.py` | 1.23 | Minimal-Header mit `MLL_FW_VERSION`, `MLL_IDENTIFY`, Status-LED-Pixel; `minimal_header(version)` (PR 265) |
| `test_minimal_header.py` | 1.01 | Zwei neue Tests (PR 265) |
| `_web/web_form_comport.py` | 1.62 | Typ-Spalte 160 px statt 90 px (PR 266) |
| `webmobaledlib.py` | 6.52 | `minimal_header` bekommt die Programmversion (PR 265); VERSION, REQUIRED_FILES, History |
| `install/BETATEST_Checkliste.md` | 4.94 | Release 6.52: Punkte 625 bis 631 (6.50 bis 6.52) |
| `install/ANLEITUNG_Installation.md` | 6.52 | Release 6.52: Datei-Version |
| `wiki/webmobaledlib/fehlersuche.txt` | 1.24 | „Hochladen: Keine Antwort“ (not in sync): Bootloader-Prüfung beim Hochladen mit Nano seit 6.52 |
| `wiki/webmobaledlib/pg_arduino.txt` | 1.29 | dasselbe in der Fehlertabelle |
| `wiki/webmobaledlib/wz_programm_einstellungen.txt` | 1.30 | Bootloader des Nano: Prüfung auch beim Suchen und Hochladen, Uno bleibt Uno |
| `wiki/webmobaledlib/seiten_update.txt` | 1.33 | Stand 6.52, Spalte bleibt „Seit Paket 6.35“ (12 von 42 Seiten) |

Checklistenpunkte beim nächsten Release:
- Mini mit Nano (Umstellung von Classic): Classic mit Nano auf Mini umstellen, Programm hochladen. Erwartung: kein „not in sync“, in Hardware Optionen steht der passende Bootloader.
- Uno hochladen: Blatt mit Uno, Programm hochladen. Erwartung: Die Einstellung bleibt Uno.
- Suchen bzw. Typwechsel bei offener Verbindung: Erwartung: Die Verbindung wird vor der Geräteauswahl getrennt.
- Minimale WLAN-Firmware per USB hochladen, Geräteauswahl öffnen. Erwartung: Das Gerät erscheint als LichtMaschine mit Plattform und Version (ESP32 und ESP32-S3); beim Markieren blinken die Status-LEDs der Hauptplatine.
- Geräteauswahl mit Geräten verschiedener Typen (Unbekannte Ports anzeigen): Der Typ steht in einer Zeile und überdeckt nicht die Spalte „Port“.

Erledigt mit Release 6.52 (Punkte 627 bis 631).

**Release 6.52** (2026-12-21, Test-Release): `Release_Stand_6.52.zip` mit `tools/release_bauen.py`, Vorpaket Release 6.49. Enthält 6.50, 6.51 und 6.52. Die offenen Checklistenpunkte aus 6.50 und 6.51 stehen als Punkte 625 und 626. Die Wiki-Spalte bleibt „Seit Paket 6.35“. Gebaut im Cloud-Container (pandoc, wkhtmltopdf).

---

## 6.51 (2026-12-20): OTA-Fehlerzeile in der Logdatei

Anlass: Log eines Testers (Raspberry Pi 400 und Pi 4B, 6.49). Am Pi 4B brachen 7 von 9 OTA-Uploads zum ESP32 mitten in der Übertragung ab (0 bis 58 %). In der Logdatei stand danach nur „Uploading……“, weder die Fehlerzeile von espota noch „OTA-Upload fehlgeschlagen.“. Ursache: `headless_esp32_ota.upload` gibt die Ausgabe mit `strip()` zurück, sie endet also ohne Zeilenende; `M08_ARDUINO` schrieb sie und das Ergebnis ohne Zeilenende ins Protokollfenster. `web_log` schreibt eine Zeile erst beim Zeilenende in die Logdatei, die letzte Zeile (`[ERROR]: Error Uploading`) und das Ergebnis blieben deshalb hängen. Bei Erfolg standen sie zusammengeklebt („SuccessOTA-Upload erfolgreich.“) erst später im Log. Jetzt bekommen die Meldung „Firmware wird per WLAN übertragen …“, die espota-Ausgabe, der Firewall-Hinweis und das Ergebnis je ein Zeilenende. Keine Änderung am Ablauf des Uploads (Harold: vor V4.0.0 keine Änderungen an zentralen Abläufen).

Ursache der Abbrüche selbst (nicht geändert, für später): espota bricht ab, wenn das ESP32 10 s kein OK schickt; ArduinoOTA im ESP32 wartet je Block nur 1 s (3 Wiederholungen). Die Daten kamen nur mit 11 bis 28 KB/s an, der Datenstrom zwischen Pi 4B und ESP32 stockt (WLAN-Stromsparmodus des Pi oder Last). Weitere Befunde aus dem Log, nicht umgesetzt: Nach einem gelungenen OTA fragt `M42.After_Full_Flash` (WLAN) sofort nach und bekommt noch die Antwort der alten Firmware („passt nicht, ganzes Programm“); beim Classic fand die Prüfung einen Optiboot 4.4 mit 115200 Baud, hochgeladen wurde mit `nano_old` (avrdude: not in sync); die Firmware aus Blatt DCC_PICO_RC5 stürzt auf dem ESP32 ohne Konfiguration in einer Schleife ab (Interrupt-Watchdog). Vorschläge: automatische Wiederholung des OTA, `ArduinoOTA.setTimeout`, Warten auf den Neustart, Hinweis bei abweichender Bootloader-Baudrate.

| Datei | Version | Änderung |
|---|---|---|
| `proggen/M08_ARDUINO.py` | 1.58 | OTA-Upload per WLAN: Meldung, espota-Ausgabe, Firewall-Hinweis und Ergebnis mit Zeilenende |
| `test_ota_log_zeilen.py` | 1.00 | Neu: schickt die OTA-Ausgaben durch das echte Protokollfenster und prüft die Zeilen der Logdatei (4 Tests) |
| `webmobaledlib.py` | 6.51 | VERSION, REQUIRED_FILES, History |

Checklistenpunkt beim nächsten Release (erledigt mit Release 6.52, Punkt 626): ESP32 per WLAN mit absichtlich gestörtem OTA (ESP32 während des Uploads ausschalten); Erwartung: in `webmobaledlib.log` stehen „Error Uploading“ und „OTA-Upload fehlgeschlagen.“ in eigenen Zeilen.

---

## 6.50 (2026-12-20): Zugzielanzeiger-Firmware unter Linux kompilierbar (Pull Request 260)

Anlass: Pull Request 260 von moosbewohner. Der ESP32-Build des Zugzielanzeigers brach unter Linux mit `fatal error: Wstring.h: No such file or directory` ab. Der Arduino-Header heißt `WString.h`; Windows unterscheidet bei Dateinamen nicht zwischen Groß- und Kleinschreibung, Linux schon. Der Include ist korrigiert. Keine Änderung an Firmwarelogik, Gerätekennung oder Netzwerkfunktionen. Der Fehler entsteht beim Kompilieren und betrifft USB- und WLAN-Übertragung gleichermaßen. Getestet von moosbewohner: Stationsbuild in einer Linux-VM (PlatformIO espressif32 6.9.0) erfolgreich, Tests `test_zugziel*.py` unter Windows grün; kein Hardwaretest. Hinweis: `libraries/MobaLedLib/src/Serial_Inputs.h` enthält denselben Schreibfehler, wird aber von keinem Build eingebunden (Datei der MobaLedLib, nicht geändert).

| Datei | Version | Änderung |
|---|---|---|
| `zugzielanzeiger/firmware/src/Dprintf.h` | 1.01 | `#include <WString.h>` statt `<Wstring.h>`, Versionskopf |
| `webmobaledlib.py` | 6.50 | VERSION, REQUIRED_FILES, History |

Checklistenpunkt beim nächsten Release (erledigt mit Release 6.52, Punkt 625): Zugzielanzeiger unter Linux: Stationsprojekt neu erzeugen und Firmware kompilieren; Erwartung: kein Fehler zu Wstring.h, Firmware wird erstellt.

---

## 6.49 (2026-12-20): Neue Versionen P_Schedule 0.34 und P_ScheduleDuo 0.27 (Issue 254)

Anlass: Issue 254, neue Versionen der Extensions von Peter (P_Schedule, P_ScheduleDuo). Harold hat sie in seinen Ordner `libraries/P_ScheduleMLX` und `libraries/P_ScheduleDuoMLX` kopiert und getestet. Übernommen aus Harolds Ordner. Nicht übernommen: die alte Datei `P_ScheduleMLX/P_ScheduleMLX.h` im Hauptordner der Extension (Stand 0.21, die gültige liegt unter `src/`) und `.gitattributes`. Die neue `P_ScheduleDuoMLX/MobaLedLib.properties` hatte die Angabe `"simulator": true` (eingetragen in 6.28, PR 159) nicht mehr; wieder eingetragen. Die Datei ist kein strenges JSON (Kommas), wird aber von `HE.load_properties` gelesen. Simulator-Bau mit beiden Extensions (g++, Linux) übersetzt fehlerfrei. Grundlage für die Firmware ist die `LEDs_AutoProg.ino` aus PR 213 (seit 6.38 enthalten).

| Datei | Version | Änderung |
|---|---|---|
| `libraries/P_ScheduleMLX/` (`src/P_ScheduleMLX.h`, `library.properties`, `MobaLedLib.properties`, `README.md`, `P_Schedule.pdf`) | 0.34 | neue Version von Peter |
| `libraries/P_ScheduleDuoMLX/` (`src/P_ScheduleDuoMLX.h`, `library.properties`, `MobaLedLib.properties`, `README.md`, `P_ScheduleDuo.pdf`) | 0.27 | neue Version von Peter, `"simulator": true` wieder eingetragen |
| `webmobaledlib.py` | 6.49 | VERSION, History |
| `install/BETATEST_Checkliste.md` | 4.93 | Release 6.49: Punkte 614 bis 624 (6.47 bis 6.49) |
| `install/ANLEITUNG_Installation.md` | 6.49 | Release 6.49: Datei-Version |
| `wiki/webmobaledlib/werkzeuge.txt` | 1.17 | Reiter Zugzielanzeiger (6.47) |
| `wiki/webmobaledlib/wz_programm_einstellungen.txt` | 1.29 | Spezialeinstellung Zugzielanzeiger anzeigen (6.47) |
| `wiki/webmobaledlib/erweiterungen.txt` | 1.06 | P_Schedule 0.34, P_ScheduleDuo 0.27 (6.49) |
| `wiki/webmobaledlib/seiten_update.txt` | 1.32 | Spalte „Seit Paket 6.35“ (12 von 42 Seiten geändert oder neu), Hinweis auf die Symbole von 6.48 |

Checklistenpunkte beim nächsten Release: P_Schedule und P_ScheduleDuo auf Nano, ESP32 und Pico übertragen und Schaltzeiten prüfen; beide im Simulator. Erledigt mit Release 6.49 (Punkte 623 und 624).

**Release 6.49** (2026-12-20): `Release_Stand_6.49.zip` mit `tools/release_bauen.py`, Vorpaket Release 6.46. Enthält 6.47, 6.48 und 6.49. Die offenen Checklistenpunkte aus 6.47 stehen als Punkte 614 bis 621, 6.48 als 622. Die Wiki-Spalte bleibt „Seit Paket 6.35“ (Online-Wiki noch auf Stand 6.35). Gebaut auf Harolds PC (Windows) in einer eigenen Kopie von main; dort fehlen pandoc und wkhtmltopdf, daher wurden die beiden PDF mit markdown2 und Microsoft Edge (Drucken als PDF, A4, Ränder 15 mm) erzeugt, mit demselben Stil.

---

## 6.48 (2026-12-20): Neue Symbole für Setup übertragen und Setup simulieren

Anlass: Harold, neue Icons für die Knöpfe im Programm Generator (Buttons_new.zip). Gleiche Größe wie bisher (214 x 164, RGBA), keine Codeänderung. Das neue Symbol für Setup simulieren ist dasselbe wie `Timeline_simulate.png` (Timeline Editor).

| Datei | Version | Änderung |
|---|---|---|
| `images_btn/Btn_Send_to_ARDUINO.png` | – | neues Symbol Setup übertragen |
| `images_btn/Btn_Simulate.png` | – | neues Symbol Setup simulieren |
| `webmobaledlib.py` | 6.48 | VERSION, History |

---

## 6.47 (2026-12-20): Pull Requests 246 bis 250 (Jueff, moosbewohner)

Anlass: Harold, Pull Requests 246, 248, 249, 250 von Jueff und 247 von moosbewohner (alle auf main 6.46). Entscheidung von Harold: alle fünf übernehmen. Zusammengeführt in einem Sammel-PR.

- **PR 246 Testtasten ohne Simulator:** `IsSimulatorActive` und `SendToSimulator` prüfen nur noch, ob die Bibliothek geladen und das Simulatorfenster offen ist (kein Build-Check, kein DLL-Laden je Taste, vorher etwa 60 ms je Prüfung). `loaddll(win_dll)` lädt eine schon geladene DLL nicht erneut. „Simulator bauen fehlgeschlagen“ steht nur bei geänderter Ursache erneut im Log. Hinweis von Jueff: Ein Tester meldete danach, dass der Simulator nicht auf Testtasten reagierte; im Log sah es richtig aus, Ursache nicht gefunden. Beim Betatest prüfen.
- **PR 247 Zugzielanzeiger:** Optionaler Reiter „Zugzielanzeiger“ (rechts neben Serieller Monitor, Einstellung `ShowZugzielanzeiger`, Vorgabe aus; Schalter auch im Menü Werkzeuge). Mehrere Bahnhöfe mit eigenen Zugzielen, Gleiszuordnungen und Verbindungsdaten; PlatformIO-Build und Upload (USB, OTA) der eigenen ESP32-Firmware unter `zugzielanzeiger/firmware` (portiert aus raily74/MobaLedLib, LGPL; Schriften Public Domain bzw. orgdot). Die Firmware meldet `type=ZUGZIELANZEIGER platform=ZZA`; Plattform ZZA mit Bild in `csv/Lichtmaschinen_prop.json`. Speichern beim Reiterwechsel, Beenden und Strg+S; gemeinsamer Worker. **Neu für alle ESP32-Uploads:** vor USB-Upload (M08, `flash_usb`) und OTA-Upload fragt `headless_firmware_identity.ensure_target` die Gerätekennung ab (USB `~MLLINFO`, Zeitlimit 0,6 s; WLAN über den Gerätekanal, 1,5 s). Meldet das Gerät einen fremden Typ (z. B. Zugzielanzeiger), wird nicht übertragen; ohne Kennung (alte Firmware, Erstinstallation) läuft der Upload weiter. Doppelklick und Leertaste der Tabelle wirken nur noch im Programm Generator (Klasse `mll-proggen-grid`, `on_dblmacro` nur im Reiter pg). 217 neue Texte in sieben Sprachen. **Bei der Übernahme geändert:** Markierung `v6.42` der JavaScript-Zeilen in `v6.47`, alte Zeilen als Kommentar; Tests `test_quit_unchanged` und `test_symbol_doppelklick` an die neuen Namen angepasst; Konflikt in `Lichtmaschinen_prop.json` mit PR 250 gelöst.
- **PR 248 Protokoll Steuerleitungen:** `signal_text` hängt den Zusatz „ESP32 (übliche Schaltung): läuft“ nicht mehr an (er erschien auch bei Pico und Nano). `esp32_reset_hint` bleibt.
- **PR 249 CLAUDE.md:** `test_firmware_build.py` läuft nur beim Release oder von Hand.
- **PR 250 Bild Sound/Servo:** Plattform MLL512V1 bekommt `SoundServo_image.jpg` in der Geräteauswahl. Ob 2x3-Module dieselbe Plattform melden, ist nicht an Hardware geprüft.

| Datei | Version | Änderung |
|---|---|---|
| `proggen/M39_Simulator.py` | 1.17 | PR 246: Prüfung ohne Build-Check, DLL nicht erneut laden, Logmeldung einmalig |
| `test_simulator_pruefung.py` | 1.00 | PR 246: neu, 4 Tests |
| `_web/web_tabs.py` | 1.49 | PR 247: Reiter Zugzielanzeiger, Einstellung ShowZugzielanzeiger |
| `_web/web_zugziel.py`, `_web/web_zugziel_tools.py`, `_web/web_zugziel_messages.py` | 1.00 | PR 247: neu, Oberfläche, Steuerung-Menü, Meldungen |
| `headless/headless_zugziel.py`, `headless_zugziel_device.py`, `headless_zugziel_stations.py` | 1.00 | PR 247: neu, Daten, Header, Build, Upload, Geräteprotokoll, Bahnhöfe |
| `headless/headless_firmware_identity.py` | 1.00 | PR 247: neu, Gerätekennung vor dem Upload prüfen |
| `proggen/M08_ARDUINO.py` | 1.57 | PR 247: ESP32-Upload gesperrt, wenn das Gerät einen fremden Typ meldet |
| `headless/headless_esp32_ota.py` | 1.22 | PR 247: Gerätekennung vor USB- und WLAN-Upload |
| `csv/Lichtmaschinen_prop.json` | 1.17 | PR 247: Plattform ZZA; PR 250: Bild für MLL512V1 |
| `csv/Web_Languages.csv` | – | PR 247: 217 neue Texte (7 Sprachen) |
| `images/ZZA_image.png`, `images/SoundServo_image.jpg`, `images_btn/station_*.png`, `images_btn/zza_switch.svg` | – | PR 247, 250: neue Bilder |
| `zugzielanzeiger/…` (README, platformio.ini, src/*.ino, *.h) | 1.00–1.03 | PR 247: Firmware des Zugzielanzeigers |
| `serial_transport.py` | 1.04 | PR 248: `signal_text` ohne ESP32-Hinweis |
| `test_connection_signals.py` | 1.02 | PR 248: Erwartungen angepasst, neuer Test |
| `test_pico_device_dialog.py` | 1.03 | PR 247, 250: Plattform ZZA, Bild Sound/Servo |
| `test_firmware_identity.py`, `test_zugziel*.py` (12 Dateien) | 1.00 | PR 247: neu |
| `test_quit_unchanged.py` | 1.01 | Ersatz `zugziel_state` |
| `test_symbol_doppelklick.py` | 1.01 | Ersatz `tabs`, Ersatzzelle kennt `.mll-proggen-grid` |
| `../CLAUDE.md` | 1.03 | PR 249: Regel zu `test_firmware_build.py` |
| `webmobaledlib.py` | 6.47 | PR 247: Reiter, Menü, Speichern, Tabellenereignisse; VERSION, Kopf, REQUIRED_FILES |

**Geprüft (Cloud-Container, Linux, Python 3.13, ohne tkinter):** alle Testdateien außer `test_firmware_build`: gleiche Ergebnisse wie auf main 6.46, neu grün 11 Testdateien zum Zugzielanzeiger und `test_connection_signals`; `test_simulator_pruefung`, `test_firmware_identity` und `test_zugziel_platform` brauchen tkinter und liefen hier nicht (laut PRs unter Windows grün). Syntaxprüfung aller geänderten Python-Dateien. **Nicht geprüft:** Firmware-Build des Zugzielanzeigers, Hardware (Zugzielanzeiger, ESP32-Upload mit Gerätekennung über USB und WLAN, Sound/Servo/2x3), Windows, macOS, Raspberry Pi.

**Neue Punkte für die Betatest-Checkliste (beim nächsten Release):**
- Testtasten ohne Simulator (Blatt DCC): kein „Simulator bauen fehlgeschlagen“ im Log, Tasten ohne Verzögerung.
- Testtasten mit Simulator („Setup simulieren“): die LEDs im Simulator reagieren.
- Protokoll Steuerleitungen mit Pico und Nano: Zeilen enden mit DTR, RTS, CTS, DSR, RI, CD, ohne „ESP32 (übliche Schaltung)“.
- Sound-, Servo- und 2x3-Modul in der Geräteauswahl: Bild `SoundServo_image.jpg` erscheint.
- ESP32-LichtMaschine über USB und WLAN hochladen: Upload läuft wie bisher, nicht spürbar langsamer; mit angeschlossenem Zugzielanzeiger wird der LichtMaschinen-Upload gesperrt.
- Einstellung „Zugzielanzeiger anzeigen“: Reiter erscheint rechts neben Serieller Monitor; Bahnhof anlegen, Zugziele eintragen, speichern, Programm neu starten: Daten sind da.
- Doppelklick und Leertaste in der Tabelle des Programm Generators funktionieren wie bisher.

---

## 6.46 (2026-12-19): Issues 237 bis 239 von Jueff

Anlass: Harold, Issues 237, 238 und 239 von Jueff. Entscheidung von Harold: 239 und 238 umsetzen, bei 237 nur warnen (Mindestversion bleibt Python 3.10).

- **Issue 239 „MLLCFG not supported“ nicht wiederholen:** Meldet die LichtMaschine `~MLLERR MLLCFG not supported` (Firmware ohne `MLL_DYNAMIC_CONFIG`, Stub in `MLLAdminCommunication.h`), löst `Link.read` die neue Ausnahme `DynConfigNotSupported` (Unterklasse von `DynConfigError`) aus. `_try_config_once` fällt bei USB sofort zurück, über WLAN gibt es die Ausnahme an `_wlan_attempts` weiter, das sie nicht wiederholt (`_not_supported`). Meldung: „Die Firmware in der LichtMaschine unterstützt die schnelle Konfiguration nicht. Es wird das ganze Programm hochgeladen.“ Nach dem Flashen (After_Full_Flash über WLAN) nur die Fehlermeldung, kein zweites Flashen. Wiederholt wird weiter bei Verbindungsproblemen (keine Antwort, Zeitüberschreitung, OSError).
- **Issue 238 OTA-Fortschritt am Display:** Nur mit Display (`USE_UI`). `ArduinoOTA.onStart` zeigt „OTA-Update“ mit Balken bei 0 %, `onProgress` den Prozentwert (64-Bit-Rechnung, keine Division durch null), `onEnd` „Fertig, Neustart“, `onError` den Fehler (Passwort, Start, Verbindung, Empfang, Abschluss) für 4 s, dann die normale Anzeige. Gezeichnet wird nur bei geändertem Prozentwert, höchstens alle 250 ms, und nur die unteren fünf Kachelzeilen (`updateDisplayArea`), kein `delay()`. Während des Updates ruht die normale Anzeige (`otaActive`). Neue virtuelle Methoden `otaProgress`/`otaFinished` in `UserInterface`. Es gibt nur ArduinoOTA, keinen Web-Upload.
- **Issue 237 Python 3.10:** Die vier Installer warnen bei Python 3.10 (keine Sicherheitsupdates seit Oktober 2026), die Installation läuft weiter. Mindestversion, Anleitungen, `constraints-web.txt` und Checkliste Punkt 498 unverändert; das Anheben auf 3.11 ist für einen späteren Release vorgesehen.

| Datei | Version | Änderung |
|---|---|---|
| `headless/headless_dyn_config.py` | 1.13 | `DynConfigNotSupported`, `NOT_SUPPORTED_TEXT`; `Link.read` erkennt die Antwort |
| `proggen/M42_Dyn_Config.py` | 1.20 | `_not_supported`, `NOT_SUPPORTED_MSG`; `_wlan_attempts` und `_try_config_once` wiederholen nicht |
| `csv/Web_Languages.csv` | – | Neuer Text „Die Firmware in der LichtMaschine unterstützt die schnelle Konfiguration nicht …“ (7 Sprachen, Vorschläge von Claude) |
| `test_dyn_config_wlan.py` | 1.10 | Tests: nicht wiederholt, nach dem Flashen kein Rückfall, Leser erkennt die Antwort |
| `test_dyn_config_nofallback.py` | 1.01 | Tests: WLAN nur ein Versuch, USB gleiche Meldung |
| `LEDs_AutoProg/ESP32Extensions.h` | 1.02 | OTA-Callbacks rufen die Anzeige (nur `USE_UI`) |
| `LEDs_AutoProg/U8G2UserInterface.h` | 1.3 | `otaProgress`, `otaFinished`, normale Anzeige ruht während OTA |
| `LEDs_AutoProg/UserInterface.h`, `UserInterface.cpp` | 1.01 | Virtuelle Methoden `otaProgress`, `otaFinished` |
| `install/install_windows.bat` | 1.17 | Warnung bei Python 3.10 |
| `install/install_linux.sh` | 1.13 | Warnung bei Python 3.10 (Hinweis deadsnakes, pyenv) |
| `install/install_mac.command` | 1.17 | Warnung bei Python 3.10 |
| `pi/install_pi.sh` | 1.15 | Warnung bei Python 3.10 |
| `webmobaledlib.py` | 6.46 | VERSION, Kopf, REQUIRED_FILES |
| `install/BETATEST_Checkliste.md` | 4.92 | Release 6.46: Punkte 600 bis 613 (6.45, 6.46) |
| `install/ANLEITUNG_Installation.md` | 6.46 | Release 6.46: Datei-Version |
| `wiki/webmobaledlib/pg_arduino.txt` | 1.28 | Gerätetyp-Prüfung vor dem Übertragen, Fortschrittszeilen (6.45); kein Wiederholen ohne schnelle Konfiguration (6.46) |
| `wiki/webmobaledlib/ota.txt` | 1.12 | OTA-Fortschritt am Display, kein Wiederholen ohne schnelle Konfiguration (6.46) |
| `wiki/webmobaledlib/fehlersuche.txt` | 1.23 | „Gerätetyp passt nicht zum Blatt“, kein Gerät am Anschluss (6.45), Firmware ohne schnelle Konfiguration (6.46) |
| `wiki/webmobaledlib/linux.txt` | 1.10 | Warnung bei Python 3.10 (6.46) |
| `wiki/webmobaledlib/seiten_update.txt` | 1.31 | Spalte „Seit Paket 6.35“ (10 von 42 Seiten geändert oder neu) |

**Release 6.46** (2026-12-19): `Release_Stand_6.46.zip` mit `tools/release_bauen.py`, Vorpaket Release 6.44. Enthält 6.45 und 6.46. Die Wiki-Spalte bleibt „Seit Paket 6.35“ (Stand des Online-Wikis laut Release 6.44).

**Geprüft (Cloud-Container, Linux, Python 3.13, no_tk):** 100 Testdateien außer `test_firmware_build`, `test_headless_contract`, `test_firmware_dblclick_page`: 2 Fehlschläge wie auf main 6.45 (`test_esp32s3`, `test_hardware_type`: englische Texte im Container); neu grün die Tests zu Issue 239 (5). PlatformIO-Build `esp32` mit Display (Anzeige 4 und OTA, Anzeige 1 mit OLED_TYP 1 und OTA, Anzeige 5 ohne OTA, jeweils Schnelles Update): fehlerfrei (im Container ohne LocoNet2, Download gesperrt). Syntaxprüfung der Python-Dateien, `bash -n` der Shell-Installer. **Nicht geprüft:** LichtMaschine mit Display und echtem OTA-Upload, Firmware ohne Schnelles Update über WLAN, Installer mit Python 3.10, Windows, macOS, Raspberry Pi.

**Neue Punkte für die Betatest-Checkliste (beim nächsten Release):**
- ESP32 mit Firmware ohne Schnelles Update über WLAN, Schnelles Update im Blatt an: Setup übertragen. Erwartung: ein Versuch, Meldung „Die Firmware in der LichtMaschine unterstützt die schnelle Konfiguration nicht …“, dann das ganze Programm.
- ESP32 mit Display (Anzeige 1 bis 5) über WLAN (OTA) hochladen: Balken läuft von 0 bis 100 %, am Ende „Fertig, Neustart“; der Upload dauert nicht spürbar länger.
- OTA mit Display abbrechen (WLAN trennen oder falsches Passwort): Fehlermeldung am Display, nach etwa 4 s wieder die normale Anzeige.
- Installer mit Python 3.10 (Ubuntu 22.04): Warnung erscheint, die Installation läuft weiter.

---

## 6.45 (2026-12-19): Pull Requests 224 bis 236 von Jueff übernommen

Anlass: Harold, neue Pull Requests 224, 226, 227, 228, 229, 231, 233, 235, 236 von Jueff und die Issues 232 und 234. Die PRs 224, 226, 227 und 228 setzten auf 6.42 auf, die übrigen auf 6.44. Zusammengeführt in einem Sammel-PR.

- **PR 224 Gerätetyp vor dem Übertragen prüfen:** `M08.Check_Device_Type_For_Sheet` (aufgerufen in `M06.Write_Header_File_and_Upload_to_Arduino`, nicht bei CreateFilesOnly/HeaderOnly) vergleicht den Typ im Blatt mit dem Gerät am eingetragenen Anschluss (`Device_Type_Of_Port`: USB-Erkennung, ESP32 mit esptool-Prüfung; ESP32 und ESP32-S3 gelten als ESP32). Kein Gerät: bekannte Meldung mit Suchen (Geräteauswahl), Weiter, Abbrechen. Anderes Gerät: „Gerätetyp passt nicht zum Blatt“, nichts wird übertragen. WLAN und IP werden nicht geprüft. Anlass: Forum (https://forum.mobaledlib.de/viewtopic.php?p=12062#p12062), `Invalid pin specified` mit S3-Pins an einem klassischen ESP32. **Bei der Übernahme geändert:** M08 wird 1.56 statt 1.54 (1.54 war schon durch 6.43 vergeben, 1.55 kommt aus PR 233); **Blatt ESP32 und gefunden Nano sperrt nicht**, weil ein USB-Seriell-Wandler (CH340, FTDI) auch auf ESP32-Platinen sitzt und dann als Nano erkannt wird (sonst hätten solche ESP32 nicht mehr übertragen können). Test dazu in `test_geraetetyp.py` 1.01. Die drei neuen Texte stehen in `csv/Languages.csv` (M09.Get_Language_Str), nicht in Web_Languages.csv.
- **PR 226 PicoFastpin.h:** `port_t` ist `uint32_t` statt `volatile RwReg`, `|=`/`&=` auf Registern als `a = a | b`; keine `-Wvolatile`-Warnungen mehr beim Pico-Build. Registerzugriffe bleiben volatile.
- **PR 227 und 235 LED-Kette mit showColor löschen:** FastLED 3.10 löscht mit `clearLeds(256)` 256 Einträge von `leds[]` und überschreibt dahinter liegende Variablen (ESP32-S3 ohne Schnelles Update: Absturz, Neustart in Schleife). Die Kopfdatei erzeugt `MLL_CLEAR_CONTROLLER` mit `showColor` für alle Plattformen und beide Modi (`M06_Write_Header_SW` 1.22), die Erst-Firmware ebenso (`headless_esp32_ota` 1.21).
- **PR 228 Log-Fenster:** Zeilen „Compiling“, „Archiving“, „Loading into Flash“, „Verifying Flash“, „Flash will be erased from“, „Writing at“ ersetzen die vorige Zeile dieser Art (`web_ansi.rewrite_overwrite_lines`, `split_overwrite_tail`); das Protokoll behält jede Zeile (`web_log` 1.21).
- **PR 229 offener Anschluss:** `web_serial._remember_port` merkt jeden geöffneten USB-Anschluss als `serportname` (bei fehlgeschlagener verify-Prüfung bleibt der alte Wert); die Meldung „Mit der LichtMaschine verbunden (…)“ nach dem Hochladen nennt `ARDUINO_current_portname` (`_open_portname` in `webmobaledlib.py`).
- **PR 231 Sprachcode:** `XLA_Application._system_sprachcode()` statt `locale.getdefaultlocale()` (veraltet ab Python 3.13); unter Windows `GetUserDefaultLocaleName`. Bei der Übernahme die Kopfzeile `Datei-Version` von 1.27 auf 1.28 gesetzt (der PR hatte nur `Version:` geändert, der Updater liest aber die erste Zeile).
- **PR 233 FastLED mit Besitzer:** `platformio.ini` nennt `fastled/FastLED@=…` in `[env]` und `[env:esp32s3]` (Library Manager fand sonst mehrere Pakete und brach ab); `FASTLED_VERSION_ESP32S3` wieder 3.9.13 (`M02_Public` 1.08, `M08` 1.55).
- **PR 236 Firmware-Build-Tests:** `test_firmware_build.py` baut alle Firmware-Varianten mit PlatformIO (Nano, Pico, ESP32, ESP32-S3; DMX, Selectrix, LNet, CAN, OTA), parallel nach Umgebung, rund 8 Minuten. Ohne `pio` übersprungen. Hinweis: `run_tests.py` nimmt die Datei mit, auf einem PC mit PlatformIO dauert der ganze Testlauf dann entsprechend länger.
- **Issue 232:** Die DeprecationWarning `opentelemetry._logs` (aus FastAPI) wird vor dem Import von NiceGUI mit `warnings.filterwarnings` unterdrückt.
- **Issue 234** (webmobaledlib.py aufteilen): nicht umgesetzt, Antwortentwurf für Harold.

**Geprüft (Cloud-Container, Linux, Python 3.13, ohne tkinter mit no_tk):** alle Testdateien außer `test_headless_contract`, `test_firmware_dblclick_page` und `test_firmware_build` (kein pio): 1253 Tests, 2 Fehlschläge wie auf main 6.44 (`test_esp32s3`, `test_hardware_type`: englische Texte im Container). Neu grün: `test_geraetetyp` (13), `test_clear_controller`, `test_upload_fortschritt`, `test_port_remember`, `test_sprachcode`, `test_minimal_header`. Syntaxprüfung aller geänderten Python-Dateien. **Nicht geprüft:** Builds mit PlatformIO, Hardware (Nano, Pico, ESP32, ESP32-S3), Oberfläche, Windows, macOS, Raspberry Pi.

**Neue Punkte für die Betatest-Checkliste (beim nächsten Release):**
- Gerätetyp am Blatt: Blatt auf Pico, LichtMaschine Pro (ESP32) anschließen, Setup übertragen. Erwartung: Meldung „Gerätetyp passt nicht zum Blatt“, nichts wird übertragen.
- Fehlendes Gerät: Blatt auf ESP32, eingetragenen Anschluss abziehen, Setup übertragen. Erwartung: Meldung „Es ist kein ESP32 an COM Port … angeschlossen“ mit Suchen, Weiter, Abbrechen; Suchen öffnet die Geräteauswahl.
- ESP32 mit CH340: Blatt ESP32, ESP32-Platine mit CH340 anschließen, Setup übertragen. Erwartung: keine Sperre.
- ESP32-S3 ohne Schnelles Update: Programm übertragen, verbinden. Erwartung: Startmeldung, kein Neustart in Schleife.
- Nano mit weniger LEDs konfiguriert als angeschlossen: nach dem Start sind alle übrigen LEDs aus.
- Minimale Firmware (Reiter OTA) auf ESP32 und ESP32-S3: Build läuft, Heartbeat blinkt.
- FastLED mit Besitzer: ESP32 und ESP32-S3 übersetzen, keine Meldung „More than one package has been found“; am S3 leuchten alle LEDs in der Testfarbe.
- Pico-Build ohne `-Wvolatile`-Warnungen, LEDs am Pico wie bisher.
- Fortschritt im Fenster Kompilieren und Hochladen (Pico, ESP32): je eine Zeile, die sich ändert; Protokoll vollständig.
- Anschluss nach Gerätewechsel: Pico verbinden, dann ESP32-S3 an anderem Anschluss hochladen. Erwartung: grüne Meldung nennt den Anschluss des ESP32-S3.

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.45 | VERSION, REQUIRED_FILES; `_open_portname` (PR 229); Warnung opentelemetry unterdrückt (Issue 232) |
| `proggen/M08_ARDUINO.py` | 1.56 | FastLED mit Besitzer (1.55, PR 233); Gerätetyp-Prüfung (PR 224), CH340 am ESP32-Blatt sperrt nicht |
| `proggen/M06_Write_Header.py` | 1.31 | Aufruf der Gerätetyp-Prüfung (PR 224) |
| `proggen/M06_Write_Header_SW.py` | 1.22 | `MLL_CLEAR_CONTROLLER` mit showColor (PR 227) |
| `proggen/M02_Public.py` | 1.08 | `FASTLED_VERSION_ESP32S3` 3.9.13 (PR 233) |
| `headless/headless_esp32_ota.py` | 1.21 | Erst-Firmware mit showColor (PR 235) |
| `_web/web_ansi.py` | 1.01 | Fortschrittszeilen ersetzen sich (PR 228) |
| `_web/web_log.py` | 1.21 | dazu Protokoll der ersetzten Zeilen (PR 228) |
| `_web/web_serial.py` | 1.46 | offener Anschluss als serportname (PR 229) |
| `ExcelAPI/XLA_Application.py` | 1.28 | `_system_sprachcode` (PR 231) |
| `libraries/MobaLedLib/src/PicoFastpin.h` | – | ohne volatile-Warnungen (PR 226) |
| `platformio.ini` | – | FastLED mit Besitzer (PR 233) |
| `csv/Languages.csv` | – | 3 Texte (PR 224) |
| `test_geraetetyp.py` | 1.01 | neu (PR 224), CH340-Fall |
| `test_clear_controller.py`, `test_upload_fortschritt.py`, `test_port_remember.py`, `test_sprachcode.py`, `test_minimal_header.py` | 1.00 | neu (PRs 227, 228, 229, 231, 235) |
| `test_esp32s3.py` | 1.03 | FastLED mit Besitzer, 3.9.13 (PR 233) |
| `test_firmware_build.py`, `README_Firmware_Build_Test.md`, `testConfigurations/Test_102b.MLL_pgf` | 1.00 | neu (PR 236) |

---

## 6.44 (2026-12-18): WLAN-Verbindung zum ESP32 wieder stabil

Anlass: Harold mit 6.43, Log `webmobaledlib (64).log`: Nach „ESP32-Setup über WLAN übertragen“ (ganzes Programm per OTA, danach Konfiguration über WLAN) kamen nach einigen `~MLLCFG ACK` keine Antworten mehr („Keine Antwort auf DATA 960“, dreimal je drei Versuche), einmal WinError 10054. Danach keine stabile WLAN-Verbindung, auch „ESP32 über WLAN verbinden“ meldete „keine gueltige Antwort“.

**Ursache:** `MllReplyLine` (seit `MLLAdminCommunication.h` 1.01, Pull Request 197 von Jueff, übernommen in 6.36) ruft nach jeder Antwort `port.flush()`. Für `Serial` heißt das „warten, bis gesendet ist“ (deswegen eingebaut, ESP32-S3). Beim WLAN-Stream ist `port` aber der `WiFiClient` (Port 2323), und dort leert `WiFiClient::flush()` im ESP32-Kern 2.0.x den **Empfangs**puffer (Quelltext arduino-esp32 2.0.17, `WiFiClient.cpp`: „seems that in Arduino it also means to clear RX“). Die schon angekommenen nächsten Zeilen (`~MLLCFG DATA`, `#?` nach der Anmeldung) wurden weggeworfen. Über USB tritt der Fehler nicht auf, deshalb fiel er bei den Tests über USB nicht auf. Nicht durch 6.43 entstanden, sondern seit 6.36 in der Firmware (Konfiguration über WLAN); ab 6.38 (Pull Request 207) gehen auch Anmeldung und WLAN-Einrichtung über `MllReplyLine`. Issue 225.

**Änderung:** `flush()` nur noch, wenn `port` die serielle Schnittstelle `Serial` ist.

**Geprüft (Cloud-Container):** `MLLAdminCommunication.h` mit g++ und zwei Ersatz-Streams (Serial wird geflusht, der andere nicht); `test_esp32_build_fix` (10), `test_identify` (25) grün; `test_esp32s3` mit dem bekannten Fehler wie auf main. **Nicht geprüft:** ESP32 über WLAN (Firmware muss einmal neu gebaut und hochgeladen werden, am einfachsten über USB).

**Neuer Punkt für die Betatest-Checkliste:** ESP32 mit Konfigurationsdatei: Setup über WLAN übertragen (Konfiguration mit mehreren kB) und danach über WLAN verbinden.

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.44 | VERSION |
| `LEDs_AutoProg/MLLAdminCommunication.h` | 1.04 | `flush()` nur für `Serial` |
| `test_esp32_build_fix.py` | 1.01 | Test: kein flush für andere Streams |
| `install/BETATEST_Checkliste.md` | 4.91 | Release 6.44: Punkte 596 bis 599 (6.43, 6.44) |
| `install/ANLEITUNG_Installation.md` | 6.44 | Release 6.44: Datei-Version |
| `wiki/webmobaledlib/fehlersuche.txt` | 1.22 | ESP32: beschädigtes PlatformIO-Paket (6.43), Abbruch der Konfiguration über WLAN (6.44) |
| `wiki/webmobaledlib/seiten_update.txt` | 1.30 | Spalte „Seit Paket 6.35“ (9 von 42 Seiten geändert oder neu) |

**Release 6.44** (2026-12-18): `Release_Stand_6.44.zip` mit `tools/release_bauen.py`, Vorpaket Release 6.42. Enthält 6.43 und 6.44. Forum-Text und Wiki-Spalte fassen auf Harolds Wunsch die Änderungen seit Paket 6.35 zusammen.

---

## 6.43 (2026-12-18): ESP32-Kompilierung mit PlatformIO repariert (Tester-Log 6.42)

Anlass: Log eines Testers mit 6.42 (Windows, PlatformIO, espressif32 6.9.0), Meldung „ESP32-Kompilierung mit PlatformIO fehlgeschlagen“. Im Log stehen drei verschiedene Fehler:

1. **Minimale ESP32-Firmware (Reiter OTA):** `'MllReplyLine' was not declared in this scope` in `ESP32WifiUsb.h` und `ESP32DeviceConnection.h`. Seit 6.38 (Pull Request 207 von Jueff) antworten die WLAN-Zeilen über `MllReplyLine`; die Funktion stand in `MLLAdminCommunication.h` nur bei `MLL_DYNAMIC_CONFIG` oder `MLL_IDENTIFY`. Die minimale Firmware (`headless_esp32_ota.minimal_header`) hat keins von beiden. Jetzt steht `MllReplyLine` vor dieser Abfrage, und beide WLAN-Dateien binden `MLLAdminCommunication.h` selbst ein (Include-Wächter, kein doppelter Code).
2. **Typwechsel in der Geräteauswahl:** Blatt für Pico, angeschlossen ESP32. Beim Hochladen wurde in der Geräteauswahl auf ESP32 umgestellt, gebaut wurde aber die schon erzeugte Pico-Kopfdatei (`MLL_LED_PINS` mit Pin 6 und 7): FastLED `static assertion failed: Invalid pin specified`. Vorher ging auch die Pico-Konfigurationsdatei ans schnelle Update. Jetzt erkennt `Compile_and_Upload_Prog_to_Arduino` den Typwechsel und erzeugt die Kopfdatei für den neuen Typ neu (`M06.Create_HeaderFile`, ein Durchlauf, keine Schleife).
3. **Linkerfehler `undefined reference to esp_bt_controller_mem_release`** (`esp32-hal-misc.c:253`, mehrmals, auch im ESP32-Setup). Der Fehler liegt im PlatformIO-Paket `framework-arduinoespressif32` auf dem PC (Bluetooth-Bibliothek passt nicht zum Kern, beschädigt oder gemischt), nicht im Studio. Abhilfe laut PlatformIO-Forum: Paket neu installieren. Das Studio erkennt die Zeile jetzt (`Broken_ESP32_Framework`) und nennt in der Fehlermeldung den Ordner, der gelöscht werden soll (Kompilieren und Hochladen, ESP32-Setup, minimale Firmware).

**Geprüft (Cloud-Container, Linux, Python 3.13):** Syntax der geänderten Python-Dateien; `MLLAdminCommunication.h` ohne `MLL_DYNAMIC_CONFIG`/`MLL_IDENTIFY` mit g++ und Ersatz-`Stream` übersetzt und ausgeführt; neu `test_esp32_build_fix` (9), `test_build_upload_failure` (48), `test_dyn_config_wlan` (20), `test_dyn_config` (175 Prüfungen), `test_dyn_config_retry`, `test_dyn_config_nofallback`, `test_identify` (25), `test_esp32_build_directory` grün. `test_esp32s3`: 1 Fehler, auch auf main 6.42 (Text englisch im Container). **Nicht geprüft:** echter ESP32-Build mit PlatformIO, Hochladen, Hardware.

**Neue Punkte für die Betatest-Checkliste:** Minimale ESP32-Firmware über USB übertragen (PlatformIO); Blatt für Pico, ESP32 anschließen, Setup übertragen und in der Geräteauswahl ESP32 wählen (baut und lädt für ESP32).

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.43 | VERSION, REQUIRED_FILES; minimale Firmware: Hinweis bei beschädigtem ESP32-Paket |
| `proggen/M08_ARDUINO.py` | 1.54 | Kopfdatei nach Typwechsel neu (`Board_Changed_Restart`, `Restart_With_New_Board`); `Broken_ESP32_Framework`, `Build_Watch`, Hinweis in `Show_Build_Failed` und im ESP32-Setup |
| `LEDs_AutoProg/MLLAdminCommunication.h` | 1.03 | `MllReplyLine` immer vorhanden (vor der Abfrage `MLL_DYNAMIC_CONFIG`/`MLL_IDENTIFY`) |
| `LEDs_AutoProg/ESP32WifiUsb.h` | 1.02 | bindet `MLLAdminCommunication.h` ein |
| `LEDs_AutoProg/ESP32DeviceConnection.h` | 1.02 | bindet `MLLAdminCommunication.h` ein |
| `csv/Web_Languages.csv` | | Hinweistext beschädigtes ESP32-Paket, sieben Sprachen |
| `test_esp32_build_fix.py` | 1.00 | Neu |
| `test_build_upload_failure.py` | 1.02 | neue Hilfsfunktionen in der Testumgebung |
| `test_dyn_config_wlan.py` | 1.09 | `Build_Watch` in der Testumgebung |

---

## 6.42 (2026-12-17): Multiplexer-Editor im Timeline Editor (Pull Request 216 von moosbewohner)

Anlass: Pull Request 216 von moosbewohner (Basis 6.38). Harold hat die Übernahme am 2026-12-17 freigegeben („umsetzen“). Version 6.42 setzt auf 6.41 auf.

**Inhalt (aus dem Pull Request):** Der Multiplexer-Editor wird aus dem Timeline Editor geöffnet (Knopf Multiplexer). Er verwendet die originale Multiplexer-Makroanbindung und eine gemeinsame `Multiplexer.ini` im aktiven Datenordner (der alte Ort `Dokumente/MyPattern_Config_Examples` wird weiter gelesen). Der Arbeitsstand einschließlich Bibliothek, Reiterzustand und Kombinationen wird automatisch gesichert; der getrennte INI-Import ergänzt vorhandene Einträge. Gespeicherte Einzelgruppen und Kombinationen sind über die vorhandene Makroauswahl nutzbar (Parameterdialog `web_multiplexer`, statt des Platzhalters in `M09`).

Synchrone Gruppen wiederholen dieselbe Musterliste auf weiteren LED-Blöcken (bis 50, unter Beachtung der Kanal- und LED-Grenzen). Kombinationen erzeugen unabhängige Playlists mit gemeinsamem Freigabeeingang. **`M80` erzeugt jetzt `RandMux` statt `Random` + `Counter`**, übernimmt den Kanalversatz und setzt den Multiplexer-Zähler vor jeder Kopfdatei zurück (`M06`). Das ändert auch den erzeugten Code vorhandener Multiplexer-Zeilen (zum Beispiel aus Excel-Importen).

Die Timeline-Auswahl im Multiplexer erzeugt Code aus den aktuellen Blatteinstellungen. Deaktivierte Goto-Reste werden nur in der übernommenen Kopie ignoriert; das Quellblatt bleibt erhalten und bleibt aktiv. Der Ladedialog des Multiplexers erlaubt nur MLL_pcf und ZIP (INI über den getrennten Import); der normale Ladedialog des Timeline Editors ist unverändert. Aktive Goto-Muster und einmalige Abläufe bleiben ausgeschlossen.

**Beim Übernehmen angepasst:** Konflikt in `web_timeline.py` (6.39 hatte schon 1.14): Teil aus dem Pull Request als 1.15, Zeilen mit `# v1.15`. Doppelte Zeile „Speichern“ in `csv/Web_Languages.csv` entfernt (gab es seit 6.39). Marker in `webmobaledlib.py` von `# v6.39` auf `# v6.42`. Wiki-Seitenköpfe auf „gilt für Version 6.42“. Fehlende Übersetzung „Pattern-Code“ (Feld im Mustereditor des Multiplexers) ergänzt, `test_i18n_tooltip` meldete sie. `test_timeline_toolbar` und `test_timeline_standard` an den neuen Knopf und `mux_to_generator` angepasst. Lizenzzeilen der neuen Dateien unverändert übernommen: `web_multiplexer.py`, `headless_multiplexer.py` und `test_multiplexer_original.py` tragen „GPL V3“ (Rückfrage an moosbewohner offen), `M80` ist GPL wie das Original.

**Geprüft (Cloud-Container, Linux, Python 3.13, NiceGUI 4.1.0):** Syntax aller geänderten Python-Dateien; `test_multiplexer` (23), `test_multiplexer_editor` (28), `test_multiplexer_original` (23), `test_multiplexer_registry` (12), `test_timeline_transfer` (16), `test_timeline_v37` (48), `test_goto_act_workbook` (1), `test_macro_edit` (18), `test_i18n_tooltip`, `test_timeline_standard`, jeweils einzeln, grün. Alle übrigen Testdateien einzeln: gleiche Fehler wie auf main 6.41 (Umgebung ohne Hardware/tkinter, zwei bekannte Fehler in `test_timeline_toolbar`). Studio startet ohne Traceback, `/mux-icons` liefert die Symbole; der Multiplexer-Editor baut sich im Browser fehlerfrei auf. Hinweis: `test_timeline_transfer` und `test_timeline_v37` im selben pytest-Aufruf ergeben 34 Fehler (`ActiveSheet`), das ist schon auf main so (Isolationsproblem der Tests). Von moosbewohner: Windows, Python 3.13, Studio-Start mit frischem Datenordner. **Nicht geprüft:** Übertragung auf Hardware (Nano, Pico, ESP32), Firmware-Build, macOS, iPad, Übersetzungen durch Muttersprachler.

**Neue Punkte für die Betatest-Checkliste (beim nächsten Release):** Timeline mit deaktiviertem Goto und alten E/S-Markierungen in den Multiplexer übernehmen (keine Goto-Ablehnung, Kanalzahl, Startkanal, Ablauflänge, Quellblatt bleibt aktiv); Ladedialog des Multiplexers mit PCF, ZIP, TXT, INI; Neustart mit geänderter Gruppe und Bibliothek (Arbeitsstand bleibt); Simulation Einzelmuster und Wechsel; vier LEDs mit vier synchronen Gruppen (16 LEDs); unabhängige Kombination zweier Gruppen; gespeicherten Multiplexer öffnen, exportieren, löschen (INI-Sicherung); Multiplexer-Makro auf Nano, Pico und ESP32 übertragen.

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.42 | VERSION, REQUIRED_FILES; Rückkehr zum Programmgenerator, statische Symbole `/mux-icons` |
| `_web/multiplexer_app.py` | 1.00 | Neu: Editor, Reiter-Kontextmenü, Simulation, Bibliothek, INI-Import/-Export, Makroverwaltung |
| `_web/web_multiplexer.py` | 1.00 | Neu: Parameterdialog der Multiplexer-Makroauswahl |
| `headless/headless_multiplexer.py` | 1.00 | Neu: Arbeitsstand und Makroeinträge in `Multiplexer.ini`, atomisches Speichern, Sicherung vor Löschen |
| `multiplexer_core.py` | 1.00 | Neu: Pattern-/PCF-Import, Kanalprüfung, Vorschau |
| `multiplexer_parallel.py` | 1.00 | Neu: Kombinationen unabhängiger Playlists |
| `_web/web_timeline.py` | 1.15 | Knopf Multiplexer, Blätter für den Multiplexer kompilieren, Goto-Reste ignorieren, aktives Blatt erhalten |
| `proggen/M06_Write_Header.py` | 1.30 | Multiplexer-Zähler vor jeder Kopfdatei zurücksetzen |
| `proggen/M09_Select_Macro.py` | 1.03 | Multiplexer-Parameterdialog, Adresse und lokale Eingänge übernehmen |
| `proggen/M80_Create_Multiplexer.py` | 1.22 | Python-Port repariert, `RandMux`, unabhängige Playlists, INI im Datenordner |
| `csv/Web_Languages.csv` | | 132 neue Texte aus dem Pull Request plus „Pattern-Code“, in sieben Sprachen |
| `_web/mux_icons/*`, `images_btn/Timeline_multiplexer.png` | | Neu: Symbole |
| `test_multiplexer.py`, `test_multiplexer_editor.py`, `test_multiplexer_original.py`, `test_multiplexer_registry.py` | 1.00 | Neu |
| `test_timeline_toolbar.py` | 1.05 | Knopf Multiplexer am Ende der Werkzeugleiste |
| `test_timeline_standard.py` | 1.01 | `build_patt` setzt `mux_to_generator` |
| `wiki/webmobaledlib/patterngenerator.txt` | 1.08 | Abschnitt Multiplexer mit Verweis |
| `wiki/webmobaledlib/timeline_multiplexer.txt` | 1.00 | Neu: Bedienung, Gruppentypen, Datensicherung, Einschränkungen |
| `install/BETATEST_Checkliste.md` | 4.90 | Release 6.42: Punkte 586 bis 595 (6.40, 6.41, Multiplexer) |
| `install/ANLEITUNG_Installation.md` | 6.42 | Release 6.42: Datei-Version |
| `wiki/webmobaledlib/pg_arduino.txt` | 1.27 | Schnelles Update: Meldung „Schon übertragen“ (6.41) |
| `wiki/webmobaledlib/fehlersuche.txt` | 1.21 | Meldung „Keine LichtMaschine an diesem Anschluss“ (6.40) |
| `wiki/webmobaledlib/einfuehrung.txt` | 1.15 | Verweis auf die Seite Multiplexer im Timeline-Editor |
| `wiki/webmobaledlib/seiten_update.txt` | 1.29 | Spalte „Seit Paket 6.39“, neue Seite timeline_multiplexer (42 Seiten) |

**Release 6.42** (2026-12-18): `Release_Stand_6.42.zip` mit `tools/release_bauen.py`, Vorpaket Release 6.39. Enthält 6.40, 6.41 und 6.42.

---

## 6.41 (2026-12-17): Schnelles Update, Hinweis „Schon übertragen“

Anlass: Rückmeldung an Harold (2026-12-17): Beim ESP32 mit schnellem Update geht beim zweiten Setup übertragen (ohne Änderung) das Kompilierfenster nur ganz kurz auf und wieder zu. Gewünscht: Fenster länger offen und eine Meldung wie „Schon übertragen“ für etwa 10 Sekunden. Version 6.41 setzt auf 6.40 (PR 219, Hinweis PicoServo beim Verbinden) auf.

**Ursache:** War die Konfiguration im Gerät schon aktuell, schrieb `M42._try_config_once` nur eine grüne Zeile ins Fenster; M08 schaltete sofort zurück (`showFramebyName("ProgGeneratorPage")` → `weblog.close_later()`), danach schloss `close_later_if_ok` das Fenster nach der Einstellung „Fenster nach Erfolg schließen“ (bei „sofort“ sofort).

**Änderung:** `M42` merkt sich den Fall (`_state["already_current"]`, `Already_Current()` liefert ihn einmal, `Try_Config_Only` setzt ihn zurück). `M08.Show_Already_Current` ruft `weblog.hold_open(10)` und zeigt mit `web_dialogs.notify` die Meldung „Schon übertragen: Die Konfiguration in der LichtMaschine ist schon aktuell. Es wurde nichts übertragen.“ für 10 s (Mitte des Bildschirms, Knopf OK). Gilt für alle Geräte mit schnellem Update (ESP32 und Pico, `M42.Upload_Possible`). Aufgerufen in `Compile_and_Upload_Prog_to_Arduino` (USB) und `Compile_and_Upload_ESP32_Setup` (USB und WLAN). `WebLog.hold_open`: `close_later` wartet mindestens bis zum Ende der Haltezeit (auch bei „sofort“; „nie“ bleibt nie); ein neuer Lauf (`delete_text_from_textwindow`) hebt sie auf.

**Geprüft (Cloud-Container, Linux, Python 3.13, ohne tkinter mit `no_tk`):** neuer Test `test_schon_uebertragen.py` (7 Tests: Merker nur bei „schon aktuell“ und einmal lesbar, Haltezeit gegen „sofort“ und gegen längere Einstellung, neuer Lauf, Meldung und Haltezeit aus M08, beide Aufrufstellen, Übersetzung in allen Sprachen); `test_dyn_config`, `test_dyn_config_wlan` (20 Tests), `test_upload_output`, `test_log_finished`, `test_log_drag`, `test_i18n_tooltip` grün; `web_i18n check` 100 %. **Nicht geprüft:** im Browser mit echtem ESP32 oder Pico.

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.41 | VERSION, REQUIRED_FILES |
| `proggen/M08_ARDUINO.py` | 1.53 | `Show_Already_Current`, Aufruf nach dem schnellen Update (USB und ESP32-Setup) |
| `proggen/M42_Dyn_Config.py` | 1.19 | Merker `already_current`, `Already_Current()` |
| `_web/web_log.py` | 1.20 | `hold_open(seconds)`: Fenster bleibt mindestens so lange offen |
| `_web/web_dialogs.py` | 1.20 | `notify(text, type, seconds)` aus dem Worker-Thread |
| `csv/Web_Languages.csv` | | 1 neuer Text in allen Sprachen |
| `test_schon_uebertragen.py` | 1.00 | Neu |
| `test_dyn_config_wlan.py` | 1.08 | Testumgebung um `Already_Current`/`Show_Already_Current` ergänzt, neuer Test |

---

## 6.40 (2026-12-17): Eigene Meldung, wenn am Anschluss keine LichtMaschine steckt (PicoServo-Tiny)

Anlass: Fehlermeldung eines Testers (2026-12-17, Linux, 6.39): „Studio kann keine Verbindung zum RP2040 / Pico-Zero mehr herstellen, Board wird erkannt, auch am richtigen Port.“ Das Protokoll zeigt: Am 15.12. wurde über Optionen → Firmware installieren `PicoServo-Tiny-V1.2.uf2` auf den Pico geschrieben. Die Geräteauswahl meldet `PICOSERVO V1.2 MLL512V1`, auf `#?` kommen 0 Byte. Kein Fehler im Studio, aber die Meldung „Falsche oder keine Antwort … RECEIVE_LED_COLOR_PER_RS232“ führte in die Irre.

**Änderung:** Kommt beim Verbinden keine Startmeldung und hat die Geräteauswahl am Anschluss ein anderes MobaLedLib-Gerät erkannt (`M07_COM_Port_New.OTHER_TYPES`, aus `~MLLINFO`), erscheint „Keine LichtMaschine an diesem Anschluss“ mit dem Gerätetyp und dem Weg zurück (Programm mit „Zum Arduino schicken“ neu aufspielen, BOOTSEL-Taste). Ist der Typ nicht bekannt (Geräteauswahl in diesem Programmlauf nicht geöffnet), bekommt ein Pico (USB-Kennung 2E8A) ohne Antwort im allgemeinen Text einen Hinweis auf eine andere Firmware und BOOTSEL. Beim stillen Verbinden bleibt es wie bisher beim Protokolleintrag.

**Geprüft (Cloud-Container, Linux, Python 3.13):** `test_other_device_connect.py` (5 Tests, neu), `test_connection_signals`, `test_port_labels`, `test_pico_device_dialog`, `test_i18n_tooltip`, `test_plattform_csv`: grün. `test_esp32s3` und `test_hardware_type` je 1 Fehlschlag, auf 6.39 ohne die Änderung genauso (englische Texte im Container). `web_i18n check`: 1301 Texte, alle übersetzt. Nicht geprüft: echte Hardware (Pico mit PicoServo-Tiny).

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.40 | VERSION, REQUIRED_FILES |
| `_web/web_serial.py` | 1.45 | Eigene Meldung bei anderem MobaLedLib-Gerät (`_other_device_type`), Pico-Hinweis (`_pico_no_answer_hint`) |
| `csv/Web_Languages.csv` | | 4 neue Texte in allen 7 Sprachen |
| `test_other_device_connect.py` | 1.00 | Neu |

---

## 6.39 (2026-12-17): Fehlende Übersetzungen (Timeline Editor, Menü Werkzeuge, Erweiterungen)

Anlass: Fehlermeldung von Harold (2026-12-17, Bildschirmfotos eines Testers auf Niederländisch): Im Timeline Editor sind die meisten Mouseover-Texte und die Beschreibung deutsch, im Hauptmenü „Werkzeuge“, „Wartung“ und das Fenster Einstellungen/Erweiterungen.

**Ursache 1, Mouseover-Texte im ganzen Programm:** `web_i18n.install` ersetzte `element.tooltip` über `getattr(sys.modules["nicegui"], "Element")`. Diesen Namen gibt es in NiceGUI 3 und 4 nicht, der Ersatz griff also nie. Alle Tooltips der Form `.tooltip('deutscher Text')` blieben deutsch, obwohl die Übersetzungen im Katalog standen; nur Stellen mit `.tooltip(tr(...))` waren übersetzt. Jetzt werden `nicegui.element.Element.tooltip` und jede Klasse von `ui.*` mit eigener `tooltip`-Methode (in NiceGUI 4 `Select`) umhüllt (`_tooltip_owners`, `_wrap_tooltip`, einmal je Klasse, `uninstall` stellt sie wieder her).

**Ursache 2, Menü:** Der Auszug (`extract`) sammelte in `MENU` nur Texte mit Leerzeichen oder Umlaut; die Menünamen (Schlüssel, ein Wort wie „Werkzeuge“) fehlten im Katalog. Jetzt werden die Schlüssel mit eingesammelt. Neu im Katalog: Werkzeuge, Wartung, Wartung …, Firmware installieren, Firmware installieren … (auch Titel der Fenster).

**Ursache 3, Beschreibung im Timeline Editor:** Die Standardbeschreibung („Mit diesem Blatt kann die Konfiguration …“) steht deutsch in den `.MLL_pcf`-Dateien (Main, Beispiele). Neu `web_timeline.shown_description`: Ist der Text die Standardbeschreibung (Vergleich ohne Leerraum, Zeilenumbrüche, Anführungszeichen und `{Attrib}`), zeigt das Feld die Übersetzung aus `csv/PA_Languages.csv` (ohne Übersetzung English). Der Bearbeiten-Dialog zeigt sie ebenso; gespeichert wird nur, wenn man den Text ändert. In `PA_Languages.csv` für diese Zeile Italienisch, Spanisch und Dänisch ergänzt, `??` (Zeichensatzfehler) in EN/NL/FR entfernt und das Satzende im Französischen korrigiert.

**Weitere Stellen:** Kontextmenü der Goto-Zeile (Neuer Startpunkt, Sprungziel, Springen zu …, Sequenz beenden) lief nicht durch `tr()`, weil das Zeichen davor im Text stand. Fenster Erweiterungen: Namen und Beschreibungen aus `extensions_known.json` und die Zusatzhardware (`tr(ent["hardware"])`) im Katalog. Einstellung „Automatisch verbinden“.

**Katalog (`csv/Web_Languages.csv`):** 39 neue Texte, 255 leere Spalten gefüllt (unter anderem der Bedingungs-Editor, „Spalte LM-Ausgang in der Tabelle änderbar“, die bisher 20 fehlenden Texte). `python _web/web_i18n.py check`: 1297 Texte, alle Sprachen 100 %. Die Übersetzungen ins Niederländische, Französische, Italienische, Spanische und Dänische sind Vorschläge von Claude und sollten von Muttersprachlern geprüft werden.

**Geprüft (Cloud-Container, Linux, NiceGUI 4.1.0, Python 3.13):** Oberfläche auf Niederländisch mit Playwright: Menü „Gereedschap“ mit „Firmware installeren …“ und „Onderhoud …“, Fenster Onderhoud und Uitbreidingen, Mouseover-Texte im Timeline Editor, Standardbeschreibung. Neuer Test `test_i18n_tooltip.py` (6 Tests, grün mit NiceGUI 4.1.0 und 3.19.0). `run_tests.py`: 70 von 88 Dateien grün, die übrigen 18 schlagen im Container schon vor der Änderung genauso fehl (kein tkinter, deutsche Locale). **Nicht geprüft:** Oberfläche mit NiceGUI 3, Windows, Raspberry Pi.

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.39 | VERSION, REQUIRED_FILES |
| `_web/web_i18n.py` | 1.12 | Tooltips werden übersetzt (Element und Select); Auszug mit den Menünamen |
| `_web/timeline_editor.py` | 1.10 | Kontextmenü der Goto-Zeile über `tr()` |
| `_web/web_timeline.py` | 1.14 | `shown_description`: Standardbeschreibung in der Sprache der Oberfläche |
| `_web/web_form_options.py` | 1.99 | Zusatzhardware der Erweiterungen übersetzt |
| `csv/Web_Languages.csv` | | 39 neue Texte, 255 Übersetzungen ergänzt |
| `csv/PA_Languages.csv` | | Standardbeschreibung: IT, ES, DA neu; EN, NL, FR korrigiert |
| `test_i18n_tooltip.py` | 1.00 | Neu: Tooltips, Menünamen, Katalog vollständig, Standardbeschreibung |
| `install/BETATEST_Checkliste.md` | 4.89 | Release 6.39: Punkte 571 bis 585 (6.37, PRs 202 bis 213, Übersetzungen) |
| `install/ANLEITUNG_Installation.md` | 6.39 | Release 6.39: Datei-Version |
| `wiki/webmobaledlib/pg_arduino.txt` | 1.26 | Geräteauswahl: Geräte anderer Typen mit „Unbekannte Ports anzeigen“, Frage nach der LichtMaschine (PR 209) |
| `wiki/webmobaledlib/seiten_update.txt` | 1.28 | Spalte „Seit Paket 6.36“ |

**Release 6.39** (2026-12-17): `Release_Stand_6.39.zip` mit `tools/release_bauen.py`, Vorpaket Release 6.36. Enthält 6.37, 6.38 und 6.39.

---

## 6.38 (2026-12-17): Pull Requests 202 bis 213 (Jueff)

Anlass: Pull Requests 202 bis 213 von Jueff, übernommen auf Wunsch von Harold (2026-12-17). Zusammengeführt in der Reihenfolge 202 bis 213. Alle PRs gingen von 6.36 aus und markierten mit `# v6.37`; da 6.37 schon vergeben ist, sind die Zeilen in `webmobaledlib.py` und `LEDs_AutoProg.ino` auf `v6.38` umgestellt, in den übrigen Dateien auf die Dateiversion. Konflikte: `headless/headless_usb_detect.py` (204 und 206 beide 1.05: 206 wird 1.06), `_web/web_form_comport.py` (208 und 209 beide 1.60: 209 wird 1.61), `serial_transport.py` (208 und 210 beide 1.02: 210 wird 1.03), `LEDs_AutoProg.ino` (Kopfzeilen von 211 und 213 beide übernommen).

**PR 202, Simulator-Hinweis:** Der Hinweis „Die Extensions laufen im Simulator nicht“ (Extensions konfiguriert, kein Simulator mit Extensions baubar) erscheint nur noch bei „Setup simulieren“ (`_sim_override == 3`), nicht mehr beim Start oder beim Ein- und Ausschalten.

**PR 203, Startblatt aktivieren:** Beim Start wird das zuletzt benutzte Blatt nicht nur gewählt, sondern auch aktiviert (`state["ws"].Activate()`). Vorher blieb ActiveSheet auf DCC und die Statusanzeige zeigte dessen Typ (zum Beispiel „Pico“ statt ESP32-S3).

**PR 204, Pro-S3:** Neu `headless_usb_detect.display_name`. Bei Typ „Pro“ und bekanntem Anschluss bestimmt der Chip den Namen in der Statusanzeige („Verbunden mit Pro-S3/COM25“), nur mit der Einstellung ESP32-S3 Unterstützung.

**PR 205, Umlaute in der Liste der USB Geräte:** PowerShell schreibt das JSON als UTF-8-Bytes, Python liest UTF-8 (vorher cp850 gegen cp1252: „Eingabeger„t“).

**PR 206, CH343 kein Nano:** Der Ausschluss des CH343 (1A86:55D3) bei Nano (AM328) und Uno gilt auch ohne die Einstellung ESP32-S3 (`csv/Lichtmaschinen_prop.json` 1.16, `DEFAULT_RULES`). Ohne Einstellung steht der Anschluss unter „unbekannt“. **Bei der Übernahme geändert:** Der PR hatte in `match_filter` die s3-Bedingung für alle Ausschlüsse entfernt; damit galt auch der Ausschluss des nativen USB (303A) bei den schwachen Filtern immer, entgegen der PR-Beschreibung, und `test_esp32s3` schlug fehl. Die Bedingung bleibt; der CH343-Ausschluss hat kein `s3` mehr und gilt damit immer. Tests `test_esp32s3` (1.02) und `test_hardware_type` (1.06) auf das neue Verhalten angepasst.

**PR 207, MllReplyLine (Firmware):** `MllReplyLine(port, Format, ...)` baut die Zeile selbst mit `vsnprintf` (ein Puffer `MLL_CFG_LINE_MAX`, ein `write` mit `flush`). INFO/ACK in `MLLDynConfig.h`, alle `!MLLWIFI`-Antworten in `ESP32WifiUsb.h` (neu `#include <WiFi.h>`) und Nonce/OK in `ESP32DeviceConnection.h` nutzen sie. Hinweis von Jueff: Die OTA-Variante des ESP32 linkte in seiner isolierten Kopie nicht (setup/loop fehlen), Ursache offen.

**PR 208, Autoconnect ohne Dialog, Chip-Prüfung unter der Sperre:** Nach „Board und USB Port erkennen“ verbindet das Programm still (`_silent_connect(None, False, chip_check=True)`) statt über den Befehl Verbinden mit Dialogen. Neu `web_serial.chip_check_needed` und `verify_esp32_chip` (esptool unter `PORT_ACCESS_LOCK` über `serial_transport.locked_call`, höchstens einmal je Anschluss und Programmlauf); die Geräteauswahl nutzt dieselbe Funktion. **Bei der Übernahme geändert:** `_silent_connect` übergibt `chip_check` nur, wenn es gesetzt ist (sonst scheiterte `test_sheet_connection`, dessen Ersatz-Controller das Argument nicht kennt; die übrigen Aufrufe bleiben unverändert).

**PR 209, Geräte anderer Typen in der Geräteauswahl:** Mit „Unbekannte Ports anzeigen“ erscheinen auch Geräte anderer Typen (Classic, Pro, Pico) und unbekannte Anschlüsse. Bei OK mit einem Gerät eines anderen Typs fragt ein Dialog, welche LichtMaschine es ist (Auswahl nach `devices.detect`, Namen wie im Menü der Hardware Optionen); OK stellt das Board um und speichert das Gerät im Blatt. Neu `web_form_options.device_list`, `store_sheet_device`, gemeinsamer Dialograhmen `ask_dialog`.

**PR 210, Startmeldung ESP32S3:** Der Generator schreibt bei einem S3-Blatt `ESP32S3` in die Startmeldung. `serial_transport` kennt `BOARD_ESP32S3`, nimmt die Sendeparameter über `fallback_key` vom ESP32, und `type_mismatch` sieht ESP32 und ESP32S3 als eine Familie. `_connected_type` liefert `ESP32S3`. Ersetzte Zeilen bei der Übernahme als `(entfallen)` ergänzt.

**PR 211, showColor:** Die LED-Kette wird beim Start ohne `SETUP_FASTLED` mit `controller.showColor(CRGB(0,0,0), 256, 0)` gelöscht statt mit `clearLeds(256)` (soll mit FastLED 3.10 über `leds[]` hinaus schreiben).

**PR 212, MLLIDENT nur an ESP32 und Pico:** `_Ident_Send_Now` sendet nur bei Board `esp32` oder `pico`, nicht an einen Nano oder ohne Board.

**PR 213, Extensions-Loop:** `extensions.loop()` läuft am Ende von `MLLMainLoop()` im Thread von `MobaLedLib.Update()` (ESP32: MLLTask), `extensions.loop2()` nur auf dem ESP32 am Ende von `loop()`. Vorher konnte ein `Set_Input()` aus `loop()` mitten in `Update()` treffen.

**Geprüft (Cloud-Container, Linux, ohne tkinter über `no_tk`):** `ast.parse` aller geänderten Python-Dateien; alle Testdateien einzeln (86 Dateien): grün bis auf `test_esp32s3` und `test_hardware_type` mit je einem Fehlschlag, der deutsche Texte erwartet (im Container keine deutsche Locale; auf main 6.37 genauso). REQUIRED_FILES gegen die Dateiköpfe geprüft. **Nicht geprüft:** Firmware übersetzt (ESP32, ESP32-S3, Pico, Nano, OTA-Variante), Hardware, Oberfläche (neuer Dialog der Geräteauswahl, stiller Autoconnect), Windows (PowerShell-Ausgabe).

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.38 | VERSION, REQUIRED_FILES; Startblatt aktivieren (203); Statusanzeige Pro-S3 (204); stiller Autoconnect nach der Geräteauswahl, `_silent_connect(chip_check)` (208); `_connected_type` ESP32S3 (210) |
| `proggen/M39_Simulator.py` | 1.16 | Hinweis zu fehlenden Extensions nur bei Setup simulieren (202) |
| `headless/headless_usb_detect.py` | 1.05, 1.06 | `display_name` (204); CH343-Ausschluss ohne s3 (206) |
| `csv/Lichtmaschinen_prop.json` | 1.16 | CH343-Ausschluss bei AM328 und Uno ohne s3 (206) |
| `_web/web_usb_list.py` | 1.02 | PowerShell-Ausgabe als UTF-8 (205) |
| `_web/web_serial.py` | 1.44 | `chip_check_needed`, `verify_esp32_chip`, `connect_silent(chip_check)` (208) |
| `_web/web_form_comport.py` | 1.60, 1.61 | Chip-Prüfung über `web_serial` (208); Geräte anderer Typen, Abfrage der LichtMaschine, `ask_dialog` (209) |
| `_web/web_form_options.py` | 1.98 | `device_list`, `store_sheet_device` (209) |
| `serial_transport.py` | 1.02, 1.03 | `locked_call` (208); `BOARD_ESP32S3`, `fallback_key`, `type_mismatch` (210) |
| `proggen/M06_Write_Header.py` | 1.29 | Startmeldung ESP32S3 (210) |
| `proggen/M07_COM_Port_New.py` | 1.35 | MLLIDENT nur an ESP32 und Pico (212) |
| `LEDs_AutoProg/LEDs_AutoProg.ino` | ShowColor 1.00, ExtLoop 1.00 | showColor statt clearLeds (211); extensions.loop() im Thread von Update() (213) |
| `LEDs_AutoProg/MLLAdminCommunication.h` | 1.02 | `MllReplyLine` mit Format und Varargs (207) |
| `LEDs_AutoProg/MLLDynConfig.h` | 1.08 | INFO und ACK ohne eigene Puffer (207) |
| `LEDs_AutoProg/ESP32WifiUsb.h` | 1.01 | WLAN-Antworten über `MllReplyLine` (207) |
| `LEDs_AutoProg/ESP32DeviceConnection.h` | 1.01 | Nonce und OK über `MllReplyLine` (207) |
| `test_simulator_hinweis.py` | 1.00 | neu (202) |
| `test_verbindungstyp_s3.py` | 1.00 | neu (204) |
| `test_usb_detect.py` | 1.05 | CH343 ohne Einstellung kein Nano (206) |
| `test_esp32s3.py` | 1.01, 1.02 | Antwortzeilen (207); Erwartung CH343 angepasst (Übernahme) |
| `test_chip_lock.py` | 1.00 | neu (208) |
| `test_geraeteauswahl_typwechsel.py` | 1.00 | neu (209) |
| `test_hardware_type.py` | 1.05, 1.06 | andere Typen mit „Unbekannte Ports anzeigen“ (209); CH343 beim Blatt Nano (Übernahme) |
| `test_esp32s3_startmeldung.py` | 1.00 | neu (210) |
| `test_serial_transport.py` | – | Nano, None und leer bekommen kein MLLIDENT (212) |

Neue Punkte für die Betatest-Checkliste (aus den PRs, beim nächsten Release eintragen): Simulator ohne Extensions-Bau (Hinweis nur bei Setup simulieren); Start mit einem Blatt außerhalb DCC zeigt dessen Typ; Anzeige „Pro-S3“; Umlaute in der Liste der USB Geräte; CH343 nicht als Nano (mit und ohne Einstellung); WLAN über USB (Scan, Anmeldung), Geräteverbindung, Konfiguration INFO/ACK; neue LichtMaschine ohne Firmware nach „Board und USB Port erkennen“ ohne Dialog; Geräteauswahl mit Gerät eines anderen Typs und Typwechsel; Startmeldung „ESP32S3“; Start nach Firmware-Update mit FastLED 3.10 (LEDs dunkel); Nano bei der Geräteauswahl ohne MLLIDENT; Erweiterung mit Zeitschaltung (P_Schedule) auf ESP32.

---

## 6.37 (2026-12-17): Übertragen aus dem Timeline Editor im Goto Mode

Anlass: Harold (2026-12-16, Bildschirmfoto und Log): Nach „Übertragen“ im Timeline Editor und Klick auf die Zielzeile im Programm Generator kommt immer „Fehler: Seite gewechselt während der Eingabe in einer Zelle“, der Eintrag wird nicht geschrieben.

**Ursache:** `pattgen/M13_Goto_Act.Get_Additional_Goto_Activation_Macro` aktiviert bei eingeschaltetem Goto Mode den Patterngenerator (`PG.ThisWorkbook.Activate()`), um die Pfeile zu zeichnen. Gibt es nur einen Startpunkt (`Goto_Start_Points <= 1`), kehrte die Funktion zurück, ohne das vorher aktive Arbeitsbuch (Programm Generator) wieder zu aktivieren. `M50.Get_Description_Range_from_Act_Row` und `M25.Make_sure_that_Col_Variables_match` lasen danach das Blatt „Main“ des Patterngenerators (Page_ID `*`) und meldeten den Blattwechsel. Im Log: `Copy_Pattern: PatternWorkbook Main`, danach `Seitenname: Main Page_ID: *`.

**Korrektur:** Auch beim frühen Rücksprung `X02.activate_workbook(ActWB)`. Die anderen Rücksprünge taten das schon.

**Geprüft (Cloud-Container, Linux, ohne tkinter über `no_tk`):** `ast.parse` der geänderten Dateien; neuer Test `test_goto_act_workbook.py` scheitert ohne die Korrektur und ist mit ihr grün; `test_timeline_transfer.py` und weitere Timeline-Tests grün. **Nicht geprüft:** Übertragen am PC mit echtem Muster im Goto Mode.

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.37 | VERSION, REQUIRED_FILES |
| `pattgen/M13_Goto_Act.py` | 1.01 | Goto Mode mit einem Startpunkt: vorher aktives Arbeitsbuch wieder aktivieren |
| `test_goto_act_workbook.py` | 1.00 | neu: Test dazu |

---

## 6.36 (2026-12-16): Pull Requests 195 bis 199 (Jueff)

Anlass: Pull Requests 195 bis 199 von Jueff, übernommen auf Wunsch von Harold (2026-12-16). Zusammengeführt in der Reihenfolge 195, 198, 199, 196, 197. Konflikte: `M30_Tools.py` (195 und 197 bringen beide `Expand_Pin_Ranges`; die Fassung aus 195 mit `isinstance`-Prüfung bleibt, Kopf aus 197, der beides beschreibt), `web_tabs.py` (196 und 197 beide 1.48; ein gemeinsamer History-Eintrag 1.48), `csv/Web_Languages.csv` (beide Textblöcke übernommen).

**PR 195, Pin-Bereiche:** Die Pin-Listen in `csv/Platform_Parameters.csv` (`*_Pins`) dürfen Bereiche `x-y` enthalten (zum Beispiel `1-2 4-18 21`). `M30.Get_Platform_String` löst sie für alle Plattformen auf, bevor der Wert zwischengespeichert wird. Nur Parameter auf `_Pins`, nur Teile der Form `Zahl-Zahl`, `5-3` zählt abwärts, `A0`, `V` usw. bleiben unverändert.

**PR 196, Reiter Plattform Parameter:** Neuer, schreibgeschützter Reiter „Plattform Parameter“ (Adresse `/Plattformparameter`, Modul `_web/web_platform_params.py`) für Entwickler. Er liest die CSV direkt (das Blatt lädt nur die Spalten A bis E), Plattformspalten aus der Kopfzeile („Settings Name“), Verweise `=Name` aufgelöst, Rückfälle aus `serial_transport.PLATFORM_FALLBACK` kursiv und gelb, Zeile `Parent` getrennt. Nur mit der neuen Einstellung `ShowPlatformParams` (Spezialeinstellungen, Vorgabe aus), im Anfänger Modus nie sichtbar.

**PR 197, ESP32-S3 (experimentell):** ESP32-S3 als Untertyp der LichtMaschine Pro hinter der neuen Einstellung `ESP32S3Support` („ESP32-S3 Unterstützung (experimentell)“, Spezialeinstellungen, Vorgabe aus). Erkennung über USB-ID mit Chipprüfung (esptool) nach dem Portwechsel, eigene PlatformIO-Umgebungen `esp32s3`/`esp32s3usb` mit FastLED 3.10.10 nur dort, Spalte ESP32S3 und Zeile `Parent` in `csv/Platform_Parameters.csv` (Werte der Eltern-Plattform für leere Zellen, Plattformen nur in der CSV über `Csv_Platform_Value`). Der native USB-Stecker des S3 ist gesperrt (HWCDC verliert Daten), es gilt der Stecker mit USB-Seriell-Wandler. `webmobaledlib.py` verbindet `headless_usb_detect.S3_PROVIDER` mit `web_tabs.is_esp32s3_support`. **Achtung:** Firmware (`LEDs_AutoProg`: Antworten als eine Zeile, `setTxTimeoutMs`) und Bibliothek (`libraries/MobaLedLib`: `CRGB*` statt `struct CRGB*`, S3-Zweig im AnalogScanner, CAN auf dem S3 ausgeschlossen) wirken auf alle Boards. Die Pins der Spalte ESP32S3 stammen aus der Espressif-Dokumentation, nicht aus dem Board-Layout.

**PR 198, Hänger-Wächter:** `web_logging` prüft einen Herzschlag der Ereignisschleife in einem eigenen Faden. Steht sie über 5 s still, schreibt er einmal je Hänger einen Kopf und die Aufrufe aller Threads in `webmobaledlib-crash.log` (faulthandler schreibt nur bei einem Absturz). Der fehlende Dateikopf nach den Regeln wurde ergänzt.

**PR 199, Pico-Bootmodus:** Der Aufruf `python headless_pico.py boot` (mbed-Upload ohne WinUSB-Treiber) fand `serial_transport` nicht, weil `sys.path` nur den Ordner `headless` enthielt; gemeldet wurde „Der Pico meldet sich nicht im Bootmodus“. Jetzt wird der Ordner `python` in `sys.path` aufgenommen, ein fehlendes Modul wird mit Modulnamen gemeldet (`flash_uf2`, `enter_boot_mode`).

**Geprüft (Cloud-Container, Linux, Python 3.13, ohne tkinter über `no_tk`):** `ast.parse` aller geänderten Python-Dateien; ganze Testsammlung (82 Dateien, je Datei ein Prozess): alle grün außer `test_headless_contract` (braucht echtes tkinter, scheitert auf 6.35 genauso) und `test_firmware_dblclick_page` (hängt, startet einen Server; auch bei Jueff nicht ausgewertet). `test_esp32s3` und `test_hardware_type` erwarten deutsche Texte und laufen nur mit deutscher Systemsprache (`LANG=de_DE.UTF-8`) grün, mit englischer Vorgabe scheitern je ein Test an der Übersetzung. `web_i18n.py check`: keine neuen fehlenden Texte. **Nicht geprüft:** Hardware (ESP32-S3-Board, Nano, klassischer ESP32 und Pico mit der geänderten Firmware und Bibliothek, Pico-Upload ohne Treiber), Darstellung des Reiters Plattform Parameter im Browser, Dunkler Modus, macOS, Raspberry Pi, iPad.

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.36 | VERSION, REQUIRED_FILES; Reiter Plattform Parameter (PR 196); Einstellung ESP32-S3 an die Erkennung anbinden (PR 197) |
| `proggen/M30_Tools.py` | 1.04 | `Expand_Pin_Ranges` (PR 195), Spalte nach `Get_PlatformKey`, `Csv_Platform_Value` mit Zeile `Parent` (PR 197) |
| `_web/web_platform_params.py` | 1.00 | neu: Reiter Plattform Parameter (PR 196) |
| `_web/web_tabs.py` | 1.48 | Einstellungen `ShowPlatformParams` (PR 196) und `ESP32S3Support`, `is_esp32s3_support` (PR 197) |
| `_web/web_logging.py` | 1.07 | Hänger-Wächter (PR 198), Kopf ergänzt |
| `headless/headless_pico.py` | 1.06 | `sys.path` beim Aufruf als Datei, Meldung bei fehlendem Modul (PR 199) |
| `proggen/M02_Public.py` | 1.07 | Build-Optionen ESP32-S3, `Is_ESP32S3`, `S3_Enabled` (PR 197) |
| `proggen/M02a_Public.py` | 1.03 | `Get_PlatformKey` (PR 197) |
| `proggen/M06_Write_Header.py` | 1.28 | Sperre des USB-Steckers, Chip nach Anschluss (PR 197) |
| `proggen/M06_Write_Header_SW.py` | 1.21 | Hinweis „andere Plattform“ kennt ESP32S3 (PR 197) |
| `proggen/M08_ARDUINO.py` | 1.52 | PlatformIO-Umgebungen `esp32s3`, `esp32s3usb` (PR 197) |
| `proggen/M42_Dyn_Config.py` | 1.18 | Umgebung für schnellen Upload (PR 197) |
| `proggen/UserForm_Options.py` | 1.07 | Optionsfelder für den S3 (PR 197) |
| `_web/web_form_comport.py` | 1.59 | Spalte Typ, gesperrte Zeile, CPU-Prüfung nach Portwechsel (PR 197) |
| `_web/web_form_options.py` | 1.97 | Board erkennen (PR 197) |
| `_web/web_serial.py` | 1.43 | Verbinden am USB-Stecker gesperrt (PR 197) |
| `headless/headless_usb_detect.py` | 1.04 | Erkennungsregeln mit `not` und Schalter `s3` (PR 197) |
| `headless/headless_esp32_ota.py` | 1.20 | `detect_chip`, `erase_filesystem` für den S3 (PR 197) |
| `csv/Platform_Parameters.csv` | – | Spalte ESP32S3, Zeile Parent (PR 197) |
| `csv/Lichtmaschinen_prop.json` | – | Erkennungsregeln (PR 197) |
| `csv/Web_Languages.csv` | – | 14 neue Texte (PR 196), 10 neue Texte (PR 197) |
| `LEDs_AutoProg/LEDs_AutoProg.ino`, `MLLAdminCommunication.h`, `MLLDynConfig.h` | – | Antworten als eine Zeile, `setTxTimeoutMs`, Plattform ESP32S3 (PR 197) |
| `libraries/MobaLedLib/src/MobaLedLib.cpp`, `MobaLedLib.h`, `AnalogScannerESP32.cpp`, `MLL_CAN/ESP32SJA1000.cpp` | – | S3-Zweig, CAN auf dem S3 aus, `CRGB*` (PR 197) |
| `test_pinbereiche.py` | 1.00 | neu: 3 Tests (PR 195) |
| `test_plattform_ansicht.py` | 1.00 | neu: 17 Tests (PR 196) |
| `test_esp32s3.py` | 1.00 | neu (PR 197) |
| `test_hardware_type.py`, `test_usb_detect.py` | 1.04 | S3-Fälle (PR 197) |
| `test_haenger_waechter.py` | 1.00 | neu: 6 Tests (PR 198) |
| `test_pico_driver.py` | 1.02 | Test für fehlendes Modul (PR 199) |
| `install/BETATEST_Checkliste.md` | 4.88 | Release 6.36: Punkte 562 bis 570 |
| `install/ANLEITUNG_Installation.md` | 6.36 | Release 6.36: Datei-Version |
| `wiki/webmobaledlib/pg_speichern.txt` | 1.14 | Arbeitsbereiche: WLAN/OTA gilt je Arbeitsbereich, Passwörter für alle (Wunsch Harold vom 2026-12-15) |
| `wiki/webmobaledlib/ota.txt` | 1.11 | Hinweis auf Arbeitsbereiche |
| `wiki/webmobaledlib/wz_programm_einstellungen.txt` | 1.28 | Spezialeinstellungen: Plattform Parameter anzeigen, ESP32-S3 Unterstützung, Konsolenfenster anzeigen; Timeline Editor2 entfernt (seit 6.28 weg) |
| `wiki/webmobaledlib/seiten_update.txt` | 1.27 | Spalte „Seit Paket 6.35“ |

**Für die Checkliste (nächstes Release):** Pin-Bereiche in `A_Pins` (PR 195); Reiter Plattform Parameter mit Einstellung und im Anfänger Modus (PR 196); Einstellung ESP32-S3, alle bisherigen Geräte einmal verbinden, bauen und hochladen, ESP32-S3 mit Hardware (PR 197); Pico-Upload ohne WinUSB-Treiber und mit fehlendem Programmteil (PR 199). Texte stehen in den PR-Beschreibungen.

**Release 6.36** (2026-12-16): `Release_Stand_6.36.zip` mit `tools/release_bauen.py`, Vorpaket Release 6.35. Harold hat Pico, Nano und ESP32 mit 6.36 getestet (ok).

---

## 6.35 (2026-12-15): WLAN/OTA des ESP32 je Arbeitsbereich (Issue 191)

Anlass: Meldung von Harold (Issue 191). Arbeitsbereich Test_Peter_ESP32 mit WLAN/OTA aus, Kopie Test_Peter_ESP32_WLAN mit WLAN/OTA an. Nach dem Wechsel zurück war auch im ersten Bereich WLAN/OTA an.

Ursache: Die WLAN-Einstellungen gehören seit 3.40 zum Blatt (`esp32_wlan`, in der Arbeitsmappe gesichert). `save_settings` schrieb aber zusätzlich WLAN, OTA und Hostname als „Vorgabe für neue Blätter“ in `esp32-ota.json` im globalen Datenordner. `load_settings` nahm diese Vorgabe für jedes Blatt ohne eigene Werte, zum Beispiel wenn der Dialog im Bereich nie gespeichert wurde und „aus“ nur der Standard war. So galt die zuletzt gespeicherte Einstellung in allen Arbeitsbereichen.

Umsetzung: Die Vorgabe steht jetzt in `esp32_wlan_vorgabe.json` im Ordner des Arbeitsbereichs (`arbeitsbereich.current_dir`) und wird beim Duplizieren, Exportieren und Importieren mitgenommen (`AREA_FILE_PREFIXES`). Ohne Vorgabe ist WLAN/OTA aus. Nur im Bereich Standard gelten, solange er keine eigene Vorgabe hat, die alten globalen Werte (Installationen bis 6.34). Die Passwörter je Gerät bleiben in `esp32-ota.json` (gehören zum Rechner). Außerdem gehört `esp32_wlan` jetzt zur Signatur der Arbeitsmappe (`workbook_signature`): eine Änderung im WLAN/OTA-Dialog löst die Zwischensicherung aus und zählt beim Beenden als Änderung.

**Geprüft:** neuer Test `test_esp32_wlan_bereich.py` (4 Tests, genau der Ablauf aus Issue 191), `test_arbeitsbereich`, `test_quit_unchanged`, `ast.parse`, ganze Testsammlung im Cloud-Container: dieselben Dateien scheitern wie auf 6.34 (kein tkinter bzw. kein Browser im Container), keine neuen Fehler. **Nicht geprüft:** im Programm mit echten Arbeitsbereichen und am ESP32.

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.35 | VERSION, REQUIRED_FILES, `workbook_signature` mit `esp32_wlan` |
| `headless/headless_esp32_ota.py` | 1.19 | Vorgabe je Arbeitsbereich (`esp32_wlan_vorgabe.json`, `_area_dir`, `_read_area_defaults`, `_write_json`), ohne Vorgabe WLAN/OTA aus |
| `arbeitsbereich.py` | 1.01 | `esp32_wlan_vorgabe` in `AREA_FILE_PREFIXES` |
| `test_esp32_wlan_bereich.py` | 1.00 | neu: 4 Tests |
| `install/BETATEST_Checkliste.md` | 4.87 | Release 6.35: Punkte 548 bis 561 (6.32 bis 6.35) |
| `install/ANLEITUNG_Installation.md` | 6.35 | Release 6.35: Datei-Version |

**Release 6.35** (2026-12-15): `Release_Stand_6.35.zip` mit `tools/release_bauen.py`, Vorpaket Release 6.30. Harold hat 6.35 getestet („funktioniert“).

---

## 6.34 (2026-12-15): Pull Requests 189 und 186, Plattformparameter

Anlass: Pull Requests 189 und 186 (beide Jueff), übernommen auf Wunsch von Harold (2026-12-15).

**PR 189, Pin-Listen ohne Leerzeichen:** Die Pin-Listen in `csv/Platform_Parameters.csv` (`SPI_Pins`, `A_Pins`, `I_Pins`, `O_Pins`, `OV_Pins`, `Pu_Pins`) brauchten ein Leerzeichen am Anfang und am Ende, weil der Code mit `InStr(Liste, ' ' + Pin + ' ')` suchte und `SPI_Pins` ohne Trenner vor die Liste setzte.

Umsetzung: Neue Funktion `Pin_In_List` in `M06_Write_Header_SW` teilt die Liste an Leerzeichen und vergleicht ganze Einträge („1“ steht nicht in „10 11“). `Set_PinNrLst_if_Matching` und `_Board_Hint` nutzen sie; `SPI_Pins` wird mit einem Leerzeichen vor die Liste der Plattform gesetzt. Die Werte in der CSV bleiben unverändert und funktionieren mit und ohne Leerzeichen; nur der Hinweis „list must have leading & trailing blanks“ entfällt in sechs Kommentaren.

**PR 186, Sendeparameter aus der Plattformtabelle:** Die Sende- und Verbindungsparameter der LichtMaschine standen fest in `serial_transport.py` und waren aus den Regeln des Excel-Programms 3.6.0 abgeleitet. Excel ist keine Vorlage mehr. Elf neue Zeilen in `csv/Platform_Parameters.csv` je Plattform (Nano = AM328, ESP32, Pico): `TxRepeat` (2/1/1), `TxCharPauseUs` (5000/0/0), `ServoSleepUsPerLed` (33/0/0), `ServoBytewise` (true/false/false), `DtrOnOpen` (false/false/true), `ConnectRetryIntervalMs` (100), `ConnectMaxTries` (20), `AskBootPico` (true), `TxQueueMax` (20), `SerialBaudrate` (115200), `ServoLedChangePauseMs` (200). `serial_transport.platform_values` liest sie über `M30.Get_Platform_String` (leise); fehlt ein Wert (ältere CSV im Datenordner) oder ist er ungültig, gilt `PLATFORM_FALLBACK` mit denselben Werten. `Policy`, `board_needs_dtr`, `trim_value_messages`, `make_port` und `open_port` nutzen die Werte; die Verbindungswerte, die Warteschlangengrenze, die Baudrate und die Servo-Pause gelten für die im Blatt eingestellte Plattform (`connect_values`, `ask_boot_pico`, `sheet_value`). Die Konstanten `DEFAULT_TX_PAUSE_US`, `HANDSHAKE_CHAR_PAUSE_US`, `SERVO_US_PER_LED` und die ungenutzte Funktion `_excel_platform` in `web_serial` entfallen. Bei unveränderter CSV ändert sich das Verhalten nicht. Hinweis: Wiederholung und Pause folgen jetzt `TxRepeat` und `TxCharPauseUs`, nicht mehr `UseHardwareHandshake`.

**Geprüft:** neue Tests (`test_pinlisten.py` 7, `test_plattform_csv.py` 16), angepasste Tests `test_serial_transport.py` und `test_servo_slider.py`, `ast.parse`, ganze Testsammlung im Cloud-Container (Linux): bis auf `test_firmware_dblclick_page` und `test_headless_contract` ohne Fehler; diese beiden scheitern auf main 6.33 genauso (kein Browser bzw. kein tkinter im Container). **Nicht geprüft:** Erzeugen einer vollständigen Konfiguration, Hardware (Nano, ESP32, Pico: Testtasten, Servo Test, Verbinden), Lesen der Werte aus dem geladenen Blatt (die Tests setzen die Werte aus der CSV-Datei ein).

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.34 | VERSION, REQUIRED_FILES |
| `serial_transport.py` | 1.01 | `platform_values`, `PLATFORM_FALLBACK`, `connect_values`, `ask_boot_pico`, `sheet_value`; `Policy`, `board_needs_dtr`, Warteschlange und Baudrate nach den Parametern (PR 186) |
| `_web/web_serial.py` | 1.42 | Servo byteweise nach `ServoBytewise`, Anfragen beim Verbinden nach `connect_values`, Warteschlangengrenze `TxQueueMax`, `_excel_platform` entfällt (PR 186) |
| `_web/web_servotest.py` | 2.21 | Pause beim Wechsel der LED-Nummer aus `ServoLedChangePauseMs` (PR 186) |
| `proggen/M07_COM_Port_New.py` | 1.34 | `AskBootPico` aus der CSV (PR 186) |
| `test_plattform_csv.py` | 1.00 | neu: 16 Tests (PR 186) |
| `test_serial_transport.py` | 1.01 | an die CSV angepasst (PR 186) |
| `test_servo_slider.py` | 1.08 | zwei Tests setzen die Sendepolicy (PR 186) |
| `proggen/M06_Write_Header_SW.py` | 1.20 | `Pin_In_List` (ganze Einträge); `Set_PinNrLst_if_Matching` und `_Board_Hint` nutzen sie; `SPI_Pins` mit Leerzeichen vor der Liste |
| `proggen/M30_Tools.py` | 1.03 | Kommentar in `Test_Get_Platform_String` ohne den Hinweis |
| `csv/Platform_Parameters.csv` | – | Hinweis „list must have leading & trailing blanks“ in 6 Zeilen entfernt, Werte unverändert (PR 189); 11 neue Sendeparameter (PR 186) |
| `test_pinlisten.py` | 1.00 | neu: 7 Tests |

---

## 6.33 (2026-12-15): Issue 187, Leertaste schaltet Aktiv wieder um

Anlass: Issue 187 (Harold): Die Umschaltung des Hakens in Spalte Aktiv mit der Leertaste (seit 2.93) und das Kontextmenü „Zeilen aktivieren/deaktivieren“ gingen nicht. Zwei getrennte Ursachen, beide von Harold nachgestellt (Protokoll und Bildschirmfoto).

**1. Leertaste startete das Hochladen neu:** Zwei Zeilen markiert, „Setup übertragen“, Fehlermeldung („Mehr LED Gruppen verwendet als LED Ausgangspins definiert“) geschlossen, Leertaste: statt die Haken umzuschalten, lief das Hochladen erneut (im Protokoll viermal „Aktive Zelle vor dem Befehl“). Der Knopf der Werkzeugleiste behielt nach dem Mausklick den Tastaturfokus; der Quasar-Dialog gibt beim Schließen den Fokus an das vorher fokussierte Element zurück, also an den Knopf, und die Leertaste löste ihn aus. `JS_SPACE_KEY` reagiert nur auf eine Zelle mit Fokus und kam nicht zum Zug. Erst ein Klick in die Tabelle half.
- `web_toolbar` 1.04: Jeder Knopf der Werkzeugleiste unterdrückt das Standardverhalten von `mousedown` (`NO_FOCUS_JS`, nur linke Taste): er nimmt beim Mausklick keinen Fokus an (wie das Excel-Menüband), der Klick selbst kommt weiter. Mit der Tab-Taste bleibt er erreichbar. Gilt auch für die Knöpfe im Timeline-Reiter und den Ansichtsumschalter (gleiche Funktion).
- Neuer Parameter `after` von `build_tool_button`: wird nach dem Ende des Befehls aufgerufen, auch bei einem Fehler. `webmobaledlib.py` übergibt `refocus_table` (`window.mllRefocusLater()`: die zuletzt benutzte Zelle bekommt den Fokus zurück, wenn kein Dialog offen ist und der Fokus nicht schon in einer Zelle oder einem Eingabefeld steht).

**2. Haken in sonst leeren Zeilen ließ sich nicht entfernen:** `plan_active_toggle` ließ „ganz leere“ Zeilen unverändert; gezählt wurde der Inhalt ohne die Spalte Aktiv. Eine Zeile, in der nur der Haken steht (Bildschirmfoto: Zeilen 63 bis 73), galt damit als leer, die Leertaste und das Kontextmenü taten nichts. Jetzt zählt eine Zeile mit Haken als benutzt (`used`): der Haken wird entfernt. Zeilen ganz ohne Inhalt und ohne Haken bleiben wie bisher unverändert.

**3. Menü öffnete sich mit der Leertaste wieder:** Menü „Datei“ öffnen, in eine Zelle klicken (Menü schließt), Leertaste: das Menü ging wieder auf. Gleiche Ursache wie 1: der Menüknopf hatte den Fokus, und Quasar gibt ihn beim Schließen des Menüs an den Knopf zurück. Jetzt nehmen die Knöpfe der Menüleiste (Datei, Tabelle, Einstellungen, Hilfe, ...) beim Mausklick keinen Fokus an (`NO_FOCUS_JS`), die Menüs und das Untermenü Arbeitsbereich haben `no-refocus`, und beim Schließen (`hide`) bekommt die zuletzt benutzte Zelle den Fokus (`mllRefocusLater`). Im Browser geprüft (NiceGUI 3 und 4): alt öffnet die Leertaste das Menü wieder, neu bleibt es zu und die Leertaste schaltet den Haken der angeklickten Zeile um.

**Geprüft:** im Browser (Chromium, NiceGUI 3.19 und 4.1, altes gegen neues Verhalten): nur Haken, Leertaste: alt unverändert, neu entfernt; Werkzeugknopf „Delete table“, Abbrechen, Leertaste: alt Fokus auf `body` und keine Wirkung, neu Fokus in der Zelle und die Haken der markierten Zeilen werden umgeschaltet. **Nicht geprüft:** der Ablauf mit echter Fehlermeldung beim Hochladen an Harolds PC (im Cloud-Container läuft kein Hochladen bis zum Fehler).

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.33 | VERSION, REQUIRED_FILES, `refocus_table` an den Knöpfen der Werkzeugleiste, `plan_active_toggle` zählt Zeilen mit nur dem Haken, Menüleiste ohne Fokus und mit `no-refocus` |
| `_web/web_toolbar.py` | 1.04 | Knöpfe ohne Fokus beim Mausklick (`NO_FOCUS_JS`), Parameter `after` |
| `test_issue187_space.py` | 1.00 | neu: 10 Tests (Regel der Leertaste, kein Fokus, `after` auch bei Fehler, Einbindung, Menüleiste) |

---

## 6.32 (2026-12-15): Pull Requests 177 bis 183

Anlass: Pull Requests 177 bis 183 (alle Jueff), übernommen auf Wunsch von Harold (2026-12-15).

**PR 177, Start-LED-Nummer inaktiver Zeilen (Forum 1349):** Nach dem Entfernen des Aktiv-Hakens blieb die Start-LED-Nummer der Zeile stehen, dieselbe Nummer stand dadurch doppelt. `Clear_LED_Nr_Columns` leerte die Zelle mit `.Formula = '=""'` (Excel-Weg); `P01.Cells` liefert in der Web-Umsetzung bei jedem Aufruf ein neues CRange-Objekt, `Formula` wirkt dort nicht auf den Zellwert. Jetzt wird der Zellwert direkt auf '' gesetzt. Neuer Test `test_led_nr_inaktiv.py`.

**PR 178, Offline-Zeile der Geräteauswahl:** Der gespeicherte Anschluss („Pro COM24 offline“) stand auch neben angeschlossenen Geräten in der Liste. `web_form_comport` hängt die Offline-Zeile nur noch an, wenn kein wählbares Gerät angeschlossen ist (gleiche Logik wie die Vorauswahl seit 1.38).

**PR 179, Konfiguration übertragen:** Beim Test mit der LichtMaschine Pro (ESP32-S3, frisch hochgeladen, Dateisystem gelöscht) blieb die Antwort auf `DATA 96` aus, der zweite Durchlauf mit denselben Daten lief sofort. `send_blob` (headless_dyn_config 1.12) wiederholt jetzt die ganze Übertragung bis zu zweimal, wenn die Antwort auf einen DATA-Block ausbleibt (`DynConfigNoAnswer`; vorher `~MLLCFG ABORT`, 0,2 s Pause). Nicht wiederholt werden Fehler vom Gerät, falsche Bestätigung, fehlende Antwort auf BEGIN oder END. **Geänderte Regel:** Passt die Firmware (Signatur aus INFO) und scheitert nur die Übertragung, fällt `Try_Config_Only` nicht mehr auf das ganze Programm zurück (M42 1.16: `ConfigSendError`, `_send_failed`, `Send_Failed()`); M08 1.51 zeigt eine Meldung statt zu bauen, `Last_Upload.ok=False`. USB und WLAN. Rückfall bleibt bei fehlender INFO-Antwort, nicht zu öffnendem Anschluss und falscher Signatur. Ein verlorenes END-OK gilt jetzt ebenfalls als gescheiterte Übertragung ohne Build. 1 neuer Text. Neue Tests `test_dyn_config_retry.py`, `test_dyn_config_nofallback.py`.

**PR 180, Auto-Connect während Upload:** Ein Klick auf „Kompilieren und Hochladen“ kurz nach dem Start: `startup_autoconnect` wartete höchstens 5 s auf `state["busy"]` und öffnete danach den Anschluss auch bei laufendem Build (esptool: „Could not open COM3“). Neu `autoconnect_wait_idle`; läuft nach der Wartezeit noch ein Vorgang, wird übersprungen (Protokollzeile), zusätzlich Prüfung direkt vor Verbinden und Suche. Neuer Test `test_autoconnect_busy.py`.

**PR 181, Zeitlimit beim Verbinden:** ESP32-S3 am nativen USB: Verbinden hing nach „#?“ dauerhaft. `web_serial` 1.41 setzt während des Handshakes `write_timeout = 2 s` (`connect_write_timeout`), `flush()` und Schließen laufen mit Frist (`_call_limited`), ein Schreib- oder Lesefehler schließt den Anschluss und steht im Protokoll. `M07_COM_Port_New` 1.33: `flush()` und `close()` der Geräteabfragen mit Frist (`_Limited`), sonst hielt ein hängender Treiber `PORT_ACCESS_LOCK` (Tester: 79 s). Ursache beim ESP32-S3 nicht bewiesen. Neuer Test `test_connect_write_timeout.py`.

**PR 182, Typ-Warnung:** Nach dem Hochladen auf einen ESP32 erschien „Verbunden ist ein Nano …“: eine Firmware ohne Konfiguration meldet `LEDs_AutoProg: no configuration,0` ohne Typ, `_connected_type()` machte daraus „Nano“. Neu `_startmessage_type()` (über `serial_transport.connected_type_from_startmessage`); `after_connect` und `_connected_type_ok` vergleichen damit, ein unbekannter Typ löst keine Warnung und keine Trennung am Hinweis-Anschluss aus. Beim Zusammenführen: `test_sheet_connection.py` (1.02) liest `_startmessage_type` mit aus, sonst schlugen zwei Tests fehl.

**PR 183, Wartezeit:** In `After_Full_Flash` 100 ms statt 500 ms zwischen den fünf Versuchen. Beim Zusammenführen mit PR 179 trug `M42_Dyn_Config.py` in beiden die Version 1.16: die Änderung aus PR 183 ist auf 1.17 umnummeriert (Kopf und Zeilenmarken).

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.32 | VERSION, REQUIRED_FILES, `autoconnect_wait_idle` und Prüfungen in `startup_autoconnect` (PR 180), `_startmessage_type` in `after_connect` und `_connected_type_ok` (PR 182) |
| `proggen/M20_PageEvents_a_Functions.py` | 1.22 | `Clear_LED_Nr_Columns` leert den Zellwert (PR 177) |
| `_web/web_form_comport.py` | 1.58 | Offline-Zeile nur ohne wählbares angeschlossenes Gerät (PR 178) |
| `headless/headless_dyn_config.py` | 1.12 | `send_blob` mit bis zu drei Versuchen, `DynConfigNoAnswer`, `_send_blob_once` (PR 179) |
| `proggen/M42_Dyn_Config.py` | 1.16, 1.17 | kein Rückfall bei passender Firmware (PR 179); 100 ms zwischen den Versuchen (PR 183) |
| `proggen/M08_ARDUINO.py` | 1.51 | bei `M42.Send_Failed()` Meldung statt Build (PR 179) |
| `csv/Web_Languages.csv` | – | 1 neuer Text (PR 179) |
| `_web/web_serial.py` | 1.41 | Zeitlimit für Schreiben, `flush()` und Schließen beim Verbinden (PR 181) |
| `proggen/M07_COM_Port_New.py` | 1.33 | `flush()` und `close()` der Geräteabfragen mit Frist (PR 181) |
| `test_led_nr_inaktiv.py` | 1.00 | neu (PR 177) |
| `test_hardware_dialog.py` | 1.03 | an PR 178 angepasst |
| `test_dyn_config_retry.py`, `test_dyn_config_nofallback.py` | 1.00 | neu (PR 179) |
| `test_dyn_config_wlan.py` | 1.07 | `ConfigSendError`, `Send_Failed`, ein neuer Test (PR 179) |
| `test_autoconnect_busy.py` | 1.00 | neu (PR 180) |
| `test_connect_write_timeout.py` | 1.01 | neu (PR 181) |
| `test_typwarnung_unbekannt.py` | 1.00 | neu (PR 182) |
| `test_sheet_connection.py` | 1.02 | `_startmessage_type` mit auslesen (Zusammenführen PR 182) |

**Tests:** Syntax aller geänderten Python-Dateien. Unter Linux (Cloud, ohne tkinter, mit `no_tk`): alle Testdateien der Sammlung ohne neue Fehlschläge; `test_headless_contract` scheitert in dieser Umgebung schon auf main 6.31 (tksheet braucht Tk), die Timeline- und Browser-Tests wurden nicht gestartet. Laut PRs unter Windows: die neuen Tests und `test_dyn_config`, `test_serial_transport`, `test_connection_signals`, `test_single_connection`. Nicht geprüft: Hardware (ESP32-S3, ESP32, Pico, Nano), Oberfläche, macOS, Raspberry Pi, iPad.

---

## 6.31 (2026-12-14): Wiki zu 6.30

Anlass: Harold („Ja bitte“, 2026-12-14): Die Wiki-Seiten sind online auf dem Stand des Pakets 6.30; die Neuerungen von 6.30 fehlten noch im Wiki, `seiten_update` soll die Änderungen seit Paket 6.30 zeigen.

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.31 | VERSION |
| `../wiki/webmobaledlib/pg_arduino.txt` | 1.25 | Typwechsel öffnet die Geräteauswahl ohne Rückfrage, Verbinden und Trennen schneller, gelber Hinweis bei anderem Gerät, Anschluss-Hinweis `*COM3`, Wiederverbinden nach Fehlschlag, Zeilen für Kompilier- und Hochladefehler |
| `../wiki/webmobaledlib/fehlersuche.txt` | 1.20 | Zeilen „Kompilieren fehlgeschlagen“, „Hochladen fehlgeschlagen“, gelber Hinweis bei anderem Gerät |
| `../wiki/webmobaledlib/seiten_update.txt` | 1.26 | Spalte „Seit Paket 6.30“ mit den geänderten Seiten, Seitenstände und Titel aus den Dateien |

---

## 6.30 (2026-12-14): Pull Requests 169 bis 172, Issue 168

Anlass: Pull Requests 169, 170, 171 und 172 und Issue 168 (alle Jueff), übernommen auf Wunsch von Harold („umsetzen“, 2026-12-14).

**PR 169, Typwechsel:** Beim Wechsel der LichtMaschine auf einen anderen Haupttyp (Classic, Uno, Pro, Pico) in den Hardware Optionen fragte das Programm erst „Soll jetzt nach der angeschlossenen LichtMaschine gesucht werden?“. In `_web_change_main_type` (web_form_options 1.96) entfällt die Rückfrage, die Geräteauswahl öffnet sich sofort über den Handler von „Suchen“. Bei gleichem Haupttyp (zum Beispiel Classic → Mini) bleibt alles wie bisher. Zwei nicht mehr verwendete Texte aus `Web_Languages.csv` entfernt.

**PR 170, Verbindung nach Fehlschlag:** Vor dem Kompilieren und Hochladen trennt `M08_ARDUINO` die Verbindung; wieder verbunden wurde nur nach erfolgreichem Upload (`connect_after_upload`, `Last_Upload["ok"]`). `transfer_setup` merkt sich jetzt die offene Verbindung (`_open_connection`: Anschluss oder WLAN-Adresse, Typ) und verbindet bei einem Fehlschlag mit `restore_connection` still wieder (USB: gleicher Anschluss, Pico mit DTR; WLAN: ESP32 mit gespeichertem Passwort), auch bei ausgeschaltetem AutoConnect.

**PR 171, serielle Schicht (Issue 164):** Neues Modul `serial_transport.py` (im Ordner `python`, weil auch `headless` und `proggen` es brauchen) bündelt Sendepolicy (Nano Zeichen für Zeichen mit 5 ms Pause und zweimal; ESP32 und Pico ganze Zeile einmal ohne Pause), Servo-Test-Pausen wie VBA, Warteschlange, Öffnen und Schließen (DTR/RTS je Plattform), Reset-Pulse und `type_mismatch`. Die Policy richtet sich nach dem tatsächlich verbundenen Gerät (Startmeldung ab Ver 3), das Board im Blatt gilt als Rückfall; passt beides nicht zusammen, erscheint nach dem Verbinden eine gelbe Meldung (neuer Text). Verbinden ohne feste Wartezeit, `#?` alle 100 ms (höchstens 20 Versuche wie Excel); Trennen beendet den Empfangsthread mit `cancel_read` sofort. Anschluss-Hinweis im Blatt einheitlich `*<Anschluss>` (`Port_Hint`, `Port_Hint_From_Value`, `Force_Port_Dialog`), die Excel-Schreibweise (`*3`, `-3`) wird unter Windows weiter gelesen. Rund 860 Zeilen toter Code in `M07_COM_Port.py` gelöscht. Neu: `run_tests.py` (jede Testdatei in einem eigenen Prozess; mehrere Testmodule in einem Prozess melden „protocol 'loop' not known“, Ursache nicht untersucht). `release_manifest.json` ist nicht angepasst.

**PR 172, Kompilier- und Hochladefehler:** `Prog_Generator.execute_shell_cmd` legt die Ausgabe in `last_output`. `M08_ARDUINO` wertet sie nach einem Fehler aus (`Failure_Stage`, `Build_Error_Lines`, `Upload_Error_Line`) und zeigt „Kompilieren fehlgeschlagen“ mit Anzahl der Fehler und rollbarer Fehlerliste (`web_msgbox_scroll`, web_dialogs 1.19) oder „Hochladen fehlgeschlagen“ mit der Meldung des Hochladens. Die alte Meldung mit dem „rechten Arduino“ entfällt. Nebenwirkung: `_lines` war seit web_log 1.16 immer leer; „Prüfung fehlgeschlagen“, „not in sync“ und die Umstellung des Pico auf mbed laufen jetzt wieder. 24 neue Texte. Beim Zusammenführen mit PR 171 trug `M08_ARDUINO.py` in beiden die Version 1.49: die Änderungen aus PR 172 sind auf 1.50 umnummeriert (Kopf und Zeilenmarken).

**Issue 168, Tests:** Alle Korrekturen in den Tests, bis auf eine Zeile in `headless_pio_cache.py`. `test_fast_paths` vereinheitlicht die Zeilenenden vor dem Umwandeln in CRLF. `test_macro_edit`: die Attrappe `M25` kennt `LED_Cha_Col`. `test_headless_contract`: die dokumentierte Abweichung von tksheet (`move_rows([0,2,4], 2)`) gilt als erwartet, Rückgabewert 1 nur bei neuen Abweichungen. `test_timeline_cells`: Ursache war die Reihenfolge der Importe, nicht `XLA_Application.py`. Die Zelltests laden `ExcelAPI.XLA_Application` vor `webmobaledlib`, `HEADLESS` war dadurch `False`; nur `ActiveSheet` vor die Bedingung zu ziehen hätte nicht gereicht (danach fehlt `Selection`). Der Test setzt jetzt `MLL_HEADLESS=1` vor allen Importen und hat `unittest.main()`; `XLA_Application.py` bleibt unverändert. Zusätzlich für Linux: `test_hardware_type` prüft die Zusammenfassung auf Deutsch (`use_language(0)`), `headless_pio_cache.core_dir` nimmt das Laufwerk mit `ntpath.splitdrive` (unter Windows gleich, `test_pio_core_dir` läuft so auch unter Linux), `test_build_upload_failure` vereinheitlicht die Zeilenenden (Git speichert LF).

**Tests:** Syntax aller geänderten Python-Dateien. Ganze Testsammlung unter Linux (68 Dateien, ohne tkinter): keine Fehlschläge mehr in den Unittests. Laut PRs unter Windows 11: `test_hardware_type` (27), `test_serial_transport` (69), `test_build_upload_failure` (48). Am Gerät (Jürgen): Nano, ESP32 und Pico Verbinden, Senden, Servo Test, Typ von Blatt und Gerät passt nicht (PR 171); Pico per USB mit Kompilierfehler (PR 170). Nicht geprüft: WLAN-Zweig von PR 170, Anschluss-Hinweis am Gerät, echte Läufe für PR 172, macOS, Raspberry Pi, iPad.

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.30 | VERSION, REQUIRED_FILES; `_open_connection`, `restore_connection` (PR 170); Anschluss-Hinweis, gelbe Meldung bei anderem Gerätetyp (PR 171) |
| `serial_transport.py` | 1.00 | neu: gemeinsames Transportmodul (PR 171) |
| `_web/web_serial.py` | 1.40 | nutzt das Transportmodul, schnelleres Verbinden und Trennen (PR 171) |
| `_web/web_form_options.py` | 1.96 | Geräteauswahl ohne Rückfrage nach Typwechsel (PR 169) |
| `_web/web_dialogs.py` | 1.19 | `web_msgbox_scroll` (PR 172) |
| `proggen/M07_COM_Port.py` | 1.26 | `DetectArduino` über das Transportmodul, `Port_Hint`, toter Code gelöscht (PR 171) |
| `proggen/M07_COM_Port_New.py` | 1.32 | gleicher Sendeweg für `~MLLIDENT`, `#?`, `#X` (PR 171) |
| `proggen/M08_ARDUINO.py` | 1.49, 1.50 | `Force_Port_Dialog` (PR 171); Kompilier- und Hochladefehler (PR 172) |
| `proggen/M08_Install_FastBootLoader.py` | 1.04 | `Force_Port_Dialog` (PR 171) |
| `proggen/F00_mainbuttons.py` | 1.04 | Anschluss-Hinweis `*<Anschluss>` (PR 171) |
| `mlpyproggen/Prog_Generator.py` | 1.14 | `last_output` (PR 172) |
| `headless/headless_dyn_config.py` | 1.11 | `open_port`, `close_port` (PR 171) |
| `headless/headless_esp32_ota.py` | 1.18 | `open_port`, `pulse_esp32_reset` (PR 171) |
| `headless/headless_pico.py` | 1.05 | 1200-Baud-Berührung über `open_port` (PR 171) |
| `headless/headless_pio_cache.py` | 1.02 | `ntpath.splitdrive` (Issue 168) |
| `csv/Web_Languages.csv` | – | 2 Texte entfernt (PR 169), 1 neu (PR 171), 24 neu (PR 172) |
| `run_tests.py` | 1.00 | neu: alle Testdateien, je eine in eigenem Prozess (PR 171) |
| `test_serial_transport.py` | 1.00 | neu, 69 Tests (PR 171) |
| `test_build_upload_failure.py` | 1.01 | neu, 48 Tests (PR 172); Zeilenenden (Issue 168) |
| `test_port_hint.py`, `test_servo_slider.py`, `test_connection_signals.py` | 1.02, 1.07, 1.01 | angepasst (PR 171) |
| `test_hardware_type.py` | 1.02, 1.03 | angepasst (PR 169); Zusammenfassung auf Deutsch (Issue 168) |
| `test_fast_paths.py` | 1.01 | Zeilenenden (Issue 168) |
| `test_macro_edit.py` | 1.03 | `M25.LED_Cha_Col` in der Attrappe (Issue 168) |
| `test_headless_contract.py` | 1.02 | bekannte Abweichung als erwartet (Issue 168) |
| `test_timeline_cells.py` | 1.07 | `MLL_HEADLESS` vor den Importen, `unittest.main()` (Issue 168) |
| `install/BETATEST_Checkliste.md` | 4.86 | Punkte 541 bis 547 |
| `install/ANLEITUNG_Installation.md` | 6.30 | Datei-Version 6.30; Fehlersuche: „Kompilieren fehlgeschlagen“, „Hochladen fehlgeschlagen“ (Release) |

---

## 6.29 (2026-12-14): Pull Requests 162 und 165, Issue 163

Anlass: Pull Requests 162 und 165 (Jueff) und Issue 163 (Jueff), übernommen auf Wunsch von Harold („umsetzen“, 2026-12-14).

**PR 162, Simulator-Nachtrag:** Die Simulatorkarte ließ sich auf dem iPad und iPhone nicht verschieben, weil nur Maus-Ereignisse ausgewertet wurden. Jetzt Pointer-Events für Maus, Stift und Finger, `touch-action: none` auf der Titelzeile. Der Simulator-Bau übernahm nur `#define`-Zeilen aus LEDs_AutoProg.h, deren Name als Konstruktor-Argument vorkommt; Schalter, die nur in den Extension-Headern per `#ifdef` abgefragt werden (z. B. `_PeterDebug`), fehlten. Jetzt liest `sim_ext_gen.condition_names` die Namen aus `#ifdef`, `#ifndef` und `#if defined`, `collect_defines` übernimmt sie; `#define` ohne Wert und `/* */`-Kommentare werden erkannt. Neubau des Simulators nur noch mit „Setup simulieren“ (`_sim_override == 3`, `build(..., allow_build=False)` meldet sonst `CacheMissing`); „Setup übertragen“ prüft den Simulator nicht mehr (kein Bau, kein Log, kein Dialog).

**PR 165, Aufräumen:** Sechs ungenutzte Altdateien entfernt (`canvas_image_zoom1.py`, `logger/logger_setup1.py`, `pattgen/T09_Tabelle9_old.py`, `proggen/DieseArbeitsmappe1.py`, `proggen/Userform_ServoAnim_old.py`, `proggen/Userform_LEDColorAnim_old.py`). Per Textsuche geprüft: kein Import, keine Verwendung.

**Issue 163, Bau-Ergebnisse im Repo:** Die vom Programm erzeugten Dateien in `Configuration` (`Configuration.cpp.d/.o/.elf`, `LEDConfig.bin`, `L2VConfig.bin`, `AddressConfig.bin`, `dyn/MLL*.bin`, `dyn/mllcfg.bin`, `dyn/mllmb.bin`, `dyn/MLLDynConfig.elf/.o`) sind aus dem Repo entfernt und stehen in `.gitignore`. `AddressConfig.bin` fehlte in der Liste des Issues, gehört aber zur selben Gruppe (gleicher Bau in `build.cmd`). `zip_erstellen.bat` 1.12 lässt sie über `SKIP_GEN` aus der `webmobaledlib.zip` heraus. Fehlende Dateien führen seit M39_Simulator 1.04 nicht zum Absturz. `Configuration.cpp`, `build.cmd`, `dyn/MLLDynConfig.cpp` und die DLLs unter `default/` bleiben. Neu: `tools/entfernt_seit_4.93.txt`; `tools/release_bauen.py` 1.01 übernimmt die dort genannten Dateien nicht mehr aus dem vorigen Paket. Hinweis: Das Update über ein Änderungs-ZIP löscht keine Dateien; bei bestehenden Installationen bleiben die entfernten Dateien liegen (harmlos).

**Tests:** Syntax aller geänderten Python-Dateien; ganze Testsammlung unter Linux (66 Dateien): dieselben 4 Fehlschläge wie in 6.28 (`test_hardware_type`, `test_macro_edit`, `test_pio_core_dir`, `test_timeline_cells`); 73 Simulator-Tests grün. Laut PR 162: 73 Tests unter Windows. Nicht geprüft: Fingerbedienung auf iPad oder iPhone, Simulator-Bau mit `#define _PeterDebug`, `zip_erstellen.bat` (nur unter Windows lauffähig), macOS, Raspberry Pi, Hardware.

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.29 | VERSION, REQUIRED_FILES |
| `_web/web_simulator.py` | 1.02 | Karte per Pointer-Events verschiebbar (PR 162) |
| `simulator_linux/sim_ext_gen.py` | 1.01 | Schalter aus `#ifdef` der Header, `#define` ohne Wert, `/* */` (PR 162) |
| `simulator_linux/build_simulator.py` | 1.01 | `allow_build`, `CacheMissing` (PR 162) |
| `proggen/M38_Extensions.py` | 1.09 | Schalter der Extension-Header an `collect_defines` (PR 162) |
| `proggen/M39_Simulator.py` | 1.15 | Neubau nur mit Setup simulieren; Setup übertragen ohne Simulator (PR 162) |
| `test_simulator_build.py` | 1.02 | neue Tests (PR 162) |
| `install/BETATEST_Checkliste.md` | 4.85 | Punkte 537 bis 540 |
| `install/ANLEITUNG_Installation.md` | 6.29 | Datei-Version 6.29; Simulator: Neubau nur mit „Setup simulieren“ |
| 6 Altdateien | – | gelöscht (PR 165) |
| `Configuration/*.bin`, `.o`, `.elf`, `.cpp.d`, `dyn/*` | – | aus dem Repo entfernt (Issue 163) |
| `../zip_erstellen.bat` | 1.12 | `SKIP_GEN`: Bau-Ergebnisse nicht ins ZIP (Issue 163) |
| `../.gitignore` | – | Bau-Ergebnisse in `Configuration` (Issue 163) |
| `../tools/release_bauen.py` | 1.01 | entfernte Dateien nicht aus dem vorigen Paket (Issue 163) |
| `../tools/entfernt_seit_4.93.txt` | 1.00 | neu: Liste der entfernten Dateien |

---

## 6.28 (2026-12-13): Pull Requests 157, 158 und 159

Anlass: Pull Requests 157 und 159 (Jueff) und 158 (moosbewohner), übernommen auf Wunsch von Harold („umsetzen“, 2026-12-13).

**PR 157, Issue 156:** Beim Start kam HTTP 500 mit `NameError: cannot access free variable 'activate'`, wenn das aktive Blatt beim Aufbau der Seite ausgeblendet war. `rebuild_sheet_tabs` rief `activate()` auf, bevor die Funktion in `build_page` definiert ist. Jetzt wird beim Aufbau nur das erste sichtbare Blatt in `state["ws"]` gemerkt und mit `Activate()` aktiviert. **Ergänzt in 6.28:** Im laufenden Betrieb (Merker `tabs_guard["page_ready"]`, gesetzt nach der Definition von `activate`) wird wie bisher `activate()` aufgerufen. Sonst würde beim Verstecken des aktiven Blatts die Tabelle nicht neu gezeichnet, LastSheet nicht gemerkt und der Anschluss des Blatts nicht nachgeführt.

**PR 158, ein Timeline-Reiter:** Der neue Timeline-Editor (`web_timeline.build`) wird im vorhandenen Reiter `patt` aufgebaut, die bisherige Tabellenoberfläche (`web_pattgen`) dort nicht mehr. Reiter `patt2`, sein Container und `build_patt2` entfallen, ebenso die Einstellung `ShowTimelineEditor2` (wird auch aus einer bereits geladenen Parameterliste entfernt; ein gespeicherter Altwert bleibt wirkungslos). `/TimelineEditor2` und `/Patterngenerator` öffnen den Reiter `patt`, Rückrufe mit `patt2` werden auf `patt` abgebildet. `web_pattgen.py` und `web_timeline2.py` bleiben im Paket.

**PR 159, Simulator mit Extensions:** Der Simulator baut seine Bibliothek bei Bedarf mit g++ aus den Quellen der LichtMaschine einschließlich der Extensions, die `"simulator": true` in `MobaLedLib.properties` tragen (P_ScheduleMLX, P_ScheduleDuoMLX). Ohne g++ wird die mitgelieferte Bibliothek ohne Extensions benutzt (`Configuration/default/x64|x86/MobaLedLibWrapper.dll`, mit Hinweis); die alten DLLs unter `Configuration/x64` und `x86` sind gelöscht. Unter Windows kann g++ (WinLibs GCC 15.2.0, SHA-256 geprüft) heruntergeladen oder über „Pfad angeben“ gewählt werden; die Zone-Kennzeichnung des Archivs wird vor dem Entpacken entfernt. Ist der Compiler von Windows gesperrt (Smart App Control), erscheint ein Hinweis. Caches je Arbeitsmappe und Blatt, beim Start bleibt nur der neueste je Plattform (`PrepareCacheAtStart`). Die Testtasten melden das Loslassen auch an den Simulator (`ReleaseTestButton`). Die Anzeige ist unter Windows und Linux die Karte im Browser (verschiebbar, Lage im localStorage `mllSimPos`). Die Simulator-Teile der Oberfläche stehen in `_web/web_sim_ui.py`. Eine fertige Linux-Bibliothek liegt nicht bei. **Ergänzt in 6.28:** Text „Pfad angeben“ in Web_Languages.csv, Kopf von M39 (1.14) und web_log, Kopfzeilen von web_tabs und web_timeline (die alte Datei-Version stand als Kommentar davor und wäre von `check_file_versions` als zu alt gemeldet worden), Anleitung (Download im Dialog, Linux ohne mitgelieferte Bibliothek).

**Tests:** Syntax aller geänderten Python-Dateien; ganze Testsammlung unter Linux (Python 3.13, NiceGUI 4.2): dieselben 4 Fehlschläge wie in 6.27 (`test_hardware_type`, `test_macro_edit`, `test_pio_core_dir`, `test_timeline_cells`), alle neuen Tests grün (87 Simulator-Tests, 6 in `test_timeline_standard`). Linux-Bibliothek ohne Extensions mit `build_snapshot.py` gebaut und geladen. Studio startet, nur ein Timeline-Reiter. Laut PRs: Windows-Tests, Timeline im Browser unter Windows, P_ScheduleMLX auf einer Linux-VM. Nicht geprüft: Start mit ausgeblendetem Blatt in der Oberfläche, gesperrter Compiler mit Smart App Control, macOS, Raspberry Pi, iPad, Hardware. Die beiden Windows-DLLs hat Jueff gebaut.

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.28 | VERSION, REQUIRED_FILES; Start mit ausgeblendetem Blatt (PR 157, page_ready); ein Timeline-Reiter (PR 158); Simulator-Aufrufe über web_sim_ui, Testtasten, Cache beim Start (PR 159) |
| `_web/web_tabs.py` | 1.47 | ShowTimelineEditor2 entfällt, alte Adressen auf `patt` (PR 158) |
| `_web/web_timeline.py` | 1.13 | Rückkehr zum Reiter `patt` (PR 158) |
| `_web/web_sim_ui.py` | 1.00 | neu: Simulator-Teile der Oberfläche (PR 159) |
| `_web/web_simulator.py` | 1.01 | Karte erst bei Bereitschaft, Takt wie die LichtMaschine (PR 159) |
| `_web/web_log.py` | 1.19 | Simulator-Zeilen, gelbe Warnzeilen (PR 159) |
| `proggen/M38_Extensions.py` | 1.08 | Simulator-Fähigkeit aus MobaLedLib.properties (PR 159) |
| `proggen/M39_Simulator.py` | 1.14 | Compiler-Auswahl, Bau, Cache, Loslassen der Testtasten (PR 159) |
| `proggen/clsExtension.py` | 1.02 | Simulator-Kennzeichnung (PR 159) |
| `simulator_linux/build_simulator.py`, `build_snapshot.py`, `compiler_install.py`, `sim_ext_gen.py` | 1.00 | neu (PR 159) |
| `simulator_linux/build_simulator_linux.sh`, `wrapper_linux.cpp`, `Arduino-stub/*` | – | Extensions, Logdatei, `random()`, `PSTR` (PR 159) |
| `libraries/P_ScheduleMLX`, `libraries/P_ScheduleDuoMLX` | – | `"simulator": true`, Ausgaben nur mit `_PeterDebug` (PR 159) |
| `Configuration/default/x64`, `x86/MobaLedLibWrapper.dll` | – | neu; `Configuration/x64`, `x86` gelöscht (PR 159) |
| `csv/Web_Languages.csv` | – | 13 neue Texte (12 aus PR 159, „Pfad angeben“) |
| `install/ANLEITUNG_Installation.md` | 6.28 | Simulator (Compiler, Karte), ein Timeline-Reiter |
| `install/BETATEST_Checkliste.md` | 4.84 | Punkte 532 bis 536 |
| `test_timeline_standard.py` | 1.00 | neu (PR 158) |
| `test_web_sim_ui.py`, `test_simulator_build.py`, `test_simulator_inputs.py`, `test_simulator_unsupported.py`, `test_simulator_default_so.py`, `test_compiler_install.py` | 1.00 | neu (PR 159) |

---

## 6.27 (2026-12-13): Pull Requests 150, 152 und 153

Anlass: Pull Requests 150 (moosbewohner), 152 und 153 (Jueff), übernommen auf Wunsch von Harold („umsetzen“, 2026-12-13).

**PR 150, Timeline-Editor:** Bei Start Grün oder Blau wurde die erste LED-Gruppe weiter als volle Dreiergruppe behandelt. Nummerierung, Gruppengrenzen, Farbzuordnung und Darstellung richten sich jetzt nach den tatsächlich verbleibenden Kanälen, danach folgen volle RGB-Gruppen. Das Kontextmenü der LED-Nummer bietet für volle RGB-Gruppen eine eigene gemeinsame oder separate Darstellung. Abweichungen von der Grundeinstellung werden in den Blattdaten gespeichert und durch ein Symbol unter der LED-Nummer gekennzeichnet (RGB-Verlauf bzw. orange-violett geteilt). Eine Kopie übernimmt die Auswahl, eine leere neue Timeline nicht. Im HSV-Modus gibt es die Einzelwahl nicht. Kanalwerte und Pattern-Code bleiben unverändert. Bilder unter der Timeline lassen sich über das Kontextmenü eine Spalte nach links oder rechts verschieben (Spalte 1 ist die Grenze, belegte Spalten gesperrt). Die Position wird in der Studio-Arbeitsmappe gespeichert und beim Ersetzen behalten, im alten Excel-Format nicht.

**PR 152, Issue 151:** Mit 6.25 scheiterte das Hochladen zum Nano bei einem Windows-Benutzerprofil mit Umlaut („Das System kann den angegebenen Pfad nicht finden“). `pio.cmd` (seit M08 1.47) wurde als ASCII geschrieben, das „ü“ wurde zu „?“. `GetShortPath` gab den Pfad unverändert zurück. Jetzt liefert `GetShortPath` die 8.3-Form über `GetShortPathNameW`, und `PIO_SAC_Shim` schreibt `pio.cmd` nur mit ASCII-Pfad. **Ergänzt in 6.27:** Ist der Pfad nicht ASCII-sicher (zum Beispiel keine 8.3-Namen auf dem Laufwerk), wird eine vorhandene alte `pio.cmd` gelöscht, sonst fände `pio` sie weiter zuerst (`mll_bin` steht in den Startdateien vorn im PATH). **Nebenwirkung, zu beobachten:** `GetShortPath` kürzt jetzt wirklich. Nach dem ersten Hochladen steht `USERPROFILE` im laufenden Programm in der 8.3-Form (bei Profilnamen über 8 Zeichen, mit Leerzeichen oder Umlaut). Pfade über `~` erscheinen danach kurz, bleiben aber gültig (Checkliste 531).

**PR 153:** CLAUDE.md, Hinweis zu Windows-Pfaden mit Umlaut.

**Tests:** Syntax aller geänderten Python-Dateien; 171 Tests unter Linux bestanden (Timeline-Tests, `test_pio_sac_shim` mit neuem Test für das Löschen, `test_pico_driver`; `test_pio_umlaut` läuft nur unter Windows und wird unter Linux übersprungen). Laut PR: 127 Timeline-Tests unter Windows und Ubuntu, Upload mit Nano an Hardware unter Windows 11 mit Umlaut-Profil. Nicht geprüft: ESP32, Pico, macOS, Raspberry Pi, iPad.

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.27 | VERSION, REQUIRED_FILES |
| `_web/timeline_editor.py` | 1.09 | LED-Gruppen bei Start Grün/Blau, gemeinsame/separate RGB-Darstellung je LED, Symbole (PR 150) |
| `_web/timeline_bridge.py` | 1.02 | Darstellungs-Ausnahmen je Timeline speichern und laden (PR 150) |
| `_web/timeline_tabs.py` | 1.02 | leere Timeline ohne Ausnahmen (PR 150) |
| `_web/timeline_pictures.py` | 1.01 | Bildspalten speichern, Verschieben prüfen, Position beim Ersetzen (PR 150) |
| `_web/web_timeline.py` | 1.12 | Bildpositionen, Kontextmenü Verschieben (PR 150) |
| `proggen/M08_ARDUINO.py` | 1.48 | `GetShortPath` mit 8.3-Form, `pio.cmd` nur mit ASCII-Pfad (PR 152); alte `pio.cmd` löschen (6.27) |
| `csv/Web_Languages.csv` | – | 5 neue Texte in 7 Sprachen (PR 150) |
| `install/ANLEITUNG_Installation.md` | 6.27 | Timeline: Darstellung je LED, Bilder verschieben (PR 150) |
| `install/BETATEST_Checkliste.md` | 4.83 | Punkte 526 bis 531 |
| `test_timeline_cells.py` | 1.06 | Startkanäle, gemischte Darstellung (PR 150) |
| `test_timeline_pictures.py` | 1.01 | Bildverschiebung (PR 150) |
| `test_timeline_v37.py` | 1.04 | Darstellungs-Ausnahmen (PR 150) |
| `test_pio_umlaut.py` | 1.00 | neu (PR 152, nur Windows) |
| `test_pio_sac_shim.py` | 1.01 | Test: alte `pio.cmd` wird gelöscht |
| `CLAUDE.md` | – | Hinweis Windows-Pfade mit Umlaut (PR 153) |

---

## 6.26 (2026-12-12): Start unter Windows ohne Konsolenfenster

Anlass: Frage von Harold, ob das schwarze Fenster nach dem Programmstart offen bleiben muss. Wunsch: verbergen (freigegeben am 2026-12-12).

**Lösung:** `start_windows.bat` startet das Programm mit `venv_web\Scripts\pythonw.exe` (`start ""`, die Batch endet sofort; die Verknüpfung startet sie minimiert, es blitzt höchstens kurz ein Eintrag in der Taskleiste). Fehlt `pythonw.exe`, läuft es wie bisher im Konsolenfenster. `pythonw.exe` kommt wie `python.exe` aus der Installation von python.org und ist signiert; keine neue EXE, kein neues Paket, Smart App Control ist nicht betroffen. Das neue Modul `win_console.py` (nur Standardbibliothek) wird in `webmobaledlib.py` direkt nach der Prüfung auf ein abgebrochenes Update geladen, vor dem Einrichten des Protokolls:
- Kein Konsolenfenster (`GetConsoleWindow() == 0`): `sys.stdout`/`sys.stderr` (bei pythonw `None`) gehen nach `webmobaledlib-console.log` im Datenordner (über 5 MB: `.1`). Die Datei schrieb bisher schon der Neustart nach einem Update.
- Gestartet mit `--open-if-running` (also über `start_windows.bat`): Meldungen, die bisher nur im Fenster standen, kommen als Meldungsfenster (`start_message`, `notify_user` unter Windows): Port belegt, fremdes Programm auf dem Port, alte Instanz läuft noch, Start einer anderen Instanz nicht abgeschlossen, Browser nicht zu öffnen, unbehandelter Fehler beim Start (mit den Pfaden der Protokolle). Die Mitteilung „startet, bitte warten“ kommt unter Windows nicht (kein Fenster bei jedem Start).
- Einstellung `ShowConsoleWindow` (Spezialeinstellungen, nur unter Windows angezeigt, Vorgabe aus), gelesen direkt aus `MobaLedTest_param.json`/`MobaLedTest_config.json` im Datenordner: Mit Haken legt das Programm mit `AllocConsole` ein eigenes Konsolenfenster an (UTF-8, Titel MobaLedLib Studio). Gilt ab dem nächsten Start, auch nach dem Neustart durch ein Update.
- `sys.executable` zeigt danach wieder auf `python.exe` im selben Ordner: Unterprozesse (pip, headless_pico, ESP32-OTA, Neustart) laufen wie bisher, ohne Fenster über `CREATE_NO_WINDOW` (5.13).

Beenden: Knopf „Beenden“ (wie bisher). Ein Doppelklick auf das Symbol bei laufendem Programm öffnet nur den Browser. Notfalls Task-Manager (`pythonw.exe`). Ein Symbol im Infobereich (pystray) wurde bewusst nicht eingebaut: neues Paket, Neuinstallation nötig, kein Mehrwert gegenüber Beenden in der Oberfläche.

**Tests:** `test_win_console.py` 1.00 (10 Tests: Einstellung lesen, python.exe für Unterprozesse, Protokoll rotieren, Umleitung der Ausgaben ohne Konsole). Programmstart unter Linux unverändert (`/mll-version` meldet 6.26, keine Fehler im Protokoll). **Nicht unter echtem Windows getestet** (keine Windows-Umgebung): bitte Start per Symbol, zweiter Doppelklick, Beenden, Port belegt (Meldungsfenster), Einstellung Konsolenfenster, Setup übertragen (keine aufblitzenden Fenster) und Neustart nach Update prüfen, auch mit aktiver Smart App Control.

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.26 | VERSION, REQUIRED_FILES; `win_console.setup` beim Start, `start_message`, `notify_user` unter Windows, Meldungsfenster bei Port belegt und unbehandeltem Fehler beim Start, keine Startmitteilung unter Windows |
| `win_console.py` | 1.00 | neu: Ausgaben in `webmobaledlib-console.log`, Meldungsfenster, Konsolenfenster auf Wunsch, `python.exe` für Unterprozesse |
| `_web/web_tabs.py` | 1.46 | Einstellung `ShowConsoleWindow` (Spezialeinstellungen, nur Windows) |
| `install/start_windows.bat` | 1.06 | Start mit `pythonw.exe`, Rückfall auf das Konsolenfenster ohne `pythonw.exe` |
| `csv/Web_Languages.csv` | – | Text und Hinweis der neuen Einstellung in 7 Sprachen |
| `test_win_console.py` | 1.00 | neu |
| `install/ANLEITUNG_Installation.md` | 6.26 | Starten und Beenden unter Windows, Fehlersuche |
| `START_HIER.txt` | 1.02 | kein schwarzes Fenster mehr beim Arbeiten |
| `wiki/webmobaledlib/windows.txt` | 1.10 | Programm starten, Beenden, Fehlersuche ohne schwarzes Fenster |

---

## 6.25 (2026-12-12): Tabellen verstecken und einblenden

Anlass: Fehlermeldung eines Anwenders, von Harold nachgestellt. Nach dem Verstecken mehrerer Blätter (eigene Kopien von DCC und Examples) über das Kontextmenü der Reiter erschienen Systemblätter wie `Config` oder `Languages` als Reiter, obwohl „Versteckte Tabellen anzeigen“ aus war. Diese ließen sich dann selbst verstecken, und das Wiedereinblenden wirkte scheinbar nicht.

**Ursache:** `tab_can_hide` und `tab_hide` zählten alle Blätter ohne `user_hidden` als sichtbar, auch die vom Programm ausgeblendeten Systemblätter. Wurde das aktive Blatt versteckt, wählte `tab_hide` den Nachbarn in der Reihenfolge der Arbeitsmappe; Kopien stehen dort hinter den Systemblättern, so wurde `Config`, `Named_Ranges` oder `Languages` aktiv und erschien über die Regel „das aktive Blatt ist immer sichtbar“. Im Cloud-Browser nachgestellt (NiceGUI 3.19.0 und 4.1.0).

**Lösung:** Eine Regel für Reiter, Verstecken und Einblenden: `sheet_allowed` (Systemblätter nur mit „Versteckte Tabellen anzeigen“) und `sheet_shown` (erlaubt und nicht versteckt). Verstecken ist nur möglich, wenn ein anderer regulärer Reiter bleibt; der Nachfolger kommt nur aus den regulären Reitern (`web_sheet_tabs.can_hide`, `next_after_hide`). Ein Systemblatt, das nur als aktives Blatt dasteht, wird beim Verstecken nicht markiert, nur verlassen. Der Dialog „Versteckte Tabellen“ bietet keine Systemblätter an, wechselt nach dem Einblenden von einem Systemblatt auf das erste eingeblendete Blatt und wird außerhalb des Reiter-Kontextmenüs angelegt (das Menü wird beim Neuaufbau der Reiter gelöscht); geschlossene Dialoge werden gelöscht.

**Tests:** `test_sheet_tabs_hide.py` 1.00 (4 Tests). `test_timeline_tabs` und `test_protocol_switch` grün. Browser (Playwright, NiceGUI 3 und 4): drei Kopien von DCC anlegen, Examples und die Kopien einzeln verstecken, alle wieder einblenden, einzeln einblenden, alle Blätter bis auf eines verstecken: kein Systemblatt erscheint, das letzte Blatt lässt sich nicht verstecken.

**Nicht nachgestellt:** „Alle vier einblenden, es passiert nichts“ trat im Cloud-Browser nicht auf. Vermutlich Folge des aktiven Systemblatts; der Dialog liegt jetzt außerhalb des Menüs. Bitte am PC prüfen. Wer schon ein verstecktes `Config` in der Arbeitsmappe hat, merkt davon nichts mehr (es wird nicht mehr angeboten).

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.25 | VERSION, REQUIRED_FILES; `sheet_allowed`, `sheet_shown`, `shown_sheet_names`; `tab_can_hide`, `tab_hide`, `hidden_sheet_names`, `tab_show_hidden` nach der gemeinsamen Regel; Dialog in `tabs_host` |
| `_web/web_sheet_tabs.py` | 1.07 | `can_hide`, `next_after_hide`; Callback `can_hide_tab(name)`; Dialog wird nach dem Schließen gelöscht |
| `test_sheet_tabs_hide.py` | 1.00 | neu: Tests für Verstecken |
| `install/ANLEITUNG_Installation.md` | 6.25 | Abschnitt 2.9j1 Arbeitsbereiche, Hinweis zum Verstecken (Release) |
| `install/BETATEST_Checkliste.md` | 4.82 | Punkte 522 bis 525 (Release) |
| `wiki/webmobaledlib/pg_tabelle.txt` | 1.27 | Tabelle verstecken: letzte Tabelle, keine Systemblätter, Haken im Dialog |

---

## 6.24 (2026-12-12): MLL-Arbeitsbereiche

Anlass: Ein Anwender hat auf seiner Anlage mehrere unabhängige Bereiche mit je eigener LichtMaschine (Bahnhof Frankreich, Bahnhof Deutschland, Dorf Frankreich, Stadt Deutschland) und hatte im Excel-Programm je Bereich eine eigene Excel-Datei. Konzept „MLL-Arbeitsbereiche“ (Claude Doc vom 2026-12-12), von Harold freigegeben: Bereiche als Unterordner im Datenordner, Export und Import als `.MLL_WAF`.

**Aufteilung:** Ein Arbeitsbereich enthält nur die Anlagendaten: Tabellen `<Präfix>_<Arbeitsmappe>.json` (darin auch COM-Port, ESP32-WLAN und -Optionen je Blatt), `pattern_pictures/`, `Sicherungen/` (Inkrementell speichern) und `tabellenabgleich*.json`. Global bleiben `MobaLedTest_config.json`, `MobaLedTest_param.json`, Erweiterungen, `esp32-ota.json`, Passwort, Netzwerk, Protokolle, Update-Dateien, NiceGUI-Speicher. Der Code trennte das schon fast: `ctrl.data_dir` für Anlagendaten, `userdata.data_dir()` für alles andere. Ausnahme waren Config und Param in `HeadlessAppController.readConfigData`, die jetzt aus `settings_dir` (Datenordner) gelesen werden.

**Ordner:** Standard = Datenordner (unverändert für alle bisherigen Anwender). Weitere Bereiche in `<Datenordner>/Arbeitsbereiche/<Name>`, mit `arbeitsbereich.json` (Name, angelegt, Beschreibung, Herkunft). Aktiver Bereich in `<Datenordner>/arbeitsbereich_aktiv.json`, gilt ab dem nächsten Start; `arbeitsbereich.start()` legt den Bereich beim Start für die Laufzeit fest. Fehlt der Ordner des eingetragenen Bereichs, startet Standard (Warnung im Protokoll). Gelöschte Bereiche werden vorher vollständig als `.MLL_WAF` in `Arbeitsbereiche/_geloescht/` gesichert.

**Bedienung:** Menü Datei → Arbeitsbereich (Untermenü, neu im Menübau: Eintrag mit Liste statt Funktion): Wechseln (speichert, `restart_program`), Neu (leer), Duplizieren (Kopie des aktiven Bereichs mit dem Stand im Speicher über `area_snapshot`, ohne Sicherungen und Zwischenstände), Umbenennen und Löschen (nicht Standard, nicht aktiv, nicht für den nächsten Start eingetragen), Exportieren (`.MLL_WAF`, ZIP mit `mll_arbeitsbereich.json`, wahlweise mit Sicherungen), Importieren (legt immer einen neuen Bereich an, Namensanfang der Tabellen wird angepasst, Obergrenze 500 MB). Namen: höchstens 60 Zeichen, keine Zeichen `\ / : * ? " < > |`, nicht `Standard`, keine Windows-Gerätenamen, nicht mit `_` oder `.` am Anfang, Groß/Klein zählt beim Vergleich nicht. Kopfzeile: Name des Bereichs neben der Version (Klick öffnet Wechseln) und im Titel des Browser-Reiters, sobald es mehr als Standard gibt. „Über“ zeigt Datenordner und Bereich. `web_settings_transfer`: Tabellen beim Übernehmen in den aktiven Bereich.

**Tests:** `test_arbeitsbereich.py` 1.00 (9 Tests: Standard, Namen, Dateiauswahl, Neu leer und Duplizieren, Wechsel, fehlender Bereich, Umbenennen und Löschen mit Regeln, Export/Import mit anderem Präfix, Einstellungsübernahme in den Bereich). `test_userdata.py` unverändert grün. Browser (Playwright, NiceGUI 4.1.0): Neu, Wechsel mit Neustart (Kopfzeile und Reitertitel zeigen den Bereich), Duplizieren, Export (Download), Import, Löschen. NiceGUI 3.19.0: Untermenü und Duplizieren-Dialog.

**Nicht geprüft:** Windows (Pfade mit Leerzeichen und Umlauten im Namen, Umbenennen nur in Groß/Klein), Raspberry Pi als Dienst (Neustart durch systemd) und mehrere Browser gleichzeitig, iPad.

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.24 | VERSION, REQUIRED_FILES, Start mit `arbeitsbereich.start()`, Untermenü Datei → Arbeitsbereich, `area_snapshot`, Anzeige in Kopfzeile und Reitertitel, Über-Fenster |
| `arbeitsbereich.py` | 1.00 | neu: Logik der Arbeitsbereiche (nur Standardbibliothek) |
| `_web/web_arbeitsbereich.py` | 1.00 | neu: Fenster der Arbeitsbereiche |
| `headless/headless_app_controller.py` | 1.11 | `settings_dir` für Config und Param, `data_dir` = Anlagendaten |
| `_web/web_settings_transfer.py` | 1.01 | Tabellen aus dem und in den aktiven Bereich (`area_dir`) |
| `csv/Web_Languages.csv` | – | 58 neue Zeilen (7 Sprachen, Übersetzungen von Claude, von Muttersprachlern prüfen) |
| `test_arbeitsbereich.py` | 1.00 | neu |
| `wiki/webmobaledlib/pg_speichern.txt` | 1.13 | Abschnitt Arbeitsbereiche, Eintrag in der Tabelle Menü Datei |

---

## 6.23 (2026-12-12): Windows 11 Smart App Control

Anlass: Harold meldet, dass unter Windows 11 die Intelligente App-Steuerung (Smart App Control, SAC) die Installation verhindert.

**Was SAC blockt (Analyse):** (1) `.bat`, `.cmd` und `.lnk` mit Internet-Markierung (Mark of the Web) ohne Ausnahme; die Markierung bekommen alle Dateien, die der Explorer aus der heruntergeladenen ZIP entpackt. (2) `pio.exe` und `platformio.exe`, die unsignierten Starter, die pip anlegt (`[WinError 4551]`, Beitrag im PlatformIO-Forum). (3) Möglich, nicht bestätigt: unsignierte Compiler und Upload-Programme (avr-gcc, avrdude, esptool) und `.pyd`-Dateien ohne Ruf in der Cloud. Nicht betroffen: Python-Installer, Git über winget, Arduino-Setup (signiert), pip-Downloads (ohne Markierung).

**Umsetzung:** `M08_ARDUINO.PIO_SAC_Shim` legt unter Windows neben `penv\Scripts` den Ordner `penv\mll_bin` mit `pio.cmd` an (`"<penv>\Scripts\python.exe" -m platformio %*`; `python.exe` ist von python.org signiert, eine lokal erzeugte `.cmd` hat keine Internet-Markierung). `Find_PIO` liefert diesen Pfad, wenn neben `pio.exe` ein `python.exe` mit dem Paket `platformio` liegt, sonst wie bisher `pio.exe`. `PIO_Add_To_Path` setzt den Ordner unter Windows vorn in den PATH, damit `pio run …` in den Befehlen `pio.cmd` findet. Die Start-Dateien (`Start_*_Sub.cmd`) rufen `call pio run …` und haben `mll_bin` vorn im PATH. `headless_esp32_ota._esptool_tools` sucht `python.exe` bei `pio.cmd` in `penv\Scripts`. `headless_extensions._registry_install` fragt zuerst `Find_PIO`. `install_windows.bat` prüft und ruft PlatformIO mit `python.exe -m platformio`. Anleitung (Schnellstart und Fehlertabelle), `START_HIER` und Wiki-Seite Windows: ZIP vor dem Entpacken entsperren (Eigenschaften, „Zulassen“), Abhilfe für schon entpackte Dateien (`Unblock-File`).

**Tests:** `test_pio_sac_shim.py` 1.00 (pio.cmd wird angelegt und bei gleichem Inhalt nicht neu geschrieben, ohne Paket platformio bleibt es bei pio.exe, Linux unverändert, PATH-Reihenfolge, esptool findet python.exe). `test_pico_driver.py` 1.01 (PIO_Add_To_Path im Namensraum). Übrige Tests: dieselben Fehler wie vor der Änderung (fehlendes tkinter u. a. im Container).

**Geprüft (Harold):** Windows 11 mit ausgeschalteter SAC: `pio.cmd` wird angelegt, Kompilieren und Hochladen mit PlatformIO laufen sauber durch.

**Nicht geprüft:** Windows 11 mit eingeschalteter SAC (kein solcher Rechner verfügbar); ob SAC die Compiler von PlatformIO blockt. Pull Request 109 (Setup-EXE) hilft erst mit Signatur der EXE.

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.23 | VERSION, REQUIRED_FILES, History |
| `proggen/M08_ARDUINO.py` | 1.47 | `PIO_SAC_Shim`, `PIO_Add_To_Path`, `Find_PIO` liefert `pio.cmd`, Start-Dateien mit `call pio` |
| `headless/headless_esp32_ota.py` | 1.17 | `_esptool_tools`: python.exe bei `pio.cmd` in `penv\Scripts` |
| `headless/headless_extensions.py` | 1.05 | `_registry_install`: zuerst `Find_PIO` |
| `install/install_windows.bat` | 1.16 | PlatformIO mit `python.exe -m platformio` prüfen und aufrufen |
| `install/ANLEITUNG_Installation.md` | 6.23 | ZIP entsperren (Schnellstart), zwei Zeilen in der Fehlertabelle |
| `START_HIER.md`, `START_HIER.txt`, `python/START_HIER.txt` | 1.03 / 1.01 | ZIP entsperren |
| `wiki/webmobaledlib/windows.txt` | 1.09 | ZIP entsperren, zwei Zeilen in „Wenn etwas nicht klappt“ |
| `wiki/webmobaledlib/fehlersuche.txt` | 1.19 | Zwei Zeilen: Sperre der Installation und WinError 4551 beim Hochladen |
| `test_pio_sac_shim.py` | 1.00 | neu |
| `test_pico_driver.py` | 1.01 | `PIO_Add_To_Path` im Namensraum |

---

## 6.22 (2026-12-12): Pull Requests 135, 137, 139, 140, 141 (Jueff), Issues 134, 136, 129

Anlass: fünf Pull Requests von Jueff nach Release 6.21, gemeinsam übernommen. Konflikt nur im Kopf von `M07_COM_Port.py` (PR 139 und PR 140 wollten beide 1.23): PR 139 bleibt 1.23, PR 140 wird 1.24 (Zeilenmarken `# v1.24`).

### Issue 134 (PR 135): schneller Upload bei geänderten Ausgangskanälen

**Fehler:** Ändern sich nur die Zielvariablen (zum Beispiel kommt ein PushButton-Makro hinzu oder fällt weg), verschieben sich die Nummern der Ausgangskanäle. Der schnelle Upload (Konfiguration getrennt von der Firmware, `MLL_DYNAMIC_CONFIG`) hätte dann nur die Konfigurationsdatei schicken müssen, verlangte aber eine vollständige Firmware.

**Ursache:** `Write_Switches_Header_File_Part_A` (`M06_Write_Header_SW.py`) schrieb den Block `//*** Output Channels ***` mit `#define START_VARIABLES` und den `#define`-Zeilen der Zielvariablen (`Servo0` …) außerhalb der Marken `//MLLDYN_BEGIN` und `//MLLDYN_END`. `normalize_header` (`headless_dyn_config.py`) lässt nur den Inhalt zwischen den Marken aus der Firmware-Signatur, der Block ging also in die Signatur ein. Die Eingangskanäle (`INCH_xxx`) und `TOTAL_VARIABLES` standen schon zwischen den Marken (M06_Write_Header 1.22, M06_Write_Header_SW 1.16).

**Umsetzung:** Im Modus `MLL_DYNAMIC_CONFIG` (`M42.Active()`) steht der ganze Block jetzt zwischen den Marken. Die Namen der Zielvariablen kommen nur in der Konfigurationstabelle (Abschnitt `CONFIG_ONLY`, ebenfalls zwischen den Marken) vor, `START_VARIABLES` benutzt keine Firmware-Datei. Eine Ersetzung der Namen durch die Nummern in `normalize_header` wie bei `INCH_xxx` ist deshalb nicht nötig. Die klassische Kopfdatei (ATmega) bleibt unverändert.

**Tests:** `test_dyn_config.py` 1.07 prüft `normalize_header`: mit Marken ändern andere Nummern der Ausgangskanäle die Signatur nicht, ohne Marken (bisheriger Zustand) schon. Der Generator selbst ist nur über `py_compile` und Lesen der Änderung geprüft; es gibt keinen Test, der eine Kopfdatei erzeugt.

**Nicht geprüft:** Ein Upload auf echter Hardware (zuerst Programm mit PushButton übertragen, dann eine Zielvariable hinzufügen oder entfernen und erneut senden). Wird eine Variable außerhalb der Konfigurationstabelle benutzt (zum Beispiel in einer Erweiterung außerhalb der Marken), ginge eine geänderte Nummer an der Signatur vorbei; solche Stellen sind im Code nicht bekannt.

| Datei | Version | Änderung |
|---|---|---|
### Issue 136 (PR 137): Mainboard LEDs und MLL_IDENTIFY ohne schnelles Update

Ohne „schnelles Update“ fehlten bei ESP32 und Pico die Zeilen `#define Mainboard_LEDn` in `LedAutoprog.h`. Ursache: `Remove_Mainboard_LED_Defines` (M06 1.23/1.26) entfernte sie immer, vorgesehen war das nur für das schnelle Update, bei dem die Firmware die Mainboard LEDs aus der Tabelle `.mllmb` der Konfigurationsdatei liest. Im klassischen Modus gibt es diese Tabelle nicht (`MLL_DYN_MAINBOARD` ist nicht gesetzt), die Firmware wertet `Mainboard_LEDn` direkt aus.

Umsetzung: Die Defines werden nur noch bei Konfigurationsdatei entfernt. Zusätzlich ist `MLL_IDENTIFY` bei ESP32 und Pico jetzt auch ohne schnelles Update aktiv (`Write_Identify_Defines`). Die Status LEDs des ESP32 brauchen dafür `MLL_STATUS_LED_OFFSET`, das Blinken beim Pico braucht `MLL_LED_BUS_PINS`, damit LED-Bus-Pins nicht blinken; `MLL_FW_VERSION` sorgt dafür, dass `~MLLINFO` die Version meldet. `LEDs_AutoProg.ino` (Identify 1.07) bindet `MLLAdminCommunication.h` auch mit `MLL_IDENTIFY` ein.

Geprüft (Jueff): Python-Tests, Firmware auf Nano, ESP32 und Pico mit und ohne schnelles Update kompiliert und am Board getestet (Windows). Offen: Die Regex von `Remove_Mainboard_LED_Defines` entfernt im schnellen Update auch `Mainboard_LED0` und `Mainboard_LED4` bis `16`, die die ino weiter auswertet.

### Issue 129 Punkt 1 (PR 139): kein Reset der LM Pro beim Start, Steuerleitungen im Protokoll

Die LM Pro (ESP32 am CP2102) wurde beim Start zurückgesetzt. Ursache: `_board_needs_dtr` liest das Board aus dem Blatt. Beim automatischen Verbinden beim Start steht dort noch Pico (der zwischengespeicherte Stand wird erst danach wiederhergestellt), also öffnete `_open_serial` den Anschluss mit DTR und RTS an (Boot-ROM-Meldung `rst:0x1 (POWERON_RESET)` im Protokoll).

Umsetzung: `_dtr_for_port` entscheidet beim Öffnen in dieser Reihenfolge: Vorgabe `dtr_override`, Typ des Anschlusses laut USB-Kennung (`_monitor_dtr`: Pico an, Nano/Uno und ESP32 aus), Board im Blatt. `_close_serial` schaltet RTS vor DTR aus und folgt dem Zustand beim Öffnen (`_dtr_on_open`). Das Verbindungsprotokoll nennt die Steuerleitungen (DTR, RTS gesetzt; CTS, DSR, RI, CD gelesen) beim Öffnen, nach der Wartezeit, nach der Startmeldung und beim Schließen, dazu USB-Daten, Grund der Entscheidung, Reset-Meldung des ESP32 (`rst:`) und Anlass des Schließens. `DetectArduino` und die Geräteauswahl schreiben die Leitungen ebenfalls (nur Protokoll). Punkte 2 und 5 des Issues kamen laut Jueff von „Beim Trennen alle LEDs ausschalten“ und sind kein Fehler.

Geprüft (Jueff): Tests unter Windows, am Gerät mit ESP32 (LM Pro, CP2102), Pico und Nano. Nicht geprüft: Linux, macOS, Raspberry Pi, Uno, ESP32 mit CH340.

### PR 140: Start ändert die Anschlüsse nicht mehr, Typprüfung einmal je Blatt

Beim Start machte `__Clear_COM_Port_Check` (M28) in jedem Datenblatt einen rein numerischen Anschluss negativ (Erbe des Excel-Programms). Die negative Zahl war außerdem der einzige Auslöser der Typprüfung vor dem Hochladen.

Umsetzung: `__Clear_COM_Port_Check` ändert nichts mehr. `Check_USB_Port_with_Dialog` ruft bei gültigem Anschluss `Check_Port_Type_Once` auf: Typ des Blatts gegen den Typ am Anschluss (`Classify_Port`); bei einem anderen erkannten Typ öffnet sich der Dialog Board und USB Port erkennen. Einmal je Blatt und Spalte; der Typ je Anschluss steht in `_PORT_TYPE_CACHE`. WLAN, kein Anschluss, fehlender Anschluss, nicht lesbare Liste und unbekannte Geräte werden nicht beanstandet.

Nicht geprüft: echte Geräte, der Dialog selbst, Linux. ESP32 mit CH340 werden vermutlich als „Nano“ erkannt und lösen den Dialog einmal je Blatt aus.

### PR 141: Beenden ohne Rückfrage, wenn nichts geändert wurde

`nothing_to_save()` vergleicht `workbook_signature()` mit dem neuen Bezugsstand `_AUTOSAVE["sig_clean"]` (gesetzt beim ersten `autosave_tick` und nach Strg+S; nach Wiederherstellen und Sicherungsdatei öffnen `False`). Bei unverändertem Stand ruft `quit_program` direkt `finish_quit("save")`; sonst Dialog wie bisher. `power_action` (Raspberry Pi) lässt bei unverändertem Stand die Frage nach dem Speichern weg, die Bestätigung bleibt. Nicht geprüft: Browser, Raspberry Pi; ändert das Verbinden eine Zelle, wird weiter gefragt.

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.22 | VERSION, REQUIRED_FILES, History; PR 141: `nothing_to_save`, `finish_quit`, `sig_clean`, `power_action` |
| `proggen/M06_Write_Header_SW.py` | 1.19 | Block Output Channels zwischen //MLLDYN_BEGIN und //MLLDYN_END |
| `test_dyn_config.py` | 1.07 | Test der Ausgangskanäle zwischen den Marken |
| `proggen/M06_Write_Header.py` | 1.27 | Mainboard-LED-Defines nur mit Konfigurationsdatei entfernen, `Write_Identify_Defines` |
| `LEDs_AutoProg/LEDs_AutoProg.ino` | Identify 1.07 | `MLLAdminCommunication.h`, Empfang und `MllIdentUpdate()` auch mit `MLL_IDENTIFY` |
| `test_identify.py` | 1.03 | Tests mit/ohne schnelles Update |
| `_web/web_serial.py` | 1.39 | `_dtr_for_port`, Schließen RTS vor DTR, Steuerleitungen im Protokoll |
| `proggen/M07_COM_Port.py` | 1.24 | 1.23: Steuerleitungen in `DetectArduino` (PR 139); 1.24: `Check_Port_Type_Once`, `_PORT_TYPE_CACHE` (PR 140) |
| `proggen/M07_COM_Port_New.py` | 1.31 | Steuerleitungen in `_Open_Serial` (nur Protokoll) |
| `proggen/M28_Diverse.py` | 1.04 | Start macht Anschlüsse nicht mehr negativ |
| `test_connection_signals.py` | 1.00 | neu, 18 Tests |
| `test_port_type_check.py` | 1.00 | neu, 13 Tests |
| `test_quit_unchanged.py` | 1.00 | neu, 15 Tests |
| `install/BETATEST_Checkliste.md` | 4.80 | Punkte 510 bis 518 |

## 6.21 (2026-12-11): Gesammelte Punkte (PR 128, PR 130, Issues 131, 129, 126, Forum)

Harold hat am 11.12. gesammelt: zwei Pull Requests, drei Issues, ein Fehler im ProgrammGenerator, eine Anwendermeldung unter Windows 11 und ein Wunsch zu den Erweiterungen.

- **Pull Request 128 (Jueff, Issue 110):** `Handle_Restore_Status` setzt die Eingänge über die Hilfsfunktion `Set_Input()`, der gespeicherte Pulse-Taster wird danach wieder losgelassen. Vorher blieb der Eingang auf 1, der erste Druck auf Rot erzeugte keine Flanke. Laut Jueff ist die jetzige Fassung (Pulse und Toggle über `Set_Input`) noch nicht auf der Zentrale getestet. Damit ist der in CLAUDE.md als Firmware-Fehler vermerkte rote Taster behoben.
- **Pull Request 130 (moosbewohner, Entwurf):** Timeline Editor mit v38-Fachlogik, Gotos, Farbwähler, Import/Export, Mehrfachlöschung (Dateiliste in der Tabelle unten, Texte für HOC und Checkliste aus der PR-Beschreibung). Offen laut PR: Die Datenbytes des Regenbogen-Beispiels weichen noch vom eingefügten Excel-Makro ab.
- **Nebenbei (Test aus PR 130 scheiterte unter Linux):** `.MLL_pcf` mit LF-Zeilenende (Git-Checkout unter Linux/Mac) wurde als eine einzige Zeile gelesen, weil `VBFiles.openFile` immer `newline="\r\n"` nimmt. Jetzt wird LF genommen, wenn die Datei kein CRLF enthält. Release-ZIPs aus Windows haben CRLF und waren nicht betroffen.
- **Issue 131:** `M27.Del_Icons` ist im übersetzten Code leer (`return #*HL`), `Del_one_Icon_in_IconCol` tat also nichts. Ersatz `del_one_icon_in_iconcol` in `webmobaledlib.py` löscht das Bild-Shape der Zeile in der Icon-Spalte (Testtasten bleiben) und wird in `start_backend` in M27 eingetragen. `op_clear` (Entf, Ausschneiden) ruft danach `refresh_icons_after_paste` wie Rückgängig. Wirkt auch beim Ändern eines Makros (vorher lagen zwei Bilder übereinander).
- **DMX512/ESP32-Erweiterung:** Die Makrosuche fand `// Use_DMX512()` (Suchname mit Klammer zu) und den mehrzeiligen ESP32-Block (`#ifdef ESP32 …`, Suchname `ESP_Extentions`) nicht; `FindMacro_and_Add_Icon_and_Name` setzte bei `//` „Muster Pattern_Configurator“, beim ESP32 nichts. `fast_paths` 1.02 sucht zuletzt auch nach dem ganzen Text in Suchname- und Makro-Spalte.
- **Windows 11, Datenordner nicht beschreibbar:** `os.access` prüft unter Windows keine Rechte. `userdata` 1.04 legt eine Probedatei an, versucht bei Fehler `icacls /grant <Benutzer>:(OI)(CI)F`, sonst Ersatzordner im Temp-Verzeichnis und `problem()`. `webmobaledlib.py` zeigt die Meldung mit Abhilfe auf der Konsole, im Dialog „Meldungen beim Programmstart“ und rot oben auf der Seite. `web_table_sync` stürzt beim Speichern nicht mehr ab. `install_windows.bat` 1.15 setzt nach einem Lauf als Administrator die Rechte auf Programm-, Daten- und PlatformIO-Ordner. Vermutete Ursache: `pi_check.py` legte den Datenordner während der Installation als Administrator an.
- **Issue 126:** `port_owner` ermittelt das Programm auf dem Port (Windows `netstat -ano` und `tasklist`, Linux `ss`, macOS `lsof`). Ist es kein python, beendet sich der Start mit Fehlermeldung (das Startfenster bleibt offen), statt den Browser mit „Wird geladen…“ zu öffnen.
- **Erweiterungen:** Fehler beim Hinzufügen stehen im Protokoll, die Meldung bleibt stehen. Fehlt `MobaLedLib.properties`, erklärt sie, dass normale Arduino-Bibliotheken nach `python/lib` gehören.
- **Issue 129 (LM Pro im Reset):** `web_serial` 1.38 schaltet vor jedem Schließen DTR und RTS aus (außer Pico). Nicht an Hardware getestet. Punkt 1 (Reset beim Start von webMLL) ist nicht geklärt: Das Log aus dem Issue ließ sich hier nicht laden.

Geprüft im Cloud-Browser (ganze App, NiceGUI 4.1): DMX-Zeile eingefügt, Symbol und „Use DMX512 protocol“ bleiben nach „Tabelle reparieren“ und „Tabelle neu berechnen“; Entf auf zwei markierten Zeilen entfernt das Symbol, Strg+Z bringt es zurück; nicht beschreibbarer Datenordner zeigt die Meldung im Startdialog. Tests: neue `test_fast_paths.py`, `test_userdata.py` und alle Tests aus PR 130 bestanden (`test_timeline_v37` erst nach der LF-Korrektur). Wie bisher scheitern im Cloud-Container ohne die Änderungen: test_dyn_config_wlan, test_hardware_dialog, test_hardware_type, test_macro_edit, test_pio_core_dir, test_servo_slider, test_timeline_toolbar (kein tkinter).

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.21 | del_one_icon_in_iconcol, op_clear, data_dir_problem_lines, port_owner, VERSION, REQUIRED_FILES, History |
| `LEDs_AutoProg/LEDs_AutoProg.ino` | Restore 1.00 | Pull Request 128: Restore über Set_Input, Pulse-Taster wieder loslassen |
| `fast_paths.py` | 1.02 | Makrosuche über den ganzen Text (DMX512, ESP32-Erweiterung) |
| `userdata.py` | 1.04 | Probedatei statt os.access, icacls-Reparatur, problem() |
| `vb2py/vbclasses.py` | 1.05 | Dateien nur mit LF zeilenweise lesen |
| `_web/web_table_sync.py` | 1.12 | save_settings beim Start ohne Absturz |
| `_web/web_serial.py` | 1.38 | _close_serial: DTR/RTS aus vor dem Schließen |
| `_web/web_form_options.py` | 1.95 | Fehler beim Hinzufügen einer Erweiterung ins Protokoll, Meldung bleibt stehen |
| `headless/headless_extensions.py` | 1.04 | Meldung bei fehlender MobaLedLib.properties |
| `install/install_windows.bat` | 1.15 | Rechte nach Installation als Administrator |
| `csv/Web_Languages.csv` | – | 6 neue Texte (Datenordner, Erweiterung), 7 Sprachen; dazu 92 Texte aus Pull Request 130 |
| `test_fast_paths.py` | 1.00 | neu |
| `test_userdata.py` | 1.00 | neu |
| Pull Request 130 | | `ExcelAPI/P01_Worksheetcalc.py` 1.00, `ExcelAPI/XLA_Application.py` 1.27, `_web/timeline_activation.py` 1.00, `_web/timeline_bridge.py` 1.01, `_web/timeline_cells.py` 1.02, `_web/timeline_color_dialog.py` 1.00, `_web/timeline_editor.py` 1.08, `_web/timeline_modules.py` 1.00, `_web/timeline_tabs.py` 1.01, `_web/timeline_validation.py` 1.01, `_web/web_form_exchange.py` 1.07, `_web/web_pattgen.py` 1.27, `_web/web_timeline.py` 1.11, `headless/headless_pattgen.py` 1.23, `pattgen/M07_Save_Sheet_Data.py` 1.00, `pattgen/M13_Goto_Act.py` 1.00, `pattgen/M17_Import_a_Dec_Macro.py` 1.03, 8 Symbole in `images_btn/`, `install/ANLEITUNG_Installation.md`, 7 Testdateien |

## 6.20 (2026-12-07): Fehler Harold: Ziehen auf der Zeilennummer erst nach einem Klick

Harold: Nach dem Öffnen einer Tabelle wird beim Ziehen auf der Zeilennummer nur die Markierung bewegt. Erst nachdem man einmal eine Zelle oder Zeile angeklickt hat, funktioniert das Ziehen.

Ursache: `mllRowDragApi` und `mllGetApi` holen die Grid-API über die Element-ID von `.nicegui-aggrid` und entfernten dafür das Präfix `ng-` (NiceGUI 4). Unter NiceGUI 3 (Python 3.10) heißt das Element `c143`, die Zahl war damit ungültig und es blieb nur `window.mllApi`, das erst `mllCellFocused` beim ersten Klick setzt. Jetzt wird jedes Präfix aus Nicht-Ziffern entfernt. Das betrifft auch alle anderen Stellen mit `mllGetApi` (zum Beispiel Fokus nach Befehlen), die unter NiceGUI 3 bis zum ersten Klick ebenfalls auf die alte API angewiesen waren.

Geprüft im Cloud-Browser (ganze App): mit NiceGUI 3.19 vorher nachgestellt (API nicht gefunden), nachher markiert Ziehen gleich nach dem Öffnen 5 Zeilen, auch nach Wechsel auf Selectrix; mit NiceGUI 4.1 weiter alle Prüfungen aus 6.19 in Ordnung.

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.20 | Element-ID für NiceGUI 3 und 4 (mllGetApi, mllRowDragApi), VERSION, History |
| install/BETATEST_Checkliste.md | 4.77 | Release 6.20: Punkte 495 bis 498 (6.14 bis 6.20) |
| install/ANLEITUNG_Installation.md | 6.20 | Release 6.20: Kopfzeile |

## 6.19 (2026-12-07): Wunsch Harold: mehrere Zeilen mit der Maus markieren

Harold: Mehrere Zeilen wie in Excel markieren: Maus auf die erste Zeile, linke Maustaste drücken, bis zur letzten gewünschten Zeile ziehen und loslassen.

AG Grid Community kann das nicht selbst (Bereichsauswahl gibt es nur in Enterprise). Neu ist `JS_ROW_DRAG` (Kopf der Seite): Drücken der linken Maustaste auf der Zeilennummer (Spalte `_rn`, ohne Strg, Umschalt, Alt) merkt die Zeile; beim Ziehen markiert der Browser alle Zeilen von dort bis zur Zeile unter der Maus (auch nach oben) mit `setNodesSelected(..., source: 'mllRowDrag')`. Am oberen und unteren Rand der Datenzeilen rollt die Tabelle mit. Beim Loslassen kommt einmal `mll_row_drag` mit den Zeilen an den Server; `on_row_drag` setzt die Auswahl im Blatt wie ein Klick auf die Zeilennummer (aktive Zelle = erste Zelle der obersten Zeile), die Grafik folgt, das Auswahlereignis läuft. `on_selection_changed` übergeht die Zwischenstände mit der Quelle `mllRowDrag`. Der Klick, den der Browser nach dem Ziehen eventuell noch auslöst, wird 300 ms lang verworfen. Nur auf der Zeilennummer, damit Zellbearbeitung, Testtasten und Symbolklick unverändert bleiben. AG Grid 35 (NiceGUI 4) hat einen neuen DOM-Aufbau (`.ag-grid-viewport` mit Kopf und angehefteten Zeilen darin); der Code kennt auch den alten (`.ag-body-viewport`, NiceGUI 3 für Python 3.10).

Geprüft im Cloud-Browser (ganze App, NiceGUI 4.1, Reiter Program Generator): Ziehen von Zeile 6 bis 11 markiert 6 Zeilen, von unten nach oben ebenso, Ziehen über den unteren Rand rollt mit (16 Zeilen), Einzelklick markiert danach wieder eine Zeile, Kopieren liefert alle Zeilen, „Zeilen duplizieren“ nach Ziehen über Zeile 3 bis 4 dupliziert beide. Nicht geprüft: NiceGUI 3 (Python 3.10), iPad (Touch rollt weiter, kein Markieren per Ziehen). Tests: dieselben 8 Tests scheitern im Cloud-Container auch ohne die Änderung.

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.19 | JS_ROW_DRAG, on_row_drag, on_selection_changed übergeht Quelle mllRowDrag, VERSION, History |

## 6.18 (2026-12-07): Fehler Harold: Zeilen duplizieren kopiert in das falsche Blatt

Harold: Der Knopf „Zeilen duplizieren“ kopiert die Zeile immer in die Tabelle, in der zuerst dupliziert wurde, nicht in die eigene.

Ursache: `M23.Proc_Copy_Row` schreibt die Kopie mit `P01.RowDict["von:bis"] = Werte`. `RowDict` ist ein einziges Objekt auf Modulebene von `XLA_Application` (`CRowDict()` ohne Blatt). `CRowDict.__setitem__` setzte beim ersten Aufruf `self.ws = ActiveSheet` und nahm danach immer dieses Blatt. Die Leerzeilen wurden im richtigen Blatt eingefügt (`Rows(...).Insert` nutzt das aktive Blatt), die Werte landeten im ersten Blatt. Behoben: ohne festes Blatt wird bei jedem Zugriff das aktuell aktive Blatt genommen. `CSheetsDict` hatte dasselbe Muster (Arbeitsmappe des ersten aktiven Blatts): `Workbook.SheetsDict` bekommt jetzt die eigene Arbeitsmappe (`CSheetsDict(workbook=self)`), sonst gilt das aktuell aktive Blatt.

Geprüft im Cloud-Browser (ganze App, Reiter Program Generator): Zeile 3 in DCC, dann in Examples, dann in CAN dupliziert. Ohne Korrektur bekamen Examples und CAN nur eine Leerzeile, mit Korrektur hat jedes Blatt (auch Selectrix) seine eigene Kopie. Tests: `test_timeline_v37.py` lief mit einer ersten Fassung nicht (die Pattern-Arbeitsmappe fand das Blatt Main nicht), mit der endgültigen Fassung OK. 8 Tests (u. a. test_hardware_type, test_servo_slider) scheitern im Cloud-Container auch ohne diese Änderung.

| Datei | Version | Änderung |
|---|---|---|
| `ExcelAPI/XLA_Application.py` | 1.26 | CRowDict ohne festgehaltenes Blatt, CSheetsDict mit eigener Arbeitsmappe, Kopf |
| `webmobaledlib.py` | 6.18 | VERSION, REQUIRED_FILES (XLA_Application 1.26), History |

## 6.17 (2026-12-07): Wunsch Harold: History im Dateikopf von webmobaledlib.py sortiert

Die History of Change im Kopf von `webmobaledlib.py` lag in Blöcken durcheinander (nach 1.80 folgte 5.39, nach 6.16 kam 5.73 abwärts bis 5.19, dann 1.79 abwärts bis 1.69, und weitere absteigende Blöcke zwischen 4.10 und 5.18). Alle 481 Einträge sind jetzt aufsteigend nach Version sortiert (wie überwiegend in der Datei üblich, neueste unten). Sortiert wurde stabil: Text jeder Zeile unverändert, keine Zeile entfernt oder ergänzt (per Skript geprüft: gleiche Zeilenmenge vorher und nachher). Keine Code-Änderung.

Gefunden, aber nicht geändert:
- Versionsnummer doppelt vergeben: 1.63 (Balken nach Neustart / Stufe 3b), 2.87 (zwei Einträge Makroauswahl), 5.50 (Anschluss als negative Zahl / Issue 77). Beide Einträge bleiben in der ursprünglichen Reihenfolge.
- 5.62 trägt das Datum 2026-11-27, 5.61 das Datum 2026-11-28.
- Keine Lücken in der Nummerierung von 1.39 bis 6.17.

| Datei | Version | Änderung |
|---|---|---|
| `webmobaledlib.py` | 6.17 | History of Change aufsteigend sortiert, VERSION, Kopf |

## 6.16 (2026-12-07): Wunsch Harold: Symbol als Überschrift der Spalte Icon

Harold hat ein Symbol für die Überschrift der Spalte Icon geliefert (Icon_Icon.zip: 64 px und 200 px, weiß auf transparent). Die mitgeschickten Knopfsymbole Btn_Send_to_ARDUINO.png und Btn_Simulate.png sind byte-gleich mit denen aus 6.14 und daher nicht geändert.

Spalte Icon (J, `M25.MacIcon_Col`): In `show()` bekommt die Überschriftenzeile (Zeile 2, `_r == 1`) in dieser Spalte statt des Textes das Bild `/mll_icons/Icon_Icon.png` (Feld `_img`, gezeichnet von `cell_renderer_js`, 18 px); der Tooltip bleibt. Die Spalte hat eine feste Anzeigebreite `icon_column_width(scale)` (18 px Symbol plus Rand), ist nicht verschiebbar in der Breite und hat die Klasse `mll-icon-col` (Rand 2 px, stärker als der einstellbare Zellrand `--mll-outer-margin` aus web_layout). Die im Blatt gespeicherte Spaltenbreite ändert sich nicht; `on_column_resized` übergeht die Spalte, damit Shapes nicht verschoben werden.

Geprüft im Cloud-Browser (Reiter Program Generator, Blatt DCC): Überschrift J zeigt das Symbol (18 px), Spalte 26 px breit, Buchstabe J im Kopf sichtbar.

| Datei | Version | Änderung |
|---|---|---|
| `icons/Icon_Icon.png` | – | neu: Symbol der Spalte Icon (64 × 64) |
| `icons_gross/Icon_Icon.png` | – | neu: Symbol der Spalte Icon (200 × 200) |
| `webmobaledlib.py` | 6.16 | ICON_HEADER_URL, icon_column_width, Spalte Icon in show(), CSS mll-icon-col, on_column_resized, VERSION, History |

## 6.15 (2026-12-07): Beitrag moosbewohner: angebundener Timeline Editor2 (PR 117)

Pull Request 117 von moosbewohner (Branch feature/timeline-editor-v37, Basis 6.13) übernommen, aber nicht direkt gemergt: Er zählte die Dateiversion von webmobaledlib.py eigenständig 6.14 bis 6.21 (Konflikt mit 6.14), ließ VERSION auf 6.13 und schrieb Entwicklungsprotokolle in ANLEITUNG_Installation.md und BETATEST_Checkliste.md. Übernommen sind alle Programmdateien, Tests, Bilder und Texte; die Änderungen in webmobaledlib.py sind als 6.15 eingetragen. Nicht übernommen: TIMELINE_V37.md, die Protokolle in Anleitung und Checkliste, seine HOC-Einträge (hier zusammengefasst).

Inhalt: Der Reiter Timeline Editor2 (patt2, weiter nur mit ShowTimelineEditor2) zeigt nicht mehr die iframe-Demo, sondern `web_timeline.TimelineView`, angebunden an dieselbe Pattern-Arbeitsmappe wie der Reiter Timeline Editor (`_PATT["page"]`, Auffrischen beim Wechsel auf den Reiter). Editor-Kern `timeline_editor.py` (Timeline v37), Umsetzung Tabelle ↔ Editor `timeline_bridge.py`, Zellmenü und RGB-Farbauswahl `timeline_cells.py`, HSV-Anzeige mit Dreiecken und Farbverlauf, sofortige RGB/HSV-Umschaltung, Bilder unter den Spalten 2, 4, 6 … (`timeline_pictures.py`), Blattreiter unten mit Kontextmenü (`timeline_tabs.py`), Werkzeugleiste mit Symbolen aus `Buttons_TL.png`. Die Demo-Seite /timeline2 bleibt. „Gleich zur LichtMaschine schicken“ nach dem Export: das Hinweisband exportiert ohne Direktaufruf und ruft danach `transfer_setup` (Setup übertragen mit WLAN/USB-Auswahl).

Geprüft: `ast.parse` aller geänderten Python-Dateien. Die Tests des Beitrags (test_timeline_*.py) konnten in der Cloud nicht ausgeführt werden (Ausführung von Fremdcode gesperrt); laut moosbewohner 62 Tests unter Windows und 87 auf einer Linux-VM erfolgreich. Nicht an Hardware übertragen. `Web_Languages.csv` mit BOM wie bisher.

| Datei | Version | Änderung |
|---|---|---|
| `_web/web_timeline.py` | 1.10 | neu: Reiterinhalt des angebundenen Timeline Editors (TimelineView), Werkzeugleiste, Bilder |
| `_web/timeline_editor.py` | 1.07 | neu: Editor-Kern v37 mit RGB/HSV, Zellmenüs |
| `_web/timeline_cells.py` | 1.01 | neu: Zellmenü und RGB-Farbauswahl |
| `_web/timeline_bridge.py` | 1.00 | neu: Lesen und Schreiben des Musters aus der Tabelle |
| `_web/timeline_columns.py`, `timeline_history.py`, `timeline_validation.py` | 1.00 | neu: Spalten, Rückgängig, Prüfung |
| `_web/timeline_pictures.py` | 1.00 | neu: Bilder einfügen, ersetzen, löschen |
| `_web/timeline_tabs.py` | 1.00 | neu: Blattreiter, Kontextmenü, Beschreibung |
| `_web/web_timeline2.py` | 1.01 | `build` mit Studio-Argumenten baut den angebundenen Editor, sonst Demo im iframe |
| `_web/web_form_exchange.py` | 1.06 | Parameter `transfer_setup`; Übertragung nach erfolgreichem Export |
| `_web/web_pattgen.py` | 1.26 | Löschbereich der Optionen abschaltbar (`options_allow_delete`) |
| `_web/web_sheet_tabs.py` | 1.06 | eigene Begriffe im Reitermenü (`labels`) |
| `images_btn/Buttons_TL.png`, `Btn_Timeline_Picture.png` | – | neu: Symbole |
| `csv/Web_Languages.csv` | – | 132 neue Texte, fünf Übersetzungen ergänzt oder verbessert |
| `test_timeline_*.py` (7 Dateien) | – | neu: Tests des Beitrags |
| `install/BETATEST_Checkliste.md` | 4.76 | Punkte 492 bis 494 |
| `webmobaledlib.py` | 6.15 | build_patt2 angebunden, transfer_setup an das Hinweisband, REQUIRED_FILES, VERSION, History |

## 6.14 (2026-12-07): Neue Symbole für Setup übertragen und Setup simulieren

Harold hat zwei überarbeitete Knopfsymbole des Programm Generators geliefert (gleiche Größe 214 × 164 RGBA, gleiche Dateinamen, daher keine Codeänderung). Geprüft im Cloud-Browser (Reiter Program Generator): beide Symbole werden in 214 × 164 geladen und richtig angezeigt; Setup simulieren dafür eingeblendet (sonst nur mit der Option Simulator anzeigen).

| Datei | Version | Änderung |
|---|---|---|
| `images_btn/Btn_Send_to_ARDUINO.png` | – | neues Symbol (Haus mit blauem Pfeil) für Setup übertragen |
| `images_btn/Btn_Simulate.png` | – | neues Symbol (Würfel mit blauem Pfeil) für Setup simulieren |
| `webmobaledlib.py` | 6.14 | VERSION, History |

## 6.13 (2026-12-05): Wunsch Harold: Start LedNr und Testtasten nach Löschen und Duplizieren

Beim Test von 6.12 aufgefallen: Zeilen löschen und Zeilen duplizieren über die Werkzeugleiste ließen die alten Werte in Start LedNr stehen, und die Kopie hatte keine Testtaste. Neu `after_row_command` (in `run_command` nach F00_delete und F00_copy, vor dem Rückgängig-Schritt, damit dieser den berechneten Stand enthält): bei Duplizieren Update_TestButtons für die Kopien (erste Kopie = insert_at, Anzahl = markierte Zeilen), dann Update_Start_LedNr und sync_shapes, Ereignisse aus.

Geprüft im Cloud-Browser: drei Zeilen (LED 1, 2, 3), mittlere gelöscht: letzte Zeile hat LED 2; Rückgängig stellt 1, 2, 3 wieder her. Erste Zeile dupliziert: Kopie mit Testtaste und Symbol, LED 1 bis 4; Rückgängig.

| Datei | Version | Änderung |
|---|---|---|
| webmobaledlib.py | 6.13 | after_row_command, VERSION, History |
| install/BETATEST_Checkliste.md | 4.75 | Release 6.13: Punkte 486 bis 491 (6.06 bis 6.13) |
| install/ANLEITUNG_Installation.md | 6.13 | Release 6.13: Kopfzeile, Fehlersuche „Internal Server Error“ |
| wiki/webmobaledlib/*.txt | - | Release 6.13: pg_werkzeugleiste 1.17, pg_grafisch 1.09, programmgenerator 1.13, pg_tabelle 1.25, faq 1.08, patterngenerator 1.06, wz_programm_einstellungen 1.26, fehlersuche 1.18, installation 1.07, seiten_update 1.24; LIESMICH_Wiki_Gesamt.md 1.64 |

## 6.12 (2026-12-05): Wunsch Harold: Rückgängig für Zeilenbefehle

Bisher merkte sich der Rückgängig-Verlauf (4.02) nur Zellinhalte mit Position; nach Einfügen, Löschen oder Verschieben von Zeilen passten die Positionen nicht mehr, und der Verlauf wurde geleert. Jetzt legt jeder Zeilenbefehl einen Schritt `{"kind": "sheet", "before", "after"}` an: `sheet_snapshot` sichert das Blatt mit `getData` (wie beim Speichern: Inhalte, Feldfarben, manuelle Farben, ausgeblendete Zeilen, Zeilenhöhen, Spaltenbreiten, Testtasten und Symbole, Anlagenansicht) und die Zeilenzahl; `sheet_restore` setzt es mit `setData` zurück (vorher Shapes, Daten und Farben leeren, danach `sync_shapes`, Update_Start_LedNr). Weil die Zeilenzahl danach wieder stimmt, bleiben die Zellschritte davor gültig. Harold: „Tabelle löschen“ ja, Aus- und Einblenden nein. Bei „Tabelle löschen“ mit „Ja“ (ganze Seite entfernen) gibt es keinen Schritt, nur bei „Nein“ (Inhalt löschen).

Angebunden: Werkzeugleiste Zeile einfügen, Zeilen löschen, Zeilen duplizieren, Tabelle löschen (`run_command`, `ROW_COMMAND_LABELS`), Zeilen verschieben (Zielklick in `fire_selection_event`), Kontextmenü „Kopierte Zeilen vor aktueller Zeile einfügen“ (Einfügen und Schreiben sind ein Schritt), Grafik: Löschen, Verschieben einzeln und mehrfach.

Geprüft im Cloud-Browser: Zeilen löschen, Rückgängig, Wiederholen, Rückgängig; Duplizieren, Verschieben, Kopierte Zeilen einfügen, Tabelle löschen (Nein) jeweils mit Rückgängig, Inhalte, Testtasten und Symbole kommen zurück; Zelländerung, dann Zeile löschen, zweimal Rückgängig und zweimal Wiederholen. Die Grafik-Befehle sind nicht im Browser geprüft (gleicher Ablauf). Nebenbei gesehen, nicht geändert: Zeilen löschen und Duplizieren über die Werkzeugleiste rechnen Start LedNr nicht neu, und die duplizierte Zeile bekommt keine Testtaste.

| Datei | Version | Änderung |
|---|---|---|
| webmobaledlib.py | 6.12 | sheet_snapshot, sheet_record, sheet_restore, Rückgängig/Wiederholen für Blattschritte, Anbindung der Zeilenbefehle, import copy, VERSION, History |
| csv/Web_Languages.csv | - | 5 Texte (Namen der Schritte, „Zeilen“; 7 Sprachen, Vorschläge von Claude) |

## 6.11 (2026-12-05): Wunsch Harold: Kopierte Zeilen vor aktueller Zeile einfügen; Korrektur Adresse und Typ beim Einfügen ganzer Zeilen

Wunsch: Kontextmenü der Tabelle, unter „Einfügen“ ein Punkt „Kopierte Zeilen vor aktueller Zeile einfügen“, nur aktiv nach dem Kopieren ganzer Zeilen. Umgesetzt als Umbenennung und Umbau von „Als Zeilen einfügen“: Der Punkt nimmt die beim Kopieren gemerkten Zeilen (`clip_buf`, neu `whole` und `cols`) samt Feldfarben, liest nicht die Zwischenablage des Browsers, wirkt auch von einer Zelle aus (Zeile der Zelle) und schreibt jede Spalte an ihre echte Position (ausgeblendete Spalten verschieben nichts mehr). Beim Öffnen des Menüs wird er mit `set_enabled` aktiv oder grau geschaltet.

Fehler (Harold): Beim Kopieren und Einfügen einer ganzen Zeile fehlten die Spalten D und E (Adresse, Typ). Im Cloud-Browser nachgestellt: `write_cells` schrieb die Zeile Zelle für Zelle mit Worksheet_Change. Beim Schreiben der Adresse rief M20 `Update_TestButtons` auf; InCnt der Zielzeile war noch leer (die Spalte kommt weiter rechts), und seit der Änderung vom 08.12.25 löscht `Update_TestButtons` dann Typ und Adresse. Korrektur: Zeilen, in denen Adresse oder Typ und InCnt geschrieben werden (`block_rows`), werden wie in Excel als Block ohne Ereignisse geschrieben; danach `after_block_write`: Format_Cells_to_Row, je Zeile Complete_Addr_Column_with_InCnt und Update_TestButtons (mit Startwert), zuletzt Update_Start_LedNr. Gilt auch für „Einfügen“ über die Zeilennummer und für Rückgängig/Wiederholen ganzer Zeilen. Außerdem ruft das Einfügen von Zeilen jetzt `sync_shapes` auf; vorher hielt Update_TestButtons die Tasten der verschobenen Zeilen für verwaist und löschte sie.

Geprüft im Cloud-Browser (NiceGUI 4.1.0): Zeile mit Adresse 5, Typ OnOff, InCnt 1 eingefügt, D und E bleiben, Testtaste vorhanden; Menüpunkt nach dem Kopieren einer Zelle grau, nach dem Kopieren der Zeile aktiv; Einfügen von einer Zelle aus vor Zeile 4, Start LedNr neu berechnet, Testtasten beider Zeilen vorhanden.

| Datei | Version | Änderung |
|---|---|---|
| webmobaledlib.py | 6.11 | Menüpunkt, clip_buf whole/cols, op_paste_rows_before, block_rows, after_block_write, sync_shapes nach dem Einfügen, VERSION, History |
| csv/Web_Languages.csv | - | 2 Texte (Menüpunkt, Hinweis; 7 Sprachen, Vorschläge von Claude) |

## 6.10 (2026-12-05): Wunsch Harold: Timeline Editor2 nur mit Einstellung

Damit der neue Reiter die Anwender nicht verwirrt, erscheint er nur mit der neuen Einstellung „Timeline Editor2 anzeigen“ (`ShowTimelineEditor2`, Programm Einstellungen, Spezialeinstellungen, hinter „Z21 Simulator anzeigen“; Vorgabe aus). Umsetzung wie beim Z21 Simulator: `OPTIONAL_TABS["patt2"]`, neue Option in `PARAM_ADDITIONS`; `apply_optional_tabs` blendet den Reiter beim Aufbau der Seite und sofort nach dem Speichern ein oder aus. Im Anfänger-Modus bleibt er ausgeblendet. Wer die Adresse /TimelineEditor2 bei ausgeschalteter Einstellung öffnet, bekommt einen Hinweis, wo man sie einschaltet (bisher hätte der Hinweis „DM Servo Einstellungen anzeigen“ genannt). Die Knopfleiste aus Harolds Screenshot ist dort noch ein Platzhalter und kommt mit der nächsten Version des Editors. Geprüft: `tab_enabled` (leer/aus, an, an mit Anfänger-Modus) und die Reihenfolge der Optionen mit einer nachgebauten Konfiguration; Studio nicht gestartet.

| Datei | Version | Änderung |
|---|---|---|
| _web/web_tabs.py | 1.45 | Option ShowTimelineEditor2, OPTIONAL_TABS |
| csv/Web_Languages.csv | - | 3 Texte (Option, Hinweistext, Hinweis bei der Adresse; 7 Sprachen, Vorschläge von Claude) |
| webmobaledlib.py | 6.10 | Hinweis bei /TimelineEditor2, VERSION, History, REQUIRED_FILES |

## 6.09 (2026-12-05): Wunsch Harold: neuer Timeline Editor zum Testen (Reiter Timeline Editor2)

Harold hat eine neue Implementierung des Timeline Editors geschickt (TimelineEditor_v37_komplett.zip: pattern_timeline_editor_gui_v37.py, timeline_history_v32.py, timeline_validation_v33.py, timeline_columns_v36.py, timeline_regression_v37.py). Sie kommt zusätzlich als Reiter „Timeline Editor2“ direkt hinter „Timeline Editor“; der bestehende Timeline Editor bleibt unverändert. Der neue Editor ist eine eigene NiceGUI-Seite `/timeline2`; der Reiter zeigt sie in einem iframe (`web_timeline2.build`), weil das CSS des Editors global gilt (`body`, `.grid`, `.cell`, `.title`, `.top`, `.head`, `.q-page`) und sonst das Studio verstellen würde. Änderungen an den Dateien aus der ZIP: Importe relativ (Paket `_web/timeline2`), CSS als `_CSS`, Aufbau der Oberfläche in `build()` statt beim Import, `ui.run` entfallen. `build()` setzt das Muster bei jedem Laden der Seite auf die Vorgabe zurück (passend zu den Vorgaben der Eingabefelder). Adresse `/TimelineEditor2` öffnet das Studio mit diesem Reiter; im Anfänger-Modus ausgeblendet. Einschränkungen: Der Zustand liegt im Modul (zwei offene Fenster teilen sich ein Muster), keine Übernahme in die Tabelle (Ergebnis nur über die Zwischenablage), kein dunkler Modus im iframe. Regressionstest aus der ZIP als `test_timeline2.py` (läuft ohne NiceGUI). Im Browser mit NiceGUI 4.1.0 und web_i18n.install geprüft: Seite im iframe, Eingabe von Dauer und Werten, erzeugtes Pattern und Kontextmenü der Spalten verhalten sich wie das Original v37; das CSS des Editors wirkt nicht auf die umgebende Seite. Das ganze Studio wurde nicht gestartet.

| Datei | Version | Änderung |
|---|---|---|
| _web/web_timeline2.py | 1.00 | neu: Seite /timeline2, Inhalt des Reiters (iframe) |
| _web/timeline2/__init__.py | 1.00 | neu: Paket |
| _web/timeline2/pattern_timeline_editor_gui_v37.py | 1.00 | neu aus v37: relative Importe, build(), ohne ui.run |
| _web/timeline2/timeline_history_v32.py | 1.00 | neu aus v37, nur Header |
| _web/timeline2/timeline_validation_v33.py | 1.00 | neu aus v37, nur Header |
| _web/timeline2/timeline_columns_v36.py | 1.00 | neu aus v37, nur Header |
| _web/web_tabs.py | 1.44 | Adresse /TimelineEditor2, Titel, Anfänger-Modus |
| csv/Web_Languages.csv | - | 2 Texte (Reitername, Fehlermeldung) |
| test_timeline2.py | 1.00 | neu: Regressionstest aus v37 |
| webmobaledlib.py | 6.09 | Reiter patt2, Container, Seite registrieren, VERSION, History, REQUIRED_FILES |

## 6.08 (2026-12-05): Korrektur zu 6.07: Tooltip des Ansicht-Knopfs

Harold: Der Knopf funktioniert, der Tooltip zeigt aber immer „Tabelle (aktiv)“. Ursache: `web_i18n.install` ersetzt `ui.tooltip` (und `ui.label`) durch abgeleitete Klassen; `element.tooltip()` legt aber die Originalklasse an, `_find(..., ui.tooltip)` fand den Tooltip deshalb nicht, `set_text` lief nie. In 6.07 nur ohne web_i18n getestet. Jetzt sucht `_find` nach den Klassen aus `nicegui.elements` (Image, Label, Tooltip). Mit web_i18n.install nachgestellt und mit NiceGUI 3.19.0 und 4.1.0 im Browser geprüft.

| Datei | Version | Änderung |
|---|---|---|
| _web/web_viewswitch.py | 1.02 | Tooltip, Bild und Beschriftung über die Originalklassen finden |
| webmobaledlib.py | 6.08 | VERSION, History, REQUIRED_FILES |

## 6.07 (2026-12-05): Wunsch Harold: ein Ansicht-Knopf statt drei

Die drei Knöpfe Tabelle, Grafik, Beides (web_viewswitch 1.00, gewählte Ansicht gelb) sind ein Knopf im Stil der Werkzeugleiste. Klick schaltet Tabelle → Grafik → Beides → Tabelle (Reihenfolge = `VIEWS`). Symbol und Text zeigen die Ansicht, die der nächste Klick einstellt (`next_view`). Rechtsklick öffnet `ui.context_menu` mit allen drei Ansichten (Symbol, Name, Haken bei der aktuellen); auf Touch-Geräten öffnet Quasar das Menü mit langem Drücken. Tooltip (`tooltip_text`, zwei Zeilen): „Ansichten der Reihe nach: Tabelle (aktiv) → Grafik → Beides → von vorn“ und „Klick: Grafik. Rechtsklick (iPad: lange drücken): Ansicht direkt wählen“. Aufrufe der Klasse unverändert (value, set_value, set_visibility, images, labels), neu der Parameter `tr`. Achtung NiceGUI 4: `element.tooltip()` legt den Tooltip neben dem Knopf an (target), nicht darin; `_find` sucht in Knopf und Zeile. Die CSS-Regeln `mll-view-on` in web_layout.py werden nicht mehr benutzt, bleiben aber stehen. Im Browser mit NiceGUI 3.19.0 und 4.1.0 geprüft (Klick, Kontextmenü, Tooltip), nicht auf dem iPad.

| Datei | Version | Änderung |
|---|---|---|
| _web/web_viewswitch.py | 1.01 | ein Knopf, Kontextmenü, Tooltip mit allen Ansichten |
| csv/Web_Languages.csv | - | 3 Texte des Tooltips (7 Sprachen, Vorschläge von Claude) |
| test_viewswitch.py | 1.00 | neu: Reihenfolge, Tooltip, Texte in Web_Languages.csv |
| webmobaledlib.py | 6.07 | ViewSwitch mit tr, VERSION, History, REQUIRED_FILES |

## 6.06 (2026-12-05): Internal Server Error nach frischer Installation (Paketversionen festgelegt)

Ein Anwender (Windows 11, frische Installation) bekam beim Start nur „Internal Server Error“: `TypeError: get_logger() takes 1 positional argument but 3 positional arguments (and 1 keyword-only argument) were given` in `fastapi/telemetry/_asgi.py`, Zeile 332. Ursache: FastAPI braucht seit 0.160 `opentelemetry-api`. Version 1.46.0 (4.12.2026, 17:20 UTC) machte die Argumente von `get_logger()` keyword-only, 1.46.1 (21:25 UTC) nahm das zurück. Die Installer installierten ungepinnt und ohne `--upgrade`, ein erneuter Lauf reparierte daher nichts. Mit 1.46.0 nachgestellt (HTTP 500, gleicher TypeError), mit den neuen Constraints unter Python 3.10 und 3.13 repariert und gestartet (HTTP 200).

Neu: `install/constraints-web.txt` mit den getesteten Versionen der reinen Python-Pakete (nicegui, fastapi, starlette, uvicorn, opentelemetry-api, python-socketio, python-engineio, pydantic, pyserial, openpyxl); für Python 3.10 eigene Zeilen (NiceGUI 4 und FastAPI ab 0.163 brauchen 3.11). Pakete mit übersetztem Code bleiben frei. Neue Paketversionen erst testen, dann dort eintragen.

| Datei | Version | Änderung |
|---|---|---|
| install/constraints-web.txt | 1.00 | neu: getestete Paketversionen |
| install/requirements-web.txt | 1.02 | opentelemetry-api!=1.46.0 |
| pi/requirements-pi.txt | 1.02 | opentelemetry-api!=1.46.0 |
| install/install_windows.bat | 1.14 | pip install --upgrade -c constraints-web.txt |
| install/install_linux.sh | 1.12 | pip install --upgrade -c constraints-web.txt |
| install/install_mac.command | 1.16 | pip install --upgrade -c constraints-web.txt |
| pi/install_pi.sh | 1.14 | pip install --upgrade -c install/constraints-web.txt |
| _web/web_update.py | 1.18 | pip_install mit --upgrade und Constraints; geänderte constraints-web.txt löst die Paketaktualisierung aus |
| webmobaledlib.py | 6.06 | VERSION, History, REQUIRED_FILES |

## 6.05 (2026-12-03): Korrektur zu 6.04: Parameternamen MinHue und MaxHue

Harold meldete (Screenshot Version 6.04): kein Farbbalken. Ursache: `HUE_KEYS` enthielt `Min_Hue`/`Max_Hue` aus `Define_substitutes.txt`, das Parameterformular nutzt aber die Namen aus `csv/Lib_Macros.csv`: `Set_CandleTab(MinHue,MaxHue,...,ChgHue,...)`. Der Test prüft die Namen jetzt gegen Lib_Macros.csv.

| Datei | Version | Änderung |
|---|---|---|
| _web/web_form_other.py | 1.27 | HUE_KEYS = HSVColor, MinHue, MaxHue |
| test_hue_led.py | 1.01 | Namen gegen Lib_Macros.csv geprüft |
| webmobaledlib.py | 6.05 | VERSION, History, REQUIRED_FILES |

## 6.04 (2026-12-03): Wunsch 3: Farbbalken für Min_Hue und Max_Hue (Set_CandleTab), An LED zeigen

Der Farbbalken (`_add_hue_row`) wurde nur für den Parameter `HSVColor` gezeichnet. Jetzt für `HUE_KEYS = (HSVColor, Min_Hue, Max_Hue)`; `Chg_Hue` ist eine Wahrscheinlichkeit und bleibt Schieber. Neu in jeder Farbbalken-Zeile: Schalter „An LED zeigen“ (Glühbirne). Ist er an, sendet die Zeile den Farbton als `#L`-Befehl an LED 0 (plus Kanal-Offset), höchstens alle 0,2 s, mit 60 % Helligkeit (`HUE_LED_LEVEL`), Farbe über `hsv_rainbow` wie das Farbfeld. Kein Mini-Farbtest-Fenster und keine Rückübernahme (RGB zu Hue ist nicht eindeutig, Entscheidung Variante 2a). Beim Schließen des Dialogs bleibt die zuletzt gesendete Farbe an der LED stehen. Nicht an der Hardware und nicht im Browser getestet (nur test_hue_led.py: Schlüssel und Befehlstext).

| Datei | Version | Änderung |
|---|---|---|
| _web/web_form_other.py | 1.26 | HUE_KEYS, hue_led_message, Schalter An LED zeigen |
| csv/Web_Languages.csv | - | Tooltip (nur Deutsch) |
| test_hue_led.py | 1.00 | neu |
| webmobaledlib.py | 6.04 | VERSION, History, REQUIRED_FILES |

## 6.03 (2026-12-03): Wunsch: Meldungen beim Start (Wiederherstellen) verständlicher und abschaltbar

Anlass: Tester wählt „Beenden ohne Speichern“, beim nächsten Start kommt „Zwischengespeicherter Stand gefunden – Das Programm wurde zuletzt nicht normal beendet“ und „Wiederherstellen“ holt die verworfene Arbeit zurück. Zwei Dialoge in `offer_recovery` / `offer_discarded` (webmobaledlib.py): der Zwischenstand (autosave, nach Absturz) und der verworfene Stand (discarded, nach Beenden ohne Speichern). Beide neu formuliert; neue Einstellung `AskDiscardedOnStart` (Vorgabe an; aus: die Sicherungskopie nach Beenden ohne Speichern wird beim Start ohne Frage gelöscht). Die Meldung nach einem Absturz (autosave) bleibt immer (Entscheidung Harold; ob der Tester die falsche Meldung erhielt, ist ungeprüft). Die neuen Texte stehen nur auf Deutsch in `Web_Languages.csv`. Die Rückgängig-Funktion (Wunsch 1) ist nicht umgesetzt; Harold verweist auf Inkrementelles Speichern.

| Datei | Version | Änderung |
|---|---|---|
| webmobaledlib.py | 6.03 | ask_discarded_enabled, beide Dialoge neu formuliert, nur die Abfrage nach Beenden ohne Speichern abschaltbar |
| _web/web_tabs.py | 1.43 | Einstellung AskDiscardedOnStart |
| _web/web_params.py | 1.21 | Einstellung in den Allgemeinen Einstellungen |
| csv/Web_Languages.csv | - | 4 neue Texte (nur Deutsch) |
| wiki/wz_programm_einstellungen.txt | 1.25 | neue Einstellung beschrieben |

## 6.02 (2026-12-03): Wunsch: Makroauswahl verschiebbar (Variante A)

Der Dialog bleibt modal (persistent), die Seite dahinter bleibt gesperrt: ein Klick oder Fokuswechsel in der Tabelle während der Auswahl könnte den Ablauf stören (Entscheidung Harold). Die Titelzeile ist der Griff (Klasse `mll-drag-handle`), die Karte `mll-drag-card` wird per CSS `translate` verschoben. Ein Skript je Seite (Pointer-Ereignisse, Maus und Touch, `touch-action: none`); Eingabefeld und Knöpfe in der Titelzeile starten kein Ziehen. Beim erneuten Öffnen entsteht eine neue Karte, sie sitzt wieder mittig. Mit Playwright an einer Testseite geprüft (Ziehen, zweites Ziehen, Eingabefeld), nicht im echten Dialog.

| Datei | Version | Änderung |
|---|---|---|
| _web/web_macro_tree.py | 1.16 | DRAG_JS, Titelzeile als Griff |
| webmobaledlib.py | 6.02 | VERSION, History, REQUIRED_FILES |

## 6.01 (2026-12-03): Issue 112: Platine nanoatmega328full unter Linux

Log: `Processing nano_full (platform: atmelavr; board: nanoatmega328full ...)`, dann `UnknownBoard: Unknown board ID 'nanoatmega328full'`. Die Platinendefinition liegt in `Boards/nanoatmega328full.json`; PlatformIO sucht eigene Platinen standardmäßig im Projektordner `boards` (klein). Windows unterscheidet die Schreibweise nicht, Linux schon. Der Schnellweg (headless_hex_upload) setzte boards_dir schon, nur die erzeugte platformio.ini nicht.

| Datei | Version | Änderung |
|---|---|---|
| proggen/M08_ARDUINO.py | 1.46 | platformio.ini: `boards_dir = Boards` im Abschnitt [platformio] |
| platformio.ini | - | dieselbe Zeile (mitgelieferte Datei) |
| webmobaledlib.py | 6.01 | VERSION, History, REQUIRED_FILES |

## 6.00 (2026-12-02): Issue 111: DMX-Fehler unter Linux (Groß-/Kleinschreibung der Include-Datei)

Forum und Issue 111: Build auf Ubuntu 24.04 scheitert mit „DmxInterface.h: No such file“. `M06_Write_Header_SW.py` schrieb `#include "DmxInterface.h"`, die Datei in `libraries/MobaLedLib/src` heißt `DMXInterface.h` (ihre `.cpp` und die Klasse `DMXInterface` ebenso). Windows unterscheidet die Schreibweise nicht, Linux (ext4) und macOS mit Groß-/Kleinschreibung schon. Dieselbe Zeile steht im VBA-Original (Excel 3.6.0, `M06_Write_Header_SW.bas` Zeile 1281). Prüfung aller `#include "….h"` in den Python-Quellen gegen die Dateien der Bibliothek (ohne Unterschied Groß-/Kleinschreibung): sonst keine Abweichung. Nicht auf Linux übersetzt.

| Datei | Version | Änderung |
|---|---|---|
| `proggen/M06_Write_Header_SW.py` | 1.18 | `#include "DMXInterface.h"` |
| `webmobaledlib.py` | 6.00 | VERSION, Verlauf, REQUIRED_FILES |
