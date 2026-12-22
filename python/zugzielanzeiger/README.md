# Zugzielanzeiger für MobaLedLib Studio

Datei-Version: 1.00 (2026-12-20). Basis: Studio 6.46; optionaler Zugzielanzeiger für ESP32.

NiceGUI-Port des TextMessages Tool v4 und PlatformIO-Projekt für den Zugzielanzeiger.

Quelle: https://github.com/raily74/MobaLedLib/tree/main/OLED/Zugzielanzeiger/Sketch
Original-Sketch: Hardi sowie Tobias, Klaus, Freddy und weitere Mitwirkende (siehe Dateikopf).
Die übernommenen Firmware-Dateien behalten ihre Urheber- und Lizenzangaben (LGPL 2.1 oder später laut Sketch).
Die neue Python-Oberfläche und der PlatformIO-Adapter stammen von moosbewohner.

Aufruf in Studio: Werkzeuge → Zugzielanzeiger anzeigen. Der zusätzliche Reiter erscheint rechts neben dem seriellen Monitor. Er ist standardmäßig ausgeblendet und kann über denselben Menüpunkt wieder ausgeblendet werden. Alternativ: Einstellungen → Spezial → Zugzielanzeiger anzeigen. Vorhandene JSON-Dateien können geladen werden.
Beim Übertragen erzeugt Studio im Build-Ordner der aktiven Steuerung `platformio.ini`, den Sketch und `Text_Messages.h`.
Bauen: `pio run -e esp32`.
Hochladen: `pio run -e esp32 -t upload --upload-port COM7` (Port anpassen).
Linux zum Beispiel `/dev/ttyUSB0`. Kein Upload wird automatisch gestartet.

Unterstützt wird ausschließlich ESP32. Die Pins entsprechen der ursprünglichen Steuerungsplatine.
Bei direkter SDA-Umschaltung werden die eingetragenen Werte als GPIO verwendet;
im Multiplexerbetrieb bezeichnen sie TCA9548A-Kanäle (0–31, bis vier Bausteine).

Die Vorschau ist ausschließlich über Rechtsklick auf eine Zugzielzeile erreichbar und öffnet ein kleines Fenster.

WLAN-Übertragung: „Über WLAN übertragen“ öffnet die Zielauswahl für IP-Adresse
oder Hostname und ein optionales, bereits auf dem ESP32 gesetztes OTA-Passwort.
Zuerst wird der aktuelle Stand kompiliert, danach nur firmware.bin gesendet.
Das aktuelle Upload-Passwort wird lokal je Bahnhof gespeichert und in der Ausgabe maskiert.
USB-Anschluss, WLAN-Ziel und aktuelles OTA-Passwort werden in den übrigen Gerätedialogen desselben Bahnhofs vorgeschlagen.
Der Bahnhof-Export entfernt WLAN-Zugangsdaten, Hostnamen und beide OTA-Passwörter; die lokalen Daten bleiben erhalten.
Das Passwort der neuen Firmware wird mit den Projekteinstellungen gespeichert.
Die erste Installation samt WLAN-Zugangsdaten erfolgt per USB.
PC und ESP32 müssen einander erreichen; OTA nutzt UDP 3232 am ESP32 und
für die Rückverbindung TCP 32323 am PC. Es werden keine Firewall-Regeln geändert.
Hardware-Übertragung noch nicht geprüft.

USB-Übertragung: „Über USB übertragen“ listet die Anschlüsse auf, ohne sie zu öffnen.
Nach der Auswahl baut der Editor den aktuellen Stand und startet den PlatformIO-Upload.
Verschwindet der gewählte Anschluss, wird abgebrochen, ohne einen anderen zu wählen.
WLAN-Zugangsdaten zuvor unter Einstellungen eintragen, damit OTA danach erreichbar ist.

WLAN-Startfix: Netzwerkaufbau erfolgt im Hintergrund, ohne fünfsekündige Startwartezeit.
OTA wird erst bei bestehender WLAN-Verbindung gestartet. Nach Verbindungsabbruch wird
OTA beendet und bei erneuter Verbindung wieder gestartet. Wiederverbindung wird bei
fehlendem WLAN alle 15 Sekunden angestoßen. Ohne WLAN-Name bleibt der Netzwerkteil aus.

Unter Einstellungen kann „OTA-Passwort (neue Firmware)“ gesetzt werden.
Ein leeres Feld bedeutet weiterhin OTA ohne Passwort.
Dieses Passwort wird erst beim Installieren der neuen Firmware wirksam.
Beim OTA-Upload muss dagegen das bisher auf dem Gerät gesetzte Passwort verwendet werden.
Das erste Installieren des WLAN-Startfixes bei nicht erreichbarem OTA erfolgt per USB.

## Gemeinsame Studio-Funktionen und getrennte Daten

Der Editor läuft als optionaler, erst beim Öffnen erzeugter Studio-Reiter.
Er nutzt Studios Python/NiceGUI, Übersetzung, Konfiguration und Benutzerordner.
PlatformIO wird über proggen/M08_ARDUINO.Find_PIO gefunden. Es werden weder eine
zweite PlatformIO-Installation noch eine eigene Compilerverwaltung installiert.
Build und Upload verwenden den Studio-Worker und die gemeinsame Prozessausgabe
von headless_esp32_ota.run_streaming. Solange ein Vorgang läuft, sind weitere
Werkzeugaufträge in dieser Studio-Sitzung gesperrt.

Tabellen und Einstellungen des Zugzielanzeigers liegen ausschließlich unter
`<Studio-Datenordner>/Zugzielanzeiger/`. Das eigene PlatformIO-Projekt liegt darunter
in `PlatformIO`. Die LichtMaschinen-Arbeitsmappe, WLAN-Konfiguration je Studio-Blatt
und die Verbindung der LichtMaschine werden nicht übernommen oder verändert.
Ein Upload auf den aktuell verbundenen LichtMaschinen-Anschluss wird abgelehnt;
das gilt für USB und für WLAN, auch bei Hostnamen und zugehöriger IP-Adresse.
Beim Reiterwechsel und beim Beenden mit Speichern wird der Zugzielanzeiger gesichert.

Die Anzeige- und DCC-Logik basiert weiterhin auf Testversion 1.05. Die Multiplexer- und
Ausgabeänderungen aus Testversion 1.06 sind nicht enthalten. Ergänzt wurde die Geräteidentifikation.

Geprüft unter Windows: frischer Studio-Datenordner, optionaler Reiter und Menü,
Build über die vorhandene PlatformIO-Installation sowie automatisierte Prüfungen
zu Datenablage, bestehender LichtMaschinen-Verbindung und gemeinsamem Worker.
USB-/OTA-Hardwareupload und die Oberfläche unter Linux wurden nicht geprüft.

Beim WLAN-Upload werden Prozentwerte und ein Fortschrittsbalken angezeigt.
Das Protokoll enthält nach Ende ausdrücklich Erfolg oder Fehler. 100 Prozent
übertragene Bytes allein ersetzen nicht die abschließende Erfolgsprüfung.

Geräteidentifikation (Firmware-Port 1.03):
- `~MLLINFO` antwortet mit `~MLLINFO type=ZUGZIELANZEIGER platform=ZZA ver=1.03`.
- `~MLLIDENT 1` lässt die vorhandene Status-LED schnell blinken; `~MLLIDENT 0` beendet das Blinken. Ohne erneute Anforderung endet es nach 1,8 Sekunden.
- `~MLLIDENTITY` liefert dieselbe Kennung unter diesem Präfix; `~MLLIDENTITY 1/0` ist zusätzlich als Alias unterstützt. Studio verwendet regulär MLLINFO und MLLIDENT.
- USB arbeitet weiterhin mit 115200 Baud. Die vorhandenen `#`-Anzeigebefehle bleiben erhalten; Admin-Befehle werden getrennt verarbeitet.
- Über WLAN steht der Studio-Gerätekanal TCP 2323 mit dem vorhandenen HMAC-SHA256-Anmeldeverfahren bereit. Passwort ist das aktuelle OTA-Passwort, bei leerem OTA-Passwort entsprechend leer.
- Vor Firmware-Uploads wird die Kennung abgefragt. Ein bekannter fremder Gerätetyp sperrt den Upload in beiden Richtungen. Studio nutzt dabei seine vorhandene Portabfrage und den authentifizierten WLAN-Kanal, keine zweite serielle Implementierung.
- Alte Firmware ohne Kennung und leere ESP32 bleiben erstmalig installierbar. Fehlende Kennung wird beim Zugzielanzeiger im Protokoll angezeigt; in diesem Fall ist keine sichere Typzuordnung möglich. Nach der ersten USB-Aktualisierung steht die neue Kennung zur Verfügung.
- Die Kennung schützt vor Verwechslungen in den Studio-Uploadwegen; manuelles Flashen mit externen Werkzeugen wird dadurch nicht verhindert.

Mehrere Bahnhöfe / Steuerungen:
- Beim ersten Öffnen wird nach einem Namen gefragt. Eine vorhandene Zugzielanzeiger.json wird in den ersten Reiter übernommen, die Originaldatei bleibt erhalten.
- Neben den Bereichsreitern stehen die Bahnhofsreiter und ein Plus zum Hinzufügen. Jeder neue Reiter beginnt mit eigenen Daten und einem eigenen Hostnamen.
- Jeder Reiter besitzt eine eigene JSON einschließlich Zugzielen, DCC-Adressen, Gleiszuordnungen, USB-Anschluss, WLAN-/OTA-Ziel und Einstellungen. „Bahnhof laden“ und „Bahnhof exportieren“ gelten jeweils nur für den aktiven Reiter.
- Beim Reiterwechsel werden offene Tabellenänderungen gespeichert. Während Kompilierung oder Übertragung kann die Steuerung nicht gewechselt oder gelöscht werden.
- Ablage im Studio-Datenordner: Zugzielanzeiger/Stations.json für Namen und Auswahl, Zugzielanzeiger/Stations/<Kennung>/Zugzielanzeiger.json je Steuerung. PlatformIO verwendet einen eigenen Build-Ordner je Steuerung und weiterhin die gemeinsame Studio-Installation.
- Rechtsklick auf einen Bahnhofsreiter → „Bahnhof / Steuerung löschen“ öffnet eine Bestätigung. Seine JSON wird zuvor unter Zugzielanzeiger/Deleted/<Kennung>/ gesichert. Andere Reiter bleiben erhalten. Zum Wiederherstellen einen neuen Reiter anlegen und die gesicherte JSON laden.
- Nach dem Löschen aller Reiter kann eine neue Steuerung angelegt werden; bereits übernommene Altdaten werden dabei nicht erneut automatisch importiert.

Kompakte Bedienung:
- Links neben den Bahnhofsreitern stehen Zugziele, Einstellungen, Gleiszuordnung und Steuerung. Einstellungen öffnen ein eigenes Fenster. Steuerung enthält DCC-Adressübersicht, Gerätestand und Hardwarediagnose, Anzeige identifizieren sowie Konfiguration vom Gerät abrufen.
- Oben stehen „Bahnhof laden“, „Bahnhof exportieren“ und „Übertragen“ mit Auswahl USB/WLAN. Separate Schaltflächen für Speichern, Kompilieren, Header-Export und Projekt-Export entfallen.
- Das Speichern im Studio (auch Strg+S) übernimmt die aktuelle ZZA-Tabelle einschließlich offener Zellen in die eigene Bahnhofs-JSON. Bei fehlerhaften Eingaben wird kein erfolgreicher Speichervorgang gemeldet.
- Firmware wird beim Übertragen automatisch gebaut. Ausgabe und Fortschrittsbalken erscheinen in einem eigenen Fenster. Der Balken berücksichtigt beim USB-Upload alle Flash-Blöcke und wird erst nach erfolgreichem Abschluss grün; Fehler werden rot angezeigt.

DCC-Adressen und zusätzliche Gleise:
- Die erste Zugziel-Adresse ergibt sich aus Startadresse + 2 + 2 × aufgerundet(Gleisanzahl / 2). Bei Startadresse 100 sind das 104 für 1–2 Gleise, 106 für 3–4 Gleise, 108 für 5–6 Gleise usw. Es werden keine zusätzlichen Reserveadressen eingefügt.
- Bei vollständiger Gleiszuordnung wird die Anzeige sofort neu berechnet. Leere Zuordnungen ohne Kanal zählen nicht als Gleis.
- Müssen bereits belegte Zugziel-Adressen nach hinten verschoben werden, erscheint vor dem Übernehmen ein Dialog mit alter und neuer erster Adresse, Sicherungsempfehlung, „Trotzdem weiter“ und „Abbrechen“. Abbrechen stellt die vorherige Zuordnung wieder her. Auch Speichern und Übertragen prüfen diese Änderung.
- Rechtsklick → „Ausgewählte Zeilen löschen“ leert die markierten Plätze. Nachfolgende Zugzielzeilen rücken nicht auf. Beide Tabellen erweitern sich am Ende um fünf Zeilen; leere Zugzielzeilen zeigen keine DCC-Adresse.

Alte JSON-Dateien verwenden dieselbe Berechnung ohne Reserve. Ein eventuell aus der kurzzeitigen Testfassung vorhandener `dcc_text_offset` wird ignoriert und beim nächsten Speichern entfernt.

Neue Bahnhöfe beginnen mit fünf leeren Zugzielzeilen und fünf leeren Gleiszuordnungen. Es werden keine Beispielzüge oder Beispielgleise eingetragen. Leere Eingabeplätze besitzen keine aktive DCC-Zuordnung. Bereits vorhandene Bahnhöfe und ausdrücklich importierte Dateien behalten ihre Daten.

In der ersten leeren Zeile stehen halbtransparente Eingabehinweise. Beim Bearbeiten des Felds verschwinden sie. Diese Hinweise sind keine Zellwerte und werden weder gespeichert noch exportiert, übertragen oder für DCC-Zuordnungen gezählt.

Grafische Kanalauswahl der Multiplexer-Steuerung:
- In der Gleiszuordnung öffnet ein Klick auf das Kanalfeld die Draufsicht der Steuerung. Jeder Steckplatz ist über eine Linie mit seinen vier Kanälen verbunden.
- Links stehen die Vierergruppen 16–19, 20–23, 24–27, 28–31. Rechts stehen 12–15, 8–11, 4–7, 0–3.
- Weiß bedeutet frei, Blau ausgewählt, Grau anderweitig belegt und gesperrt. Der Hinweis am belegten Kanal nennt Gleis und Seite. Es sind nur Kanäle von 0 bis 31 auswählbar.
- Mehrfachauswahl ist möglich. Erneutes Anklicken entfernt die Auswahl. „Übernehmen“ aktualisiert die Zuordnung, „Abbrechen“ verwirft die Auswahl. Fremdbelegungen werden beim Übernehmen zusätzlich geprüft.
- Die Zuordnungen sind je Bahnhof unabhängig. Im Modus direkte SDA-Umschaltung bleibt die vorhandene GPIO-Eingabe mit ihren eigenen Plattformregeln erhalten.

Zugziele: Mehrere Zeilen mit Strg, Umschalt oder Mausrahmen markieren und per Rechtsklick kopieren, einfügen oder leeren. Kopien werden in freie Plätze eingefügt und erhalten die DCC-Adresse des Zielplatzes. Belegte Plätze und nachfolgende Zuordnungen werden nicht verschoben. Spaltenfilter, Sortierung und Umordnen sind gesperrt; die globale Suche bleibt verfügbar. Die Spalte Schalter trägt ein eigenes rot-grünes Symbol. Hinweise an Schaltflächen und Feldern sind in sieben Sprachen vorhanden.

In Zugziele sind alle Inhaltsfelder per Doppelklick editierbar. DCC-Adresse und Schalter bleiben schreibgeschützt. Globale Makro-Doppelklicks und die Leertasten-Auswahl des Programm Generators sind auf dessen eigene Tabelle beschränkt.


Erweiterte Gerätefunktionen (ab Firmware 1.02, Identifikation verlängert in 1.03):
- Steuerung → Gerätestand und Hardwarediagnose prüft Multiplexer und Display-ACK pro Kanal. ACK bestätigt die Busantwort, nicht die sichtbare Bildqualität. Fehlende Anzeigen erzeugen keine dauernden Schreibversuche; Wiederholung nach zwei Sekunden.
- Steuerung → Anzeige identifizieren zeigt Kanal und Gleis acht Sekunden auf einem einzelnen OLED. Der ausgewählte Kanal blinkt währenddessen auch in der grafischen Kanalauswahl. Das Fenster bleibt für weitere Identifikationen offen; Schließen beendet die Auswahl. Danach kehrt auf dem OLED der gespeicherte Inhalt zurück. Firmware 1.02 zeigt weiterhin vier Sekunden; für acht Sekunden muss die Firmware vollständig per USB oder WLAN übertragen werden. Ein Konfigurationsupload allein genügt nicht.
- Dieselbe Diagnose zeigt Firmwareversion, Konfigurationsformat, Bahnhofname und Prüfsumme. Unterschiede vor dem Ersetzen werden anhand der Zugzielplätze und Gleiszuordnungen angezeigt.
- Übertragen → Nur Konfiguration übertragen sendet Zugziele, Kanalzuordnungen und DCC-Startadresse ohne Kompilierung über USB oder den authentifizierten WLAN-Gerätekanal TCP 2323. Einmalig muss die Test-Firmware 1.02 übertragen werden. WLAN-Zugangsdaten, Displaytyp, Gruppierungsmodus, Rotation und Zufallsmodus binden weiterhin die Firmware; Änderungen verlangen einen vollständigen Firmware-Upload.
- Pakete verwenden SHA256 und zwei getrennte LittleFS-Dateien. Erst ein vollständig geprüftes Paket wird über einen NVS-Zeiger aktiv. Der ESP32 startet danach neu. Ein unvollständiges Paket wird nach 30 Sekunden verworfen; die vorherige Konfiguration bleibt aktiv. Bei erstmals unformatiertem Dateisystem wird LittleFS erst auf den ausdrücklichen Konfigurationsupload hin eingerichtet.
- Größenlimit: 192 KiB pro Paket, darin höchstens 96 KiB Anzeigetext. Große Konfigurationen bleiben über den vollständigen Firmware-Upload möglich. Die angezeigte Prüfsumme erkennt Unterschiede, sie ersetzt keine Verschlüsselung des WLAN-Kanals. Der vorhandene Studio-HMAC-Handshake bleibt erhalten.
- Gerätekonfiguration abrufen legt nach Bestätigung einen neuen Bahnhofsreiter an. Andere Bahnhöfe bleiben erhalten; USB-Port und WLAN-Ziel des PCs werden nicht auf das Gerät übertragen. Das zurückgelesene JSON enthält die Geräteeinstellungen einschließlich WLAN-Zugangsdaten und ist entsprechend zu behandeln.
- Ein vollständiger Firmware-Upload mit geänderten Quelldaten aktiviert zunächst wieder die neu kompilierten Daten. Eine ältere gespeicherte Laufzeitkonfiguration überlagert diese nicht.
- DCC-Adressübersicht zeigt Rot/Grün-Funktionen und exportiert einen UTF-8-CSV-Adressplan. Leere Plätze bleiben frei, nachfolgende Zuordnungen bleiben positionsgebunden.
- Vorschau: nur Rechtsklick → Zugziel-Vorschau, kleines Fenster mit Gleis und L/R. Schematische Darstellung, kein pixelgenauer U8g2-Emulator. Überlängen werden angezeigt.

Korrekturen aus der Sketchanalyse:
- Arraygrenzen am Ende einer Gleisgruppe, initiale und fehlgeschlagene Multiplexerauswahl, expliziter Reset des Auswahlcaches.
- Fehlende Wire-Einbindung im direkten Betrieb, DCC-Hilfe bei abgeschaltetem DCC, letzte DCC-Adresse bei gerader Textanzahl.
- Wiederholfilter berücksichtigt Adresse und Richtung. DCC wird zwischen Displayaktualisierungen bedient, bereits dekodierte Anforderungen werden begrenzt gepuffert. Überläufe sind im Gerätestatus sichtbar; eine Paketverlustrate an echter Hardware wurde nicht gemessen.
- Richtiger aktueller Text pro Anzeige, überlaufsichere Laufzeittermine, begrenzte serielle Verarbeitung und Timeout für unvollständige Altbefehle, sichere 64-Bit-Funktionstasten und OTA-Prozentberechnung.
- Lauftextpuffer für 120 Nutzzeichen, reservierte Steuerzeichen in Benutzertexten abweisen, Gleisnamen mit führenden Nullen zusammenhängend sortieren und nicht vorhandene GPIOs im direkten Betrieb abweisen.

Prüfstatus: Python-Tests und ESP32-Buildmatrix werden im separaten Testordner protokolliert. Keine echte Hardware geflasht; Display-, DCC-, USB- und WLAN-Betrieb sowie Stromausfall während des Speicherns müssen am Testgerät geprüft werden.

Auch nach einem vollständigen Firmware-Upload ist die kompilierte Konfiguration direkt zurücklesbar, sofern sie innerhalb der genannten Paketgrenzen liegt. Bei größeren Konfigurationen bleibt die lokale JSON die Sicherung; dann meldet das Gerät für diesen Rückleseweg keine verfügbare Konfiguration.

Integration vom 19.12.2026 auf main 6.46: WLAN-Antwortkorrektur MLLAdminCommunication.h 1.04 unverändert übernommen. Der ZZA-TCP-Kanal ruft kein WiFiClient.flush() auf; Dateisystem-Flush bleibt beim Speichern erhalten. Die frühen Standalone-Paketstarter und deren PlatformIO-Umleitungen gehören nicht zur Studio-Integration.

Fehlermeldungen der ZZA-Dialoge werden in der gewählten Studio-Sprache angezeigt. Namensauflösung, Verbindungsablehnung, Zeitüberschreitung und ein nicht antwortendes Display werden getrennt erklärt. Ein nicht auflösbarer Hostname ist keine Displaydiagnose. Datei- und Eingabefehler verwenden ebenfalls übersetzbare Meldungen statt roher Betriebssystemtexte.

Die eigene Plattform `ZZA` ist im Knoten `platforms` von `csv/Lichtmaschinen_prop.json` registriert. Die Gerätekennung verwendet `type=ZUGZIELANZEIGER platform=ZZA`; ESP32 bleibt das Hardware- und Buildziel. Name und Bild der Gerätesuche werden vom gemeinsamen Plattformkatalog geladen. Auch die grafische Kanalauswahl nutzt dessen Bild aus `images/ZZA_image.png`. Die Plattform erscheint nicht als LichtMaschine auf der Startseite. Für die neue Plattformkennung muss die ZZA-Firmware vollständig aktualisiert werden; eine ältere Firmware mit `platform=ESP32` bleibt am Gerätetyp erkennbar, liefert aber noch keine ZZA-Bildzuordnung.

Die Spaltenbreiten der Tabellen Zugziele und Gleiszuordnung werden je Bahnhof in der lokalen JSON gespeichert und nach erneutem Öffnen wiederhergestellt. Eine Breitenänderung speichert nur das Layout, keine noch unbestätigten Einstellungen. Das Layout wird nicht zur Steuerung übertragen und beeinflusst weder Konfigurationsprüfsumme noch Firmwarekennung.

Für Tabellenfelder gelten: Zugnummer 7, Ziel 16, Zuglauf 1 und 2 jeweils 20, Wagenstand 7 und Lauftext 100 Zeichen. Die Uhrzeit behält ihre bisherige Grenze von 5 Zeichen. Die Grenzen stehen im Hinweis am Spaltenkopf und gelten bei Eingabe, Einfügen, Import, Speichern und Übertragen. Zu lange Werte werden mit Zeile und Feld gemeldet, nicht still gekürzt. Bereits gespeicherte ältere Bahnhöfe bleiben zum Korrigieren lesbar.
