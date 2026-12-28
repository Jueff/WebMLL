Datei-Version: 1.50 (2026-12-28) - RELEASE_Hinweise_6.94.md
Gilt für MobaLedLib Studio 6.94 (Test-Release V4.1.0)

# MobaLedLib Studio 6.94 (Test-Release V4.1.0)

Anhänge dieses Releases: `webmobaledlib.zip` (Programm, mit `zip_erstellen.bat` Version 1.12 gebaut, `ROOT_IN_ZIP=1`), `START_HIER.txt` (erste Schritte), `ANLEITUNG_Installation.pdf` (Anleitung, Version 6.94) und `BETATEST_Checkliste.pdf` (Checkliste für Betatester, Version 5.02).
Installation: siehe `START_HIER.txt` und den Schnellstart der Anleitung. Aktualisieren: Menü **Hilfe → Update Testversion ...** und `test_V4.1.0-6.94` auswählen (das normale Update bietet Test-Releases nicht an), danach das Programm **neu starten** und die Seite mit Strg+F5 neu laden.

## Wichtig beim Aktualisieren

- **Update von 3.92 oder älter:** Das ZIP enthält ab diesem Release `START_HIER.txt` im obersten Ordner. Der Update-Code bis 3.92 weist so ein ZIP ab („Das ZIP enthält nicht den Ordner python …“). Wer 3.92 oder älter hat, aktualisiert zuerst auf 3.93 und dann auf 4.33, oder lädt das ZIP von Hand (siehe Anleitung, Kapitel 7).
- **Nach dem Update das Programm neu starten** und die Seite neu laden. Oben darf keine rote Meldung stehen.
- **Neues Programmsymbol (4.10):** Für die Verknüpfung auf dem Desktop den Installer noch einmal ausführen.

## Neu seit Version 6.61 (bis 6.94)

**Neu seit 6.81 (6.82 bis 6.94), drittes Test-Release V4.1.0:**
- **Firmware neu übertragen (6.83 bis 6.89):** Die Firmware ist geändert. Nach dem Update bitte einmal „Setup übertragen“. ESP32 und Pico übertragen dabei einmal die ganze Firmware, auch mit dem schnellen Update. Gespeicherte Schaltzustände können danach einmal falsch sein, dann bitte einmal neu schalten. Wer danach zu einer älteren Version von MobaLedLib Studio zurückgeht, überträgt mit ihr ebenfalls noch einmal. Beim Sicherungsverteiler PRO das Setup in seinem eigenen Reiter ebenfalls neu übertragen.
- **Umfang:** Gegenüber dem zweiten Test-Release (6.81) sind 41 Dateien neu, 140 geändert und 16 gelöscht. Gegenüber V4.0.1 sind 183 Dateien gelöscht, 124 neu und 253 geändert, von jetzt insgesamt 2524.
- **Rückfrage beim Update:** Das Update von V4.0.1 löscht 183 Dateien des alten Programms und fragt vorher nach. Bitte „Ja, 183 Dateien löschen und aktualisieren“ wählen, vorausgewählt ist „Abbrechen“. Die eigene Konfiguration bleibt erhalten. Von 6.77 und 6.81 aus kommt diese Rückfrage nicht.
- **Virenscanner:** Das Update von V4.0.1 ändert und löscht in kurzer Zeit über 500 Dateien. Manche Virenscanner halten das für Ransomware und warnen. Kommt die Warnung genau während des Updates und nennt sie MobaLedLib Studio oder Python und den Programmordner, kann der Vorgang zugelassen werden.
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
- **Geprüft:** Hochladen auf Nano und ESP32 von Harold. Die Firmware lässt sich für Nano, Pico, ESP32 und ESP32-S3 übersetzen (17 von 17 Varianten), das Update von 6.81 und V4.0.1 ist unter Linux nachgestellt. Noch zu prüfen: ESP32-S3, Pico, Sicherungsverteiler PRO und die einzelnen Änderungen an der Hardware (Checkliste, Punkte zu 6.83 bis 6.94) und die Neuinstallation unter Windows, Linux und auf dem Mac.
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
