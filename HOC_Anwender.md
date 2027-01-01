Datei-Version: 1.337 (2027-01-01) - HOC_Anwender.md
Stand: Version 7.38

# MobaLedLib Studio: Änderungen (Kurzfassung)

Enthält die Versionen ab 6.00. Neueste Version oben.

## Version 7.38 (2027-01-01): Hinweis auf den CH340-Treiber

Korrekturen:
- Windows: Lässt sich ein Nano mit dem USB-Chip CH340 wegen eines zu neuen Treibers nicht ansprechen, sagt das Programm das jetzt und nennt die Abhilfe. Bisher hieß es beim Übertragen, ein anderes Programm benutze den Anschluss.

## Version 7.37 (2027-01-01): Sicherheit bei Bildern in Mappen

Korrekturen:
- Über eine präparierte Mappe konnten angemeldete Benutzer fremde Dateien des Rechners lesen. Jetzt werden nur noch Bilder angezeigt.
- Kleine Korrekturen im Simulator und im Testcode der Bibliothek. „Setup übertragen“ ist dafür nicht nötig.

## Version 7.36 (2027-01-01): Farben von Feuer und Kamin, Simulator mit PlatformIO

Korrekturen:
- Pico und Simulator: Feuer und Kamin zeigen die richtigen Farben (Rot, Orange, Gelb) statt Grün und Blau. Damit das am Pico wirkt, einmal „Setup übertragen“.
- „Setup simulieren“ verlangt mit PlatformIO nicht mehr nach der Arduino IDE. Fehlende Werkzeuge werden einmalig installiert.

## Version 7.35 (2027-01-01): Sicherheitslücke geschlossen

Korrekturen:
- Über die Adresse der App-Symbole ließen sich in den Versionen 7.28 bis 7.34 fremde Dateien des Rechners lesen. Das geht nicht mehr. Bitte aktualisiere, wenn du eine dieser Versionen benutzt.

## Version 7.34 (2026-12-31): Goto-Muster und PingPong

Korrekturen:
- Goto-Muster zeigen bei einem Wert ohne passende Startmarke keine zufälligen Farben mehr.
- PingPong-Muster mit mehr als 128 Zuständen zeigen alle Zustände. Sie laufen dann nur vorwärts und beginnen von vorn.
- Damit das wirkt, einmal „Setup übertragen“.

## Version 7.33 (2026-12-31): Pico Zero und MoLLi erkennen

Neue Funktionen:
- Pico Zero und MoLLi zeigen sich beim Auswählen des COM-Ports mit der RGB-LED auf der Platine (gelb, weiß, blau), die MoLLi auch mit der LED am LED-Bus 0.
- Damit das wirkt, einmal „Setup übertragen“.

Korrekturen:
- Die auf der Startseite gewählte LichtMaschine wird jetzt im Blatt gespeichert.

## Version 7.32 (2026-12-31): Frage „Überlappende Kanäle“

Korrekturen:
- Beim Bearbeiten einer vorhandenen Zeile kommt die Frage „Überlappende Kanäle entdeckt“ nicht mehr, wenn die Kanäle gleich bleiben. Deine frühere Antwort bleibt erhalten.
- Bei Makros mit mehr als drei Kanälen, zum Beispiel dem Baustellenlicht 3-15x, kommt die Frage nicht mehr. Jede Zeile bekommt dort eigene LEDs.

## Version 7.31 (2026-12-31): Baustellenlicht 3-15x

Korrekturen:
- Baustellenlicht 3-15x: Beim Öffnen zeigt der Dialog wieder die Werte der Zeile, auch die Zahl der LEDs.
- Baustellenlicht 3-15x: Eine eingetragene, kopierte oder duplizierte Zeile behält ihre Adresse.
- Baustellenlicht 3-15x: Die Pause zwischen zwei Lichtern geht nicht mehr verloren.
- Fehlen in einer vorhandenen Zeile Adresse oder LEDs: Zeile einmal öffnen, mit OK bestätigen und die Adresse eintragen.

## Version 7.30 (2026-12-31): LEDs laufen beim Empfang weiter

Korrekturen:
- LichtMaschine Pro und Pico: Ein einzelnes Zeichen `~` auf der seriellen Schnittstelle oder über WLAN hält die LEDs nicht mehr an.
- Damit das wirkt, einmal „Setup übertragen“.

## Version 7.29 (2026-12-31): Zellbereiche, Timeline Editor und Soundmodul Pro

Neue Funktionen:
- Programm Generator und Timeline Editor: Mehrere Zellen lassen sich wie in Excel mit der Maus markieren, gemeinsam kopieren, einfügen, löschen und über das kleine Quadrat unten rechts ausfüllen. Zahlenreihen laufen dabei weiter.
- Ganze Zeilen markierst du über die Zeilennummer. Strg oder Umschalt mit einem Klick auf eine Zelle markiert jetzt Zellen.
- Timeline Editor: Bilder lassen sich per Rechtsklick an einer bestimmten Spalte einfügen und zusammen mit allen folgenden nach rechts verschieben.
- Timeline Editor: Eigene Beschreibungen können formatiert werden (fett, kursiv, Listen).
- Soundmodul Pro: Neues Makro für bis zu drei Soundmodule an einer LED-Nummer, für ESP32 und Pico.

Korrekturen:
- Timeline Editor: Beschreibung und Muster-Ausgabe nutzen die volle Breite, lange Ausgaben werden umgebrochen. Zeiten wie „500 s“ werden richtig übernommen.
- Servo mit 5 Positionen: Die eingestellte Zeit für die Bewegung wirkt jetzt (bisher immer 10 Sekunden).
- Raspberry Pico und Simulator: Zufallswerte rechnen wie auf Nano und ESP32, zum Beispiel bei Kerzen mit einem Farbbereich über Rot hinweg.
- DCC Arduino (1.63): Kommen sehr viele Schaltbefehle auf einmal, gehen nicht mehr alle wartenden Befehle verloren. Dafür den DCC Arduino einmal aktualisieren.
- Simulator: Er belegt beim wiederholten Simulieren nicht mehr immer mehr Speicher.
- Beim nächsten „Setup übertragen“ wird einmal das ganze Programm übertragen.

## Version 7.28 (2026-12-31): Als App installieren

Neue Funktionen:
- Knopf „Als App installieren“ oben rechts neben „Vollbild“, dazu ein Eintrag im Menü „Hilfe“. In Chrome und Edge öffnet er das Installationsfenster des Browsers, dort genügt ein Klick.
- Bietet der Browser das nicht an (zum Beispiel Firefox, Safari oder ein iPad), zeigt das Programm eine kurze Anleitung für diesen Browser.
- Der Knopf verschwindet, sobald die App installiert ist. Er lässt sich auch ausblenden.

## Version 7.27 (2026-12-30): Firmware

Korrekturen:
- ESP32 im WLAN: Geht der PC in den Ruhezustand, lässt sich der ESP32 nach etwa 30 Sekunden wieder verbinden. Bisher half nur ein Neustart.
- Raspberry Pico: Soundbefehle kommen zuverlässiger an.
- Tag/Nacht-Uhr: Nach einem Farbtest läuft sie normal weiter, statt die Zeit im Zeitraffer nachzuholen.
- Damit diese drei Korrekturen wirken, einmal „Setup übertragen“.

## Version 7.26 (2026-12-30): Update-Tests und feste Versionen

Korrekturen:
- Hochladen: Die Software zum Übersetzen hat jetzt überall denselben geprüften Stand. Beim ersten Hochladen auf Nano oder Pico wird sie einmal neu geladen, dafür ist Internet nötig.
- Installation unter Arch und Manjaro: Der Zugriff auf die USB-Anschlüsse wird richtig eingerichtet.

## Version 7.25 (2026-12-30): Bedienung und Meldungen

Korrekturen:
- Hochladen: Kann PlatformIO etwas nicht herunterladen, sagt die Meldung das jetzt. Unter Windows gelingt der Download auch, wenn ein Virenscanner oder das Firmennetz den Internetverkehr prüft.
- Startseite: Die Kachel „Uno“ stellt den Arduino Uno ein.
- Goto-Aktivierung im Timeline Editor: Zeiten mit Komma wie „1,5 Sek“ werden richtig übernommen.
- Makrodialog: Der LM-Ausgang lässt sich nur noch von 0 bis 9 einstellen. Kommazahlen an der falschen Stelle werden gemeldet.
- Zugzielanzeiger: Ist eine Datei beschädigt, steht im Reiter, welche, und die letzte Sicherung lässt sich einsetzen.
- Update: Klappt der Neustart nicht, bleiben die Knöpfe im Fenster bedienbar.

## Version 7.24 (2026-12-30): Verbindung

Korrekturen:
- Verbindung: Wird das USB-Kabel abgezogen, während Daten gesendet werden, verbindet sich das Programm nach dem Einstecken von selbst wieder.
- Während des Hochladens nehmen DCC-Keyboard, Z21-Simulator, Testtasten und serieller Monitor dem Hochladen den Anschluss nicht mehr weg.
- Servo Test und Sound Test arbeiten nach einer kurzen Unterbrechung zum Browser weiter, zum Beispiel auf dem Tablet.

## Version 7.23 (2026-12-30): Speichern und Rückgängig

Korrekturen:
- Tabelle: Beim Verschieben von Zeilen gehen Farben und Zeilenhöhen mit.
- Rückgängig nimmt keine Änderungen mehr zurück, die nach dem letzten Schritt dazugekommen sind. Strg+Z wirkt nur noch im Programm Generator.
- Speichern: Lassen sich die Einstellungen nicht speichern, kommt eine Meldung.
- „Beenden ohne Speichern“ nach dem Wiederherstellen einer Sicherung lässt auch die Muster des Timeline Editors unverändert.
- Multiplexer: Änderungen werden erst mit „Übernehmen“ gespeichert.

## Version 7.22 (2026-12-30): Spaltenbreiten folgen der Fenstergröße

Neue Funktionen:
- Die Spalten im Programm Generator passen sich sofort an, wenn du die Größe des Fensters änderst.

Korrekturen:
- Von Hand gezogene Spaltenbreiten gehen in einem schmalen Fenster nicht mehr verloren.

## Version 7.21 (2026-12-30): Fenster nach dem Beenden schließen

Neue Funktionen:
- Nach „Beenden“ schließt sich das Fenster der Browser-App von selbst. Im normalen Browser gibt es den Knopf „Diese Seite schließen“.

## Version 7.20 (2026-12-30): Start über das angeheftete Symbol

Neue Funktionen:
- Die Browser-App zeigt „MobaLedLib Studio läuft nicht“, wenn das Programm nicht gestartet ist. Unter Windows startest du es dort mit dem Knopf „Starten“, auch über ein an die Taskleiste angeheftetes Symbol.

Korrekturen:
- Timeline Editor: Beim Speichern bleibt die eingestellte Kanalzahl erhalten. Stehen Werte in weiteren Kanälen, kommt ein Hinweis.
- Windows: Mit der Option --no-browser öffnet sich auch dann kein Fenster, wenn das Programm schon läuft.

## Version 7.18 und 7.19 (2026-12-30): Start als Browser-App

Neue Funktionen:
- Hast du die Oberfläche in Chrome, Edge oder Safari als App „MobaLedLib Studio“ installiert, öffnet das Programm beim Start diese App.

Korrekturen:
- Windows: Ein Browser, der in der Umgebungsvariable MLL_BROWSER steht, wird jetzt benutzt.

## Version 7.17 (2026-12-30): Korrekturen aus einer Durchsicht des Programmcodes

Neue Funktionen:
- „Einstellungen übernehmen“ fragt, ob auch die Erweiterungen aus der ZIP-Datei übernommen werden sollen. Sie enthalten fremden Code für die LichtMaschine.
- „Update“ fragt nach, wenn noch ein Vorgang läuft, zum Beispiel das Hochladen.

Korrekturen:
- Tabelle: Sind Zeilen ausgeblendet, bleiben neu eingefügte Zeilen sichtbar. Beim Löschen und Verschieben sind genau die markierten Zeilen betroffen.
- Tabelle: Nach dem Laden einer kleineren Datei bleiben keine alten Zeilen, Farben und Symbole mehr stehen.
- Timeline Editor: Zeiten wie „2s“ oder „1 Minute“ gelten jetzt auch in der Tabelle. Beim Importieren von Mustern mit langen Zeiten stimmen die Zeiten.
- Multiplexer mit einzelnen LEDs: Weitere Gruppen beginnen an der richtigen LED, und beim Ausschalten gehen alle LEDs aus.
- Haus: Die Höchstzahl folgt wieder der Zahl der Räume. Ein Mindestwert über dem Höchstwert wird gemeldet.
- Parametereingabe: „An LED zeigen“ zeigt die Farbe an der LED und schaltet danach zurück.
- Zugzielanzeiger: Beim Einspielen eines Bahnhofs bleiben WLAN-Name und Passwort erhalten.
- Hardware Optionen: Das Schließen ohne Auswahl ändert das Board nicht mehr.
- ESP32 und Pico: Push-Button-Taster arbeiten auch mit mehr als 256 Eingängen richtig.
- Zähler mit Zeitablauf arbeiten auf ESP32 und Pico dauerhaft richtig. Bitte einmal „Setup übertragen“.
- Mehrere Fehlermeldungen, die bisher zu einem Absturz führten, erscheinen jetzt.
- Einstellungen, Erweiterungen und Updates können keine Dateien außerhalb des Programms mehr ändern oder löschen.

## Version 7.16 (2026-12-30): Sicherer übertragen, schneller laden

Neue Funktionen:
- „Setup übertragen“ fragt auch bei Nano und Pico nach, bevor es ein anderes MobaLedLib-Gerät überschreibt, zum Beispiel einen Sicherungsverteiler PRO.
- Vor dem Hochladen zeigt das Log-Fenster, was gerade geprüft wird (Gerätetyp, Bootloader).
- Während Firmware auf den Pico geschrieben wird, zeigt ein Fenster, dass der Vorgang läuft.
- Windows: Die Installation richtet den USB-Treiber für ESP32-Platinen mit CP2102 gleich mit ein.

Korrekturen:
- Das Laden einer MLL_pgf-Datei und das Vorbereiten von „Setup übertragen“ gehen schneller.
- ESP32 und Pico: Eine unveränderte Konfiguration wird nach einem Neustart des Programms oder einem Blattwechsel nicht noch einmal übertragen.
- Sound-Kanäle des Hauptblatts gehen nicht mehr verloren, wenn ein Blatt mit include eingebunden ist.
- Windows: Meldet ein Gerät einen Fehler, zeigt die Geräteauswahl „Gerätefehler“ mit einem Hinweis zu Kabel und USB-Hub, statt ein anderes Programm als Ursache zu nennen.
- Eine fehlende Simulator-Bibliothek beendet das Programm nicht mehr.
- Der Reset im Seriellen Monitor wird abgelehnt, solange die Konfiguration übertragen wird.
- Automatisches Neuverbinden und offene Meldungen behindern sich nicht mehr.
- Die Start-Firmware und der Reset des Pico funktionieren auch, wenn das Schreiben auf USB-Laufwerke gesperrt ist.
- ARDUINO IDE: Beim Aktualisieren der Boards bleibt das vorhandene Board erhalten, wenn du mit Nein antwortest oder die Installation scheitert.

## Version 7.15 (2026-12-30): Änderungs-ZIP über das Menü einspielen

Neue Funktionen:
- „Hilfe → Update Testversion“ nimmt als eigenen Link oder als Datei auch eine Änderungs-ZIP an, zum Beispiel Aenderungen_seit_Stand_7.13_Stand_7.14.zip. Das Programm prüft, ob sie zur installierten Version passt.

Korrekturen:
- Wer eine Änderungs-ZIP von Hand entpackt, bekommt nicht mehr die Meldung, dass nicht alle Dateien zur Version passen.

## Version 7.14 (2026-12-29): LichtMaschine Pro am Raspberry Pi

Korrekturen:
- Raspberry Pi und Linux: Die LichtMaschine Pro verbindet sich zuverlässig über USB. Bisher wartete das Programm nicht lange genug auf ihre Antwort.
- Raspberry Pi und Linux: Die Geräteauswahl erkennt die LichtMaschine Pro zuverlässiger.

## Version 7.13 (2026-12-29): ESP32, WLAN und USB-Anschlüsse

Neue Funktionen:
- „WLAN über USB einrichten“ zeigt, mit welchem WLAN der ESP32 schon verbunden ist, und übernimmt die Adresse. Ist er nicht verbunden, sucht es gleich die WLANs. Dafür braucht der ESP32 die neue Firmware.
- Der Knopf „ESP32-Firmware über WLAN hochladen“ steht jetzt im Fenster „Firmware installieren“ (Menü Werkzeuge).

Korrekturen:
- Die minimale ESP32-Firmware lässt sich auch auf einen leeren oder anders eingeteilten ESP32 übertragen.
- Linux: Fehlt das Recht auf den USB-Anschluss, sagt das Programm das und nennt den Befehl. Bisher hieß es, ein anderes Programm benutze den Anschluss.
- Eine gestörte Übertragung verschluckt keine Meldungen der LichtMaschine mehr und löst keine falschen Belegtmeldungen aus.

## Version 7.12 (2026-12-29): Version des rechten Arduino

Neue Funktionen:
- Die Hardware Optionen zeigen die Version des rechten Arduino (DCC, Selectrix, LNet). Dafür muss das Programm der LichtMaschine einmal neu übertragen werden.
- Ist das Programm des rechten Arduino veraltet, bietet das Studio das Aktualisieren an.
- „Taste losgelassen selbst erzeugen“ lässt sich auf Aus, Automatisch oder Immer stellen. Vorgabe ist Automatisch, der DCC-Arduino braucht dafür das neue Programm.

Korrekturen:
- Die Geräteauswahl wählt den rechten Arduino nicht mehr als LichtMaschine vor.

## Version 7.11 (2026-12-29): ESP32-Platinen mit CH340 oder FTDI

Neue Funktionen:
- Hardware Optionen, ESP32: Neuer Haken „ESP32 mit CH340 oder FTDI bei der Suche erkennen“. Damit findet die Gerätesuche auch ESP32-Platinen, deren USB-Chip sonst für einen Nano gehalten wird. Er gilt je Blatt und ist aus, bis du ihn setzt.
- Schlägt das Hochladen auf einen ESP32 fehl, nennt die Meldung auch Anschlüsse, an denen ein solcher ESP32 hängen könnte.

Korrekturen:
- Während ein Anschluss geprüft wird, steht ein Wartefenster. Bisher war nicht zu sehen, dass das Programm arbeitet.

## Version 7.10 (2026-12-29): LEDs der Hauptplatine mit Pin-Namen, schnelles Update öfter möglich

Neue Funktionen:
- Makro „LEDs der Hauptplatine steuern“: Als Nummer der LED geht auch ein Pin-Name wie KEY80_P1, auf ESP32 und Pico auch GPIO17. Achtung: Der Pin wird zum Ausgang, dort darf kein Taster angeschlossen sein.
- ESP32 und Pico: Beim ersten Eingang mit Adresse oder gespeichertem Zustand wird nur noch die Konfiguration übertragen. Nach dem Update auf diese Version wird einmal alles neu übertragen.

Korrekturen:
- Mit mehreren offenen Browserfenstern gelten „Verbinden“ und die Einstellungen des Blatts für das Fenster, in dem du gerade arbeitest.
- Mehrere PlatformIO-Projekte löschen sich nicht mehr gegenseitig die übersetzten Dateien. Beim ersten Hochladen wird einmal alles neu übersetzt.

## Version 7.09 (2026-12-29): Bibliotheken für PlatformIO mit festem Stand (Issue 454)

Neue Funktionen:
- Keine.

Korrekturen:
- Die Bibliotheken für die Firmware werden immer im selben, geprüften Stand geladen. Neue Fassungen aus dem Internet können das Hochladen nicht mehr stören. Beim ersten Hochladen werden sie einmal neu geladen.

## Version 7.08 (2026-12-28): Aufräumen im Upload und im übersetzten VBA-Code (Issues 454, 458 bis 461)

Neue Funktionen:
- Keine. Diese Version räumt im Programm auf.

Korrekturen:
- Passt die gewählte Platine zu keiner bekannten LichtMaschine, meldet das Programm das. Bisher baute es dann für den Nano.
- Die DCC-Bibliothek wird mit einer festen Version benutzt, damit eine neue Fassung das Hochladen nicht stört.

## Version 7.07 (2026-12-28): Grenzen in der Firmware (Issues 422, 439 bis 443)

Neue Funktionen:
- Nano: Das Programm weist darauf hin, wenn eine Zeile mehr als 8 Ein/Aus-Eingänge hat und die Schaltzustände gespeichert werden sollen. Gespeichert werden nur die ersten 8.

Korrekturen:
- Sehr viele Schalter oder LED-Variablen halten die LichtMaschine nicht mehr an.
- DCC am ESP32 und Pico: Erkennt die LichtMaschine einmal fälschlich, dass die Zentrale das Loslassen nicht meldet, berichtigt sie das jetzt von selbst.
- Töne: Viele Tonbefehle kurz nacheinander bringen die Konfiguration nicht mehr durcheinander.
- CAN: Ungewöhnliche Nachrichten auf dem Bus schalten nichts mehr.
- Damit die Korrekturen wirken, die Firmware einmal neu übertragen.

## Version 7.06 (2026-12-28): Dateien, Netz und Einstellungen (Issues 421, 431, 432, 434, 435, 447)

Neue Funktionen:
- Einstellungen → Netzzugriff → Weitere Namen: Namen eintragen, unter denen die Oberfläche zusätzlich erreichbar sein soll, zum Beispiel über einen Reverse Proxy.
- Einstellungen sichern: OTA-Passwörter kommen nur noch mit, wenn du es ausdrücklich wählst.

Korrekturen:
- Fremde Webseiten können die Oberfläche nicht mehr über deinen Browser ansprechen.
- Ein zweites Programm mit demselben Datenordner startet nicht mehr. Bisher konnten sich beide die Tabellen überschreiben.
- Scheitert das Übernehmen von Einstellungen, bleibt der alte Stand vollständig erhalten, und das Programm meldet den Fehler.
- Zu große Dateien werden abgewiesen, ohne den Speicher zu füllen. Temporäre Dateien werden früher gelöscht.

## Version 7.05 (2026-12-28): Vorgänge, Verbinden und Beenden (Issues 423, 426 bis 430, 433, 444 bis 446)

Neue Funktionen:
- Läuft beim Beenden, beim Neustart oder beim Update noch ein Vorgang, zum Beispiel das Hochladen, fragt das Programm nach.

Korrekturen:
- Wird das Browserfenster während des Hochladens geschlossen, kann kein zweites Hochladen mehr dazwischenkommen.
- Meldungen erscheinen immer in dem Browserfenster, in dem der Vorgang gestartet wurde.
- Beim Beenden bleibt die Oberfläche nicht mehr stehen, während die LichtMaschine getrennt wird.
- Solange beim Verbinden eine Meldung offen ist, blockiert sie andere Funktionen nicht mehr.
- Tabellenabgleich: Scheitert das Übernehmen, bleibt die gespeicherte Tabelle unverändert. Während eines anderen Vorgangs ist es gesperrt.
- Große Tabellen werden schneller gesichert.

## Version 7.04 (2026-12-28): Kleine Punkte aus dem Code-Review (Issues 420, 424, 425, 436 bis 438, 448 bis 452, 455 bis 457)

Korrekturen:
- „Abbrechen“ bei der Frage zum rechten Arduino bricht das Hochladen jetzt wirklich ab.
- Fehlt ein Programm zum Hochladen, kommt nur noch eine Meldung.
- Lässt sich eine Erweiterung nicht neu laden, bleibt die alte erhalten.
- Eine beschädigte Datei des Tabellenabgleichs verhindert den Programmstart nicht mehr.
- Mehrere Meldungen beim Start, beim Update und beim Verbinden erscheinen jetzt in der eingestellten Sprache.
- Raspberry Pi: Die Installation beachtet die Optionen auch, wenn sie ohne sudo gestartet wird.

## Version 7.03 (2026-12-28): Schutz vor Datenverlust

Neue Funktionen:
- Speichern mit Strg+S und die Zwischensicherung umfassen jetzt auch die Muster des Timeline Editors.

Korrekturen:
- Lässt sich eine Tabelle nicht speichern, meldet das Programm den Fehler. Der zuletzt gespeicherte Stand bleibt erhalten.
- Beschädigte Tabellen und Einstellungen werden nicht mehr überschrieben. Das Programm meldet sie und hebt die Datei im Datenordner mit der Endung „.defekt_“ und Datum auf.
- Bricht das Speichern der Einstellungen ab, bleiben die bisherigen Einstellungen erhalten.

## Version 7.02 (2026-12-28): Schneller verbunden nach dem Hochladen

Neue Funktionen:
- Nach dem Hochladen per USB verbindet sich das Programm schneller wieder mit der LichtMaschine.

Korrekturen:
- Die Liste der Anschlüsse wird nicht mehr von mehreren Programmteilen gleichzeitig gelesen.
- Der Hilfetext zum Steuereingang bei Selectrix erscheint wieder in der gewählten Sprache.

## Version 7.01 (2026-12-28): USB oder WLAN je Blatt

Neue Funktionen:
- ESP32 mit WLAN: In den Hardware Optionen, Reiter WLAN (OTA), wählst du für das Blatt USB oder WLAN. Beim Verbinden und Hochladen fragt das Programm nicht mehr jedes Mal.
- Vorhandene Blätter mit WLAN und OTA fragen einmal und merken sich die Antwort. Neue Blätter stehen auf USB.
- Ist WLAN gewählt und die LichtMaschine nicht erreichbar, wechselt das Programm beim Hochladen nicht von selbst auf USB.
- Hat die LichtMaschine noch ein anderes OTA-Passwort, fragt das Programm danach.
- Hardware Optionen: Sind im Reiter WLAN (OTA) Änderungen noch nicht gespeichert, fragt das Programm beim Schließen, ob es sie speichern soll.

## Version 7.00 (2026-12-28): Mehrere LichtMaschinen im WLAN

Neue Funktionen:
- ESP32 mit WLAN: Ein neues Blatt bekommt einen eigenen Namen wie „mobaledlib-3F2A“. Vorhandene Namen bleiben.
- Antwortet über WLAN eine andere LichtMaschine als beim letzten Hochladen des Blatts, fragt das Programm vor dem Hochladen nach. Dafür muss die neue Firmware einmal übertragen sein.

Hinweis: Beim ESP32 wird nach dem Update einmal die ganze Firmware übertragen.

## Version 6.99 (2026-12-28): Gleiche Fehlermeldungen für alle Geräte

Neue Funktionen:
- ESP32 mit WLAN: Scheitert das Kompilieren oder Hochladen, erscheint jetzt wie bei den anderen Geräten eine Meldung mit der Ursache und Hilfen. Bisher stand der Fehler nur im Fenster „Kompilieren und Hochladen“.
- Beim Hochladen über WLAN nennt die Meldung Hinweise zum WLAN, zum OTA-Passwort und zur Firewall.
- ESP32 mit WLAN: Nach dem Hochladen steht die Dauer in der Statuszeile.

Korrekturen:
- Nach „Vorgang abbrechen“ kommt keine Fehlermeldung mehr.
- Ist der ESP32 über WLAN nicht erreichbar (zum Beispiel ausgeschaltet) oder stimmt das OTA-Passwort nicht, kommt die Meldung sofort. Bisher wurde trotzdem die ganze Firmware kompiliert.

## Version 6.98 (2026-12-28): Falsches Gerät wird früher erkannt (ESP32 mit WLAN)

Neue Funktionen:
- ESP32 mit WLAN: Das Zielgerät wird schon vor dem Kompilieren geprüft. Ein falsches Gerät oder eine nicht erreichbare Adresse wird sofort gemeldet, nicht erst nach dem Kompilieren. Das gilt auch für die minimale Firmware.

Korrekturen:
- Steckt am Anschluss ein ESP32-S3, obwohl im Blatt WLAN eingestellt ist, wird die Firmware für den ESP32-S3 übertragen (ohne WLAN). Bisher wurde die Firmware für den ESP32 ohne S3 gebaut.
- Fehlt git, steht das beim ESP32 mit WLAN jetzt im Fenster „Kompilieren und Hochladen“.

## Version 6.97 (2026-12-28): PlatformIO an einer Stelle

Neue Funktionen:
- Keine. Das Finden und Aufrufen von PlatformIO wurde intern zusammengelegt.

Korrekturen:
- Ist in Windows ein gemeinsamer Arbeitsordner für PlatformIO eingestellt (`PLATFORMIO_WORKSPACE_DIR`), stören sich LichtMaschine und Zugzielanzeiger nicht mehr, und der Zugzielanzeiger lässt sich auch über WLAN übertragen.
- PlatformIO wird unter Windows auch gefunden, wenn es in `C:\.platformio` installiert ist.

## Version 6.96 (2026-12-28): Hochladen über WLAN mit Fortschritt

Neue Funktionen:
- Beim Hochladen über WLAN zum ESP32 siehst du jetzt den Fortschritt und kannst die Übertragung abbrechen, auch im Fenster „ESP32-Firmware über WLAN hochladen“.

Korrekturen:
- „Vorgang abbrechen“ wirkt beim ESP32 jetzt auch zwischen zwei Schritten und in der Pause vor einem neuen Versuch.
- Linux und macOS: Nach dem Abbrechen laufen beim ESP32 keine Hilfsprogramme mehr weiter, die den Anschluss belegen.
- Umlaute in Ordnernamen erscheinen auch bei ESP32-Firmware mit WLAN und beim Zugzielanzeiger richtig.

## Version 6.95 (2026-12-28): Testwerkzeug für Entwickler

Neue Funktionen:
- Keine für Anwender. Entwickler können Geräteauswahl und Hochladen jetzt mit nachgebildeten Geräten prüfen.

## Version 6.94 (2026-12-28): Aufgeräumter Programmcode

Neue Funktionen:
- Keine. Das Erzeugen des Programms für die LichtMaschine wurde intern aufgeräumt, an der Bedienung ändert sich nichts.

## Version 6.93 (2026-12-28): Weniger Dateien

Neue Funktionen:
- Alle Makros stehen jetzt in einer Datei (`Lib_Macros.csv`), alle Übersetzungen ebenfalls (`Languages.csv`). An der Bedienung ändert sich nichts.
- Wer beim Übersetzen hilft, braucht nur noch `Languages.csv`.

## Version 6.92 (2026-12-28): Ohne Excel-Datei

Neue Funktionen:
- Das Programm kommt jetzt ganz ohne die mitgelieferte Excel-Datei aus, alle Tabellen stehen in CSV-Dateien.
- Das Update entfernt die alte Datei, deine eigenen Daten und Einstellungen bleiben erhalten.
- Daten aus dem alten Excel-Programm lassen sich weiter über „Datei → Importieren v. altem Programm“ übernehmen.

## Version 6.91 (2026-12-28): Tabellen aus CSV-Dateien

Neue Funktionen:
- Makros, Parameterbeschreibungen, Übersetzungen, Plattform-Parameter und die Liste der Bibliotheken kommen jetzt aus CSV-Dateien statt aus der alten Excel-Datei.
- 24 weitere Meldungen erscheinen in der eingestellten Sprache, zum Beispiel beim Hochladen und beim Simulator.

Korrekturen:
- Testmakros wie „HLMakro“ stehen nicht mehr in der Makrotabelle.
- Das Makro „Pattern“ fehlt nicht mehr, und Erweiterungen erscheinen nach dem Aus- und Einschalten nicht mehr doppelt.
- Die Beschreibungen zu „Letzte Zielvariable“ und zum Farbwert sind korrigiert.

## Version 6.90 (2026-12-28): Timeline Editor schneller und sicherer

Neue Funktionen:
- Werden im Timeline Editor ausgefüllte Kanalzeilen entfernt, fragt das Programm vorher und kann die Timeline zur Sicherung duplizieren.
- Zeiteingaben werden geprüft: Ohne Einheit gelten Millisekunden, die Obergrenze ist 17 Minuten.
- Die Goto-Auswahl erklärt die Aktivierungsarten direkt im Menü.
- Timeline Editor, Multiplexer und Zugzielanzeiger zeigen bei längeren Vorgängen „Bitte warten …“.

Korrekturen:
- Der Timeline Editor reagiert bei Änderungen und großen Tabellen schneller.
- Die Kanalanzahl wird erst nach abgeschlossener Eingabe übernommen.
- Lange Zeiten (PF_SLOW) werden im Multiplexer mit der richtigen Zeitbasis verarbeitet.
- Die Übergangsoptionen schalten den nötigen weichen Übergang automatisch ein.
- Die Symbolleiste des Zugzielanzeigers ist im Studio bündig ausgerichtet.

## Version 6.89 (2026-12-28): Extensions schneller ändern, Schaltzustände schonender speichern

Hinweis: Bei ESP32 und Pico wird nach dem Update beim ersten Hochladen einmal die ganze Firmware übertragen.

Neue Funktionen:
- ESP32 und Pico: Geänderte Zahlen und Kanäle einer Extension, zum Beispiel die Uhrzeiten des Zeitplans (P_Schedule), werden in wenigen Sekunden übertragen.
- Reichen die LEDs einer Zeile über das Ende der vorhandenen LEDs hinaus, kommt vor dem Hochladen eine Meldung mit der Zeile.
- Der Bootloader des Arduino Nano wird immer geprüft. Die Einstellung „Bootloader des Nano beim Prüfen erkennen“ entfällt.

Korrekturen:
- ESP32 und Pico: LED_to_Var funktioniert auch mit Variablen über 255.
- ESP32 und Pico: Gespeicherte Schaltzustände werden gesammelt geschrieben. Das schont den Speicher und vermeidet kurze Aussetzer der LEDs. Nach dem Schalten bis zu 10 Sekunden warten, bevor der Strom abgeschaltet wird.
- Zeilen mit mehr als 6 Einzelkanälen zählen die belegten LEDs am Ende der Kette richtig.

## Version 6.88 (2026-12-28): Korrekturen

Hinweis: Damit die Korrekturen der LichtMaschine wirken, das Setup einmal neu übertragen.

Neue Funktionen:
- Keine.

Korrekturen:
- Nach dem Hochladen zum rechten Arduino erscheint die Meldung zum Umstecken wieder, und die LichtMaschine wird danach übertragen.
- Nach Fehlern in der Konfiguration (Haus-Zeiten, zu viele Eingangskanäle, InCnt) wird nicht mehr hochgeladen.
- Lässt sich die Kopfdatei nicht schreiben, kommt eine Meldung und die bisherige Datei bleibt erhalten.
- Anlagen, die länger als 49 Tage ohne Neustart laufen: Sound-Module, Tag/Nacht-Zeitgeber und Status-LED arbeiten weiter richtig.
- Arduino Nano: Gespeicherte Schaltzustände werden auch bei mehr als 14 Tastern oder Schaltern in einer Zeile wiederhergestellt.
- DMX am ESP32: Bei vielen Kanälen werden die letzten Kanäle nicht mehr verfälscht.
- Wird ein Gerät abgezogen und ein anderes am selben Anschluss angesteckt, prüft das Programm das neue Gerät.
- macOS: Der Bootloader des Nano wird erkannt.
- Rückmelder Adressen für den ATTiny CAN GBM werden wieder verarbeitet.

## Version 6.87 (2026-12-27): Geräteauswahl und rechter Arduino

Neue Funktionen:
- Rechter Arduino (DCC, Selectrix, LNet): Ein Knopf „DCC Programm installieren“ öffnet die Geräteauswahl und lädt das Programm danach sofort hoch. Vorher das USB-Kabel an den rechten Arduino stecken.
- Die Geräteauswahl erkennt, wenn der rechte Arduino angeschlossen ist, und fragt nach, bevor er als LichtMaschine benutzt wird.
- Die Geräteauswahl zeigt die Typen der Geräte schneller an.

Korrekturen:
- Nach dem Hochladen zum rechten Arduino und dem Umstecken wird die LichtMaschine wieder automatisch übertragen.
- Ein anderes MobaLedLib-Gerät, das in der Geräteauswahl bestätigt wurde, wird beim Hochladen nicht mehr abgewiesen. Die Bestätigung gilt nur für dieses Hochladen.
- ESP32: Nach der Suche nach WLAN-Netzwerken über USB verbindet sich die LichtMaschine wieder mit ihrem Netzwerk. Dafür muss die Firmware einmal neu übertragen werden.

## Version 6.86 (2026-12-27): Sicherungsverteiler PRO

Hinweis: Damit die neue Schrift erscheint, im Reiter „Sicherungsverteiler PRO“ das Setup einmal neu übertragen.

Neue Funktionen:
- Keine.

Korrekturen:
- Der Name des Netzteils wird im Display nicht mehr vom Gesamtstrom überschrieben. Nur Namen mit vielen breiten Buchstaben (M, W) können noch zu lang sein.
- Die Vorgabe beim Displaytyp ist jetzt „Standard (ST7735)“. Gespeicherte Einstellungen bleiben, wie sie sind.

## Version 6.85 (2026-12-27): Übertragen, gespeicherte Zustände, mehrere Browserfenster

Hinweis: ESP32 und Pico nach dem Update einmal vollständig übertragen. Gespeicherte Schalterzustände können danach einmal falsch sein, bitte einmal neu schalten.

Neue Funktionen:
- Das Fenster „Kompilieren und Hochladen“ steht in der Mitte vor der Seite und lässt sich an der Ecke rechts unten in der Größe ändern.
- Das Protokoll nennt den Grund, wenn beim Start nicht automatisch verbunden wird.

Korrekturen:
- ESP32 und Pico: Nach dem Übertragen der Firmware wird die Konfiguration zuverlässiger übertragen.
- ESP32 und Pico: Bei Schaltern mit mehr als 8 Stellungen bleiben nach dem Neustart alle Zustände erhalten.
- ESP32 und Pico: Zustände von Eingangskanälen über 255 werden richtig gespeichert.
- Während eines Vorgangs kann ein zweites Browserfenster nicht mehr gleichzeitig übertragen oder Einstellungen ändern.
- Bei „Gesicherter Stand gefunden“ wartet das Programm mit dem Verbinden, bis du gewählt hast.

## Version 6.84 (2026-12-27): WLAN-Pico entfernt

Neue Funktionen:
- Keine.

Korrekturen:
- Die Unterstützung für den Pico über WLAN ist entfernt, weil sie nicht mehr benutzt wird. Der Pico am USB-Anschluss und der ESP32 über WLAN bleiben unverändert.
- Alte Dateien mit einem Pico über WLAN lassen sich weiter laden. Das Programm stellt sie auf den Raspberry Pico am USB-Anschluss um und zeigt einen Hinweis.
- Die Einstellung „IP Upload Timeout“ gibt es nicht mehr.

## Version 6.83 (2026-12-27): Korrekturen an der Firmware

Hinweis: Damit die Korrekturen an RandMux, Feuer, Helligkeitssensor und LNet wirken, das Setup einmal neu übertragen.

Neue Funktionen:
- Keine.

Korrekturen:
- RandMux mit RF_NOT_SAME hält die LichtMaschine nicht mehr an und wählt nicht zweimal nacheinander denselben Ausgang.
- Pico: Der Helligkeitssensor (LDR) funktioniert auch zusammen mit Analogtastern.
- Feuer: Bei mehr als 8 LEDs bleiben die letzten beiden nicht mehr dunkel. Bestehende Feuer sehen dadurch etwas anders aus.
- LNet am ESP32: Die Kabelerkennung stimmt auch, wenn der Empfang nicht an Pin 4 liegt.
- Umlaute in Pfaden werden beim Kompilieren und Hochladen richtig angezeigt.
- Fehlende Übersetzungen ergänzt, „Unbekannte Ports anzeigen“ erscheint in der gewählten Sprache.
- Das Programm räumt weitere temporäre Ordner beim Beenden auf.

## Version 6.82 (2026-12-26): Wiki-Seite „Was ist neu?“

Neue Funktionen:
- Wiki: Die neue Seite „Was ist neu?“ zeigt die Änderungen der freigegebenen Versionen ab V4.0.0.

Korrekturen:
- Wiki: Die Seite „Der Timeline Editor“ beschreibt jetzt den heutigen Timeline Editor, mit neuen Bildern.

## Version 6.81 (2026-12-26): Uno wieder hochladen

Neue Funktionen:
- Keine.

Korrekturen:
- Windows: Der Anschluss eines Uno wird beim Hochladen und Suchen nicht mehr als „blockiert“ gemeldet (Fehler aus 6.79).

## Version 6.80 (2026-12-26): Geräte überall gleich erkannt

Neue Funktionen:
- Keine.

Korrekturen:
- Die Erkennung der angeschlossenen Geräte arbeitet jetzt an allen Stellen des Programms gleich.
- Linux: Leere Schnittstellen (/dev/ttyS…) erscheinen in keiner Auswahl der Anschlüsse mehr.

## Version 6.79 (2026-12-26): Stabiler beim Verbinden und Hochladen

Neue Funktionen:
- Keine.

Korrekturen:
- Windows: Das Programm beendet sich bei Vorgängen über 25 Sekunden, zum Beispiel beim Hochladen, nicht mehr ohne Meldung.
- Windows: Eine mögliche Ursache für Abstürze beim Hochladen, Verbinden, Trennen und Beenden ist behoben.
- Beim Hochladen erscheint nicht mehr fälschlich „Verbindung verloren“.
- Ein Doppelklick auf „Setup übertragen“ stört das laufende Hochladen nicht mehr.
- Beim Schließen der Geräteauswahl versucht das Blinken nicht mehr, einen leeren Anschluss zu öffnen.
- In der Geräteauswahl steht eine erkannte LichtMaschine jetzt als „LichtMaschine“ in der Liste.
- Unvollständige Antworten eines Geräts führen nicht mehr zu einem falschen Gerätetyp.
- Beim Hochladen für Nano oder ESP32 wird der USB-Treiber des Pico nicht mehr geprüft.

## Version 6.78 (2026-12-26): Verbesserungen in der Firmware

Nach dem Update das Programm einmal neu zur LichtMaschine übertragen.

Neue Funktionen:
- Geräteauswahl: Beim Nano und beim Sicherungsverteiler PRO steht der Bootloader (alt, neu oder full) sofort in der Liste, ohne Neustart des Geräts.
- LichtMaschine Pro: Das Programm erkennt ESP32 und ESP32-S3 ohne Neustart der LichtMaschine.
- Serieller Monitor: „Reset auslösen“ startet jetzt auch den Pico neu.
- Arduino Nano: Rund 1 kByte mehr Platz für die eigene Konfiguration.
- Sicherungsverteiler PRO: Das Programm braucht deutlich weniger Speicher.

Korrekturen:
- XPattern mit Enable: Ist der Enable-Eingang aus, stört das XPattern die folgenden Funktionen nicht mehr.
- Schnelles Update (ESP32 und Pico): Ein Stromausfall beim Speichern löscht die Konfiguration nicht mehr.
- ESP32 und Pico: Zufällige Effekte laufen nicht mehr nach jedem Einschalten gleich ab.
- Ein ESP32-S3 mit CP210x wird auch direkt nach dem Programmstart richtig erkannt.
- Sicherungsverteiler PRO: Nach dem Identifizieren zeigen die LEDs sofort wieder den richtigen Zustand.

## Version 6.77 (2026-12-25): Farbkreis flüssiger

Neue Funktionen:
- Keine.

Korrekturen:
- Der Farbkreis im Farb Test und im Mini-Farbtest staut sich auf langsamen Rechnern nicht mehr.

## Version 6.76 (2026-12-25): Farb Test schneller

Neue Funktionen:
- Keine.

Korrekturen:
- Mit verbundener LichtMaschine reagieren Farb Test, Servo Test und der Wechsel zwischen den Reitern wieder schnell.

## Version 6.75 (2026-12-25): Aufgeräumt, Teil 13

Neue Funktionen:
- Keine. Reiter, Einstellungen, Menü und Startablauf stehen im Programm jetzt in eigenen Dateien; Aussehen und Bedienung bleiben gleich.

Korrekturen:
- Keine.

## Version 6.74 (2026-12-25): Aufgeräumt, Teil 12

Neue Funktionen:
- Keine. Tabelle und Werkzeugleiste stehen im Programm jetzt in eigenen Dateien; Aussehen und Bedienung bleiben gleich.

Korrekturen:
- Keine.

## Version 6.73 (2026-12-25): Aufgeräumt, Teil 11

Neue Funktionen:
- Keine. Bearbeiten der Tabelle und Testtasten stehen im Programm jetzt in eigenen Dateien; Aussehen und Bedienung bleiben gleich.

Korrekturen:
- Keine.

## Version 6.72 (2026-12-25): Blatt duplizieren

Neue Funktionen:
- Keine.

Korrekturen:
- Nach „Blatt duplizieren“ zeigt die Tabelle jetzt immer die Kopie. Bisher blieb manchmal das vorige Blatt stehen.

## Version 6.71 (2026-12-25): Aufgeräumt, Teil 10

Neue Funktionen:
- Keine. Blattreiter und Grafik stehen im Programm jetzt in eigenen Dateien; Aussehen und Bedienung bleiben gleich.

Korrekturen:
- Keine.

## Version 6.70 (2026-12-25): Aufgeräumt, Teil 9

Neue Funktionen:
- Keine. Verbindung und Hochladen stehen im Programm jetzt in eigenen Dateien; Aussehen und Bedienung bleiben gleich.

Korrekturen:
- Keine.

## Version 6.69 (2026-12-25): Aufgeräumt, Teil 8

Neue Funktionen:
- Keine. Update, Drucken und Suche stehen im Programm jetzt in eigenen Dateien; Aussehen und Bedienung bleiben gleich.

Korrekturen:
- Keine.

## Version 6.68 (2026-12-25): Aufgeräumt, Teil 7

Neue Funktionen:
- Keine. Speichern und Beenden stehen im Programm jetzt in eigenen Dateien; Aussehen und Bedienung bleiben gleich.

Korrekturen:
- Keine.

## Version 6.67 (2026-12-24): Aufgeräumt, Teil 6

Neue Funktionen:
- Keine. Die Hauptdatei des Programms ist aufgeteilt; Aussehen und Bedienung bleiben gleich.

Korrekturen:
- Keine.

## Version 6.66 (2026-12-24): Aufgeräumt, Teil 5

Neue Funktionen:
- Keine. Die letzten Reste der alten Fenstertechnik (Tk) sind entfernt.

Korrekturen:
- Die Fenster Wartung und Firmware installieren öffnen sich auch dann, wenn der Anfänger Modus eingeschaltet ist.

## Version 6.65 (2026-12-24): Aufgeräumt, Teil 4

Neue Funktionen:
- Keine. Die Fenster des Programms sind neu geordnet; Aussehen und Bedienung bleiben gleich.

Korrekturen:
- Export aus dem Timeline Editor: Abbrechen nach einer Fehlermeldung schließt das Hinweisband der Zeilenauswahl.

## Version 6.64 (2026-12-24): Aufgeräumt, Teil 3

Neue Funktionen:
- Keine. Alte, abgeschaltete Zeilen im Programmcode sind entfernt; diese Liste beginnt jetzt mit Version 6.00.

Korrekturen:
- Keine.

## Version 6.63 (2026-12-24): Aufgeräumt, Teil 2

Neue Funktionen:
- Keine. Der Programmteil für Meldungen, Kompilieren und Hochladen ist vom alten Programm getrennt; die Bedienung bleibt gleich.

Korrekturen:
- Keine.

## Version 6.62 (2026-12-23): Aufgeräumt

Neue Funktionen:
- Keine. 109 Dateien des alten Programms, die nicht mehr gebraucht werden, sind entfernt. Beim Update fragt das Programm deshalb einmal nach, ob es sie löschen darf.

Korrekturen:
- Keine.

## Version 6.61 (2026-12-23): Mehr Platz auf dem Arduino Nano

Neue Funktionen:
- Arduino Nano: Das Programm der LichtMaschine braucht rund 1,9 kByte weniger Speicher, es passen größere Konfigurationen auf den Nano.

Korrekturen:
- Farbtest: „Alle LEDs aus“ schaltet auch beim Arduino Nano alle LEDs aus.

## Version 6.60 (2026-12-23): Sicherungsverteiler PRO

Neue Funktionen:
- Neuer Reiter „Sicherungsverteiler PRO“: Namen, Grenzwerte und Farben einstellen und mit „Setup übertragen“ auf den Arduino Nano laden. Er erscheint, wenn in den Programm Einstellungen „Sicherungsverteiler PRO anzeigen“ gesetzt ist.
- Sicherungsverteiler PRO: Auf Wunsch lässt sich das Display mit den Tasten um 180 Grad drehen.
- Sicherungsverteiler PRO: Auf Wunsch geht das Display nach einer Minute dunkel.

## Version 6.59 (2026-12-23): Neue Geräteauswahl

Neue Funktionen:
- Die Geräteauswahl zeigt zuerst die Geräte, die zum Blatt passen.
- Mit „Unbekannte Ports anzeigen“ erscheinen auch Geräte anderer Typen. Sie lassen sich nach einer Rückfrage verwenden.
- Unter Windows startet der Nano bei der Suche nicht mehr neu, und die Suche ist schneller.

Korrekturen:
- Die Meldung „Gerätetyp passt nicht zum Blatt“ erscheint nicht mehr, wenn das Gerät in der Geräteauswahl schon bestätigt wurde.

## Version 6.58 (2026-12-23): WLAN-Verbindung und Hochladen über WLAN

Neue Funktionen:
- Bricht das Hochladen über WLAN mittendrin ab, startet das Programm bis zu zwei neue Versuche.

Korrekturen:
- Wird eine über WLAN verbundene LichtMaschine ausgeschaltet, meldet das Programm nach etwa 15 Sekunden „Verbindung verloren“.
- ESP32: Das Hochladen über WLAN verträgt kurze Aussetzer besser (die neue Firmware muss dafür einmal hochgeladen sein).

## Version 6.57 (2026-12-23): Fortschritt beim Hochladen, Serieller Monitor, Timeline

Neue Funktionen:
- Beim Hochladen zeigt eine Fortschrittsleiste, wie weit die Übertragung ist.
- Serieller Monitor: Der Knopf „Reset auslösen“ startet eine LichtMaschine mit Nano/Uno oder ESP32 am USB-Anschluss neu.
- Serieller Monitor: Mit dem Haken „Automatisch scrollen“ bleibt die neueste Meldung sichtbar.
- Timeline Editor: Von der Seite Main aus lassen sich andere Timelines löschen.

Korrekturen:
- Timeline Editor: Lange Zeiten laufen im Simulator in der eingestellten Dauer. Das irreführende Häkchen „¼ Geschwindigkeit“ entfällt.
- Timeline Editor und Zugzielanzeiger: Tabellen sind in beiden Dunkelmodi lesbar.
- Zugzielanzeiger: Die Werkzeugleiste sieht aus wie im Programm Generator, Spaltenbreiten werden zuverlässig gespeichert.

## Version 6.56 (2026-12-23): Korrekturen beim Hochladen, im Simulator und im WLAN

Korrekturen:
- Das Fenster „Kompilieren und Hochladen“ erscheint auch wieder, nachdem die Seite neu geladen wurde.
- Blattwechsel direkt nach dem Hochladen: Das Programm verbindet sich mit der LichtMaschine des neuen Blatts und zeigt keine falsche Warnung mehr.
- Schnelles Update: Eine unveränderte Konfiguration wird nicht mehr erneut übertragen.
- Simulator: Die Tag/Nacht-Zeit läuft in der eingestellten Geschwindigkeit und beginnt nach erneutem Öffnen wieder um 12:00.
- P_Schedule: Eine LED, die zur Schaltzeit schon richtig steht, blockiert die folgenden Schaltungen nicht mehr.
- Die Suche nach WLAN-Netzwerken über USB funktioniert auch, wenn die LichtMaschine schon mit einem Netzwerk verbunden ist (die neue Firmware muss dafür einmal hochgeladen sein).
- Temporäre Ordner des Programms sammeln sich nicht mehr an.

## Version 6.55 (2026-12-23): Funktionserklärung auf kleinen Bildschirmen

Korrekturen:
- Die Erklärung einer Funktion ist bei der Parametereingabe auch auf kleinen Bildschirmen lesbar, zum Beispiel bei Schedule Duo.
- Schreibfehler „Letze Zielvariable“ korrigiert.

## Version 6.54 (2026-12-22): Hilfe, wenn der ESP32 nicht antwortet

Neue Funktionen:
- Antwortet beim Hochladen kein ESP32, nennt die Meldung weitere gefundene ESP32-Anschlüsse und den Hinweis auf die Taste BOOT.
- Wiki: Fehlersuche beschreibt den falschen Anschluss bei mehreren ESP32-Geräten.

## Version 6.53 (2026-12-21): ESP32 über WLAN

Korrekturen:
- ESP32 über WLAN: Nach dem Hochladen des Programms wird die Konfiguration jetzt zuverlässig übertragen (die neue Firmware muss dafür einmal hochgeladen sein).

## Version 6.52 (2026-12-21): Bootloader des Nano, Erst-Firmware, Geräteauswahl

Neue Funktionen:
- Hochladen mit einem Nano prüft den Bootloader am Anschluss und stellt die passende Einstellung selbst ein.
- Die minimale WLAN-Firmware meldet sich in der Geräteauswahl als LichtMaschine mit Plattform und Version, die Status-LEDs blinken beim Suchen.
- Wiki: Fehlersuche, Verbinden und Übertragen und Programm Einstellungen beschreiben die Prüfung des Bootloaders beim Hochladen.

Korrekturen:
- Die LichtMaschine Mini mit Arduino Nano lässt sich nach dem Umstellen von Classic wieder hochladen („not in sync“ entfällt).
- Ein Uno bleibt immer ein Uno.
- Beim Suchen der LichtMaschine und beim Wechsel des LichtMaschinen-Typs wird eine offene Verbindung zuerst getrennt.
- Die Hinweise zum Bootloader nennen den Knopf „Suchen“ unter Hardware Optionen.
- In der Geräteauswahl überdeckt der Gerätetyp nicht mehr die Portnummer.

## Version 6.51 (2026-12-20): OTA-Fehler im Protokoll

Korrekturen:
- Scheitert ein OTA-Upload zum ESP32, stehen der Grund und „OTA-Upload fehlgeschlagen.“ jetzt auch in der Logdatei.

## Version 6.50 (2026-12-20): Zugzielanzeiger unter Linux

Korrekturen:
- Die Firmware des Zugzielanzeigers lässt sich jetzt auch unter Linux kompilieren (Pull Request 260).

## Version 6.49 (2026-12-20): Neue Versionen P_Schedule und P_ScheduleDuo

Neue Funktionen:
- Die Erweiterungen P_Schedule (Version 0.34) und P_ScheduleDuo (Version 0.27) liegen in neuer Version bei (Issue 254).
- Wiki: Die Werkzeug-Reiter, Programm Einstellungen und Erweiterungen beschreiben den Zugzielanzeiger und die neuen Versionen von P_Schedule.

Korrekturen:
- P_ScheduleDuo bleibt im Simulator nutzbar.

## Version 6.48 (2026-12-20): Neue Knopf-Symbole

Neue Funktionen:
- Programm Generator: Die Knöpfe „Setup übertragen“ und „Setup simulieren“ haben neue Symbole.

## Version 6.47 (2026-12-20): Zugzielanzeiger, Bild für Sound/Servo

Neue Funktionen:
- Zugzielanzeiger (optional, Einstellung „Zugzielanzeiger anzeigen“ oder Menü Werkzeuge): eigener Reiter für Zugziele mehrerer Bahnhöfe, Gleiszuordnung und Übertragen an einen eigenen ESP32 mit Display.
- Vor dem Hochladen auf einen ESP32 wird die Gerätekennung geprüft. Ist dort ein anderes Gerät (zum Beispiel ein Zugzielanzeiger), wird nichts übertragen.
- Geräteauswahl: Sound-, Servo- und 2x3-Module zeigen ein eigenes Bild.

Korrekturen:
- Testtasten ohne Simulator lösen keine unnötigen Simulator-Prüfungen mehr aus; das Log bleibt übersichtlich.
- Das Protokoll der Steuerleitungen zeigt bei Pico und Nano keinen ESP32-Hinweis mehr.

## Version 6.46 (2026-12-19): OTA-Fortschritt am Display, schneller Rückfall

Neue Funktionen:
- ESP32 mit Display: Beim Hochladen über WLAN (OTA) zeigt das Display einen Balken mit Prozentwert, am Ende „Fertig, Neustart“ oder den Fehler. Die Firmware muss dafür einmal neu hochgeladen werden.
- Die Installer warnen, wenn sie Python 3.10 finden: Es bekommt keine Sicherheitsupdates mehr. Die Installation läuft trotzdem weiter.
- Wiki: Verbinden und Übertragen, ESP32 per WLAN und OTA, Fehlersuche und Linux beschreiben die Neuerungen von 6.45 und 6.46.

Korrekturen:
- Kann die Firmware in der LichtMaschine das Schnelle Update nicht, wird über WLAN nicht mehr dreimal versucht. Eine klare Meldung erscheint und das ganze Programm wird sofort hochgeladen.

## Version 6.45 (2026-12-19): Gerätetyp prüfen, LED-Kette sicher löschen

Neue Funktionen:
- Vor dem Übertragen wird geprüft, ob das angeschlossene Gerät zum Typ im Blatt passt. Passt es nicht, wird nichts übertragen und eine Meldung nennt das gefundene Gerät.
- Fehlt das Gerät am eingetragenen Anschluss, öffnet „Suchen“ in der Meldung die Geräteauswahl.
- Im Fenster Kompilieren und Hochladen ersetzen die Fortschrittszeilen die vorige Zeile, das Fenster bleibt übersichtlich. Das Protokoll enthält weiter jede Zeile.

Korrekturen:
- ESP32-S3 ohne Schnelles Update: Das Gerät startete nach der Startmeldung immer wieder neu. Das ist behoben.
- Beim Start werden alle angeschlossenen LEDs ausgeschaltet, auch wenn weniger LEDs konfiguriert sind; die minimale Erst-Firmware macht es ebenso.
- ESP32 und ESP32-S3: PlatformIO bricht nicht mehr mit „mehrere FastLED-Pakete gefunden“ ab. Der ESP32-S3 nutzt wieder FastLED 3.9.13.
- Nach dem Hochladen nennt die Meldung „Mit der LichtMaschine verbunden“ den richtigen Anschluss.
- Keine Warnungen mehr beim Start (opentelemetry) und bei der Sprache des Systems (Python 3.13) sowie beim Pico-Build (volatile).

## Version 6.44 (2026-12-18): WLAN-Verbindung zum ESP32

Neue Funktionen:
- Wiki: Fehlersuche erklärt das beschädigte ESP32-Paket von PlatformIO und den Abbruch der Konfiguration über WLAN.

Korrekturen:
- Die Konfiguration lässt sich wieder über WLAN auf den ESP32 übertragen, die WLAN-Verbindung bleibt stabil. Die Firmware muss dafür einmal neu hochgeladen werden.

## Version 6.43 (2026-12-18): ESP32-Kompilierung

Neue Funktionen:
- Ist das ESP32-Paket von PlatformIO auf dem PC beschädigt (Fehler „esp_bt_controller_mem_release“), nennt die Fehlermeldung den Ordner, den man löschen muss, damit PlatformIO das Paket neu lädt.

Korrekturen:
- Die minimale ESP32-Firmware (Reiter OTA) lässt sich wieder kompilieren.
- Wird beim Hochladen in der Geräteauswahl ein anderer Typ der LichtMaschine gewählt (zum Beispiel ESP32 statt Pico), wird das Programm jetzt für den neuen Typ erzeugt.

## Version 6.42 (2026-12-17): Multiplexer im Timeline Editor

Neue Funktionen:
- Im Timeline Editor lassen sich mit dem Knopf Multiplexer mehrere Muster zu wechselnden LED-Abläufen zusammenstellen und simulieren.
- Synchrone Wiederholungen und unabhängige Gruppenkombinationen können als Multiplexer-Makro an den Programmgenerator gesendet werden.
- Multiplexer-Gruppen werden automatisch gespeichert und lassen sich über INI-Dateien importieren, exportieren und verwalten.
- Wiki: neue Seite „Multiplexer im Timeline-Editor“.
- Wiki: Fehlersuche erklärt die Meldung „Keine LichtMaschine an diesem Anschluss“, Verbinden und Übertragen die Meldung „Schon übertragen“.

Korrekturen:
- Das Multiplexer-Makro der Makroauswahl hat wieder einen eigenen Parameterdialog und erzeugt lauffähigen Code.
- Deaktivierte Goto-Reste führen beim Übernehmen eines Timeline-Blatts in den Multiplexer nicht mehr zur falschen Ablehnung.

## Version 6.41 (2026-12-17): Hinweis „Schon übertragen“

Neue Funktionen:
- Schnelles Update (alle LichtMaschinen, die es unterstützen, also ESP32 und Pico): Drückt man ein zweites Mal Setup übertragen, ohne etwas zu ändern, erscheint für 10 Sekunden die Meldung „Schon übertragen“ und das Fenster Kompilieren und Hochladen bleibt so lange offen.

## Version 6.40 (2026-12-17): Meldung bei Pico mit anderer Firmware

Korrekturen:
- Steckt am gewählten Anschluss keine LichtMaschine, sondern ein anderes MobaLedLib-Gerät (zum Beispiel ein Pico mit der Servo-Firmware PicoServo-Tiny), sagt die Meldung beim Verbinden das jetzt deutlich und nennt den Weg zurück zur LichtMaschine.
- Antwortet ein Pico beim Verbinden nicht, weist die Meldung auf eine mögliche andere Firmware und die BOOTSEL-Taste hin.

## Version 6.39 (2026-12-17): Übersetzungen

Neue Funktionen:
- Die Beschreibung der Blätter im Timeline Editor erscheint in der eingestellten Sprache (auch Italienisch, Spanisch und Dänisch).
- Wiki: Die Seite Verbinden und Übertragen beschreibt die Geräteauswahl mit Geräten anderer Typen.

Korrekturen:
- Die Mouseover-Texte erscheinen im ganzen Programm in der eingestellten Sprache, vorher standen viele (zum Beispiel im Timeline Editor) auf Deutsch.
- Das Menü Werkzeuge mit „Wartung“ und „Firmware installieren“ ist übersetzt.
- Im Fenster Erweiterungen sind Namen, Beschreibungen und Zusatzhardware der Erweiterungen übersetzt.
- Das Kontextmenü der Goto-Zeile im Timeline Editor ist übersetzt.
- Fehlende Übersetzungen ins Niederländische, Französische, Italienische, Spanische und Dänische sind ergänzt (zum Beispiel im Bedingungs-Editor).

## Version 6.38 (2026-12-17): Geräteauswahl, ESP32-S3, Firmware

Neue Funktionen:
- Die Statusanzeige nennt bei einer LichtMaschine mit ESP32-S3 den Typ „Pro-S3“, zum Beispiel „Verbunden mit Pro-S3/COM25“.
- Geräteauswahl: Mit „Unbekannte Ports anzeigen“ erscheinen auch angeschlossene Geräte eines anderen Typs. Wählt man eines aus, fragt ein Dialog, welche LichtMaschine es ist; der Typ im Blatt wird dann umgestellt und der Anschluss eingetragen.
- Der ESP32-S3 meldet sich mit seinem eigenen Typ ESP32S3, MobaLedLib Studio erkennt ihn daran.

Korrekturen:
- Simulator: Der Hinweis, dass die Extensions im Simulator nicht laufen, erscheint nur noch bei „Setup simulieren“.
- Beim Start zeigt die Statusanzeige den Typ des zuletzt benutzten Blattes statt immer den des Startblattes DCC.
- In der Liste der USB Geräte stehen die Gerätenamen unter Windows wieder mit richtigen Umlauten.
- Ein ESP32-S3 an einer USB-UART-Brücke CH343 erscheint in der Geräteauswahl nicht mehr als Arduino Nano.
- Die Antworten der LichtMaschine über USB und WLAN kommen vollständig und Zeile für Zeile an.
- Nach „Board und USB Port erkennen“ mit einer neuen LichtMaschine ohne Programm erscheint keine Fehlermeldung „Falsche oder keine Antwort vom Gerät“ mehr; die Meldung „Zugriff verweigert“ bei der Chip-Prüfung ist behoben.
- Für den ESP32-S3 gibt es keinen falschen Hinweis mehr, dass die LichtMaschine nicht zum Blatt passt.
- Beim Start werden die LEDs mit einer Funktion gelöscht, die den Speicher hinter der LED-Liste nicht mehr überschreibt.
- Die Geräteauswahl sendet keine Identifikationsbefehle mehr an einen Nano.
- Erweiterungen schalten Ausgänge auf dem ESP32 zuverlässiger, weil sie nicht mehr zeitgleich mit der LED-Berechnung laufen.

## Version 6.37 (2026-12-17): Übertragen aus dem Timeline Editor

Neue Funktionen:
- Keine.

Korrekturen:
- Übertragen aus dem Timeline Editor mit eingeschaltetem Goto Mode und nur einem Startpunkt meldet nicht mehr „Seite gewechselt während der Eingabe in einer Zelle“; das Makro wird in die gewählte Zeile geschrieben.

## Version 6.36 (2026-12-16): ESP32-S3 (experimentell), Plattform Parameter, Pico-Bootmodus

Neue Funktionen:
- Pin-Listen in den Plattformparametern dürfen Bereiche wie `4-18` enthalten.
- Neue Einstellung „Plattform Parameter anzeigen (Entwickler)“ (Programm Einstellungen, Spezialeinstellungen): zeigt den Reiter „Plattform Parameter“ mit der Tabelle der Plattformparameter (nur Anzeige). Im Anfänger Modus gibt es den Reiter nicht.
- LichtMaschine Pro mit ESP32-S3 (experimentell): Mit „ESP32-S3 Unterstützung (experimentell)“ in den Spezialeinstellungen erkennt das Programm den S3, baut und lädt ihn über den Stecker mit dem USB-Seriell-Wandler hoch.
- Hängt das Programm länger als 5 Sekunden, steht jetzt in der Absturzdatei, woran es hing.
- Wiki: Die Seiten Speichern und Laden sowie ESP32 per WLAN und OTA erklären, dass WLAN/OTA je Arbeitsbereich gilt; die Seite Programm Einstellungen beschreibt die neuen Spezialeinstellungen.

Korrekturen:
- Der Pico lässt sich jetzt auch ohne WinUSB-Treiber hochladen. Der Schritt, der den Pico in den Bootmodus versetzt, fand bisher eine Hilfsdatei nicht und brach ab.
- Fehlt beim Hochladen ein Programmteil, nennt die Meldung jetzt das fehlende Modul, statt „Der Pico meldet sich nicht im Bootmodus“.

## Version 6.35 (2026-12-15): WLAN/OTA je Arbeitsbereich

Neue Funktionen:
- Keine.

Korrekturen:
- Die WLAN/OTA-Einstellung des ESP32 gilt jetzt je Arbeitsbereich: Wird sie in einem Bereich eingeschaltet, bleibt sie in den anderen Bereichen unverändert (Issue 191).
- Eine Änderung der WLAN/OTA-Einstellungen wird jetzt wie eine Änderung der Tabellen zwischengesichert.

## Version 6.34 (2026-12-15): Plattformparameter aufgeräumt

Neue Funktionen:
- Keine.

Korrekturen:
- Intern: Die Pin-Listen der Plattformparameter brauchen keine Leerzeichen am Anfang und Ende mehr.
- Intern: Die Sendeeinstellungen der LichtMaschine (Nano, ESP32, Pico) stehen jetzt in der Tabelle der Plattform-Parameter; das Verhalten ändert sich nicht.

## Version 6.33 (2026-12-15): Leertaste schaltet Zeilen wieder um

Neue Funktionen:
- Keine.

Korrekturen:
- Nach einer Fehlermeldung beim Übertragen startet die Leertaste nicht mehr das Hochladen neu, sondern schaltet wieder die Haken der markierten Zeilen um (Issue 187).
- Der Haken in einer sonst leeren Zeile lässt sich mit der Leertaste und mit „Zeilen aktivieren/deaktivieren“ wieder entfernen (Issue 187).
- Ist ein Menü (zum Beispiel „Datei“) offen und klickt man in die Tabelle, öffnet die Leertaste das Menü nicht mehr erneut, sondern schaltet den Haken um (Issue 187).

## Version 6.32 (2026-12-15): Verbinden und Konfiguration robuster

Neue Funktionen:
- Bleibt die Antwort der LichtMaschine beim Übertragen der Konfiguration einmal aus, wird die Übertragung bis zu zweimal automatisch von vorn wiederholt, bevor eine Fehlermeldung erscheint.

Korrekturen:
- Wird eine Zeile auf inaktiv gesetzt, verschwindet jetzt auch ihre Start-LED-Nummer. Dieselbe Nummer erscheint nicht mehr doppelt.
- In der Geräteauswahl der LichtMaschine wird ein nicht angestecktes Gerät nicht mehr als „offline“ aufgeführt, solange andere Geräte angeschlossen sind.
- Passt die Firmware in der LichtMaschine und scheitert nur die Übertragung der Konfiguration, wird nicht mehr das ganze Programm neu übersetzt und hochgeladen. Eine Meldung nennt den Grund; das Programm in der LichtMaschine bleibt unverändert.
- Klickt man gleich nach dem Start auf „Kompilieren und Hochladen“, blockiert die automatische Verbindung zur LichtMaschine den Upload nicht mehr.
- Das Verbinden mit einer LichtMaschine bleibt nicht mehr dauerhaft hängen, wenn der USB-Treiber das Senden nicht abschließt; nach wenigen Sekunden erscheint eine Meldung und die Oberfläche lässt sich wieder bedienen.
- Nach dem Hochladen auf eine LichtMaschine mit ESP32 erscheint nicht mehr fälschlich die gelbe Warnung „Verbunden ist ein Nano“.
- Ein fehlgeschlagener Versuch, die Konfiguration nach dem Hochladen zu übertragen, wird schneller wiederholt (nach 100 ms statt nach 500 ms).

## Version 6.31 (2026-12-14): Wiki zu 6.30

Neue Funktionen:
- Die Wiki-Seiten „Verbinden und Übertragen“ und „Fehlersuche“ beschreiben die Neuerungen von 6.30 (Geräteauswahl beim Typwechsel, Hinweis bei anderem Gerät, neue Fehlermeldungen beim Kompilieren und Hochladen).

Korrekturen:
- Keine.

## Version 6.30 (2026-12-14): Verbindung und Fehlermeldungen

Neue Funktionen:
- Wenn Sie in den Hardware Optionen eine andere LichtMaschine wählen (zum Beispiel von Classic auf Pro), erscheint die Geräteauswahl sofort, ohne Rückfrage.
- Die Verbindung mit der LichtMaschine baut sich schneller auf, und das Trennen dauert nicht mehr fast zwei Sekunden.
- Passt das verbundene Gerät nicht zum Typ im Blatt (zum Beispiel ESP32 verbunden, Blatt für Nano), erscheint nach dem Verbinden ein Hinweis; gesendet wird passend zum verbundenen Gerät.
- Der Anschluss im Blatt wird einheitlich als `*COM3` (Linux: `*/dev/ttyUSB0`) gespeichert; ältere Blätter bleiben lesbar.
- Nach einem Fehler beim Kompilieren zeigt MobaLedLib Studio die Anzahl der Fehler und den ersten Fehler; mit „Fehlerliste anzeigen“ erscheinen alle Fehlerzeilen in einem rollbaren Fenster.
- Scheitert nur das Hochladen, sagt die Meldung, dass das Programm erfolgreich kompiliert wurde, und nennt die Meldung des Hochladens mit Hilfen.

Korrekturen:
- Schlägt das Kompilieren oder Hochladen fehl, verbindet sich das Programm danach wieder mit der LichtMaschine, mit der es vorher verbunden war.
- Das Senden an ESP32 und Pico nutzt nicht mehr die Pause je Zeichen, die nur für den Nano nötig ist.
- Die allgemeine Fehlermeldung nennt nicht mehr den „rechten Arduino“.
- Die Hinweise „Prüfung fehlgeschlagen“ und „Keine Antwort (not in sync)“ erscheinen wieder.
- Die automatischen Tests laufen auch unter Linux ohne Fehlschläge.

## Version 6.29 (2026-12-14): Simulator auf dem iPad, Aufräumen

Neue Funktionen:
- Der Simulator wird nur noch mit „Setup simulieren“ neu gebaut; „Setup übertragen“ geht dadurch schneller und zeigt keine Simulator-Meldungen mehr.

Korrekturen:
- Die Simulatorkarte lässt sich auch auf dem iPad und iPhone mit dem Finger an der Titelzeile verschieben.
- Schalter wie `#define _PeterDebug` aus dem Blatt wirken jetzt auch im Simulator, wenn sie in den Extension-Dateien abgefragt werden.
- Ungenutzte alte Dateien und vom Programm erzeugte Zwischendateien sind nicht mehr im Programmpaket.

## Version 6.28 (2026-12-13): Simulator mit Extensions, ein Timeline Editor

Neue Funktionen:
- Der Simulator zeigt auch die Extensions P_ScheduleMLX und P_ScheduleDuoMLX, wenn sie im Programm benutzt werden.
- Unter Windows lässt sich der Compiler g++ für den Simulator im Hinweisfenster herunterladen oder über „Pfad angeben“ auswählen.
- Der Simulator zeigt die LEDs auch unter Windows und auf anderen Rechnern im Netz in einer Karte im Browser; sie lässt sich an der Titelzeile verschieben, der Browser merkt sich die Lage.
- Der neue Timeline Editor steht direkt im Reiter „Timeline Editor“; der zusätzliche Reiter „Timeline Editor2“ und sein Schalter entfallen, alte Direktlinks funktionieren weiter.

Korrekturen:
- Der Start bricht nicht mehr mit Fehler 500 ab, wenn das zuletzt aktive Blatt ausgeblendet ist.
- Alte Simulator-Zwischenstände werden beim Start aufgeräumt.
- Die Testtasten schalten beim Loslassen auch im Simulator aus.

## Version 6.27 (2026-12-13): Timeline-Darstellung, Hochladen mit Umlaut im Benutzernamen

Neue Funktionen:
- Im Timeline-Editor lassen sich einzelne RGB-LEDs per Rechtsklick auf die LED-Nummer gemeinsam oder separat darstellen; ein kleines Symbol unter der Nummer zeigt eine Abweichung von der Grundeinstellung.
- Bilder unter der Timeline lassen sich über ihr Kontextmenü um eine Spalte nach links oder rechts verschieben.

Korrekturen:
- Bei Start Grün oder Blau stimmen in der Timeline die erste LED-Gruppe, ihre Nummer, die Trennlinien und die Farbzuordnung mit den verbleibenden Kanälen überein.
- Hochladen zum Nano funktioniert wieder, wenn der Windows-Benutzername Umlaute enthält (Fehler „Das System kann den angegebenen Pfad nicht finden“).

## Version 6.26 (2026-12-12): Start ohne schwarzes Fenster (Windows)

Neue Funktionen:
- Unter Windows bleibt nach dem Start über das Desktop-Symbol kein schwarzes Konsolenfenster mehr offen; das Programm läuft im Hintergrund und wird mit dem Knopf Beenden beendet.
- Die Ausgaben des Programms stehen in der Datei webmobaledlib-console.log im Datenordner, Fehler beim Start (zum Beispiel Port belegt) zeigt ein Meldungsfenster.
- Neue Einstellung „Konsolenfenster anzeigen (Windows)“ in den Spezialeinstellungen: Mit Haken erscheint das Konsolenfenster wieder, zum Beispiel zur Fehlersuche.

Korrekturen:
- Keine.

## Version 6.25 (2026-12-12): Tabellen verstecken und einblenden

Neue Funktionen:
- Keine.

Korrekturen:
- Beim Verstecken von Tabellen über den Reiter erscheinen keine Systemblätter wie Config oder Languages mehr.
- Die letzte sichtbare Tabelle lässt sich nicht mehr verstecken; Systemblätter zählen dabei nicht mit.
- Der Dialog „Versteckte Tabellen“ bietet nur noch eigene Tabellen an und blendet die angehakten zuverlässig wieder ein.

## Version 6.24 (2026-12-12): Arbeitsbereiche für mehrere Anlagenteile

Neue Funktionen:
- Arbeitsbereiche: Für unabhängige Anlagenteile mit je eigener LichtMaschine gibt es getrennte Arbeitsbereiche mit eigenen Tabellen, wie bisher je eine Excel-Datei.
- Menü Datei → Arbeitsbereich: Wechseln, Neu, Duplizieren, Umbenennen, Löschen, Exportieren und Importieren.
- Ein Arbeitsbereich lässt sich als Datei mit der Endung .MLL_WAF sichern und auf einem anderen PC wieder einlesen.
- Der Name des aktiven Arbeitsbereichs steht oben neben der Version und im Titel des Browser-Reiters.
- Die Programm Einstellungen gelten weiter für alle Arbeitsbereiche gemeinsam.

Korrekturen:
- Keine.

## Version 6.23 (2026-12-12): Windows 11 mit Intelligenter App-Steuerung

Neue Funktionen:
- Die Anleitung, START_HIER und das Wiki erklären, wie man unter Windows 11 die ZIP-Datei vor dem Entpacken entsperrt, damit die Intelligente App-Steuerung die Installation nicht sperrt.

Korrekturen:
- Windows 11: PlatformIO wird ohne das gesperrte Programm pio.exe aufgerufen, damit die Intelligente App-Steuerung das Übersetzen und Hochladen nicht mehr blockiert (WinError 4551).
- Das Installationsskript prüft PlatformIO auf dieselbe Weise.

## Version 6.22 (2026-12-12): Korrekturen von Jueff (LichtMaschine, Anschlüsse, Beenden)

Neue Funktionen:
- Das Verbindungsprotokoll zeigt, wie die Steuerleitungen DTR und RTS beim Öffnen und Schließen des Anschlusses stehen.
- Hängt am eingetragenen Anschluss eine andere LichtMaschine als im Blatt eingestellt, öffnet sich vor dem Hochladen einmal je Blatt die Geräteerkennung.
- Beenden ohne Änderung seit dem Laden oder dem letzten Speichern (Strg+S): keine Rückfrage mehr, gesichert wird trotzdem. Beim Raspberry Pi entfällt dann die Frage nach dem Speichern.

Korrekturen:
- Ändern sich nur die Zielvariablen (zum Beispiel kommt ein PushButton-Makro dazu), geht der schnelle Upload wieder; die Firmware muss dafür nicht mehr vollständig übertragen werden (Issue 134).
- ESP32 und Pico: Die LEDs auf der Hauptplatine der LichtMaschine werden auch ohne „schnelles Update“ wieder angesteuert (Issue 136).
- ESP32 und Pico: Das Blinken der LichtMaschine bei der Auswahl des COM-Ports funktioniert auch ohne „schnelles Update“.
- Beim automatischen Verbinden beim Start wird die LichtMaschine (ESP32) nicht mehr zurückgesetzt (Issue 129).
- Beim Start ändert das Programm die Anschlüsse in den Blättern nicht mehr.

## Version 6.21 (2026-12-11): Timeline Editor erweitert, Fehler aus Forum und GitHub

Neue Funktionen:
- Timeline Editor (Beitrag von moosbewohner): neue Timeline leer oder als Kopie anlegen, mehrere Timelines auf einmal löschen, beim Abrufen ersetzen oder neues Blatt anlegen.
- Timeline Editor: Timelines importieren und exportieren, bei ZIP-Dateien eine Auswahl treffen, Export auch für die alte Excel-Version.
- Timeline Editor: gemeinsamer Farbwähler (HEX/RGB), gruppierte LED-Nummern, Flash-Bedarf aufgeschlüsselt, Goto-Aktivierungen bequemer einstellen.
- Ist der Datenordner nicht beschreibbar, startet das Programm trotzdem und sagt beim Start, was zu tun ist.
- Belegt ein anderes Programm den Port 8080, nennt MobaLedLib Studio dessen Namen.

Korrekturen:
- Der rote Taster eines Signals mit gespeichertem Zustand wirkt nach dem Einschalten schon beim ersten Druck (Beitrag von Jueff, Firmware).
- Nach „Entf“ auf markierten Zeilen verschwinden auch die Symbole in der Spalte Icon.
- Die Makros „DMX512 Protokoll verwenden“ und „ESP32 Erweiterung“ behalten nach „Tabelle neu berechnen“ und „Tabelle reparieren“ ihr Symbol und ihren Namen.
- Nach einer Installation als Administrator stürzt der Start nicht mehr ab; die Installation gibt dem Benutzer die nötigen Rechte.
- Beim Hinzufügen einer Erweiterung, die keine MobaLedLib-Erweiterung ist, erklärt die Meldung, dass normale Arduino-Bibliotheken in den Ordner python/lib gehören; der Fehler steht auch im Protokoll.
- LichtMaschine Pro: Beim Trennen werden die Reset-Leitungen freigegeben, damit das Gerät nicht im Reset hängen bleibt (bitte testen).
- Timeline Editor: Nach dem Abrufen sind die Daten sofort sichtbar, Enter beendet die Eingabe des Makronamens, kleines und großes x beim Überblenden ergeben dasselbe.

## Version 6.20 (2026-12-07): Zeilen markieren gleich nach dem Öffnen

Korrekturen:
- Zeilen per Ziehen auf der Zeilennummer markieren klappt jetzt sofort nach dem Öffnen einer Tabelle, nicht erst nach einem Klick in die Tabelle (betraf Installationen mit Python 3.10).

## Version 6.19 (2026-12-07): Zeilen mit der Maus markieren

Neue Funktionen:
- Mehrere Zeilen lassen sich wie in Excel markieren: linke Maustaste auf der Zeilennummer der ersten Zeile drücken, bis zur letzten Zeile ziehen und loslassen; am Rand rollt die Tabelle mit.

## Version 6.18 (2026-12-07): Zeilen duplizieren im richtigen Blatt

Korrekturen:
- „Zeilen duplizieren“ legt die Kopie jetzt immer in der Tabelle an, in der man gerade arbeitet, nicht mehr in der Tabelle, in der zuerst dupliziert wurde.

## Version 6.17 (2026-12-07): Aufgeräumte Versionsliste

Korrekturen:
- Die Liste der Änderungen im Kopf der Programmdatei ist wieder nach Version geordnet; am Programm ändert sich nichts.

## Version 6.16 (2026-12-07): Schmale Spalte Icon

Neue Funktionen:
- Die Spalte Icon im Programm Generator zeigt als Überschrift ein Symbol statt des Wortes „Icon“ und ist nur noch so breit wie die Symbole.

## Version 6.15 (2026-12-07): Timeline Editor2 arbeitet mit der Tabelle (Beitrag von moosbewohner)

Neue Funktionen:
- Der Reiter „Timeline Editor2“ (Einstellung „Timeline Editor2 anzeigen“) bearbeitet jetzt dieselben Blätter wie der Timeline Editor, mit Blattreitern unten und eigener Werkzeugleiste.
- Wertezellen haben ein Kontextmenü mit Farbauswahl; die RGB-Werte werden direkt eingetragen.
- Im HSV-Modus zeigt der Editor Kanalnamen, Zahlen und eine Farbgrafik; die Umschaltung RGB/HSV wirkt sofort.
- Bilder lassen sich unter den Spalten einfügen, ersetzen und löschen.

Korrekturen:
- „Gleich zur LichtMaschine schicken“ nach dem Export einer Timeline nutzt jetzt den normalen Weg „Setup übertragen“, beim ESP32 also mit Auswahl WLAN oder USB.

## Version 6.14 (2026-12-07): Neue Knopfsymbole

Neue Funktionen:
- Die Knöpfe „Setup übertragen“ und „Setup simulieren“ im Programm Generator haben überarbeitete Symbole.

## Version 6.13 (2026-12-05): LED-Nummern und Testtasten nach Löschen und Duplizieren

Korrekturen:
- Nach „Zeilen löschen“ und „Zeilen duplizieren“ in der Werkzeugleiste werden die Start-LED-Nummern sofort neu berechnet.
- Duplizierte Zeilen bekommen ihre Testtasten gleich mit.

## Version 6.12 (2026-12-05): Zeilenbefehle rückgängig machen

Neue Funktionen:
- Zeile einfügen, Zeilen löschen, verschieben und duplizieren, Tabelle löschen (nur der Inhalt) und „Kopierte Zeilen vor aktueller Zeile einfügen“ lassen sich mit Strg+Z oder über das Kontextmenü rückgängig machen und mit Strg+Y wiederholen. Das gilt auch für Löschen und Verschieben in der Grafik. Testtasten, Symbole und Farben kommen mit zurück.
- Nach einem Zeilenbefehl bleibt der Verlauf erhalten: Auch die Änderungen davor lassen sich weiter rückgängig machen.

## Version 6.11 (2026-12-05): Kopierte Zeilen vor der aktuellen Zeile einfügen

Neue Funktionen:
- Im Kontextmenü der Tabelle heißt „Als Zeilen einfügen“ jetzt „Kopierte Zeilen vor aktueller Zeile einfügen“. Der Punkt ist nur aktiv, wenn vorher ganze Zeilen kopiert wurden, und wirkt auch beim Rechtsklick auf eine Zelle: Die kopierten Zeilen kommen als neue Zeilen über die angeklickte Zeile.

Korrekturen:
- Beim Einfügen ganzer Zeilen gingen Adresse und Typ (Spalten D und E) verloren. Jetzt bleiben sie erhalten, und die Testtasten werden angelegt.
- Nach dem Einfügen von Zeilen über das Kontextmenü verschwanden die Testtasten der folgenden Zeilen. Sie wandern jetzt mit.

## Version 6.10 (2026-12-05): Timeline Editor2 nur auf Wunsch

Neue Funktionen:
- Der Reiter „Timeline Editor2“ erscheint nur, wenn in den Programm Einstellungen unter Spezialeinstellungen „Timeline Editor2 anzeigen“ eingeschaltet ist. Die Einstellung wirkt sofort nach dem Speichern.

## Version 6.09 (2026-12-05): Neuer Timeline Editor zum Testen

Neue Funktionen:
- Neuer Reiter „Timeline Editor2“ hinter „Timeline Editor“ mit einer neuen Implementierung des Timeline Editors zum Testen. Der bisherige Timeline Editor bleibt unverändert. Das erzeugte Pattern wird über die Zwischenablage übernommen.

## Version 6.08 (2026-12-05): Tooltip des Ansicht-Knopfs

Korrekturen:
- Der Tooltip des Ansicht-Knopfs zeigte immer „Tabelle (aktiv)“, auch wenn Grafik oder Beides eingestellt war. Jetzt ist die tatsächlich aktive Ansicht markiert.

## Version 6.07 (2026-12-05): Ein Knopf für die Ansicht im Programm Generator

Neue Funktionen:
- Statt der drei Knöpfe Tabelle, Grafik und Beides gibt es einen Knopf. Jeder Klick schaltet weiter: Tabelle, Grafik, Beides, dann wieder von vorn. Der Knopf zeigt die Ansicht, die der nächste Klick einstellt.
- Ein Rechtsklick auf den Knopf (iPad: lange drücken) öffnet ein Menü, in dem man die Ansicht direkt wählt. Der Tooltip nennt alle drei Ansichten in ihrer Reihenfolge und zeigt, welche gerade aktiv ist.

## Version 6.06 (2026-12-05): Internal Server Error nach frischer Installation

Korrekturen:
- Nach einer Installation am 4. oder 5.12.2026 zeigte der Browser nur „Internal Server Error“. Schuld war eine fehlerhafte Version eines Zusatzpakets (opentelemetry-api 1.46.0). Die Installation nimmt jetzt immer die getesteten Paketversionen; ein erneuter Start des Installers repariert eine betroffene Installation.

## Version 6.05 (2026-12-03): Farbbalken bei Set_CandleTab erscheint

Korrekturen:
- Set_CandleTab: Der in 6.04 angekündigte Farbbalken mit „An LED zeigen“ erschien nicht, weil die Parameter anders heißen. Jetzt sind Min und Max HSV Farbe Farbbalken.

## Version 6.04 (2026-12-03): Farbbalken bei Set_CandleTab

Neue Funktionen:
- Set_CandleTab: Min HSV Farbe und Max HSV Farbe haben jetzt wie RGB_Heartbeat_Color einen Farbbalken mit Farbfeld statt eines einfachen Schiebereglers.
- Neben jedem Farbbalken schaltet die Glühbirne „An LED zeigen“ ein: Solange sie an ist, leuchtet die LED 0 in der Farbe des Reglers (nur der Farbton, ohne Flackern der Kerze).

## Version 6.03 (2026-12-03): Verständlichere Meldungen beim Start (Wunsch aus dem Forum)

Neue Funktionen:
- Die Meldung beim Start nach nicht gespeicherten Änderungen heißt jetzt „Gesicherter Stand gefunden“ (nach Absturz, Stromausfall oder geschlossenem Browserfenster) bzw. „Sicherungskopie gefunden“ (nach „Beenden ohne Speichern“) und erklärt, was „Verwerfen“ bewirkt.
- Neue Einstellung „Nach „Beenden ohne Speichern“ beim Start fragen“ (Allgemeine Einstellungen, Vorgabe an). Ohne Haken fragt das Programm danach nicht, die Sicherungskopie wird beim Start gelöscht. Die Meldung nach einem Absturz kommt immer.

## Version 6.02 (2026-12-03): Makroauswahl verschiebbar

Neue Funktionen:
- Das Fenster der Makroauswahl lässt sich an der Titelzeile verschieben (Maus und Touch), damit man die Tabelle dahinter sehen kann. Beim nächsten Öffnen sitzt es wieder in der Mitte.

## Version 6.01 (2026-12-03): Nano Full Memory unter Linux (Issue 112)

Korrekturen:
- Nano Full Memory: Beim Übersetzen unter Linux kam „UnknownBoard: Unknown board ID nanoatmega328full“. PlatformIO findet die eigene Platine jetzt auch dort (Issue 112).

## Version 6.00 (2026-12-02): DMX unter Linux

Korrekturen:
- DMX: Beim Übersetzen unter Linux (und macOS) kam die Fehlermeldung, dass DmxInterface.h nicht gefunden wird. Der erzeugte Header benutzt jetzt den richtigen Dateinamen DMXInterface.h. Unter Windows fiel das nicht auf (Issue 111).
