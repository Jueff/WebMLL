Datei-Version: 1.55 (2027-01-01) - RELEASE_Hinweise_7.36.md
Gilt für MobaLedLib Studio 7.36 (Test-Release V4.1.0)

# MobaLedLib Studio 7.36 (Test-Release V4.1.0)

Anhänge dieses Releases: `webmobaledlib.zip` (Programm, mit `zip_erstellen.bat` Version 1.13 gebaut, `ROOT_IN_ZIP=0`), `START_HIER.md` (erste Schritte), `ANLEITUNG_Installation.pdf` (Anleitung, Version 7.36) und `BETATEST_Checkliste.pdf` (Checkliste für Betatester, Version 5.26).
Installation: siehe `START_HIER.md` und den Schnellstart der Anleitung. Aktualisieren: Menü **Hilfe → Update Testversion ...** und `test_V4.1.0-7.36` auswählen (das normale Update bietet Test-Releases nicht an), danach das Programm **neu starten** und die Seite mit Strg+F5 neu laden.

## Wichtig beim Aktualisieren

- **Nach dem Update das Programm neu starten** und die Seite neu laden. Oben darf keine rote Meldung stehen.
- **Neues Programmsymbol (4.10):** Für die Verknüpfung auf dem Desktop den Installer noch einmal ausführen.

## Neu seit Version 6.61 (bis 7.36)

**Neu seit 7.27 (7.28 bis 7.36), achtes Test-Release V4.1.0:**
- **Sicherheitslücke geschlossen (7.35):** In den Zwischenständen 7.28 bis 7.34 ließen sich über die Adresse der App-Symbole fremde Dateien des Rechners lesen. In keinem veröffentlichten Release war die Lücke enthalten. Wer einen dieser Stände aus GitHub (`main`) oder als Änderungs-ZIP benutzt, aktualisiert bitte auf 7.36.
- **Firmware neu übertragen (7.29 bis 7.36):** Nach dem Update bitte einmal „Setup übertragen“. ESP32 und Pico übertragen dabei einmal das ganze Programm. Wer von 7.19 oder früher kommt, beachtet auch die Hinweise unter „Neu seit 7.19“ und „Neu seit 7.02“.
- **DCC-Arduino aktualisieren (7.29, Issue 535):** Das Programm für den DCC-Arduino hat jetzt die Version 1.63. Kommen sehr viele Schaltbefehle auf einmal, gehen nicht mehr alle wartenden Befehle verloren. Installiert wird es über Hardware Optionen, Reiter DCC Arduino, „DCC Programm installieren“.
- **Umfang:** Gegenüber dem siebten Test-Release (7.27) sind im Programmordner 23 Dateien neu und 77 geändert, 15 nicht mehr benötigte Dateien entfallen. Von V4.0.1 aus löscht das Update weiter über 200 Dateien des alten Programms und fragt vorher nach (siehe „Neu seit 7.02“).
- **Als App installieren (7.28):** Der neue Knopf „Als App installieren“ oben rechts und im Menü „Hilfe“ öffnet in Chrome und Edge das Installationsfenster des Browsers. Für andere Browser zeigt er eine kurze Anleitung.
- **Mehrere Zellen (7.29):** Im Programm Generator und im Timeline Editor lassen sich mehrere Zellen wie in Excel mit der Maus markieren, gemeinsam kopieren, einfügen, löschen und ausfüllen. Strg oder Umschalt mit einem Klick auf eine Zelle markiert jetzt Zellen, ganze Zeilen markiert man über die Zeilennummer.
- **Timeline Editor (7.29):** Bilder lassen sich an einer bestimmten Spalte einfügen und zusammen mit allen folgenden verschieben. Beschreibungen können formatiert werden. Zeiten wie „500 s“ werden richtig übernommen.
- **Soundmodul Pro (7.29):** Neues Makro für bis zu drei Soundmodule an einer LED-Nummer, für ESP32 und Pico.
- **Baustellenlicht 3-15x (7.31 und 7.32):** Beim Öffnen zeigt der Dialog wieder die Werte der Zeile. Kopierte und duplizierte Zeilen behalten ihre Adresse. Die Frage „Überlappende Kanäle entdeckt“ kommt nur noch, wenn sie nötig ist. Fehlen in einer vorhandenen Zeile Adresse oder LEDs: Zeile einmal öffnen, mit OK bestätigen und die Adresse eintragen.
- **Pico Zero und MoLLi erkennen (7.33):** Beim Auswählen des COM-Ports blinkt auch die RGB-LED auf der Platine, bei der MoLLi zusätzlich die LED am LED-Bus 0. Die auf der Startseite gewählte LichtMaschine wird im Blatt gespeichert.
- **Goto- und PingPong-Muster (7.34, aus Issue 535):** Goto-Muster zeigen bei einem Wert ohne passende Startmarke keine zufälligen Farben mehr. PingPong-Muster mit mehr als 128 Zuständen zeigen alle Zustände, sie laufen dann nur vorwärts.
- **Feuer und Kamin (7.36, Issue 589):** Auf dem Pico und im Simulator zeigen sie die richtigen Farben (Rot, Orange, Gelb) statt Grün und Blau.
- **Simulator ohne Arduino IDE (7.36):** „Setup simulieren“ verlangt mit PlatformIO nicht mehr nach der Arduino IDE. Fehlende Werkzeuge werden einmalig installiert.
- **Weitere Korrekturen (7.29 und 7.30):** Beim Servo mit 5 Positionen wirkt die eingestellte Zeit. Zufallswerte rechnen auf dem Pico und im Simulator wie auf Nano und ESP32. Der Simulator belegt beim wiederholten Simulieren nicht mehr immer mehr Speicher. Ein einzelnes Zeichen `~` hält die LEDs von LichtMaschine Pro und Pico nicht mehr an.
- **Geprüft:** Von Harold: Update auf 7.27 am Raspberry Pi mit Nano, ESP32 und Pico. Mit 7.30 „Setup übertragen“ mit Nano, ESP32 (USB und WLAN) und Pico, auch nach einer kleinen Änderung, und das Markieren von Zellen. Das Baustellenlicht 3-15x (7.32). Mit 7.34 der Pico Zero, ein Goto-Muster ohne Startmarke und der Simulator unter Windows. Ein Tester hat das siebte Test-Release geprüft: ESP32 nach einer Funkpause, Sound am Pico und die Spaltenbreiten am iPad. Die Firmware lässt sich für Nano, Pico, ESP32 und ESP32-S3 übersetzen (17 von 17 Varianten). Noch zu prüfen: „Als App installieren“ unter Windows mit Chrome und Edge, MoLLi, GPIO 16 am Pico, Goto-Muster mit Enable, Feuer und Kamin am Pico, Simulator ohne Arduino IDE, Soundmodul Pro, DCC-Arduino 1.63, Windows hinter einem Proxy, Safari am Mac, Arch und Manjaro (Checkliste, Punkte zu 7.20 bis 7.36).
- Die Änderungen in 7.30, 7.33, 7.34 und 7.36 und die meisten in 7.29 stammen von Jürgen (Jueff), die Zellbereiche und die Neuerungen im Timeline Editor von moosbewohner.

**Neu seit 7.19 (7.20 bis 7.27), siebtes Test-Release V4.1.0:**
- **Firmware neu übertragen (7.27):** Nach dem Update bitte einmal „Setup übertragen“ (nicht nur das schnelle Update). Die Software zum Übersetzen hat jetzt überall denselben geprüften Stand. Beim ersten Übertragen auf Nano oder Pico wird sie einmal neu geladen, das braucht Internet und dauert einige Minuten. Wer von 7.02 oder früher kommt, beachtet auch die Hinweise unter „Neu seit 7.02“.
- **Umfang:** Gegenüber dem sechsten Test-Release (7.19) sind im Programmordner 9 Dateien neu und 48 geändert, zwei vom Programm erzeugte Dateien entfallen. Von V4.0.1 aus löscht das Update weiter über 200 Dateien des alten Programms und fragt vorher nach (siehe „Neu seit 7.02“).
- **App an der Taskleiste (7.20):** Ist das Programm nicht gestartet, zeigt die Browser-App „MobaLedLib Studio läuft nicht“. Unter Windows startet der Knopf „Starten“ das Programm, auch über ein an die Taskleiste angeheftetes Symbol. Dafür das Programm nach dem Update einmal über das Desktop-Symbol starten.
- **Beenden (7.21):** Das Fenster der App schließt sich nach „Beenden“ von selbst. Im normalen Browser gibt es den Knopf „Diese Seite schließen“.
- **Spaltenbreiten (7.22, Issue 560):** Die Spalten im Programm Generator passen sich sofort an, wenn sich die Größe des Fensters ändert. Von Hand gezogene Breiten bleiben erhalten.
- **Speichern und Rückgängig (7.23, aus Issues 532 und 537):** Beim Verschieben von Zeilen gehen Farben und Zeilenhöhen mit. Rückgängig nimmt keine späteren Änderungen mehr zurück, Strg+Z wirkt nur noch im Programm Generator. Lassen sich die Einstellungen nicht speichern, kommt eine Meldung. „Beenden ohne Speichern“ nach dem Wiederherstellen lässt auch die Muster des Timeline Editors unverändert.
- **Verbindung (7.24, aus Issue 531):** Wird das USB-Kabel beim Senden abgezogen, verbindet sich das Programm nach dem Einstecken von selbst wieder. Während des Hochladens nehmen andere Werkzeuge den Anschluss nicht mehr weg. Servo Test und Sound Test laufen nach einer kurzen Unterbrechung zum Browser weiter.
- **Hochladen (7.25, Issue 498):** Kann PlatformIO etwas nicht herunterladen, sagt die Meldung das jetzt. Unter Windows soll der Download auch gelingen, wenn ein Virenscanner oder das Firmennetz den Internetverkehr prüft.
- **Bedienung (7.25, aus Issues 530, 534 und 537):** Die Kachel „Uno“ stellt den Uno ein. Zeiten mit Komma wie „1,5 Sek“ werden bei der Goto-Aktivierung richtig übernommen. Der LM-Ausgang geht nur noch von 0 bis 9. Eine beschädigte Datei des Zugzielanzeigers wird genannt, die letzte Sicherung lässt sich einsetzen.
- **Timeline Editor und Multiplexer (7.20 und 7.23, Issue 519):** Beim Speichern bleibt die eingestellte Kanalzahl erhalten, stehen Werte in weiteren Kanälen, kommt ein Hinweis. Änderungen im Multiplexer werden erst mit „Übernehmen“ gespeichert.
- **Firmware (7.27, aus Issue 535):** Geht der PC in den Ruhezustand, lässt sich der ESP32 im WLAN nach etwa 30 Sekunden wieder verbinden. Soundbefehle am Pico kommen zuverlässiger an. Die Tag/Nacht-Uhr läuft nach einem Farbtest normal weiter.
- **Arch und Manjaro (7.26, aus Issue 538):** Die Installation richtet den Zugriff auf die USB-Anschlüsse richtig ein.
- **Geprüft:** Von Harold unter Windows: der Knopf „Starten“, das Schließen der App und mit 7.27 „Setup übertragen“ mit Nano, ESP32 und Pico, die Spaltenbreiten, Farben und Rückgängig und das Abziehen des USB-Kabels im Farbtest. Die Firmware lässt sich für Nano, Pico, ESP32 und ESP32-S3 übersetzen (17 von 17 Varianten). Noch zu prüfen: Raspberry Pi, ESP32 nach dem Ruhezustand des PCs, Pico mit Sound, Windows hinter einem Proxy, Edge, Safari, iPad, Arch und Manjaro (Checkliste, Punkte zu 7.20 bis 7.27).
- Die meisten Korrekturen gehen auf Hinweise von Jürgen (Jueff) zurück.

**Neu seit 7.13 (7.14 bis 7.19), sechstes Test-Release V4.1.0:**
- **Firmware (7.17):** Zähler mit Zeitablauf arbeiten auf ESP32 und Pico dauerhaft richtig.
- **LichtMaschine Pro unter Linux (7.14):** Das Verbinden über USB klappt jetzt auch am Raspberry Pi und unter Linux.
- **Änderungs-ZIP einspielen (7.15):** „Hilfe → Update Testversion“ nimmt als eigenen Link oder Datei auch eine Änderungs-ZIP an und prüft, ob sie zur installierten Version passt.
- **Sicherer hochladen (7.16, Issues 500 und 501):** „Setup übertragen“ fragt auch bei Nano und Pico nach, bevor es ein anderes MobaLedLib-Gerät überschreibt. Das Log-Fenster zeigt die Prüfschritte, ein Gerätefehler wird als solcher gemeldet.
- **Pico (7.16):** Während die Firmware geschrieben wird, zeigt ein Fenster den Vorgang. Start-Firmware und Reset funktionieren auch, wenn das Schreiben auf USB-Laufwerke gesperrt ist.
- **Schneller (7.16):** Das Laden einer MLL_pgf-Datei und das Vorbereiten von „Setup übertragen“ gehen schneller. Eine unveränderte Konfiguration wird bei ESP32 und Pico nach einem Neustart oder Blattwechsel nicht noch einmal übertragen.
- **Windows (7.16, Issue 499):** Die Installation richtet den USB-Treiber für Platinen mit CP2102 gleich mit ein.
- **Tabelle (7.17, Issues 506, 516 und 517):** Sind Zeilen ausgeblendet, bleiben neue Zeilen sichtbar, und Löschen und Verschieben betreffen genau die markierten Zeilen. Nach dem Laden einer kleineren Datei bleiben keine alten Zeilen stehen.
- **Timeline Editor und Multiplexer (7.17, Issues 510, 511 und 528):** Zeiten wie „2s“ gelten auch in der Tabelle, beim Import stimmen lange Zeiten. Beim Multiplexer mit einzelnen LEDs liegen weitere Gruppen an der richtigen Stelle.
- **Dialoge (7.17, Issues 513 bis 515, 521 und 522):** Vorgaben werden richtig angezeigt, „Haus“ rechnet die Höchstzahl wieder mit, „An LED zeigen“ schaltet danach zurück, und das Board ändert sich beim Schließen der Hardware Optionen nicht mehr. Beim Einspielen eines Bahnhofs bleiben die WLAN-Daten erhalten.
- **Start als App (7.18 und 7.19):** Ist die Oberfläche in Chrome, Edge oder Safari als App „MobaLedLib Studio“ installiert, öffnet das Programm beim Start diese App. Unter Windows gilt jetzt auch die Umgebungsvariable `MLL_BROWSER`.
- **Sicherheit (7.17, Issues 523 bis 525):** „Einstellungen übernehmen“ übernimmt Erweiterungen aus der ZIP-Datei nur noch mit einem Haken. Einstellungen und Updates können keine Dateien außerhalb des Programms mehr ändern oder löschen.
- **Geprüft:** Von Harold unter Windows: Änderungs-ZIP über das Menü, Firmware auf den Pico und das schnelle Update beim Wechsel zwischen zwei Blättern (7.16). Ein Tester hat das Verbinden der LM Pro am Raspberry Pi 400 bestätigt. Die Firmware lässt sich für Nano, Pico, ESP32 und ESP32-S3 übersetzen (17 von 17 Varianten). Harold hat 7.17 mit Nano, ESP32 und Pico geprüft (Setup übertragen), dazu das Bearbeiten bei ausgeblendeten Zeilen und die Zeiteingabe im Timeline Editor. Die übrigen Korrekturen aus 7.17 sind nur mit automatischen Tests geprüft.
- Die App-Suche (7.19) ist mit Chrome unter Windows 11 geprüft, noch nicht mit Edge, unter Linux und auf dem Mac.
- Die Änderungen in 7.16, 7.18 und 7.19 stammen von Jürgen (Jueff), 7.17 geht auf seine Durchsicht des Programmcodes zurück.

**Neu seit 7.02 (7.03 bis 7.13), fünftes Test-Release V4.1.0:**
- **Firmware neu übertragen (7.07 bis 7.13):** Nach dem Update bitte auf alle Geräte einmal „Setup übertragen“. ESP32 und Pico übertragen dabei einmal die ganze Firmware, auch mit dem schnellen Update. Das erste Übertragen braucht Internet und dauert länger, weil PlatformIO die Bibliotheken einmal neu lädt. Wer von V4.0.1, 6.77 oder 6.81 kommt, überträgt auch auf den Sicherungsverteiler PRO neu; gespeicherte Schaltzustände können danach einmal falsch sein, dann bitte einmal neu schalten. Wer zu einer älteren Version von MobaLedLib Studio zurückgeht, überträgt mit ihr ebenfalls noch einmal.
- **DCC-Arduino aktualisieren (7.12):** „Taste losgelassen selbst erzeugen“ steht jetzt auf Automatisch und wird vom DCC-Arduino erledigt, nicht mehr von der LichtMaschine. Mit dem alten Programm auf dem DCC-Arduino können Tasten gedrückt bleiben, wenn die Zentrale das Loslassen nicht meldet. Bitte das angebotene Update installieren. Mit der Arduino IDE kommt das Angebot nicht: dann in den Hardware Optionen, Reiter DCC Arduino, „DCC Programm installieren“ drücken.
- **Umfang:** Gegenüber dem vierten Test-Release (7.02) sind 22 Dateien neu, 97 geändert und 2 gelöscht. Gegenüber V4.0.1 sind 243 Dateien gelöscht (31 davon gibt es weiter, nur in anderer Schreibweise), 164 neu und 279 inhaltlich geändert, von jetzt insgesamt 2559.
- **Rückfrage beim Update:** Das Update von V4.0.1 löscht über 200 Dateien des alten Programms (unter Windows und auf dem Mac rund 210, unter Linux rund 240) und fragt vorher nach. Bitte „Ja, … Dateien löschen und aktualisieren“ wählen, vorausgewählt ist „Abbrechen“. Die eigene Konfiguration bleibt erhalten. Vom Test-Release 7.02 aus kommt diese Rückfrage nicht.
- **Virenscanner:** Das Update von V4.0.1 ändert und löscht in kurzer Zeit mehrere hundert Dateien. Manche Virenscanner halten das für Ransomware und warnen. Kommt die Warnung genau während des Updates und nennt sie MobaLedLib Studio oder Python und den Programmordner, kann der Vorgang zugelassen werden.
- **Schutz vor Datenverlust (7.03, Issues 416 bis 419):** Strg+S und die Zwischensicherung umfassen auch die Muster des Timeline Editors. Scheitert das Speichern, meldet das Programm es, und der letzte Stand bleibt erhalten. Beschädigte Tabellen und Einstellungen werden gemeldet und aufgehoben statt überschrieben.
- **Beenden und Hochladen (7.04 und 7.05):** Läuft noch ein Vorgang, fragt das Programm vor dem Beenden, dem Neustart und dem Update nach. Ein geschlossenes Browserfenster lässt kein zweites Hochladen mehr zu. „Abbrechen“ bei der Frage zum rechten Arduino bricht das Hochladen wirklich ab.
- **Netzzugriff (7.06, Issues 421 und 431):** Fremde Webseiten können die Oberfläche nicht mehr ansprechen. IP-Adresse, Rechnername und Namen im Heimnetz gehen wie bisher, eigene Namen (zum Beispiel für einen Reverse Proxy) stehen unter Einstellungen → Netzzugriff → Weitere Namen. Ein zweites Programm mit demselben Datenordner startet nicht mehr.
- **Einstellungen sichern (7.06, Issue 435):** OTA-Passwörter kommen nur noch mit einem Haken in die Datei.
- **Firmware (7.07, Issues 422 und 439 bis 443):** Sehr viele Schalter oder LED-Variablen halten die LichtMaschine nicht mehr an. Viele Tonbefehle kurz nacheinander stören die Konfiguration nicht mehr. ESP32 und Pico berichtigen eine falsche Erkennung bei „Taste losgelassen“ selbst. Der Nano speichert je Zeile höchstens 8 Ein/Aus-Eingänge, darauf weist das Programm jetzt hin.
- **Feste Bibliotheken (7.08 und 7.09, Issue 454):** Die Bibliotheken für die Firmware werden immer im selben, geprüften Stand geladen.
- **LEDs der Hauptplatine (7.10, Issue 488):** Statt der Nummer geht auch ein Pin-Name wie `KEY80_P1`, auf ESP32 und Pico auch `GPIO17`. Der Pin wird zum Ausgang, dort darf kein Taster angeschlossen sein.
- **Schnelles Update (7.10):** Beim ersten Eingang mit Adresse oder gespeichertem Zustand übertragen ESP32 und Pico nur noch die Konfiguration.
- **Mehrere Browserfenster (7.10):** „Verbinden“ und die Einstellungen des Blatts gelten für das Fenster, in dem man gerade arbeitet.
- **ESP32 mit CH340 oder FTDI (7.11, Issue 290):** Mit einem neuen Haken in den Hardware Optionen findet die Gerätesuche auch diese Platinen. Er gilt je Blatt und ist aus.
- **Rechter Arduino (7.12):** Die Hardware Optionen zeigen seine Version (DCC, Selectrix, LNet). Ist sein Programm veraltet, bietet das Studio das Aktualisieren an.
- **ESP32 und WLAN (7.13, Issues 479, 480 und 490):** „WLAN über USB einrichten“ zeigt, mit welchem WLAN der ESP32 schon verbunden ist. Der Knopf „ESP32-Firmware über WLAN hochladen“ steht jetzt im Fenster „Firmware installieren“. Die minimale Firmware lässt sich auch auf einen leeren ESP32 übertragen.
- **USB-Anschluss (7.13, Issues 330 und 487):** Fehlt unter Linux das Recht auf den Anschluss, sagt das Programm das und nennt den Befehl. Gestörte Übertragungen lösen keine falschen Belegtmeldungen mehr aus.
- **Geprüft:** Hochladen und Verbinden mit Nano, ESP32 und Pico, „WLAN über USB einrichten“ und das schnelle Update nach der ersten DCC-Adresse von Harold. Die Firmware lässt sich für Nano, Pico, ESP32 und ESP32-S3 übersetzen (17 von 17 Varianten). Das Update von V4.0.1 und 7.02 ist unter Linux nachgestellt. Den rechten Arduino hat Jürgen mit zwei Nanos geprüft, vor dem Zusammenführen mit den anderen Änderungen. Noch zu prüfen: rechter Arduino mit DCC, Selectrix und LNet, Zugriff vom iPad, ESP32 mit CH340 oder FTDI, ESP32-S3, Zugzielanzeiger, Sicherungsverteiler PRO und die Neuinstallation unter Windows, Linux und auf dem Mac (Checkliste, Punkte zu 7.03 bis 7.13).
- Die meisten Änderungen in 7.10 bis 7.12 stammen von Jürgen (Jueff), 7.03 bis 7.09 gehen vor allem auf seine Durchsicht des Programmcodes zurück.

**Neu seit 6.94 (6.95 bis 7.02), viertes Test-Release V4.1.0:**
- **USB oder WLAN je Blatt (7.01, Issue 65):** Beim ESP32 mit WLAN steht die Wahl in den Hardware Optionen, Reiter WLAN (OTA). Das Programm fragt nicht mehr bei jedem Verbinden und Hochladen. Vorhandene Blätter fragen einmal, neue stehen auf USB. Das Hochladen wechselt nicht von selbst von WLAN auf USB. Nicht gespeicherte Änderungen im Reiter fragt das Programm beim Schließen ab.
- **Mehrere LichtMaschinen im WLAN (7.00, Issue 288):** Ein neues Blatt bekommt einen eigenen Namen wie `mobaledlib-3F2A`, vorhandene Namen bleiben. Antwortet eine andere LichtMaschine als beim letzten Hochladen, fragt das Programm vor dem Hochladen über WLAN nach.
- **Hochladen über WLAN (6.96):** Der Fortschritt ist zu sehen, und die Übertragung lässt sich abbrechen.
- **Meldungen beim ESP32 mit WLAN (6.98 und 6.99):** Ein falsches Gerät, ein nicht erreichbarer ESP32 und ein falsches OTA-Passwort werden vor dem Kompilieren gemeldet. Scheitert das Kompilieren oder Hochladen, nennt eine Meldung die Ursache und Hilfen. Nach „Vorgang abbrechen“ kommt keine Fehlermeldung mehr.
- **ESP32-S3 (6.98):** Ist im Blatt WLAN eingeschaltet und ein ESP32-S3 angeschlossen, wird die passende Firmware übertragen (ohne WLAN).
- **Verbinden nach dem Hochladen (7.02):** Über USB verbindet sich das Programm schneller wieder mit der LichtMaschine.
- **PlatformIO und Zugzielanzeiger (6.96 und 6.97):** Mit einem gemeinsamen Arbeitsordner (`PLATFORMIO_WORKSPACE_DIR`) stören sich LichtMaschine und Zugzielanzeiger nicht mehr. PlatformIO wird auch in `C:\.platformio` gefunden. Umlaute in Ordnernamen erscheinen richtig.
- **Selectrix (7.02):** Der Hilfetext zum Steuereingang erscheint wieder in der gewählten Sprache.
- **Für Entwickler (6.95 bis 6.99):** Alle Wege zum Hochladen benutzen dieselben Programmteile. Mit nachgebildeten Geräten lassen sich Geräteauswahl und Hochladen unter Windows ohne Hardware prüfen (`fakedevice.md`).
- Die Änderungen in 6.95 und 7.02 stammen von Jürgen (Jueff).

**Neu seit 6.81 (6.82 bis 6.94), drittes Test-Release V4.1.0:**
- **Ohne Excel-Datei (6.91 bis 6.93, Issues 400 bis 404):** Alle Tabellen kommen jetzt aus CSV-Dateien. Das Update entfernt die mitgelieferte `Prog_Generator_MobaLedLib.xlsm`. „Importieren v. altem Programm“ mit der eigenen Excel-Datei geht weiter. Makros stehen in einer Datei (`Lib_Macros.csv`), alle Übersetzungen ebenfalls (`Languages.csv`). Erweiterungen erscheinen nicht mehr doppelt.
- **Timeline Editor (6.90, von moosbewohner):** Er reagiert schneller, prüft Zeiteingaben (höchstens 17 Minuten) und fragt, bevor ausgefüllte Kanalzeilen entfernt werden. Der Multiplexer rechnet lange Zeiten richtig.
- **Rechter Arduino (6.87 und 6.88, Issue 282):** Ein Knopf „DCC Programm installieren“ (ebenso für Selectrix und LNet) öffnet die Geräteauswahl und lädt sofort hoch. Danach wird nach dem Umstecken die LichtMaschine übertragen.
- **Schnelles Update bei ESP32 und Pico (6.85 und 6.89, Issue 383):** Die Konfiguration kommt nach dem Übertragen der Firmware zuverlässiger an. Zahlen einer Erweiterung, zum Beispiel die Uhrzeiten des Zeitplans, werden in wenigen Sekunden übertragen.
- **Gespeicherte Schaltzustände (6.85, 6.88 und 6.89, Issues 324 und 335):** ESP32 und Pico merken sich auch Schalter mit mehr als 8 Stellungen und Eingangskanäle über 255 richtig und schreiben gesammelt. Nach dem Schalten bitte bis zu 10 Sekunden warten, bevor der Strom abgeschaltet wird. Am Nano klappt es auch mit mehr als 14 Tastern oder Schaltern in einer Zeile.
- **Effekte und Eingänge (6.83, Issues 319, 321 bis 323 und 327):** RandMux mit `RF_NOT_SAME` hält die LichtMaschine nicht mehr an. Beim Feuer leuchten auch ab 9 LEDs alle LEDs, bestehende Feuer sehen dadurch etwas anders aus. Am Pico funktioniert der Helligkeitssensor zusammen mit Analogtastern. Am ESP32 stimmt die Kabelerkennung von LNet an jedem Pin.
- **Dauerbetrieb und DMX (6.88, Issues 326 und 373):** Sound-Module, Tag/Nacht-Zeitgeber und Status-LED arbeiten auch nach mehr als 49 Tagen ohne Neustart richtig. DMX am ESP32 verfälscht die letzten Kanäle nicht mehr.
- **Prüfungen vor dem Hochladen (6.88 und 6.89, Issue 381):** Reichen die LEDs einer Zeile über die letzte LED hinaus oder ist die Konfiguration fehlerhaft, kommt eine Meldung, und es wird nicht hochgeladen. Der Bootloader des Nano wird immer geprüft.
- **Geräte und Fenster (6.85 bis 6.88, Issues 329 und 334):** Die Geräteauswahl zeigt die Typen schneller. Ein getauschtes Gerät am selben Anschluss wird neu geprüft. Am Mac wird der Bootloader des Nano erkannt. Zwei Browserfenster können nicht mehr gleichzeitig übertragen, das Fenster „Kompilieren und Hochladen“ lässt sich in der Größe ändern.
- **Sicherungsverteiler PRO (6.86):** Der Gesamtstrom überschreibt den Namen des Netzteils im Display nicht mehr.
- **Pico über WLAN (6.84, Issue 332):** Die Unterstützung ist entfernt. Alte Dateien stellt das Programm auf den Pico am USB-Anschluss um. Der ESP32 über WLAN bleibt.
- Die meisten Änderungen stammen von Jürgen (Jueff), die am Timeline Editor von moosbewohner.

**Neu seit 6.77 (6.78 bis 6.81), zweites Test-Release V4.1.0:**
- **Hochladen und Verbinden (6.79 bis 6.81, Issue 333):** Unter Windows beendet sich das Programm bei Vorgängen über 25 Sekunden nicht mehr ohne Meldung. Eine mögliche Ursache für Abstürze beim Verbinden, Trennen und Beenden ist behoben. „Verbindung verloren“ erscheint beim Hochladen nicht mehr fälschlich, ein Doppelklick auf „Setup übertragen“ stört nicht mehr.
- **Geräteauswahl (6.78 bis 6.80, Issue 328):** Beim Nano steht der Bootloader (alt, neu oder full) sofort in der Liste, ESP32 und ESP32-S3 werden ohne Neustart erkannt. Beides gilt, sobald die neue Firmware übertragen ist. Der Gerätetyp ist überall im Programm gleich. Leere Schnittstellen (`/dev/ttyS…`) erscheinen unter Linux nicht mehr.
- **Serieller Monitor (6.78):** „Reset auslösen“ startet jetzt auch den Pico neu.
- **Nano (6.78):** Rund 1 kByte mehr Platz für die eigene Konfiguration.
- **XPattern mit Enable (6.78, Issue 320):** Ist der Enable-Eingang aus, stört das XPattern die folgenden Funktionen nicht mehr.
- **ESP32 und Pico (6.78, Issues 325 und 336):** Ein Stromausfall beim schnellen Update löscht die Konfiguration nicht mehr. Zufällige Effekte laufen nicht mehr nach jedem Einschalten gleich ab.
- **Sicherungsverteiler PRO (6.78):** Das Programm braucht deutlich weniger Speicher. Nach dem Identifizieren zeigen die LEDs sofort wieder den richtigen Zustand.
- Die meisten Änderungen stammen von Jürgen (Jueff).

**Neu seit 6.61 (6.62 bis 6.77), erstes Test-Release V4.1.0:**
- **Aufgeräumt (6.62 bis 6.71 und 6.73 bis 6.75, Issues 241 und 234):** Die alte Fenstertechnik (Tk) aus der Zeit vor der Weboberfläche ist entfernt, der Programmcode ist auf mehrere Dateien verteilt. Aussehen und Bedienung bleiben gleich.
- **Farbtest (6.76 und 6.77):** Mit verbundener LichtMaschine reagieren Farbtest, Servo Test und der Wechsel zwischen den Reitern schneller. Der Farbkreis staut sich auf langsamen Rechnern nicht mehr.
- **Blatt duplizieren (6.72):** Die Tabelle zeigt danach immer die Kopie.
- **Timeline Editor (6.65):** Beim Export verschwindet das Hinweisband der Zeilenauswahl nach „Abbrechen“.
- **Python:** Python 3.10 wird in V4.1.0 weiter unterstützt. Eine spätere Version wird Python 3.11 oder neuer brauchen.
- **Version der Bibliothek:** Die Bibliothek MobaLedLib bleibt bei 3.6.0, deshalb steht im Programm und in der Startmeldung der LichtMaschine weiter 3.6.0.

Ältere Änderungen: siehe HOC_Anwender.md.

Ältere Änderungen: siehe HOC_Anwender.md.
