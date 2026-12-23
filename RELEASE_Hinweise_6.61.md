Datei-Version: 1.46 (2026-12-23) - RELEASE_Hinweise_6.61.md
Gilt für MobaLedLib Studio 6.61 (Test-Release für V4.0.1)

# MobaLedLib Studio 6.61 (Test-Release für V4.0.1)

Anhänge dieses Releases: `webmobaledlib.zip` (Programm, mit `zip_erstellen.bat` Version 1.12 gebaut, `ROOT_IN_ZIP=1`), `START_HIER.txt` (erste Schritte), `ANLEITUNG_Installation.pdf` (Anleitung, Version 6.61) und `BETATEST_Checkliste.pdf` (Checkliste für Betatester, Version 4.97).
Installation: siehe `START_HIER.txt` und den Schnellstart der Anleitung. Aktualisieren: Menü **Hilfe → Update MobaLedLib Studio …**, danach das Programm **neu starten** und die Seite mit Strg+F5 neu laden.

## Wichtig beim Aktualisieren

- **Update von 3.92 oder älter:** Das ZIP enthält ab diesem Release `START_HIER.txt` im obersten Ordner. Der Update-Code bis 3.92 weist so ein ZIP ab („Das ZIP enthält nicht den Ordner python …“). Wer 3.92 oder älter hat, aktualisiert zuerst auf 3.93 und dann auf 4.33, oder lädt das ZIP von Hand (siehe Anleitung, Kapitel 7).
- **Nach dem Update das Programm neu starten** und die Seite neu laden. Oben darf keine rote Meldung stehen.
- **Neues Programmsymbol (4.10):** Für die Verknüpfung auf dem Desktop den Installer noch einmal ausführen.

## Neu seit Version 3.93 (3.94 bis 6.61)

**Neu seit 6.60 (6.61), zweites Test-Release für V4.0.1:**
- **Mehr Platz auf dem Arduino Nano (6.61, Pull Request 297 von Jueff):** Das Programm der LichtMaschine braucht rund 1,9 kByte weniger Speicher, es passen größere Konfigurationen auf den Nano.
- **Farbtest am Nano (6.61, Pull Request 297):** „Alle LEDs aus“ schaltet auch beim Arduino Nano alle LEDs aus.
- **Firmware:** Beides wirkt erst, wenn das Programm einmal neu auf den Nano übertragen ist.
- **Offen:** Harold hat am 2026-12-23 Farbtest und DCC am Nano sowie ESP32 und Pico erfolgreich geprüft. Noch zu prüfen ist der Servo Test am Nano. Die offenen Punkte aus 6.60 gelten weiter, vor allem Raspberry Pi/Linux und der Sicherungsverteiler PRO (Checkliste: die letzten 30 Punkte, gekennzeichnet mit 6.55 bis 6.61).

**Neu seit 6.54 (6.55 bis 6.60), Test-Release für V4.0.1:**
- **Neue Geräteauswahl (6.59, Pull Request 292 von Jueff):** Die Liste zeigt zuerst die Geräte, die zum Blatt passen. Mit „Unbekannte Ports anzeigen“ erscheinen auch Geräte anderer Typen, sie lassen sich nach einer Rückfrage verwenden. Unter Windows startet der Nano bei der Suche nicht mehr neu, sein Bootloader wird erst bei OK geprüft.
- **Sicherungsverteiler PRO (6.60, Pull Request 293 von Jueff):** Neuer optionaler Reiter (Einstellungen → Spezial, Vorgabe aus). Namen, Grenzen und Farben einstellen und auf einen eigenen Arduino Nano mit Display übertragen.
- **WLAN und OTA (6.58):** Eine ausgeschaltete LichtMaschine wird nach etwa 15 Sekunden erkannt (Issue 245). Bricht das Hochladen über WLAN mittendrin ab, startet das Programm bis zu zwei neue Versuche.
- **Bedienung (6.57, Pull Requests 279 und 280 von Jueff, 289 und 291 von moosbewohner):** Fortschrittsleiste beim Hochladen. Serieller Monitor mit „Reset auslösen“ und „Automatisch scrollen“ (Issue 258). Timeline Editor mit richtigen Zeiten in der Simulation und lesbarem Dunkelmodus. Zugzielanzeiger mit der Werkzeugleiste des Programm Generators.
- **Korrekturen (6.56, Pull Requests 275 bis 278, 281, 284 und 287 von Jueff):** Das Fenster „Kompilieren und Hochladen“ erscheint auch nach dem Neuladen der Seite. Nach einem Blattwechsel verbindet sich das Programm mit dem richtigen Gerät. Zeiten im Simulator und P_Schedule berichtigt. Die WLAN-Suche geht auch, wenn der ESP32 schon verbunden ist. Ohne Änderung wird nicht noch einmal übertragen.
- **Funktionserklärung (6.55):** Auf kleinen Bildschirmen ist die Erklärung in der Parametereingabe wieder lesbar.
- **Firmware:** Einige Korrekturen wirken erst, wenn die Firmware einmal neu hochgeladen ist (WLAN-Suche, Aussetzer beim Hochladen über WLAN, P_Schedule).
- **Wiki:** Verbinden und Übertragen, Serial Monitor, ESP32 per WLAN und OTA, Die Werkzeug-Reiter und Programm Einstellungen ergänzt. Die Seite Seiten Update markiert alle Seiten, die seit Paket 6.35 geändert oder neu sind (13 von 42).
- **Offen:** ESP32 und Uno hat Harold am 2026-12-23 erfolgreich geprüft. Noch zu prüfen sind vor allem Nano, Pico, Raspberry Pi/Linux und der Sicherungsverteiler PRO (Checkliste: Punkte mit 6.55 bis 6.60).

**Neu seit 6.52 (6.53 bis 6.54):**
- **ESP32 über WLAN nach dem Hochladen (6.53, Pull Request 273 von Jueff):** Nach einem OTA-Upload antwortet der ESP32 bis zum Neustart nicht mehr mit der alten Firmware. Die Konfiguration wird danach zuverlässig übertragen, „MLLCFG not supported“ entfällt. Die neue Firmware muss dafür einmal hochgeladen sein. Harold hat den Firmware-Build und zwei OTA-Durchgänge an einem ESP32 erfolgreich geprüft.
- **ESP32 antwortet beim Hochladen nicht (6.54):** Meldet das Hochladen „Failed to connect to ESP32“, nennt die Meldung „Hochladen fehlgeschlagen“ jetzt weitere gefundene ESP32-Anschlüsse und erklärt die Taste BOOT. Der Ablauf des Hochladens ist unverändert. ESP32-Boards mit CH340 oder FTDI werden nicht genannt.
- **Version der Bibliothek:** Das Release heißt V4.0.0. Die Bibliothek MobaLedLib bleibt bei 3.6.0, deshalb steht im Programm und in der Startmeldung der LichtMaschine weiter 3.6.0.
- **Wiki:** Fehlersuche ergänzt (falscher Anschluss bei mehreren ESP32-Geräten). Die Seite Seiten Update markiert weiter alle Seiten, die seit Paket 6.35 geändert oder neu sind (12 von 42).
- **Offen:** Die neue Meldung ist nicht am PC mit Hardware geprüft (Checkliste Punkte 633 und 634).

**Neu seit 6.49 (6.50 bis 6.52):**
- **Bootloader des Nano beim Hochladen (6.52, Pull Request 263 von Jueff):** Beim Hochladen mit einem Nano (LichtMaschine Classic und Mini) prüft das Programm den Bootloader (57600 Baud alt, 115200 Baud neu) und stellt die passende Einstellung selbst ein. Damit entfällt „avrdude: not in sync“ nach dem Umstellen von Classic auf Mini. Ein Uno bleibt immer ein Uno. „Suchen“ und ein Wechsel des LichtMaschinen-Typs trennen eine offene Verbindung, bevor die Geräteauswahl aufgeht.
- **Erst-Firmware in der Geräteauswahl (6.52, Pull Request 265 von Jueff):** Die minimale WLAN-Firmware (Reiter OTA) meldet sich als LichtMaschine mit Plattform und Version; beim Markieren blinken die Status-LEDs der Hauptplatine.
- **Typ-Spalte der Geräteauswahl (6.52, Pull Request 266 von Jueff):** Lange Typnamen wie ESP32-S3 oder ZUGZIELANZEIGER überdecken die Portnummer nicht mehr.
- **OTA-Fehler in der Logdatei (6.51):** Scheitert ein OTA-Upload zum ESP32, stehen die Fehlerzeile von espota und „OTA-Upload fehlgeschlagen.“ jetzt in eigenen Zeilen in der Logdatei.
- **Zugzielanzeiger unter Linux (6.50, Pull Request 260 von moosbewohner):** Die Firmware des Zugzielanzeigers lässt sich auch unter Linux kompilieren.
- **Wiki:** Fehlersuche, Verbinden und Übertragen und Programm Einstellungen beschreiben die Bootloader-Prüfung beim Hochladen. Die Seite Seiten Update markiert weiter alle Seiten, die seit Paket 6.35 geändert oder neu sind (12 von 42).
- **Offen:** Bootloader-Prüfung (Nano, Mini, Uno), Erst-Firmware auf ESP32 und ESP32-S3, OTA-Log und Zugzielanzeiger unter Linux nicht an Hardware geprüft (Checkliste Punkte 625 bis 631).

**Neu seit 6.46 (6.47 bis 6.49):**
- **Zugzielanzeiger (6.47, Pull Request 247 von moosbewohner):** Neuer optionaler Reiter „Zugzielanzeiger“ rechts neben Serieller Monitor (Menü Werkzeuge → Zugzielanzeiger anzeigen oder Einstellungen → Spezial, Vorgabe aus). Zugziele für mehrere Bahnhöfe mit Gleiszuordnung und eigenen Verbindungsdaten; die Firmware für einen eigenen ESP32 mit Display wird mit PlatformIO gebaut und über USB oder WLAN (OTA) hochgeladen. Gespeichert wird beim Reiterwechsel, beim Beenden und mit Strg+S.
- **Gerätekennung vor dem ESP32-Upload (6.47, Pull Request 247):** Vor jedem Hochladen auf einen ESP32 (USB und WLAN) fragt das Programm die Gerätekennung ab. Meldet das Gerät einen anderen Typ, zum Beispiel einen Zugzielanzeiger, wird nichts übertragen. Ohne Kennung (alte Firmware, Erstinstallation) läuft der Upload wie bisher.
- **Testtasten ohne Simulator (6.47, Pull Request 246 von Jueff):** Die Testtasten prüfen nur noch, ob das Simulatorfenster offen ist. Keine Verzögerung je Taste, „Simulator bauen fehlgeschlagen“ steht nur einmal im Log.
- **Protokoll der Steuerleitungen (6.47, Pull Request 248 von Jueff):** Bei Pico und Nano erscheint kein ESP32-Hinweis mehr.
- **Bild für Sound-, Servo- und 2x3-Modul (6.47, Pull Request 250 von Jueff):** Die Geräteauswahl zeigt für diese Module ein eigenes Bild.
- **Neue Knopf-Symbole (6.48):** „Setup übertragen“ und „Setup simulieren“ im Programm Generator haben neue Symbole.
- **P_Schedule 0.34 und P_ScheduleDuo 0.27 (6.49, Issue 254):** Neue Versionen der Erweiterungen von Peter. P_ScheduleDuo bleibt im Simulator nutzbar.
- **Wiki:** Die Werkzeug-Reiter (neuer Abschnitt Zugzielanzeiger), Programm Einstellungen und Erweiterungen ergänzt. Die Seite Seiten Update markiert alle Seiten, die seit Paket 6.35 geändert oder neu sind (12 von 42).
- **Offen:** Zugzielanzeiger, Gerätekennung beim ESP32-Upload, Testtasten, Modulbilder und die neuen P_Schedule-Versionen nicht an Hardware geprüft (Checkliste Punkte 614 bis 624). Den Simulator-Bau mit P_Schedule und P_ScheduleDuo hat Claude unter Linux geprüft, Harold hat beide Erweiterungen auf seinem PC getestet.

**Neu seit 6.44 (6.45 bis 6.46):**
- **Gerätetyp vor dem Übertragen prüfen (6.45, Pull Request 224 von Jueff):** Vor dem Übertragen prüft das Programm, ob am eingetragenen USB-Anschluss ein Gerät hängt, das zum Typ im Blatt passt. Passt es nicht, erscheint „Gerätetyp passt nicht zum Blatt“ mit dem gefundenen Gerät, und es wird nichts übertragen. Fehlt das Gerät, öffnet „Suchen“ in der Meldung die Geräteauswahl. Ein ESP32 mit CH340 oder FTDI wird nicht gesperrt. Über WLAN wird nicht geprüft.
- **ESP32-S3 ohne Schnelles Update (6.45, Pull Requests 227 und 235):** Der ESP32-S3 startete nach der Startmeldung immer wieder neu, weil das Löschen der LED-Kette mit FastLED 3.10 Speicher überschrieb. Behoben; beim Start werden alle angeschlossenen LEDs ausgeschaltet, auch wenn weniger konfiguriert sind, die minimale Erst-Firmware ebenso.
- **FastLED mit Besitzer (6.45, Pull Request 233):** PlatformIO bricht beim ESP32 und ESP32-S3 nicht mehr mit „More than one package has been found“ ab. Der ESP32-S3 nutzt wieder FastLED 3.9.13.
- **Übersichtliches Fenster Kompilieren und Hochladen (6.45, Pull Request 228):** Fortschrittszeilen wie „Compiling …“ oder „Writing at …“ ersetzen die vorige Zeile dieser Art. Das Protokoll enthält weiter jede Zeile.
- **Richtiger Anschluss in der Meldung (6.45, Pull Request 229):** Nach dem Hochladen nennt „Mit der LichtMaschine verbunden (…)“ den Anschluss, an dem tatsächlich hochgeladen wurde.
- **Weniger Warnungen (6.45, Pull Requests 226 und 231, Issue 232):** Keine Warnungen mehr beim Start (opentelemetry), bei der Systemsprache unter Python 3.13 und beim Pico-Build (volatile).
- **Firmware-Build-Tests (6.45, Pull Request 236):** `test_firmware_build.py` baut alle Firmware-Varianten mit PlatformIO (rund 8 Minuten, ohne PlatformIO übersprungen). Harold hat alle 16 Varianten auf seinem PC gebaut.
- **Schnelles Update ohne Wiederholung (6.46, Issue 239):** Kann die Firmware im ESP32 das schnelle Update nicht, wird über WLAN nicht mehr dreimal versucht. Die Meldung „Die Firmware in der LichtMaschine unterstützt die schnelle Konfiguration nicht. Es wird das ganze Programm hochgeladen.“ erscheint, und das ganze Programm wird sofort hochgeladen.
- **OTA-Fortschritt am Display (6.46, Issue 238):** Bei einem ESP32 mit Display zeigt die Anzeige beim Hochladen über WLAN einen Balken mit Prozentwert, am Ende „Fertig, Neustart“ oder den Fehler. Die Firmware muss dafür einmal neu hochgeladen werden.
- **Warnung bei Python 3.10 (6.46, Issue 237):** Die Installer warnen, weil Python 3.10 keine Sicherheitsupdates mehr bekommt; die Installation läuft weiter. Eine spätere Version wird Python 3.11 oder neuer brauchen.
- **Wiki:** Verbinden und Übertragen, ESP32 per WLAN und OTA, Fehlersuche und Linux ergänzt. Die Seite Seiten Update markiert alle Seiten, die seit Paket 6.35 geändert oder neu sind (10 von 42).
- **Offen:** Gerätetyp-Prüfung, ESP32-S3, OTA-Balken am Display und Installer mit Python 3.10 nicht an Hardware geprüft (Checkliste Punkte 600 bis 613). Die Firmware-Builds hat Harold geprüft.

**Neu seit 6.42 (6.43 bis 6.44):**
- **WLAN-Verbindung zum ESP32 (6.44, Issue 225):** Beim Übertragen der Konfiguration über WLAN kamen nach einigen Blöcken keine Antworten mehr („Keine Antwort auf DATA …“), danach war keine stabile WLAN-Verbindung mehr möglich. Ursache war ein `flush()` in der Firmware, das beim WLAN den Empfangspuffer leerte (seit 6.36). Behoben. Die Firmware muss dafür **einmal neu hochgeladen** werden, am einfachsten per USB.
- **Minimale ESP32-Firmware (6.43):** Die minimale Firmware im Reiter OTA ließ sich seit 6.38 nicht mehr kompilieren („'MllReplyLine' was not declared in this scope“). Behoben.
- **Typwechsel beim Hochladen (6.43):** Wird beim Hochladen in der Geräteauswahl ein anderer Typ gewählt (zum Beispiel Blatt für Pico, angeschlossen ist ein ESP32), wird das Programm jetzt für den neuen Typ erzeugt. Vorher kam „Invalid pin specified“.
- **Beschädigtes ESP32-Paket von PlatformIO (6.43):** Meldet der Linker „undefined reference to esp_bt_controller_mem_release“, liegt der Fehler im Paket `framework-arduinoespressif32` auf dem PC. Die Fehlermeldung nennt jetzt den Ordner, den man löschen muss; PlatformIO lädt das Paket dann neu.
- **Wiki:** Fehlersuche ergänzt (beschädigtes ESP32-Paket, Abbruch über WLAN). Die Seite Seiten Update markiert alle Seiten, die seit Paket 6.35 geändert oder neu sind (9 von 42).
- **Offen:** Minimale Firmware, Typwechsel und Hinweis zum beschädigten Paket nicht an Hardware geprüft (Checkliste Punkte 596 bis 599). Die WLAN-Korrektur hat Harold am ESP32 geprüft.

**Neu seit 6.39 (6.40 bis 6.42):**
- **Multiplexer im Timeline Editor (6.42, Pull Request 216 von moosbewohner):** Der neue Knopf Multiplexer öffnet einen Editor, mit dem sich mehrere Timelines zu wechselnden LED-Abläufen zusammenstellen und simulieren lassen. Synchrone Gruppen wiederholen eine Musterliste auf weiteren LED-Blöcken, Kombinationen lassen mehrere Gruppen unabhängig mit gemeinsamem Freigabeeingang laufen. Mit „An Studio senden“ entsteht ein Multiplexer-Makro im Programmgenerator. Der Arbeitsstand wird automatisch in `Multiplexer.ini` im Datenordner gesichert, INI-Dateien lassen sich importieren und exportieren.
- **Multiplexer-Makro (6.42):** Das Makro der Makroauswahl hat wieder einen eigenen Parameterdialog und erzeugt lauffähigen Code. Der erzeugte Code nutzt jetzt `RandMux`; das ändert auch den Code vorhandener Multiplexer-Zeilen (zum Beispiel aus Excel-Importen).
- **Schon übertragen (6.41):** Beim schnellen Update (ESP32 und Pico) erscheint beim zweiten Setup übertragen ohne Änderung für 10 Sekunden die Meldung „Schon übertragen“, das Fenster Kompilieren und Hochladen bleibt so lange offen.
- **Keine LichtMaschine an diesem Anschluss (6.40):** Steckt am Anschluss ein anderes MobaLedLib-Gerät (zum Beispiel ein Pico mit der Servo-Firmware PicoServo-Tiny), sagt das die Meldung beim Verbinden deutlich und nennt den Weg zurück (Zum Arduino schicken, BOOTSEL-Taste).
- **Wiki:** Neue Seite „Multiplexer im Timeline-Editor“; Timeline Editor, Einführung, Fehlersuche und Verbinden und Übertragen ergänzt.
- **Offen:** Multiplexer-Makro nicht an Hardware geprüft (Nano, Pico, ESP32), ebenso die Meldungen von 6.40 und 6.41 (Checkliste Punkte 586 bis 595). Die Übersetzungen der neuen Texte sind Vorschläge.

**Neu seit 6.36 (6.37 bis 6.39):**
- **Übertragen aus dem Timeline Editor (6.37):** Im Goto Mode mit einem Startpunkt kam nach „Übertragen“ immer „Seite gewechselt während der Eingabe in einer Zelle“ und der Eintrag wurde nicht geschrieben. Behoben.
- **Geräteauswahl (6.38, Pull Requests 208, 209 und 212 von Jueff):** Mit „Unbekannte Ports anzeigen“ erscheinen auch Geräte anderer Typen; bei OK fragt das Programm, welche LichtMaschine es ist, und stellt das Blatt um. Nach „Board und USB Port erkennen“ verbindet das Programm still, eine LichtMaschine ohne Firmware bringt keinen Fehlerdialog mehr. Ein Nano bekommt keine Identifikationsbefehle mehr.
- **ESP32-S3 (6.38, Pull Requests 204, 206 und 210):** Die Statusanzeige zeigt „Pro-S3“, die Startmeldung nennt „ESP32S3“, ein Board mit CH343-Wandler gilt nicht mehr als Nano.
- **Weitere Korrekturen (6.38, Pull Requests 202, 203 und 205):** Der Simulator-Hinweis zu fehlenden Extensions erscheint nur bei „Setup simulieren“; beim Start zeigt die Statusanzeige den Typ des zuletzt benutzten Blattes; die Liste der USB Geräte zeigt Umlaute richtig.
- **Firmware (6.38, Pull Requests 207, 211 und 213):** Antwortzeilen der LichtMaschine in einem Stück (WLAN über USB, Konfiguration), LED-Kette beim Start mit FastLED 3.10 sicher gelöscht, Erweiterungen laufen im Thread der MobaLedLib.
- **Übersetzungen (6.39):** Mouseover-Texte erscheinen im ganzen Programm in der eingestellten Sprache (vorher blieben viele deutsch). Menü Werkzeuge, Wartung, Firmware installieren, Fenster Erweiterungen, Kontextmenü der Goto-Zeile und die Standardbeschreibung im Timeline Editor sind übersetzt; alle Sprachen sind vollständig. Die Übersetzungen ins Niederländische, Französische, Italienische, Spanische und Dänische sind Vorschläge und sollten von Muttersprachlern geprüft werden.
- **Wiki:** Die Seite Verbinden und Übertragen beschreibt die Geräteauswahl mit Geräten anderer Typen.
- **Offen:** Firmware-Änderungen von 6.38 sind nicht an Hardware geprüft (ESP32, ESP32-S3, Pico, Nano, OTA-Variante des ESP32), ebenso der neue Dialog der Geräteauswahl (Checkliste Punkte 571 bis 585).

**Neu seit 6.35 (6.36 bis 6.36):**
- **ESP32-S3, experimentell (6.36, Pull Request 197 von Jueff):** Mit der neuen Einstellung „ESP32-S3 Unterstützung (experimentell)“ (Programm Einstellungen, Spezialeinstellungen, Vorgabe aus) erkennt das Programm die LichtMaschine Pro mit ESP32-S3, baut und lädt sie mit PlatformIO hoch. Benutzt wird der Stecker mit dem USB-Seriell-Wandler, der native USB-Stecker des S3 ist gesperrt. Ohne Haken zeigt das Programm nichts vom S3. Firmware und Bibliothek wurden dafür auch für die anderen Boards angepasst.
- **Reiter Plattform Parameter (6.36, Pull Request 196):** Für Entwickler zeigt der Reiter die Tabelle der Plattformparameter mit einer Spalte je Plattform (nur Anzeige). Einschalten mit „Plattform Parameter anzeigen (Entwickler)“ in den Spezialeinstellungen; im Anfänger Modus gibt es ihn nicht.
- **Pin-Bereiche (6.36, Pull Request 195):** Pin-Listen in den Plattformparametern dürfen Bereiche wie `4-18` enthalten.
- **Hänger-Wächter (6.36, Pull Request 198):** Bleibt das Programm länger als 5 Sekunden stehen, steht in `webmobaledlib-crash.log`, woran es hing.
- **Pico ohne WinUSB-Treiber (6.36, Pull Request 199):** Das Hochladen brach mit „Der Pico meldet sich nicht im Bootmodus“ ab, weil eine Hilfsdatei nicht gefunden wurde. Behoben; fehlt ein Programmteil, nennt die Meldung jetzt das Modul.
- **Wiki:** Die Seiten Speichern und Laden sowie ESP32 per WLAN und OTA erklären, dass WLAN/OTA je Arbeitsbereich gilt (Passwörter für alle Bereiche gemeinsam); die Seite Programm Einstellungen beschreibt die neuen Spezialeinstellungen.
- **Offen:** ESP32-S3 nur an einem S3 Mini (Blinken der LED) geprüft, die Pins der Spalte ESP32S3 sind noch nicht mit dem Board-Layout abgeglichen. Nano, ESP32 und Pico mit der geänderten Firmware von Harold geprüft; Pico-Upload ohne WinUSB-Treiber noch nicht an Hardware (Checkliste Punkte 562 bis 570).

**Neu seit 6.30 (6.31 bis 6.35):**
- **Wiki zu 6.30 (6.31):** Die Seiten „Verbinden und Übertragen“ und „Fehlersuche“ beschreiben die Neuerungen von 6.30.
- **Start-LED-Nummer inaktiver Zeilen (6.32, Pull Request 177 von Jueff):** Wird eine Zeile auf inaktiv gesetzt, verschwindet auch ihre Start-LED-Nummer; dieselbe Nummer steht nicht mehr doppelt.
- **Geräteauswahl (6.32, Pull Request 178):** Ein nicht angestecktes Gerät erscheint nur noch als „offline“, wenn kein anderes wählbares Gerät angeschlossen ist.
- **Konfiguration übertragen (6.32, Pull Requests 179 und 183):** Bleibt die Antwort der LichtMaschine aus, wird die Übertragung bis zu zweimal wiederholt. Passt die Firmware und scheitert nur die Übertragung, wird nicht mehr das ganze Programm neu gebaut; eine Meldung nennt den Grund.
- **Verbinden robuster (6.32, Pull Requests 180, 181 und 182):** Das automatische Verbinden stört einen gleich nach dem Start begonnenen Upload nicht mehr; das Verbinden hängt nicht mehr dauerhaft, wenn der USB-Treiber nicht antwortet (ESP32-S3); nach dem Hochladen auf einen ESP32 kommt keine falsche Warnung „Verbunden ist ein Nano“ mehr.
- **Leertaste schaltet Zeilen wieder um (6.33, Issue 187):** Nach einer Fehlermeldung oder einem geöffneten Menü startet die Leertaste nicht mehr das Hochladen neu bzw. öffnet das Menü nicht wieder, sondern schaltet die Haken der markierten Zeilen um. Ein Haken in einer sonst leeren Zeile lässt sich wieder entfernen.
- **Plattformparameter (6.34, Pull Requests 189 und 186 von Jueff):** Die Pin-Listen brauchen keine Leerzeichen mehr am Anfang und Ende; die Sendeeinstellungen für Nano, ESP32 und Pico stehen jetzt in `csv/Platform_Parameters.csv`. Das Verhalten ändert sich nicht.
- **WLAN/OTA je Arbeitsbereich (6.35, Issue 191):** Die WLAN/OTA-Einstellung des ESP32 gilt je Arbeitsbereich; das Einschalten in einem Bereich ändert die anderen nicht mehr. Eine Änderung im WLAN/OTA-Dialog wird wie eine Tabellenänderung zwischengesichert.
- **Offen:** Hardwaretests mit ESP32-S3 und Pico (Übertragung, Verbinden), Testtasten und Servo Test mit Nano, ESP32 und Pico, WLAN/OTA mit echten Arbeitsbereichen am ESP32 (Checkliste Punkte 548 bis 561).

**Neu seit 6.29 (6.30 bis 6.30):**
- **Geräteauswahl nach Typwechsel (6.30, Pull Request 169 von Jueff):** Wer in den Hardware Optionen eine LichtMaschine mit anderem Haupttyp wählt (zum Beispiel Classic → Pro), bekommt die Geräteauswahl sofort, ohne Rückfrage.
- **Wieder verbunden nach Fehlschlag (6.30, Pull Request 170):** Scheitert das Kompilieren oder Hochladen, verbindet sich das Programm danach selbst wieder mit der LichtMaschine, mit der es vorher verbunden war.
- **Neue serielle Schicht (6.30, Pull Request 171, Issue 164):** Verbinden geht schneller, Trennen dauert nicht mehr fast zwei Sekunden. Gesendet wird passend zum tatsächlich verbundenen Gerät (Nano Zeichen für Zeichen, ESP32 und Pico ganze Zeilen); passt das Gerät nicht zum Typ im Blatt, erscheint ein gelber Hinweis. Der Anschluss steht im Blatt einheitlich als `*COM3` bzw. `*/dev/ttyUSB0`, alte Blätter bleiben lesbar.
- **Verständliche Fehlermeldungen (6.30, Pull Request 172):** „Kompilieren fehlgeschlagen“ nennt die Anzahl der Fehler und zeigt auf Wunsch alle Fehlerzeilen in einem rollbaren Fenster; „Hochladen fehlgeschlagen“ sagt, dass das Kompilieren geklappt hat, und nennt die Meldung des Hochladens. Die Hinweise „Prüfung fehlgeschlagen“ und „not in sync“ erscheinen wieder.
- **Tests (6.30, Issue 168):** Die automatischen Tests laufen auch unter Linux ohne Fehlschläge; neu ist `python/run_tests.py`.
- **Offen:** WLAN-Zweig beim Wiederverbinden, Nano-Reset beim Verbinden unter Linux und Raspberry Pi, macOS und iPad nicht geprüft (Checkliste Punkte 541 bis 547).

**Neu seit 6.28 (6.29 bis 6.29):**
- **Simulator auf dem iPad (6.29, Pull Request 162 von Jueff):** Die Simulatorkarte lässt sich auch auf dem iPad und iPhone mit dem Finger an der Titelzeile verschieben.
- **Schalter im Simulator (6.29, Pull Request 162):** Schalter wie `#define _PeterDebug` aus dem Blatt wirken jetzt auch im Simulator, wenn sie nur in den Extension-Dateien abgefragt werden.
- **Simulator nur bei „Setup simulieren“ (6.29, Pull Request 162):** Der Simulator wird nur noch mit „Setup simulieren“ neu gebaut; „Setup übertragen“ geht dadurch schneller und zeigt keine Simulator-Meldungen mehr.
- **Aufräumen (6.29, Pull Request 165 und Issue 163 von Jueff):** Sechs ungenutzte alte Python-Dateien sind entfernt. Die vom Programm erzeugten Zwischendateien im Ordner `Configuration` (`*.bin`, `*.o`, `*.elf`, `*.cpp.d`, `dyn/*`) sind nicht mehr im Programmpaket; das Programm legt sie bei Bedarf selbst an. Bei bestehenden Installationen bleiben die alten Dateien nach dem Update liegen, das ist harmlos.
- **Offen:** Fingerbedienung auf iPad und iPhone, Simulator mit `#define _PeterDebug` und frische Installation ohne die Zwischendateien noch nicht an echter Hardware geprüft (Checkliste Punkte 537 bis 540).

**Neu seit 6.27 (6.28 bis 6.28):**
- **Simulator mit Extensions (6.28, Pull Request 159 von Jueff):** Der Simulator zeigt auch die Extensions P_ScheduleMLX und P_ScheduleDuoMLX. Dazu baut er seine Bibliothek bei Bedarf mit g++; unter Windows lässt sich der Compiler im Hinweisfenster herunterladen oder über „Pfad angeben“ wählen. Ohne g++ läuft der Simulator wie bisher, aber ohne Extensions. Die LEDs erscheinen unter Windows und Linux in einer verschiebbaren Karte im Browser, auch auf anderen Rechnern im Netz. Alte Simulator-Zwischenstände werden beim Start aufgeräumt, die Testtasten schalten beim Loslassen auch im Simulator aus.
- **Ein Timeline-Reiter (6.28, Pull Request 158 von moosbewohner):** Der neue Timeline Editor steht direkt im Reiter „Timeline Editor“; der zusätzliche Reiter „Timeline Editor2“ und sein Schalter in den Spezialeinstellungen entfallen. Alte Direktlinks funktionieren weiter.
- **Start mit ausgeblendetem Blatt (6.28, Issue 156, Pull Request 157 von Jueff):** Der Start bricht nicht mehr mit Fehler 500 ab, wenn das zuletzt aktive Blatt versteckt ist.
- **Offen:** Simulator mit Extensions und Compiler-Download nicht an echtem Windows mit Smart App Control und nicht auf dem Raspberry Pi geprüft; für Linux liegt keine fertige Simulator-Bibliothek bei (Checkliste Punkte 532 bis 536).

**Neu seit 6.25 (6.26 bis 6.27):**
- **Start unter Windows ohne Konsolenfenster (6.26):** Nach dem Start über das Desktop-Symbol bleibt kein schwarzes Fenster mehr offen; das Programm läuft im Hintergrund und wird mit dem Knopf „Beenden“ beendet. Die Ausgaben stehen in `webmobaledlib-console.log` im Datenordner, Fehler beim Start (zum Beispiel Port belegt) zeigt ein Meldungsfenster. Die neue Einstellung „Konsolenfenster anzeigen (Windows)“ in den Spezialeinstellungen holt das Fenster für die Fehlersuche zurück.
- **Hochladen mit Umlaut im Windows-Benutzernamen (6.27, Issue 151, Pull Request 152 von Jueff):** Das Hochladen zum Nano brach mit „Das System kann den angegebenen Pfad nicht finden“ ab, wenn der Benutzername Umlaute enthält (zum Beispiel `C:\Users\Jürgen`). Die Pfade für `pio.cmd` stehen jetzt in der kurzen 8.3-Form; eine alte, fehlerhafte `pio.cmd` wird gelöscht.
- **Timeline-Editor (6.27, Pull Request 150 von moosbewohner):** Bei Start Grün oder Blau stimmen erste LED-Gruppe, Nummerierung, Trennlinien und Farbzuordnung mit den verbleibenden Kanälen überein. Einzelne RGB-LEDs lassen sich per Rechtsklick auf die LED-Nummer gemeinsam oder separat darstellen, ein Symbol zeigt die Abweichung. Bilder unter der Timeline lassen sich über ihr Kontextmenü um eine Spalte verschieben.
- **Offen:** Start ohne Konsolenfenster (6.26) nur unter Linux per Test geprüft, noch nicht unter echtem Windows (Start, Port belegt, Neustart nach Update, Intelligente App-Steuerung). Umlaut-Profil an Hardware nur mit Nano unter Windows 11 geprüft, nicht mit ESP32 oder Pico. Nach dem ersten Hochladen erscheinen Pfade über `~` in der kurzen 8.3-Form (Checkliste Punkte 526 bis 531).

**Neu seit 6.23 (6.24 bis 6.25):**
- **Arbeitsbereiche für mehrere Anlagenteile (6.24):** Menü Datei → Arbeitsbereich mit Wechseln, Neu, Duplizieren, Umbenennen, Löschen, Exportieren und Importieren (`.MLL_WAF`). Jeder Bereich hat eigene Tabellen, Bilder und Sicherungen im Datenordner unter `Arbeitsbereiche/<Name>`; die Programm Einstellungen gelten für alle gemeinsam. Der Name des aktiven Bereichs steht oben neben der Version und im Titel des Browser-Reiters.
- **Tabellen verstecken und einblenden (6.25, Fehlermeldung eines Anwenders):** Nach dem Verstecken des offenen Blatts erschienen Systemblätter wie Config oder Languages als Reiter. Jetzt wird immer eine eigene Tabelle aktiv, die letzte sichtbare lässt sich nicht verstecken, und der Dialog „Versteckte Tabellen“ bietet nur eigene Tabellen an.
- **Offen:** Arbeitsbereiche nicht unter Windows mit Umlauten und Leerzeichen im Namen, nicht als Dienst auf dem Raspberry Pi und nicht auf dem iPad geprüft (Checkliste Punkte 522 bis 525).

**Neu seit 6.21 (6.22 bis 6.23):**
- **Windows 11 mit Intelligenter App-Steuerung (6.23):** PlatformIO wird über `pio.cmd` und das signierte `python.exe` aufgerufen statt über das gesperrte `pio.exe`, damit Übersetzen und Hochladen nicht mehr mit `[WinError 4551]` abbrechen. Anleitung, `START_HIER` und Wiki erklären, wie man die ZIP-Datei vor dem Entpacken entsperrt (Eigenschaften, „Zulassen“).
- **Schneller Upload bei geänderten Zielvariablen (6.22, Issue 134, Pull Request 135 von Jueff):** Kommt zum Beispiel ein PushButton-Makro dazu, wird nur die Konfiguration übertragen, nicht die ganze Firmware.
- **Mainboard LEDs und Blinken bei der COM-Port-Auswahl ohne schnelles Update (6.22, Issue 136, Pull Request 137 von Jueff):** ESP32 und Pico steuern die LEDs der Hauptplatine wieder an.
- **Kein Reset beim automatischen Verbinden (6.22, Issue 129, Pull Requests 139 und 140 von Jueff):** Die LichtMaschine (ESP32) startet beim Programmstart nicht mehr neu; DTR und RTS richten sich nach dem Typ des Anschlusses und stehen im Protokoll. Der Start ändert die Anschlüsse in den Blättern nicht mehr; die Typprüfung läuft einmal je Blatt.
- **Beenden ohne Rückfrage (6.22, Pull Request 141 von Jueff):** Ohne Änderung seit dem Laden oder Speichern fragt „Beenden“ nicht mehr nach dem Speichern; gesichert wird trotzdem.
- **Offen:** Mit eingeschalteter Intelligenter App-Steuerung nicht geprüft (kein solcher Rechner); ob sie die Compiler von PlatformIO sperrt, ist unbekannt. Nicht an Hardware geprüft: Checkliste Punkte 510 bis 521.

**Neu seit 6.20 (6.21 bis 6.21):**
- **Timeline Editor erweitert (6.21, Pull Request 130 von moosbewohner):** Neue Timeline leer oder als Kopie, mehrere Timelines auf einmal löschen, beim Abrufen ersetzen oder neues Blatt anlegen, Import und Export (auch ZIP mit Auswahl und Altformat für Excel), gemeinsamer Farbwähler, Flash-Bedarf aufgeschlüsselt, Goto-Aktivierungen bequemer einstellen.
- **Roter Taster nach dem Einschalten (6.21, Pull Request 128 von Jueff):** Ein Signal mit gespeichertem Zustand reagiert nach dem Einschalten schon beim ersten Druck auf Rot (Firmware `LEDs_AutoProg.ino`).
- **Symbole nach Entf (6.21, Issue 131):** Nach Entf auf markierten Zeilen verschwinden auch die Symbole; Strg+Z bringt sie zurück.
- **DMX512 und ESP32 Erweiterung (6.21):** Symbol und Name bleiben nach „Tabelle neu berechnen“ und „Tabelle reparieren“.
- **Datenordner ohne Schreibrecht (6.21):** Nach einer Installation als Administrator stürzte der Start unter Windows 11 ab. Jetzt versucht das Programm die Rechte zu reparieren, sonst startet es mit einem Ersatzordner und erklärt die Abhilfe. Die Installation setzt die Rechte, wenn sie als Administrator lief.
- **Port belegt (6.21, Issue 126):** Belegt ein anderes Programm den Port 8080, nennt die Meldung dessen Namen.
- **Erweiterungen (6.21):** Eine normale Arduino-Bibliothek wird nicht als Erweiterung hinzugefügt; die Meldung verweist auf den Ordner `python/lib` und steht auch im Protokoll.
- **LichtMaschine Pro (6.21, Issue 129, Teil):** Beim Trennen werden DTR und RTS freigegeben, damit das Gerät nicht im Reset hängen bleibt.
- **Offen:** Issue 129 Punkt 1 (Reset beim Programmstart); Datenbytes des Regenbogen-Beispiels im Timeline Editor gegenüber Excel. Nicht an Hardware geprüft: Pull Request 128, Issue 129 (Checkliste Punkte 499 bis 509).

**Neu seit 6.13 (6.14 bis 6.20):**
- **Neue Knopfsymbole (6.14):** „Setup übertragen“ und „Setup simulieren“ im Programm Generator haben überarbeitete Symbole.
- **Timeline Editor2 arbeitet mit der Tabelle (6.15, Pull Request 117 von moosbewohner):** Der Reiter „Timeline Editor2“ (Einstellung „Timeline Editor2 anzeigen“) bearbeitet dieselben Blätter wie der Timeline Editor, mit Blattreitern unten und eigener Werkzeugleiste. Wertezellen haben ein Kontextmenü mit Farbauswahl, RGB/HSV schaltet sofort um, Bilder lassen sich unter den Spalten einfügen, ersetzen und löschen. „Gleich zur LichtMaschine schicken“ nach dem Export nutzt den normalen Weg „Setup übertragen“ (beim ESP32 mit Auswahl WLAN oder USB).
- **Schmale Spalte Icon (6.16):** Die Spalte zeigt als Überschrift ein Symbol statt des Wortes „Icon“ und ist nur so breit wie die Symbole.
- **Zeilen duplizieren im richtigen Blatt (6.18):** Die Kopie entsteht immer in der Tabelle, in der man gerade arbeitet, nicht mehr in der, in der zuerst dupliziert wurde.
- **Zeilen mit der Maus markieren (6.19, 6.20):** Wie in Excel: linke Maustaste auf der Zeilennummer der ersten Zeile drücken, bis zur letzten ziehen und loslassen; am Rand rollt die Tabelle mit. Funktioniert gleich nach dem Öffnen einer Tabelle, auch mit Python 3.10.
- **Intern (6.17):** Die History of Change in `webmobaledlib.py` ist wieder nach Version sortiert.
- **Wiki:** Seiten Einführung (Strg+C/Strg+V), Programmgenerator, Tabelle bedienen, Werkzeugleiste, Pattern Configurator, Programm Einstellungen und Update aktualisiert.
- **Offen:** Servo Test am Nano unter Ubuntu reagiert verzögert; PatternConfigurator-Einstellungen aus Excel werden nicht übernommen. Neu und nur am PC oder per Test geprüft, nicht an Hardware oder auf dem iPad (Checkliste Punkte 492 bis 498).

**Neu seit 6.05 (6.06 bis 6.13):**
- **Internal Server Error nach frischer Installation behoben (6.06):** Eine fehlerhafte Version eines Zusatzpakets (opentelemetry-api 1.46.0, erschienen am 4.12.2026) verhinderte den Start. Die Installationsskripte und das Update nehmen jetzt immer die getesteten Paketversionen (`install/constraints-web.txt`). Ein erneuter Start des Installationsskripts repariert eine betroffene Installation.
- **Ein Ansicht-Knopf im Programm Generator (6.07, 6.08):** Statt der drei Knöpfe Tabelle, Grafik und Beides gibt es einen Knopf, der bei jedem Klick weiterschaltet. Rechtsklick (iPad: lange drücken) öffnet ein Menü zur direkten Wahl; der Tooltip zeigt alle Ansichten und markiert die aktive.
- **Timeline Editor2 zum Testen (6.09, 6.10):** Neuer Reiter mit einer neuen Fassung des Timeline Editors, nur sichtbar mit der Einstellung „Timeline Editor2 anzeigen“ (Programm Einstellungen, Spezialeinstellungen). Der bisherige Timeline Editor bleibt unverändert.
- **Kopierte Zeilen vor aktueller Zeile einfügen (6.11):** Der Punkt im Kontextmenü (früher „Als Zeilen einfügen“) ist nur nach dem Kopieren ganzer Zeilen aktiv und fügt sie über der angeklickten Zeile ein. Behoben: Adresse und Typ (Spalten D und E) gingen beim Einfügen verloren, Testtasten folgender Zeilen verschwanden.
- **Rückgängig für Zeilenbefehle (6.12):** Zeile einfügen, Zeilen löschen, verschieben, duplizieren, Tabelle löschen und Kopierte Zeilen einfügen lassen sich mit Strg+Z rückgängig machen und mit Strg+Y wiederholen, auch Löschen und Verschieben in der Grafik. Der Verlauf davor bleibt erhalten.
- **Start LedNr und Testtasten (6.13):** Nach „Zeilen löschen“ und „Zeilen duplizieren“ werden die Start-LED-Nummern sofort neu berechnet, Kopien bekommen ihre Testtasten.
- **Wiki:** Seiten Werkzeugleiste, Grafische Ansicht, Programmgenerator, Tabelle bedienen, Häufige Fragen, Timeline Editor, Programm Einstellungen, Fehlersuche, Installation und Linux (Fedora) aktualisiert.
- **Offen:** Servo Test am Nano unter Ubuntu reagiert verzögert; PatternConfigurator-Einstellungen aus Excel werden nicht übernommen. Neu und nur am PC oder per Test geprüft, nicht an Hardware oder auf dem iPad (Checkliste Punkte 486 bis 491).

**Neu seit 6.00 (6.01 bis 6.05):**
- **Nano Full Memory unter Linux (6.01, Issue 112):** PlatformIO meldete „UnknownBoard: Unknown board ID nanoatmega328full“, weil es die eigene Platine im Ordner `boards` (klein) sucht, der Ordner aber `Boards` heißt. Die `platformio.ini` nennt jetzt `boards_dir = Boards`.
- **Makroauswahl verschiebbar (6.02):** Das Fenster lässt sich an der Titelzeile verschieben (Maus und Touch), um die Tabelle dahinter zu sehen. Die Seite dahinter bleibt gesperrt.
- **Meldungen beim Start (6.03):** „Gesicherter Stand gefunden“ (nach Absturz, Stromausfall oder geschlossenem Fenster) und „Sicherungskopie gefunden“ (nach „Beenden ohne Speichern“) sind neu und verständlicher formuliert. Die Frage nach „Beenden ohne Speichern“ lässt sich unter Einstellungen, Allgemein abschalten (neuer Haken). Die Meldung nach einem Absturz kommt immer.
- **Farbbalken bei Set_CandleTab (6.04, 6.05):** „Min HSV Farbe“ und „Max HSV Farbe“ sind Farbbalken wie bei „Heartbeat LED, einstellbare Farbe“. Neben jedem Farbbalken zeigt die Glühbirne „An LED zeigen“ den Farbton an LED 0 (nur die Farbe, ohne Flackern).
- **Übersetzungen:** Die neuen Texte (Startseite, Importieren v. altem Prog., Startmeldungen, An LED zeigen) gibt es jetzt in allen sieben Sprachen (Englisch, Niederländisch, Französisch, Italienisch, Spanisch, Dänisch; Vorschläge, noch nicht von Muttersprachlern geprüft).
- **Wiki:** Seiten Häufige Fragen (Rückgängig), Tabelle bedienen (Makroauswahl verschieben, Farbton einstellen), Speichern und Laden, Programm Einstellungen, Fehlersuche und Arduino (UnknownBoard) aktualisiert.
- **Offen:** Servo Test am Nano unter Ubuntu reagiert verzögert; Servo Test auf sehr langsamen PCs ruckelt; PatternConfigurator-Einstellungen aus Excel werden nicht übernommen. Neu und nur am PC oder per Test geprüft, nicht an Hardware (Checkliste Punkte 482 bis 485).

**Neu seit 5.91 (5.92 bis 6.00):**
- **Importieren v. altem Prog. (5.95 bis 5.98, Issue 107 von Jueff):** Der Menüpunkt (Datei) übernimmt jetzt die Daten aus der Prog_Generator-Datei (.xlsm) des Excel-Programms: Hinweisfenster, Dateiauswahl, kompletter Inhalt aller Daten-Tabellenblätter (DCC, Selectrix, CAN, LNet und deren Kopien), ohne Config, Sprachen und Beispiele. Während des Imports zeigt das Fenster die Seite an, die gerade übernommen wird. Neue Seiten lesen die Vorlage aus dem Zwischenspeicher, dadurch ist der Import deutlich schneller.
- **Endlosschleife behoben (5.96, Fehlermeldung):** Bei Dateien mit sehr vielen Seiten blieb der Import hängen (Verbindung abgebrochen). Ursache war eine Endlosschleife beim Anlegen einer Seite (M18_Save_Load). Betrifft auch das Lesen einer PGF-Datei mit neuen Seiten.
- **Startseite „Von Excel umsteigen“ (5.99, Issue 107):** Die Startseite fragt, ob man von der Excel-Version kommt. Dann werden die Daten aus der Excel-Datei übernommen, der Anfänger-Modus ausgeschaltet und die Startseite nicht mehr angezeigt.
- **Startseite (5.93, Issue 108 von Jueff):** Die Kacheln sind nach Priorität sortiert (Pro, Classic, Pico Zero, MoLLi, Mini, Uno). „Automatisch erkennen“ meldet bei mehreren angeschlossenen LichtMaschinen die gefundenen Geräte statt „keine gefunden“.
- **DMX-Fehler unter Linux (6.00, Issue 111):** Der erzeugte Header schrieb `#include "DmxInterface.h"`, die Bibliotheksdatei heißt aber `DMXInterface.h`. Behoben.
- **Rote DCC-Testtaste (5.92, zurückgenommen in 5.94):** Der Taster reagiert nach dem Einschalten oder Hochladen erst beim zweiten Druck. Ursache ist die Firmware (mit ENABLE_STORE_STATUS, auch im Excel-Programm 3.6.0), die Korrektur kommt von Jürgen Winkler. Das Vorab-Loslassen aus 5.92 ist wieder entfernt, die Testtasten verhalten sich wie in der Excel-Version.
- **Wiki:** Seiten FAQ, Programm speichern und Startseite aktualisiert.
- **Offen:** Servo Test am Nano unter Ubuntu reagiert verzögert (Ursache noch nicht gefunden); Servo Test auf sehr langsamen PCs (um 0,9 GHz) ruckelt; Übernahme der PatternConfigurator-Einstellungen aus Excel noch nicht umgesetzt. Import, Startseite und DMX nur mit Tests am PC geprüft (Checkliste Punkte 479 bis 481).

**Neu seit 5.84 (5.85 bis 5.91):**
- **Lesbarkeit nach WCAG 2.1 (5.85, Forum-Fehlermeldung):** Das helle Standardblau (#5898D4, Kontrast 3,1:1 auf Weiß) ist durch ein dunkleres Blau (#0B57A4, 7,2:1) ersetzt. Im Dialog „Belebtes Haus“ ist der gewählte Raum dunkelblau mit weißer Schrift gefüllt, die anderen haben dunkelgrauen Rand und Text.
- **Haus-Dialog (5.86):** Der Hilfetext zu „Ersetzen“ nennt den RGB-Farbkanal statt LM-Ausgang (alle Sprachen).
- **Servo Test wie im Excel-Programm 3.6.0 (5.87, Pull Request 104 von Jürgen):** Der Servo pendelt beim Einstellen der Geschwindigkeit von selbst; kürzere Nachrichten; Nano zweimal, ESP32 und Pico einmal; Hilfetexte der Pfeiltasten; die Sendewarteschlange wächst nicht mehr unbegrenzt. DCC-Testtasten senden den Befehl nicht mehr doppelt.
- **ESP32 per USB (5.88, Pull Request 106 von Jürgen):** Die Meldung „esptool.py fehlt im PlatformIO-ESP32-Paket.“ kommt nicht mehr, wenn PlatformIO unter Windows `C:\.platformio` benutzt.
- **Neue Bilder (5.89, Pull Request 105 von Jürgen):** LichtMaschine Mini und Pico Zero.
- **Set_LEDNr (5.90, Fehlermeldung):** Die Zahl des Makros „Set_LEDNr“ wurde mit der Klammer gelesen („15)“), dadurch stimmte die LED-Anzahl nicht. Behoben.
- **Update Testversion (5.91, Fehlermeldung):** Der Dialog erkannte die neue Version falsch als „5.74“ und warnte vor einer älteren Version (die Versionszeile im Programm wurde falsch gelesen). Behoben.
- **Wiki:** Seiten Servo Einstellungen, Tabelle bedienen, Verbinden und Übertragen und Werkzeugleiste (Reiter Firmware Installation) aktualisiert.
- **Offen:** Servo Test am Nano unter Ubuntu reagiert verzögert (Ursache noch nicht gefunden). Nur mit Tests ohne Oberfläche und von Hand am PC geprüft, nicht an Hardware (Checkliste Punkte 470 bis 476).

**Neu seit 5.71 (5.72 bis 5.84):**
- **MLL_PGF speichern (5.72, 5.73, Wünsche von Testern):** Versteckte Seiten werden im Dialog „Seiten wählen“ nicht mehr angeboten; zwei Knöpfe „Alle auswählen“ und „Keine auswählen“ setzen die Häkchen, danach lässt sich noch einzeln ändern.
- **Schreibweise „LichtMaschine“ (5.74, Anmerkung im Forum):** In allen sichtbaren Texten, Meldungen, Geräte-Namen, Sprachen, Anleitung, Checkliste, Wiki und Änderungslisten heißt es jetzt „LichtMaschine“.
- **Makros ohne Parameter (5.75, Issue 97, Prio 1):** Der Dialog „Erweiterung DMX512“ zeigte unter „LM-Ausgang“ ein leeres Eingabefeld und meldete beim Bestätigen einen Fehler. Das ist behoben, auch für alle anderen Makros ohne Parameter.
- **Pico unter Windows ohne WinUSB-Treiber (5.76, Pull Request 99 von Jürgen):** Fehlt der Treiber, lädt das Programm per UF2 hoch (der Pico wird in den Bootmodus versetzt, PlatformIO kopiert auf das Laufwerk RPI-RP2).
- **KI-Anweisung (5.77, Pull Request 100 von Jürgen):** In deutschen Texten gelten echte Umlaute und ß (nur Dokument, kein Programmcode).
- **RGB_Heartbeat_Color zeigte die falsche Farbe (5.78 bis 5.80, Issue 94, Pull Request 101 von Jürgen):** Grün und Blau waren vertauscht, weil Anfangs- und Endwert des Farbton-Musters gleich waren und die Bibliothek den Endwert ersetzt. Behoben in der Bibliothek; **die LichtMaschine muss neu programmiert werden.** Der Farbregler zeigt die eingestellte Farbe mit einem weißen Ring, auch beim Ziehen.
- **Servo Test (5.79):** Die Hilfetexte erscheinen erst nach kurzer Zeit und verdecken die Knöpfe daneben nicht mehr. Das Log-Fenster meldet nach dem Neuladen der Seite keinen internen Fehler mehr.
- **Log-Fenster (5.81, Pull Request 102 von Jürgen):** Nach dem Ende des Vorgangs ist „Schließen“ sofort aktiv und „Vorgang abbrechen“ gesperrt.
- **Taste F5 (5.82, Pull Request 103 von Jürgen):** F5 überträgt das Setup (Reiter Programm Generator, nicht in Eingabefeldern und Dialogen); die Seite wird dadurch nicht mehr neu geladen.
- **Pico Firmware auswählen (5.83, Pull Request 95 von Jürgen):** Doppelklick auf einen Eintrag installiert; der Knopf heißt „Pico Firmware installieren“; die Knöpfe im Reiter sind gleich breit.
- **Doppelklick auf das Makro-Symbol (5.84, Pull Request 96 von Jürgen):** Öffnet gleich den Dialog des vorhandenen Makros, ohne Makroauswahl; der Einfachklick öffnet die Makroauswahl nach 0,2 Sekunden.
- **Offen:** Servo Test auf dem Nano (Ubuntu): Verzögerung der Tasten und eine Rückfrage „Servo zurücksetzen“ ohne Reaktion (Fehlermeldung eines Testers); die Ursache ist noch nicht gefunden.
- **Zu prüfen:** Ohne Browser und ohne Hardware geprüft; getestet von Harold: die Pull Requests 95 bis 103. Bitte vor allem Heartbeat-Farben nach dem Neuprogrammieren, Pico-Upload unter Windows, Servo Test und den Update-Neustart testen (Checkliste Punkte 463 bis 469).

**Neu seit 5.65 (5.66 bis 5.71):**
- **Servo Einstellungen, LM-Ausgang, Geräteauswahl beim Verbinden (5.66, Pull Request 89 von Jürgen):** Der LM-Ausgang ist eine Auswahlliste, die LED Nummer ist auf die letzte LED des Ausgangs begrenzt, der Servo folgt dem Regler flüssig, die Tasten < und > lassen sich gedrückt halten, Pfeil hoch/runter im Feld Anschluss wechselt die LED Nummer, das Programmieren der Servos reagiert sofort. Ist die Lichtmaschine nicht angesteckt, öffnet Verbinden gleich die Geräteauswahl; bei belegtem Anschluss fragt das Programm nur mit Ja oder Nein.
- **Doppelklick in der Makroauswahl (5.67, Pull Request 90 von Jürgen):** Ein Doppelklick übernimmt das Makro wie OK.
- **Beenden mit Meldung an die anderen Browser (5.68, Pull Request 91 von Jürgen):** Andere offene Browserfenster zeigen beim Beenden die Meldung „Programm beendet“ mit dem Knopf Neu verbinden.
- **Update: Neustart abgesichert (5.69, Fehler eines Testers unter Ubuntu mit Firefox):** Das Fenster „wird neu gestartet“ blieb offen. Die Seite fragt jetzt mit Zeitlimit nach; klappt der Neustart nicht in 90 Sekunden, erscheint der Hinweis, das Programm von Hand neu zu starten. Jeder Schritt steht im Protokoll. Die eigentliche Ursache ist noch nicht belegt.
- **iPad: Einstellungen erreichbar (5.69, Fehler eines Testers):** Dialoge richten sich nach der sichtbaren Höhe (dvh); im Dialog Optionen bleibt die Knopfreihe unten sichtbar.
- **MLL_PGF speichern (5.69 bis 5.71, Wunsch von Testern):** Dialog „Seiten wählen“ mit „Daten aus allen Seiten übernehmen“; der Dateiname beginnt mit dem Datum JJJJ-MM-TT und enthält bei einer einzelnen Seite deren Namen (Leerzeichen als Unterstrich). In 5.70 und 5.71 wurden zwei Fehler dazu behoben (Dialog erschien nicht, Absturz bei mehreren Seiten).
- **Wiki:** Seiten Verbinden und Übertragen, Serial Monitor, Werkzeug-Reiter (Liste der USB Geräte), Speichern und Laden, Aktualisieren, Fehlersuche, Tabelle bedienen und Servo Einstellungen sind angepasst.
- **Zu prüfen:** Ohne Browser und ohne Hardware geprüft; getestet von Harold: PGF speichern. Bitte vor allem Update-Neustart (Ubuntu/Firefox), iPad und die Dialoge aus 5.65 testen (Checkliste Punkte 434 bis 462).

**Neu seit 5.60 (5.61 bis 5.65):**
- **Hardware Optionen: Lichtmaschine wählen (Pull Request 88 von Jürgen, dort 5.61 bis 5.70):** Im Reiter Lichtmaschine wird die Lichtmaschine wieder ausgewählt (Classic, Mini, Pro, Pico Zero, MoLLi, Uno), gruppiert nach Plattform. Bild und Protokolle folgen der Wahl (Mini ohne Protokoll, ohne DCC Arduino), ohne gespeicherte Wahl gilt die Vorgabe der Plattform. Ein Wechsel auf einen anderen Typ setzt den COM Port zurück und fragt nach der Suche; die Geräteauswahl zeigt nur passende Geräte, beim Pico sind andere MobaLedLib Geräte nach Rückfrage wählbar. Der Knopf heißt „Suchen“.
- **Erkennung über detectionRules und USB-Liste (Jürgen, 5.65):** Die USB-Kennungen der Plattformen stehen in `csv/Lichtmaschinen_prop.json` (detectionRules, je Lichtmaschine eigene Regel-Sets, zum Beispiel für den Uno). Neu im Menü Werkzeuge: **Liste der USB Geräte** (Kennung, Bezeichnung, passende Lichtmaschine, als Text kopierbar).
- **Log-Fenster mit Farben und Cursor (5.62, Pull Request 85 von Jürgen):** Beim Kompilieren und Hochladen erscheinen die Meldungen von PlatformIO mit Farben; Fortschrittsanzeigen werden an derselben Stelle aktualisiert.
- **Mainboard LEDs, Blattwechsel, Protokollfenster (5.63, Pull Request 86 von Jürgen):** Die Mainboard LEDs kommen bei Pro (ESP32) und Pico Zero aus der Konfigurationsdatei, SPI wird nicht mehr unterstützt. Beim Blattwechsel wird die Verbindung getrennt, wenn das Blatt zu einer anderen Lichtmaschine gehört. Bei Setup übertragen ist die Meldung am Anfang des Protokollfensters übersetzt.
- **Makrotext von Erweiterungen (5.64, Pull Request 87 von Jürgen):** Makros von Erweiterungen (zum Beispiel `EX.IRReceiverNEC(23, 0, 2)`) werden beim direkten Bearbeiten nicht mehr als ungültig abgewiesen; im Fehlerdialog löst Return „Änderung prüfen“ aus.
- **Verbinden mit besserer Fehlermeldung (5.61, Meldung eines Testers mit Uno):** Die Meldung unterscheidet, ob das Gerät nicht antwortet, unlesbare Zeichen sendet oder anders antwortet, und nennt den Knopf „Zum Arduino schicken“. Ein Uno ist von einem Nano mit neuem Bootloader nicht zu unterscheiden; bei einem Uno muss in den Optionen das Board Uno eingestellt sein, bevor das Programm geladen wird.
- **Zu prüfen:** Ohne Browser und ohne Hardware geprüft (Syntax und Tests ohne Oberfläche). Die neuen Dialoge (Hardware Optionen, Geräteauswahl, Liste der USB Geräte, Log-Fenster) bitte am besten mit echten Geräten testen; die Punkte 434 bis 451 der Checkliste beschreiben, was zu prüfen ist.

**Neu seit 5.54 (5.55 bis 5.60):**
- **LM-Ausgang (5.55 bis 5.58, Wunsch von Harold):** Der „LED Kanal“ heißt jetzt **LM-Ausgang** (Lichtmaschine Ausgang; ein Tooltip erklärt ihn). Die LED-Kette bleibt unverändert. Die Tabellenspalte heißt **LM-Ausgang**, ebenso das Feld im Servo-, DM-Servo- und Soundtest, im Raum-Dialog (dort auch „Anzahl RGB-LEDs“ statt „RGB-LED Kanäle“ und „Anzahl Räume“ statt „Anzahl“), im Parameterformular, im Servo- und im LED-Farb-Animations-Dialog (vorher „Anschluss-Kanal“). Die Einstellung heißt „Spalte LM-Ausgang in der Tabelle änderbar“. Die farbigen Knöpfe heißen **LED RGB-Anschluss Auswahl** (vorher „LED Kanal Auswahl“; sie wählen R, G oder B eines WS2811-Moduls und haben mit dem LM-Ausgang nichts zu tun). Die Felder haben Tooltips („Nummer des Lichtmaschinen Ausgangs“); die Wiki-Seite Begriffe erklärt **LM-Ausgang** und **LED RGB-Anschluss**.
- **Neues Makro (5.55):** Der LM-Ausgang ist mit dem der nächsten Zeile darüber voreingestellt (Makros mit eigenem Vorgabewert, zum Beispiel Taster, behalten ihn).
- **Serieller Monitor und Verbindung (5.59, Pull Request 82 von Jürgen):** Ein Verbindungsknopf; **Verbinden** testet zuerst kurz auf den EFFECT Mode, sonst liest der Monitor nur mit (DIRECT Mode). Verbindungsverlust (zum Beispiel USB abgezogen) wird erkannt („Verbindung verloren - Pro/COMx“), danach verbindet das Programm automatisch neu. Beim Verlassen des Monitors stellt das Programm die Verbindung wieder auf das Blatt um. **Setup übertragen** mit schnellem Upload nutzt die offene Verbindung.
- **Plattformen und Protokolle (5.59, Jürgen):** `csv/Lichtmaschinen_prop.json` mit devices, platforms und protocols; Firmware-Auswahl nach Plattform; die Bestätigung der LNet-Lizenz gilt nur für das eigene Blatt.
- **Weitere Korrekturen (5.59, Jürgen):** ESP32 schreibt die Mainboard_LED-Defines nicht in die Kopfdatei; Doppelklick auf Name und Beleuchtung öffnet die Makroauswahl auch bei altem gespeicherten Schalter; die Ein/Aus-Tasten gleicher Adresse sind nach Setup übertragen alle eingeschaltet; die Kopfdatei enthält beim schnellen Update die Eingangskanal-Defines in den MLLDYN-Marken.
- **ESP32: Mainboard_LED (5.60, Pull Request 83 von Jürgen):** Das Makro schaltet die drei Status-LEDs der Hauptplatine (vorher passierte nichts). Die Firmware ist nicht kompiliert und nicht am Board geprüft.
- **Zu prüfen:** Alles ist ohne Browser und ohne Hardware geprüft (Syntax und Tests ohne Oberfläche). Jürgens Tests für den Seriellen Monitor liefen hier nicht (das Modul serial fehlt). Die Checkliste für Betatester hat dazu die Punkte 417 bis 433.

**Neu seit 5.41 (5.42 bis 5.54):**
- **Menü Werkzeuge (5.49, Wunsch von Jürgen, Issue 75):** Zwischen Einstellungen und Hilfe steht das Menü **Werkzeuge** mit Datenübertragung, Firmware installieren …, ESP32-Firmware über WLAN hochladen … und Wartung … (Entwicklungsumgebung, PlatformIO, Bibliotheken). Diese Funktionen stehen nicht mehr in Einstellungen und Hardware Optionen. Im Anfänger Modus ist das Menü ausgeblendet.
- **LED Kanal (5.51, 5.52):** In den Dialogen der Makros mit LEDs steht der **LED Kanal oben**. Im Raum-Dialog steht der Haken **Individuelle Zeiten** über den Reglern. Neue Einstellung **Spalte LED/Sound Kanal in der Tabelle änderbar** (Programm Generator, Vorgabe aus): Die Spalte lässt sich dann in der Tabelle ändern und nach unten ausfüllen, die Start LedNr werden neu berechnet. Der Anwender ist selbst für richtige Werte verantwortlich.
- **Servo-Hilfetext (5.51):** Deutsch „Programm Servo Einstellungen“ statt „Servo_Pos Programm“ (Excel-Mappe und csv).
- **Zeilen 1 und 2 geschützt (5.50, Issue 77):** „Zeile einfügen“, „Zeilen löschen“ und „Zeilen verschieben“ verändern sie nicht mehr.
- **Verbindung (5.46 bis 5.48, Pull Request 76 von Jürgen):** Neben dem Knopf steht Typ und Anschluss („Verbunden mit Pro/COM3 - EFFECT Mode“), mit Verbindung heißt der Knopf „Trennen“. Eine negative Zahl im Anschluss der Tabelle (zum Beispiel -7, von Excel gesetzt) ist ein Hinweis auf COM7; „-7“ wird nicht mehr als Anschluss COM-7 benutzt. Pro Gerät gibt es nur eine Verbindung. Strg+C beendet das Programm ohne Fehlermeldung. Setup übertragen ohne eingetragenen Anschluss brach mit „vb2py.logger has no attribute warning“ ab (behoben).
- **Datenübertragung (5.53, Pull Request 78 von moosbewohner):** Quelladresse ohne `http://` mit Portfeld (Vorgabe 45875); der Verbindungscode braucht nur noch sechs Zeichen.
- **Selectrix, Anschluss-Hinweis, Firmware (5.54, Pull Request 80 von Jürgen):** Selectrix: Channel 1 bis 99, Bitposition 1 bis 8 (Eingabe und Header); DCC, LNet und CAN: Adresse 0 nicht erlaubt. Der Anschluss-Hinweis (-3) wird auch bei Setup übertragen und Hochladen ausgewertet. Geräteauswahl: kein `COM?` mehr, OK ohne Auswahl ändert nichts, Abbrechen schließt das Übertragungsfenster; Firmware installieren (Pico) mit eigener Auswahl, lokale ZIP-Datei für die Firmware. Das Fenster Kompilieren und Hochladen ist verschiebbar. PGF-Import in ein verstecktes Blatt blendet es ein.
- **Weiteres (5.42 bis 5.45):** Startseite: Pico Zero bietet nur DCC an; Mini und MoLLi zeigen ihr eigenes Bild. Geräteauswahl: Seriennummer bei Pico-Geräten (5.44, Jürgen). Die Einstellung „Startseite beim Programmstart anzeigen“ steht unter Allgemein.
- **Zu prüfen:** Alle Punkte sind ohne Browser und ohne Hardware geprüft (Syntax und Tests ohne Oberfläche). Die Checkliste für Betatester hat dazu die Punkte 410 bis 416.
- **Nicht enthalten:** Pull Request 79 (gemeinsamer Uploadweg M08, moosbewohner): noch nicht übernommen, der Entwickler bat um Neuaufbau auf diesen Stand.

**Neu seit 5.39 (5.40, 5.41): Übernahme des offiziellen Release MobaLedLib 3.6.0**
- Das Programm meldet sich als „Ver. 3.6.0“ (ohne Zusatz wie L3). Die Bibliothek hat die Version 3.6.0 (`library.properties`), die `platformio.ini` nennt `MobaLedLib@3.6.0`; die Tabelle Libraries der mitgelieferten Excel-Mappe `csv/Prog_Generator_MobaLedLib.xlsm` (Stand 3.6.0) verlangt diese Version.
- Der Vergleich mit dem Paket `Ver_3.6.0` ergab sonst keine Änderungen: Makrotabelle, Parameter und Plattformen sind gleich, die Dateien in `LEDs_AutoProg` sind im Release älter als unsere (die Erweiterungen für OTA, WLAN-Anzeige und Identify bleiben). Neu ist das Beispiel `AddressLearn.MLL_pgf` (braucht die Erweiterung AddressLearnMLX).
- Die `README.md` der Bibliothek (`libraries/MobaLedLib`) ist die Fassung von 3.6.0 (5.41). Der Entwickler hat die Bibliothek mit GitHub verglichen: `PicoFastLED.h` bleibt bei unserer neueren Fassung, alle anderen Dateien sind gleich.
- **Zu prüfen:** Timeout (Mindestwert 0 oder 1) im Pattern Configurator und vier abweichende Beispielbilder in `Pattern_Config_Examples`. Nur gebaut und kompiliert, nicht an Hardware geprüft.

**Neu seit 5.25 (5.26 bis 5.39):**
- **Startseite überarbeitet (5.34 bis 5.36):** Zuerst wählt man die **Lichtmaschine**, dann zeigt das Programm nur die Zentralen, die sie unterstützt. Fünf Kacheln: Classic (Nano, alle Zentralen), Mini (Nano, nur DCC), Pro (ESP32, alle), Pico Zero (Pico, alle) und MoLLi (Pico, nur DCC). Alle Kacheln sind gleich groß, die Seite spricht mit Du. Die Lichtmaschinen stehen in `csv/Lichtmaschinen_prop.json`; ein neues Produkt wird nur dort ergänzt. Die Startprogramme `*.MLL_pgf` im Ordner `Startprogramme` liefert Harold noch.
- **Logic (5.26 bis 5.29):** Neues Eingabefenster für die logische Verknüpfung (UND, ODER, nicht) mit Vorschau in Klartext und Prüfung. Eingänge in Gruppen: Eingang dieser Zeile, Variablen der Tabelle, Schalter A bis D (1 bis 250), eigener Name. Das Fenster öffnet auch, wenn in der Tabelle Makros mit Parametern wie On_Min stehen.
- **Hardware Optionen und Geräteauswahl (5.30, Jürgen, Pull Request 72):** Der Reiter Lichtmaschine zeigt Hardware, Port und Bild. „Erkennen“ öffnet die Geräteauswahl mit Typ, Port, Version und USB Kennung, auch für andere MobaLedLib-Geräte; belegte Anschlüsse stehen als „blockiert“. Bootloader des Nano wird erkannt, ESP32 mit Displaytyp, Einstellungen (Protokoll, Lichtsensor, Schaltzustände speichern) im Blatt gespeichert.
- **Tabelle bedienen wie in Excel (5.31, Jürgen, Pull Request 73):** Pfeiltasten beenden die Eingabe und wechseln die Zelle, Doppelklick auf Name und Beleuchtung öffnet die Makroauswahl, die Markierung bleibt nach Dialogen und Bearbeiten.
- **Selectrix wieder da (5.33, Jürgen, Pull Request 74):** Protokoll eines Blatts auf Selectrix umstellbar, Adressen werden umgerechnet, Channel und Bitposition werden geprüft.
- **Farb Test (5.37):** Knopf „Farb Test beenden“ unten rechts; Set_ColTab öffnet den Farb Test auch ohne angeschlossene Lichtmaschine.
- **Eingabefenster der Makros (5.37):** Flags (Optionale Zähler Parameter, Mode, RandMode) wählt man in einer aufklappbaren Liste mit Haken.
- **Korrekturen:** Entf löscht ohne Meldung „Es läuft noch ein Vorgang“ (5.32). Ohne angeschlossene Lichtmaschine erscheint „Fehler beim Öffnen der Verbindung“ beim Reiterwechsel nur einmal (5.38). Makro Button: kein Fehler „Parameter … nicht gefunden“ mehr, wenn die Bibliothek aus der xlsm geladen wird und eine Zelle einen Kommentar hat (5.39).
- **Geprüft:** 5.31, 5.32, 5.33, 5.36, 5.38 und 5.39 hat der Entwickler im Browser bestätigt. Nur gebaut und kompiliert: Logic (5.26 bis 5.29), Hardware Optionen und Geräteauswahl (5.30), Startseite 5.34/5.35, Flags-Auswahl (5.37). Übersetzungen der neuen Texte gibt es nur Deutsch und Englisch.

**Neu seit 5.12 (5.13 bis 5.25):**
- **Startseite für Einsteiger (5.23, 5.24):** Beim Start fragt MobaLedLib Studio nach der **Modellbahnzentrale** (DCC, Selectrix, LNet, Märklin CAN-Bus oder ohne Zentrale) und der **Lichtmaschine** (Classic / Mini, Pro, Pico Zero / MoLLI; auch „Automatisch erkennen“). Mit **Anfangen** blendet das Programm die Tabellen der anderen Zentralen aus, öffnet die richtige Tabelle, lädt das Startprogramm aus dem Ordner `Startprogramme` (sofern vorhanden) und stellt das Board ein. Die Seite erklärt den Weg mit **Setup übertragen** und **Dialog Wizard**. Im Anfänger Modus steht ein Hinweis darunter. Ausschalten mit dem Haken auf der Seite oder unter Einstellungen → Allgemein → „Startseite beim Programmstart anzeigen“. Die Texte gibt es zunächst nur auf Deutsch. **Die Startseite ist noch nicht im Browser geprüft.** Wiki: Seite `startseite`.
- **Eingabefenster der Taster-Makros (5.19 bis 5.22, Anregung im Forum von PeterVT11):** Farben mit der Taste **Farbe wählen** (Mini-Farbtest, LED-Nummer 0, Kanal 0, es leuchtet nur die Heartbeat-LED), die Zahlen bleiben als Text änderbar, daneben ein Farbfeld. Werte 0/1 sind Ein/Aus-Schalter. Das Feld heißt „Zielvariable“, wenn es nur eine gibt; der Tooltip erklärt Test0, Test1, Test2.
- **Fehler beim Speichern eines Makros (5.20):** Eine ungültige Eingabe (zum Beispiel keine Zielvariable) wurde trotz Fehlermeldung gespeichert. Jetzt erscheint das Eingabefenster wieder; die Meldung nennt den Namen des Eingabefeldes.
- **Pico (5.15 bis 5.17, Beitrag von Jürgen, Pull Request 71, Issue 70):** Kein Abbruch mehr mit „no member named showColor“ (auch bei einer alten Kopie der Bibliothek in `.pio`). Ändert sich der COM-Port nach dem Hochladen, findet das Programm ihn wieder und trägt ihn ein. Meldet die Firmware einen Fehler, bricht die Übertragung mit verständlicher Meldung ab.
- **Board und USB Port erkennen (5.18, Pull Request 39):** Der Hinweis zum Knopf beschreibt die Suche nach Nano, ESP32 und Pico, in allen Sprachen.
- **Protokoll-Fenster (5.14, Issue 60):** Die Knöpfe „Vorgang abbrechen“ und „Schließen“ flackern nicht mehr. **Von Jürgen noch nicht bestätigt.**
- **Windows (5.13):** Beim Übertragen öffnen sich keine kurzen schwarzen Konsolenfenster mehr.
- **Begriff LocoNet (5.25):** Der geschützte Begriff steht nicht mehr in der Oberfläche und im Wiki, es heißt „LNet“. Der offizielle Lizenzdialog bleibt unverändert.

**Neu seit 4.98 (4.99 bis 5.12):**
- **Neuer Name MobaLedLib Studio (5.08, 5.09, 5.10):** Kopfzeile, Browser-Tab, Meldungen (auch Installation und Reparatur), Anleitung, Checkliste und Wiki heißen jetzt „MobaLedLib Studio“, in allen Sprachen. Das Desktop-Symbol heißt ebenfalls „MobaLedLib Studio“: Die Installationsskripte (Windows, Linux, macOS, Raspberry Pi) legen es neu an und entfernen die Symbole mit den alten Namen. **Dafür das Installationsskript einmal erneut ausführen** (nach einem Update über das Menü bleiben die alten Symbole bis dahin). Technische Namen bleiben: Dateinamen (`webmobaledlib.py`, `webmobaledlib.zip`), Datenordner `webMobaLedLib`, Update-Verfahren.
- **Parameterformular der Makros (5.04 bis 5.06):** Zahlenwerte haben einen Schieberegler mit Zahlenfeld und den Tasten − und +; das Zahlenfeld (auch LED Channel) lässt sich direkt eintragen und mit dem Mausrad ändern. Zeitwerte werden in den Feldern Min, Sek und ms eingegeben. Der Farbwert im HSV-Farbraum hat einen Regler im Farbverlauf und ein Feld mit der Farbe. Die LED Kanal Auswahl hat farbige Tasten (Gelb, Zyan, Rot, Grün, Blau). Der Hinweistext zum HSV-Farbwert nennt die Regenbogen-Zahlen (0 Rot, 32 Orange, 64 Gelb, 96 Grün, 128 Zyan, 160 Blau, 192 Violett, 224 Pink) (5.10).
- **Formular für House und GasLights (5.07):** Anzahlen und Zeiten mit Regler, Zahlenfeld, − und + und Mausrad; LED Kanal als Zahlenfeld.
- **Board und USB Port erkennen (5.02, Beitrag von Jürgen, Pull Request 39, Issue 35):** Findet die Erkennung mehrere verschiedene Lichtmaschinen, kann man vorher das Modell wählen.
- **Zentrale erkennen (4.99, Beitrag von Jürgen, Pull Request 61):** Im Dialog „Auswahl des COM Ports“ blinken die LEDs der gewählten Zentrale (ESP32, Pico). Die neue Firmware muss dafür einmal ganz übertragen werden. Der Pico bekommt die Konfiguration auch, wenn er nach dem Hochladen einen anderen COM Port hat.
- **Überzählige LEDs (5.00, Beitrag von Jürgen, Pull Request 63, Issue 62):** Hängen am Strang mehr LEDs, als konfiguriert sind, werden sie beim Start ausgeschaltet (Setup einmal ganz neu übertragen).
- **Schnelles Update nach Programm-Update (5.03, Beitrag von Jürgen, Pull Request 66, Issue 64):** Nach jedem Update wird beim ersten „Setup übertragen“ einmal die ganze Firmware übertragen.
- **Testtasten (5.01, Issue 68):** Startwert 1 schaltet alle Ein/Aus-Tasten derselben Adresse ein.
- **Niederländisch (5.11, Rückmeldung eines Testers):** Menü „Uitbreidingen …“; Hinweise (Tooltips) in den Einstellungsfenstern in der gewählten Sprache, fehlende Übersetzungen ergänzt.
- **Hilfe und Wiki (5.12):** Hilfe → Hilfe öffnen und die Hilfe-Knöpfe (OTA, Servo-Animation, Timeline Editor) führen zu den Seiten im Wiki-Kapitel `anleitungen:mobaledlibstudio`; die Wiki-Seiten des Pakets verweisen auf diesen Namensraum.
- **Firewall-Text (5.10):** Der Hinweis zur Windows-Firewall nennt die Regel „webMLL Server <Port>“.

**Neu seit 4.93 (4.94 bis 4.98):**
- **Neuinstallation mit git (4.98):** `install_windows.bat` (mit winget; `/nogit` überspringt es) und `install_mac.command` installieren jetzt git mit, das PlatformIO für ESP32 und Pico braucht. Fehlt git trotzdem, fragt das Programm beim Übersetzen für ESP32 oder Pico „git jetzt installieren?“, auch im Anfänger Modus. Bisher musste man git nachträglich in den Optionen (Entwicklungsumgebung) installieren.
- **ESP32 startet nach dem Hochladen endlos neu (4.97):** Ein altes Dateisystem (LittleFS) im Flash ließ die Firmware beim Start abstürzen („lfs_fs_grow_ assert failed“). Nach dem vollständigen Hochladen per USB löscht das Programm jetzt die Dateisystem-Partition, danach kommt die Konfiguration.
- **Laden einer Datei mit mehreren Tabellenblättern (4.96):** Bei der Frage „Soll die Seite … importiert werden?“ gibt es den Knopf „Ja, alle“.
- **Feste IP-Adresse und USB-Anschluss beim ESP32 (4.95, Meldung aus dem Forum):** Die feste IP-Adresse gilt auch in der minimalen Firmware (ESP32-Setup per OTA). Ein nicht vorhandener USB-Anschluss wird vor dem langen Build gemeldet („Board und USB Port erkennen“). Die Adresse des eigenen Rechners wird als Adresse des ESP32 abgelehnt; bleibt „Adresse für WebMLL“ leer, gilt die feste IP.
- **PlatformIO-Build-Verzeichnis (4.94, Pull Request 54):** Das Build-Verzeichnis für ESP32 wird in `headless_esp32_ota` einheitlich ermittelt (mit Test `test_esp32_build_directory.py`). Das Zusammenführen der Build-Wege (Programmgenerator, OTA, Patterngenerator) ist für später geplant.
- **Hardware geprüft (Rückmeldung):** Pico-Auswahl und Verbindung per WLAN beim Blattwechsel (4.90 bis 4.92) funktionieren.

**Neu seit 4.79 (4.80 bis 4.93):**
- **Mini-Farbtest in der grafischen Ansicht (4.83):** F3 oder Rechtsklick bei einem ConstRGB-Makro, wie in der Tabelle. Bei anderen Makros sendet der Mini-Farbtest beim Öffnen nichts, erst nach „Blinken“ oder einer Farbänderung (4.82).
- **Tabelle (4.84 bis 4.88):** Beim Einfügen springt die Anzeige nicht mehr. Nach Einfügen, Löschen, Duplizieren und Verschieben ist die betroffene Zeile markiert, mehrfaches Löschen geht hintereinander.
- **Datenübertragung (4.89, Pull Request 57, moosbewohner):** Neuer Menüpunkt „Datenübertragung“: Tabellen von einem Rechner auf einen anderen übertragen, gesichert mit Verbindungscode; vor dem Überschreiben entsteht eine Sicherung. Beschreibung in `DATENUEBERTRAGUNG.md`. Getestet unter Windows 10, Windows 11 und Raspberry Pi 4B. Bei falschem Verbindungscode erscheint eine verständliche Meldung (4.93).
- **Kompilieren und Hochladen (4.90, Issue 60):** Die Knöpfe flackern nicht mehr.
- **Pico-Firmware (4.90, Issue 58):** Sind mehrere Picos angeschlossen, fragt das Programm, welcher bespielt werden soll.
- **Verbindung folgt dem Tabellenblatt (4.90 bis 4.92, Issue 59):** Beim Blattwechsel verbindet sich das Programm mit der Lichtmaschine des Blattes (USB und WLAN); Trennen, Neu verbinden und Board wechseln gelten für das aktuelle Blatt.

**Tabelle und Farben (4.55 bis 4.66, 4.73):**
- **Farben kopieren und einfügen (4.55):** Strg+C, Strg+X und Strg+V übertragen auch die Feldfarbe, bei Zellen und ganzen Zeilen; ist das Ziel größer, wird das Muster wiederholt. „Nur Text einfügen“ (Strg+Umschalt+V oder Rechtsklick) fügt ohne Farbe ein. Von Hand gesetzte Farben sind vor den Färberegeln geschützt, bleiben mit der Tabelle gespeichert und lassen sich zurücknehmen. Farbe entfernen (4.57): die Zelle wird wieder nach den Färberegeln gefärbt.
- **Mini-Farbtest für ConstRGB (4.58 bis 4.61, Idee eines Anwenders):** Zelle Beleuchtung anklicken, F3 drücken oder Rechtsklick „Farbe mit Mini-Farbtest ändern …“. Die Farbe leuchtet live an der LED der Tabellenzeile; mit OK ersetzt das Programm die Zahlen im Makrotext, Strg+Z nimmt es zurück. F3 öffnet nicht mehr die Suche des Browsers (4.65, 4.66).
- **Tabelle drucken (4.62 bis 4.64):** Menü Datei, „Tabelle drucken …“: Spalten wählen (je Tabelle gemerkt), Zeilennummer und Farben ein oder aus, Zeilen: alle, markierte oder ein Zeilenbereich. Druckansicht in Querformat A4 mit Kopfzeile auf jeder Seite, gedruckt wird über den Druckdialog des Browsers (auch „Als PDF speichern“).
- **Tabelle färben (4.73):** Die Felder „Farbe“ zeigen die Farbe selbst, nicht nur den Farbcode.

**Hardware Optionen und Kopfzeile (4.67 bis 4.79):**
- Der Dialog heißt **Hardware Optionen**. Im Anfänger Modus sind die Reiter Entwicklungsumgebung und Firmware Installation nicht sichtbar. Boardnamen: „Lichtmaschine Classic, Mini (Nano (neue Version))“, „Lichtmaschine Pro (ESP32)“, „Lichtmaschine Pico Zero, MoLLi (Raspberry Pico)“. **PlatformIO (Standard)** steht zuerst, „ARDUINO-IDE (nur Kompatibilität – nicht mehr nutzen)“; der Knopf „ARDUINO-IDE Einstellungen“ erscheint nur mit ARDUINO-IDE. Die Reiter ESP Einstellungen und WLAN (OTA) erscheinen nur mit ESP32. Die Adresse /ARDUINOEinstellungen entfällt (4.68, 4.69).
- **ESP32-Konfiguration über WLAN (4.71, Pull Request 54, moosbewohner):** Mit „Schnelles Update“ und PlatformIO wird die Konfiguration auch über WLAN übertragen (gesicherter Kanal mit dem OTA-Passwort, bis zu drei Versuche, Nachprüfung). Die Firmware muss einmal per USB oder OTA aufgespielt sein; der Pico bleibt bei USB.
- **Speichern unter … (4.72):** Bietet der Browser keine Auswahl des Speicherorts (Zugriff über das Netz per http, Firefox), fehlt der Knopf „Speichern unter …“; ein Hinweis erklärt den Grund, die Datei geht in den Downloads-Ordner.
- **Kopfzeile (4.74):** Meldung des Programms in der Menüzeile neben „Zwischengespeichert“, Verbindungsstatus neben dem Knopf „Mit Lichtmaschine verbinden“; die Knöpfe oben rechts springen nicht mehr. Textfehler korrigiert (Sound-Datei, Programm Einstellungen, Standardschrift).
- **Dunkles Farbschema (4.75, Beitrag von moosbewohner, Pull Request 55):** Hellere, abgestufte Flächen für Dialoge, Eingabefelder und die Tabelle bei „Dunkel mit Tabelle“.
- **Port-Auswahl (4.76, Issue 37):** Nach dem Wechsel des Boards über „Andere Typen“ ändern sich Bild, Beschreibungstext und roter Hinweis.
- **Startmeldung der Lichtmaschine (4.77, Issue 30):** Das Datum steht als TT.MM.JJ, unabhängig von der Spracheinstellung des Rechners (Setup neu übertragen).
- **Dialoge und Menüs (4.77, Issue 34):** CSS-Absicherung, damit sie fest über der Seite liegen (Mac; Rückmeldung des Anwenders steht aus).
- **Simulator (4.78, Issue 45):** Eine gespeicherte Fensterlage außerhalb des Bildschirms (−32000 eines minimierten Fensters) wird nicht mehr gespeichert und beim Öffnen auf 800/400 zurückgesetzt.
- **ESP32: DHCP oder feste IP-Adresse (4.79, Anregung aus dem Forum):** Im Reiter WLAN (OTA) der Hardware Optionen wählt man „DHCP“ oder „Statische IP-Adresse“ (IP-Adresse, Gateway, Subnetzmaske, DNS-Server). Die Eingaben werden geprüft. Nach der Umstellung das ESP32-Setup einmal neu übertragen und bei „Adresse für WebMLL“ die neue IP-Adresse eintragen. Nicht enthalten: verstecktes WLAN, mehrere WLANs. Noch nicht an Hardware geprüft.

**Menüs neu geordnet (4.51 bis 4.67, Vorschlag von Michael aus dem Forum):**
- Neues Menü **Einstellungen** zwischen **Tabelle** und **Hilfe**: Allgemein, Programm Generator, Farb Test, Simulator (nur Experten Modus), Netzzugriff, Spezial, Erweiterungen …, Einstellungen sichern …, Einstellungen übernehmen …. Die Seite **Programm Einstellungen** ist kein Reiter mehr, die Einträge springen zur Gruppe.
- **Tabelle, Tabelle färben …** öffnet die Seite mit den Bedingungen für die Zeilenfarben (früher Reiter **Tabelle Färben**, Titel jetzt „Tabelle färben“). Der Knopf **Zeilen Färben** und die Option „Zeilen Färben Button verstecken“ entfallen.
- Das Menü **Lichtmaschine** entfällt: Der Pfeil neben **Mit Lichtmaschine verbinden** enthält Verbinden, Verbindung trennen, Neu verbinden, Board wechseln …, Alle LED aus.
- **ARDUINO Einstellungen** ist ein Fenster mit Speichern und Abbrechen (Optionen, Reiter Entwicklungsumgebung, Knopf **ARDUINO-IDE Einstellungen**). **ESP32-Firmware über WLAN hochladen …** steht als Knopf auf dem Reiter WLAN (OTA) der Optionen. **Erweiterungen** ist ein eigenes Fenster (Haken sofort wirksam, Schließen), der Reiter in den Optionen entfällt. **Importieren v. altem Programm …** steht im Menü **Datei**, der Reiter **Dateien** in den Optionen entfällt.
- Schritt 2 (ab 4.67): Der Knopf **Optionen Werkzeuge** heißt **Hardware Optionen**, der Reiter **Bootloader** heißt **Firmware Installation** und enthält auch den Knopf **Firmware installieren** (vorher im Reiter Lichtmaschine). Reste der alten Reiter werden später entfernt.

**Darstellung (4.44 bis 4.49, Issue 51):**
- **Darstellung der Oberfläche** (Programm Einstellungen, Allgemeine Einstellungen, unter Sprache): Hell (Vorgabe, bisheriger Stil), Hell mit Kontrast (kräftigere Blattreiter, dunklere Hinweistexte), Dunkel (die Tabelle bleibt hell), Dunkel mit Tabelle (auch Tabellen dunkel, fest eingestellte Farben bleiben) oder Wie System.
- Blattreiter besser lesbar, Beschreibungstexte und Tooltips im Dunklen Modus lesbar (4.44 bis 4.49). Der Hinweis zu „Minimale/Maximale Zeit“ nennt die House()-Funktion, die Schrifteinstellungen erklären, wo welche Schrift wirkt (4.49).

**Speichern und Verbinden (4.42 bis 4.50):**
- „Kein ESP-Port gewählt“ (Issue 50): Ist die Lichtmaschine verbunden und in der Tabelle kein Anschluss eingetragen, nimmt das Programm den Anschluss der aktiven Verbindung (auch beim ESP32-Setup per USB mit WLAN). Bei mehreren Boards entscheidet die Einstellung „Kein Anschluss in der Tabelle: bei mehreren Boards“ (4.42, 4.43).
- Workbook-Dateinamen mit Datum und Uhrzeit (MobaLedLib_2026.11.20_20.05.03.json) bei „Workbook speichern als“ und „Inkrementell speichern“; die laufende Nummer entfällt (4.50).
- Beim Trennen gehen die LEDs der Anlage nicht mehr aus. Wer es möchte, setzt „Beim Trennen alle LEDs ausschalten“ (Allgemeine Einstellungen, Vorgabe aus) (4.50).

**Verbinden:**
- Beim Start verbindet sich das Programm wieder mit der Lichtmaschine, die zuletzt verbunden war, sonst sucht es eine angeschlossene (Nano, ESP32, Pico) und verbindet, wenn es genau eine findet. Das läuft im Hintergrund. In den Programm Einstellungen abschaltbar (4.14).
- Nach „Setup übertragen“ wird mit der Lichtmaschine verbunden, auf die übertragen wurde, auch über WLAN (4.14).
- Neben „Mit Lichtmaschine verbinden“ steht ein Pfeil: Trennen, Neu verbinden, Board wechseln (4.14), ab 4.51 auch Verbinden und Alle LED aus.
- Ohne eingestellten USB-Anschluss öffnet „Verbinden“ gleich „Board und USB Port erkennen“, danach wird automatisch verbunden (4.04).

**Speichern und Tabelle:**
- **Inkrementell speichern** (Strg+Umschalt+S, die Tastenkombination ist in den Programm Einstellungen einstellbar) sichert die ganze Arbeitsmappe mit fortlaufender Nummer; **Sicherungsdatei öffnen …** und **Sicherungsort ändern …** (4.15, 4.17).
- **Rückgängig und Wiederholen** in der Tabelle (Strg+Z, Strg+Y), die letzten 50 Änderungen je Blatt (4.02). Beim Beenden ohne Speichern lassen sich die verworfenen Änderungen beim nächsten Start wiederherstellen.
- **Spaltenbreiten übertragen** auf andere Seiten; Zellinnenabstand in den Programm Einstellungen (4.08).
- Weniger Platz im Kopfbereich (4.16, 4.19, 4.20, Issue 22).

**Einstellungen und Hilfe:**
- **Update Testversion:** eigener Link zu einer ZIP-Datei oder ZIP-Datei vom Rechner wählen (3.95).
- Neuer Reiter **ESP Einstellungen** (OLED-Modus 0 bis 5, Fotowiderstand, Zustandsspeicherung; Beitrag von moosbewohner) (3.94, 4.06, 4.09).
- Neues **Programmsymbol** (4.10).

**Erweiterungen (MLX):**
- Neuer Reiter **Erweiterungen** in den Optionen: Haken ein/aus, bekannte Erweiterungen werden von GitHub geladen und danach ohne Internet benutzt, eigene Erweiterungen hinzufügen (Name, Version oder Adresse), Rückfrage beim Öffnen einer Datei mit ausgeschalteter Erweiterung (3.96 bis 3.98).
- Name und Beschreibung aus der `libraries.json` (4.22). Neu importierte Erweiterungen lassen sich kompilieren, Einbindung mit `symlink://` (4.21). InfraredMLX auf dem Pico: IRremote 4.x statt 5.0 (4.05).

**Einstellungen auf einen anderen PC (4.24, Issue 29):**
- **Datei → Einstellungen sichern …** packt Programm Einstellungen, Farbtest/Palette, Erweiterungen und ESP32-OTA in eine ZIP, auf Wunsch auch die Tabellen. **Einstellungen übernehmen …** liest sie auf dem anderen PC ein (Übernahme beim nächsten Start, die alten Einstellungen werden gesichert). Passwort, Netzzugriff, USB-Anschluss und Fensterlage bleiben am PC.

**Bedienung (4.23 bis 4.26):**
- Das Kontextmenü (Rechtsklick) bleibt im sichtbaren Fenster (4.23).
- Log-Fenster: Schließen-Knopf nach dem Ende, Abbrechen nur solange etwas läuft (4.25, Issue 28).
- Bilder von Nano und Pico waren vertauscht, jetzt richtig (4.25, Issue 27).
- Fehler „slot stack … is empty“ nach „Board und USB Port erkennen“ behoben (4.26).
- **Paketliste (Issue 26):** `DATEIEN_IM_PAKET_Issue26.md` nennt Dateien, die das Programm selbst erzeugt und nicht ins Paket gehören; offene Punkte entscheidet der Entwickler.

- **Korrektur (4.41):** In 4.38 bis 4.40 baute sich die Seite wegen eines Fehlers bei den neuen Tastenkürzeln nicht mehr auf; behoben. Alle Funktionen von 4.37 bis 4.41 sind ab diesem Release enthalten.
- **Makro in Spalte L direkt bearbeiten (4.40, Beitrag von Jürgen, Issue 42):** Der Makrotext wird beim Bearbeiten sofort geprüft (Klammern, leere Parameter, Parameterzahl). Bei einem Fehler: „Originaltext wiederherstellen“ oder „Weiter editieren“. Nach einer gültigen Änderung werden Name und Symbol und die Felder LEDs, InCnt, LocInCh, Adressen, Testtasten und Start-LEDs neu gesetzt. Rückgängig und Wiederholen funktionieren.
- **Übertragungsfenster schließt automatisch (4.40, Issue 41):** Programm Einstellungen, Allgemeine Einstellungen: nach Erfolg (Vorgabe 5 Sekunden) und nach Fehler (Vorgabe 30 Sekunden), wählbar sofort, 5, 10, 30 Sekunden oder nie.
- **Fehler „Adresse mit zwei Typen“ (4.39, Issue 48):** Eine Adresse, die mit zwei verschiedenen Typen benutzt wird (zum Beispiel AnAus und Rot), wird beim Erzeugen der Kopfdatei wieder gemeldet; das Kompilieren startet dann nicht. Das gilt auch für andere Fehler in der Tabelle (zum Beispiel Adresse außerhalb des Bereichs), die bisher unbemerkt blieben.
- **Tastenkürzel (4.38, Issue 49):** Strg+Z (Rückgängig), Strg+Y oder Strg+Umschalt+Z (Wiederholen) gelten auf der ganzen Seite. Strg+S speichert dauerhaft (Menü Datei → Speichern), wie im Excel-Programm.
- **Schnelles Update: LED-Pins und LED-Gruppen (4.37, Beitrag von Jürgen, Issue 46):** Auch die Controller-Zuordnung gehört zur Konfiguration; eine Änderung braucht keinen vollständigen Upload.
- **Schnelles Update für ESP32 und Pico (4.36, Beitrag von Jürgen, Issue 31):** Neuer Haken „Schnelles Update“ im Reiter Entwicklungsumgebung. Mit Haken wird das Programm nur noch hochgeladen, wenn es nötig ist (erster Upload, geänderter Quellcode, Erweiterung oder Einstellung); sonst geht nur die Konfiguration in wenigen Sekunden zur Lichtmaschine. Bei Abweichung, fehlender Antwort oder Ablehnung wird komplett hochgeladen. Ohne Haken wie bisher; Nano und Uno unverändert. Auf ESP32 und Pico getestet.
- **Tooltips (4.34):** Im Dialog der Raumeffekte (Haus) und der Straßenbeleuchtung erscheinen die Tooltips wie im Excel-Programm, an den Effekt-Knöpfen und an den Feldern, in der Sprache des Programms.
- Nach einem Fehler beim Verbinden blieb „Es läuft noch ein Vorgang“ dauerhaft stehen und blockierte alle Eingaben; behoben (4.35, Rückmeldung zu 4.22).

**Übertragen auf den ESP32 und Hänger (4.27 bis 4.33):**
- Minimale Firmware per USB (Reiter OTA) nimmt keine Daten mehr aus der DCC-Tabelle, nur die Heartbeat-LED (4.29). „Schließen“ im Protokoll-Fenster funktioniert nach dem Upload (4.27).
- Beim Kompilieren und Hochladen auf den ESP32 erscheint die Ausgabe sofort im Protokoll-Fenster, und „Vorgang abbrechen“ beendet den Build (4.33).
- „Setup übertragen“ blieb bei einer Zeile wie `Counter(…)` ohne Zielvariable ohne Meldung stehen (Endlosschleife, 4.31) und stürzte mit Zielvariable ab (4.32). Beides behoben.
- Hilfe zur Fehlersuche: Steht ein Befehl länger als 25 Sekunden, schreibt das Programm den Zustand an `hang_dump.txt` im Datenordner (4.28, 4.30). Beim Kompilieren entsteht dabei ein Eintrag, das ist normal.

**Korrekturen:**
- „Board und USB Port erkennen“: richtiger Anschluss bei zwei angeschlossenen Arduinos, erkanntes Board bleibt eingestellt, Nano „neu“ und „Full“ werden unterschieden (3.98 bis 4.13, Issues 13 und 14).
- „Vorgang abbrechen“ beendet alles, der COM-Port ist sofort frei (4.12, Issue 15).
- Nach „Verwerfen“ beim Start reagiert die Spalte Aktiv sofort (4.11, Issue 16).
- ESP32: OTA-Passwort wird bei Bedarf abgefragt (4.03); Übertragen per USB mit WLAN ohne OTA (4.09).
- Versteckte Tabellen: das Startblatt erscheint nicht mehr als Reiter (4.07).
- Optionen: alle Reiter sichtbar (3.99).

**Noch nicht an Hardware oder im Browser geprüft:** (die Funktionen 4.55 bis 4.93 hat der Entwickler im Browser geprüft; Rückmeldungen der Tester stehen aus). **Ab 4.94 nur gebaut und kompiliert, nicht an Hardware geprüft:** Löschen des ESP32-Dateisystems (4.97), feste IP in der minimalen Firmware (4.95), git-Installation durch die Installationsskripte und die Frage beim Übersetzen (4.98, nicht an einem frischen PC oder Mac getestet) Alles ab 4.11 (Einstellungen sichern/übernehmen, Ausgabe und Abbrechen beim ESP32-Build, Verbinden beim Start, inkrementelles Speichern und seine Tastenkombination, Kopfbereich (Abstand in Issue 22 nicht bestätigt), Erweiterungen mit `symlink://`, Name und Beschreibung aus `libraries.json`) wurde nur gebaut und kompiliert, nicht auf Hardware oder im Browser getestet. IRremote 4.x für InfraredMLX ist nicht mit einem Pico geprüft. Die Übersetzungen der neuen Texte (CSV) sind ungeprüft. Die Menüs ab 4.51 sind vom Entwickler im Browser getestet (4.74: Rückmeldung „Funktioniert“); Dunkler Modus und Dateinamen mit Datum (4.44 bis 4.50) ebenfalls. **Ab 4.99 nur gebaut und kompiliert, nicht an Hardware oder im Browser geprüft:** die Änderungen von 5.04 bis 5.12 (Parameterformular, House-Formular, Name, Symbole, Niederländisch, Hilfe-Adressen); die Installationsskripte nur mit `bash -n`. Bitte besonders Aussehen und Bedienung des Parameterformulars und das Entfernen der alten Desktop-Symbole prüfen.

**Wiki:** Paket `webmobaledlib_Wiki_Gesamt_Stand_5.39.zip` (alle Seiten im Namensraum `mobaledlibstudio`, an die neuen Menüs angepasst, Hinweise in `LIESMICH_Wiki_Gesamt.md`). Die Bilder (Menüband, Programm Einstellungen, ARDUINO-IDE Einstellungen, Optionen, Datei-Menü, Verbinden) zeigen noch den alten Stand und müssen neu aufgenommen werden.

**Geplant:** Quell-URL direkt in der `platformio.ini` (Issue 6) ist nicht vorgesehen (Cache und `symlink://` bleiben); Rückfragen dazu stehen im Issue.

## Davor (3.66 bis 3.93)

Siehe RELEASE_Hinweise_3.93.md.
