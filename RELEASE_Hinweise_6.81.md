Datei-Version: 1.49 (2026-12-26) - RELEASE_Hinweise_6.81.md
Gilt für MobaLedLib Studio 6.81 (Test-Release V4.1.0)

# MobaLedLib Studio 6.81 (Test-Release V4.1.0)

Anhänge dieses Releases: `webmobaledlib.zip` (Programm, mit `zip_erstellen.bat` Version 1.12 gebaut, `ROOT_IN_ZIP=1`), `START_HIER.txt` (erste Schritte), `ANLEITUNG_Installation.pdf` (Anleitung, Version 6.81) und `BETATEST_Checkliste.pdf` (Checkliste für Betatester, Version 4.99).
Installation: siehe `START_HIER.txt` und den Schnellstart der Anleitung. Aktualisieren: Menü **Hilfe → Update Testversion ...** und `test_V4.1.0-6.81` auswählen (das normale Update bietet Test-Releases nicht an), danach das Programm **neu starten** und die Seite mit Strg+F5 neu laden.

## Wichtig beim Aktualisieren

- **Update von 3.92 oder älter:** Das ZIP enthält ab diesem Release `START_HIER.txt` im obersten Ordner. Der Update-Code bis 3.92 weist so ein ZIP ab („Das ZIP enthält nicht den Ordner python …“). Wer 3.92 oder älter hat, aktualisiert zuerst auf 3.93 und dann auf 4.33, oder lädt das ZIP von Hand (siehe Anleitung, Kapitel 7).
- **Nach dem Update das Programm neu starten** und die Seite neu laden. Oben darf keine rote Meldung stehen.
- **Neues Programmsymbol (4.10):** Für die Verknüpfung auf dem Desktop den Installer noch einmal ausführen.

## Neu seit Version 6.61 (bis 6.81)

**Neu seit 6.77 (6.78 bis 6.81), zweites Test-Release V4.1.0:**
- **Firmware neu übertragen (6.78):** Die Firmware ist geändert. Nach dem Update bitte einmal „Setup übertragen“, das ganze Programm wird dabei neu hochgeladen. Wer danach zu einer älteren Version von MobaLedLib Studio zurückgeht, überträgt mit ihr ebenfalls noch einmal: Ältere Versionen kennen die neue Kennung des ESP32 nicht.
- **Umfang:** Gegenüber dem ersten Test-Release (6.77) sind 12 Dateien neu und 46 geändert, gelöscht ist keine. Gegenüber V4.0.1 sind 167 Dateien gelöscht, 83 neu und 195 geändert, von jetzt insgesamt 2499.
- **Rückfrage beim Update:** Das Update von V4.0.1 löscht 167 Dateien des alten Programms und fragt vorher nach. Bitte „Ja, 167 Dateien löschen und aktualisieren“ wählen, vorausgewählt ist „Abbrechen“. Die eigene Konfiguration bleibt erhalten. Von 6.77 aus kommt diese Rückfrage nicht.
- **Virenscanner:** Das Update von V4.0.1 ändert und löscht in kurzer Zeit über 400 Dateien. Manche Virenscanner halten das für Ransomware und warnen. Kommt die Warnung genau während des Updates und nennt sie MobaLedLib Studio oder Python und den Programmordner, kann der Vorgang zugelassen werden.
- **Hochladen und Verbinden (6.79 bis 6.81, Issue 333):** Unter Windows beendet sich das Programm bei Vorgängen über 25 Sekunden nicht mehr ohne Meldung. Eine mögliche Ursache für Abstürze beim Verbinden, Trennen und Beenden ist behoben. „Verbindung verloren“ erscheint beim Hochladen nicht mehr fälschlich, ein Doppelklick auf „Setup übertragen“ stört nicht mehr.
- **Geräteauswahl (6.78 bis 6.80, Issue 328):** Beim Nano steht der Bootloader (alt, neu oder full) sofort in der Liste, ESP32 und ESP32-S3 werden ohne Neustart erkannt. Beides gilt, sobald die neue Firmware übertragen ist. Der Gerätetyp ist überall im Programm gleich. Leere Schnittstellen (`/dev/ttyS…`) erscheinen unter Linux nicht mehr.
- **Serieller Monitor (6.78):** „Reset auslösen“ startet jetzt auch den Pico neu.
- **Nano (6.78):** Rund 1 kByte mehr Platz für die eigene Konfiguration.
- **XPattern mit Enable (6.78, Issue 320):** Ist der Enable-Eingang aus, stört das XPattern die folgenden Funktionen nicht mehr.
- **ESP32 und Pico (6.78, Issues 325 und 336):** Ein Stromausfall beim schnellen Update löscht die Konfiguration nicht mehr. Zufällige Effekte laufen nicht mehr nach jedem Einschalten gleich ab.
- **Sicherungsverteiler PRO (6.78):** Das Programm braucht deutlich weniger Speicher. Nach dem Identifizieren zeigen die LEDs sofort wieder den richtigen Zustand.
- **Geprüft:** Hochladen und Verbinden mit einem Uno unter Windows von Harold. Noch zu prüfen: Nano, ESP32, ESP32-S3, Pico und Sicherungsverteiler PRO mit der neuen Firmware (Checkliste, Punkte zu 6.78 bis 6.81) und die Neuinstallation unter Windows, Linux und auf dem Mac.
- Die meisten Änderungen stammen von Jürgen (Jueff).

**Neu seit 6.61 (6.62 bis 6.77), erstes Test-Release V4.1.0:**
- **Aufgeräumt (6.62 bis 6.71 und 6.73 bis 6.75, Issues 241 und 234):** Die alte Fenstertechnik (Tk) aus der Zeit vor der Weboberfläche ist entfernt, der Programmcode ist auf mehrere Dateien verteilt. Aussehen und Bedienung bleiben gleich.
- **Farbtest (6.76 und 6.77):** Mit verbundener LichtMaschine reagieren Farbtest, Servo Test und der Wechsel zwischen den Reitern schneller. Der Farbkreis staut sich auf langsamen Rechnern nicht mehr.
- **Blatt duplizieren (6.72):** Die Tabelle zeigt danach immer die Kopie.
- **Timeline Editor (6.65):** Beim Export verschwindet das Hinweisband der Zeilenauswahl nach „Abbrechen“.
- **Python:** Python 3.10 wird in V4.1.0 weiter unterstützt. Eine spätere Version wird Python 3.11 oder neuer brauchen.
- **Version der Bibliothek:** Die Bibliothek MobaLedLib bleibt bei 3.6.0, deshalb steht im Programm und in der Startmeldung der LichtMaschine weiter 3.6.0.

Ältere Änderungen: siehe HOC_Anwender.md.
