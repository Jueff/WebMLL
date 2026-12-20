# PeterScheulde MobaLedLib Extension 

The library adds Peters alternativ duo-scheduler to MobaLedLib.

More information see https://wiki.mobaledlib.de.

Questions / suggestions / praise / ...
  mobaledlib@gmx.de

**Revision History:**

**Ver.: 0.10** 16.12.2025: initial test release
**Ver.: 0.11** 06.03.2026: Anpassung my_FirstLedStatus auf P_Schedule 0.21. und Debugausgaben.
**Ver.: 0.12** 18.06.2026: Random anpassen wegen Pico 2W. Random darf nicht mit Zufall = 0 aufgerufen werden (Danke Jörn).
**Ver.: 0.13** 18.06.2026: Fehlerbehebung.
**Ver.: 0.14** 10.12.2026: Korrektur (Jürgen): IfMyTime mit uint16 statt uint8 (Schaltung ab 12 Uhr),
                           return in IfMyTime, Zeit B bei Neustart vorbelegt, Überlauf mit &0x1FF,
                           Deklarationen ohne Debug-Schalter (Kompilierfehler behoben).
**Ver.: 0.16** 12.11.2026: Anpassung an P_Schedule bzw. Speicherverbrauch.
**Ver.: 0.17** 30.11.2026: Beta Version.
**Ver.: 0.18** 02.12.2026: Sichere Schaltaufträge, wenn mehrere Objekte geschaltet werden (auch bei Zufall = 0).
**Ver.: 0.19** 03.12.2026  Korrektur Loop in Proc_ScheduleDuo.
**Ver.: 0.20** 12.12.2026  Programm-Version über Serial.Write ausgeben mit _PscheduleDuoSerial. 
**Ver.: 0.21** 13.12.2026  Neue Routine für Debug-Ausgaben. Danke an Jürgen (Jueff).
					       LastSwitchMillis() wieder eingeführt, um die Schaltvorgänge bei Zufall = 0 zu verzögern. 
**Ver.: 0.22** 14.12.2026  Neustart: Wenn mehrere Objekte geschaltet werden, wird jetzt ein sofortiger Schaltauftrag ausgelöst.					
**Ver.: 0.23** 15.12.2026  Korrektur: Je nach Compiler (PIO oder IDE) ist das Timingverhalten beim Schalten von LED's 
						   unterschiedlich. Daher kann jetzt die Pause zwischen den Schaltvorgängen angepasst werden.
					       Standard sind 25 mSek. Über "'define _PS_Time xx" kann der Wert angepasst werden. Mehr
						   als 100 mSek sollte aber nicht gewählt werden.
					       Bei mehreren Objekten wird jetzt der Typ (Zeit A oder B) gemerkt, bis alle LED's bearbeitet.
**Ver.: 0.24** 15.12.2026  Da diverse Tests gezeigt haben, dass im MOment nur die Delay-Funktion (5 ms) hilft, wird die LastSwitchMillis()
						   wieder entfernt. 
**Ver.: 0.25** 16.12.2026  Vorschlag (noch nicht auf Hardware geprüft): Schaltlogik läuft in loop() für alle Plattformen (ESP32 über MLLMainLoop im selben Thread wie Update()). loop2() wird nicht implementiert. delay(5) entfällt. ToDoCnt zählt nur LED's im Zielzustand.
**Ver.: 0.26** 17.12.2026  Vorschlag (noch nicht auf Hardware geprüft): Neustart schaltet sofort (SwitchValA/B = MyAktTime() statt MyAktTime() + 1u, der exakte Vergleich wurde bei Zeitsprüngen übersprungen).
**Ver.: 0.27** 17.12.2026  Vorschlag (noch nicht auf Hardware geprüft): Schaltzeiten A und B gelten als erreicht, wenn sie seit dem letzten Tick überschritten wurden (statt exaktem Vergleich).



