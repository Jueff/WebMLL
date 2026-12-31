// Datei-Version: SoundPro 1.00 (2026-12-31, Jürgen Winkler): MLLMainLoop() ruft vor FastLED.show() SoundModulePro::beforeShow() auf (Makro SOUND_PRO_DEFINITON, nur ESP32 und Pico).
//                Zeilen mit '// v7.29'. Entfallen: nichts.
// Datei-Version: AdminZeile 1.00 (2026-12-31, Jürgen Winkler): ESP32 und Pico (Issue 535, 6.2): '~'-Zeilen werden ohne Warten gelesen (MllAdminRead), LEDs und Muster laufen weiter.
//                Zeilen mit '// v7.30'. Entfallen: nichts. Nano unverändert.
// Datei-Version: TagNacht 1.00 (2026-12-30, Harold Linke): Nach einer Pause (zum Beispiel Farbtest) läuft die Tag/Nacht-Uhr normal weiter, statt die Pause im Zeitraffer
//                nachzuholen (Issue 535, 6.9). Zeilen mit '// v7.27'. Entfallen: nichts.
// Datei-Version: RechterArduino 1.00 (2026-12-27, Jürgen Winkler): Zeilen mit '!' (Version des DCC-, Selectrix- oder LNet-Arduino, auch die Testzeile des Programms) an den PC weitergeben. Zeilen mit '// v7.12'.
// Datei-Version: Adressen 1.00 (2026-12-28, Jürgen Winkler): ESP32 und Pico mit Konfigurationsdatei: ohne externe Adressen wird Pin A1 (SEND_DISABLE_PIN, nur Pico)
//                nicht angesteuert, denn USE_EXT_ADDR ist dort jetzt immer gesetzt. Zeilen mit '// v7.10'. Entfallen: nichts.
// Datei-Version: PinAlias 1.00 (2026-12-28, Jürgen Winkler): ESP32 und Pico ohne Konfigurationsdatei: Mainboard_LED mit Pin-Alias (MLL_MB_PINS in LEDs_AutoProg.h) schaltet
//                den GPIO direkt. Zeilen mit '// v7.10'. Entfallen: nichts.
// Datei-Version: Grenzen 1.00 (2026-12-28, Harold Linke): Send_Inputs() und Update_LED2Var() (ESP32, Pico) mit 16-Bit-Zähler, vorher endlos ab 253 Eingängen bzw. 256 Einträgen
//                (Issues 422, 442). CAN: RTR-Rahmen und zu kurze Nachrichten werden verworfen, Länge höchstens 8 (Issue 441). Zeilen mit '// v7.07'.
// Datei-Version: Speichern 1.00 (2026-12-27, Jürgen Winkler): ESP32 und Pico (Issue 324): geänderte Zustände werden gesammelt in den Flash geschrieben (persistence.h 1.01): persistence_loop() in
//                MLLMainLoop() und im Farbtest, persistence_flush() nach CLEAR_STORE_STATUS, vor dem Start der DCC-Schnittstelle und vor dem Neustart. Zeilen mit '// v6.89'. Entfallen: nichts.
// Datei-Version: LED2Var 1.00 (2026-12-27, Jürgen Winkler): ESP32 und Pico: Update_LED2Var() liest Var_Nr mit pgm_read_inch (16 Bit für Variablen über 255). Zeilen mit '// v6.89'.
//                Entfallen: pgm_read_byte_near für Var_Nr. Nano unverändert.
// Datei-Version: Extensions 1.00 (2026-12-27, Jürgen Winkler): ESP32/Pico mit Konfigurationsdatei: SETUP_EXTENSIONS() (LEDs_AutoProg.h) legt die Extensions mit den Argumenten aus der Konfigurationsdatei an,
//                direkt nach MllDynLoad(), vor dem Start von MLLTask (dessen extensions.loop() braucht das gefüllte Feld mllExtensions[]). Zeilen mit '// v6.89'. Entfallen: nichts.
// Datei-Version: Status 1.01 (2026-12-27, Jürgen Winkler): Nano: Handle_Restore_Status prüft den gespeicherten Wert je Typ. Ein zu großer Tasterwert drückte bisher einen Kanal
//                außerhalb der Gruppe und konnte den Status einer anderen Gruppe überschreiben. Zeilen mit '// v6.88'.
// Datei-Version: Überlauf 1.00 (2026-12-27, Jürgen Winkler): Tag/Nacht-Zeitgeber und LDR-Testausgabe überlaufsicher (millis() nach 49,7 Tagen, Issue 373). Zeilen mit '// v6.88'.
//                Entfallen: Next_Time_Update, Next_LDR_Update.
// Datei-Version: Status 1.00 (2026-12-27, Jürgen Winkler): ESP32 und Pico (Issue 335): Ein/Aus-Zeilen mit mehr als 8 Eingängen werden vollständig gespeichert (ein Byte je 8 Eingänge),
//                Eingangskanäle über 255 stehen mit 16 Bit in Store_Values. Ungültige Werte werden je Typ geprüft, RestoreStatus() schreibt nichts. Zeilen mit '// v6.85'. Nano unverändert.
// Datei-Version: Speicher 1.01 (2026-12-25, Jürgen Winkler): Nano: etwa 1 kByte weniger Flash. Das MobaLedLib-Objekt liegt in festem Speicher statt auf dem Heap (malloc/free entfallen, die RAM-Anzeige
//                beim Übersetzen steigt dadurch um die Größe des Objekts, der Bedarf nicht). Heartbeat-LED und Pin A1 (SEND_DISABLE_PIN) werden direkt geschaltet, Warten beim Start ohne delay(),
//                LastTime mit 16 Bit, Channel mit inch_t. Zeilen mit '// v6.78'. ESP32 und Pico: Heartbeat, Pin A1 und Objekt unverändert.
// Datei-Version: Fuse 1.00 (2026-12-23, Jürgen Winkler): Die Startmeldung des Nano enthält das High-Fuse als Hex hinter dem Typ: 'LEDs_AutoProg Ver 3: AM328(DE) ...' (DE = 512 Byte,
//                DA = 2048 Byte für den Bootloader reserviert). Bei 2048 Byte steht dahinter der Bootloader: 'AM328(DA:O)' = alt (57600 Baud), 'AM328(DA:N)' = neu (115200 Baud),
//                erkannt am Register UBRR0 vor Serial.begin(). Print_Start_Msg() gibt die Meldung beim Start und als Antwort auf '#?' aus. Zeilen mit '// v6.78'. Entfallen: Debug_Print_Fuses().
// Datei-Version: Speicher 1.00 (2026-12-23, Jürgen Winkler): Read_Numbers() liest die Zahlen der Befehle '#L', '@' und '$' statt sscanf (Nano: etwa 1,8 kByte weniger Flash). Die Anzahl FFFF
//                ('alle LEDs aus' im Farbtest) wirkt jetzt auch auf dem Nano (vorher -1). Texte mit F() im Flash statt im RAM. Zeilen mit '// v6.61'. Entfallen: sscanf.
// Datei-Version: OTAEnde 1.00 (2026-12-21, Jürgen Winkler): MLLMainLoop() schließt die WLAN-Verbindung (Port 2323) und nimmt keine neue an, solange ein OTA-Update läuft oder der Neustart aussteht.
//                Zeilen mit '// v6.53'. Entfallen: nichts.
// Datei-Version: ExtLoop 1.00 (2026-12-17, Jürgen Winkler): extensions.loop() läuft am Ende von MLLMainLoop() im Thread von MobaLedLib.Update() (Nano/Pico: aus loop(), ESP32: im MLLTask),
//                extensions.loop2() läuft nur auf dem ESP32 in loop() (Kern 1). Vorher: loop() in loop(), loop2() im MLLTask. Zeilen mit '// v6.38'. Entfallen: die alten Aufrufe.
// Datei-Version: ShowColor 1.00 (2026-12-16, Jürgen Winkler): controller.clearLeds(256) im Zweig ohne SETUP_FASTLED durch controller.showColor(CRGB(0, 0, 0), 256, 0) ersetzt.
//                Zeilen mit '// v6.38'. Entfallen: clearLeds(256).
// Datei-Version: USB 1.00 (2026-12-14, Jürgen Winkler): ESP32-S3 mit Serial am nativen USB (HWCDC, ARDUINO_USB_CDC_ON_BOOT=1, ARDUINO_USB_MODE=1): setup() setzt Serial.setTxTimeoutMs(1000).
//                Der Treiber verwirft sonst nach 100 ms ohne Abholen durch den Rechner (connected = false) Teile der Antwortzeilen. Zeilen mit '// v6.36'. Entfallen: nichts.
// Datei-Version: Identify 1.07 (2026-12-11, Jürgen Winkler): ESP32/Pico ohne Konfigurationsdatei (kein schnelles Update): MLL_IDENTIFY schaltet ~MLLIDENT und ~MLLINFO ein
//                (MLLAdminCommunication.h wird auch ohne MLL_DYNAMIC_CONFIG eingebunden, Empfang und MllIdentUpdate() wie dort). Zeilen mit '// v1.07'. Entfallen: nichts.
// Datei-Version: Restore 1.00 (2026-12-11, Jueff, Pull Request 128, Studio 6.21): Handle_Restore_Status setzt die Eingaenge ueber Set_Input(); der gespeicherte Pulse-Taster wird
//                danach wieder losgelassen (erster Druck auf den roten Taster nach dem Einschalten wirkte nicht, Issue 110).
// Datei-Version: Identify 1.06 (2026-11-27, Jürgen Winkler): Empfang ueber MllAdminReceive() (MLLAdminCommunication.h, alle Zeilen mit '~'), MllIdentUpdate() nach Set_Mainboard_LEDs(),
//                ESP32: Kommentare zu LED1_PIN..LED3_PIN (Status LEDs = erstes Pixel von LED Kanal 7). Zeilen mit '// v1.03'.
//                ESP32: Mainboard_LED1..3 (Makro) schalten die Status LEDs ueber MllStatusLedSet() wie das Identify Blinken, keine Pins. Zeilen mit '// v1.04'.
//                v1.06: Mainboard LEDs (ESP32/Pico) kommen als Tabelle (Pin, LED-Nummer, Eingang) aus der Konfigurationsdatei (MllMainboardUpdate). Die alten Zweige
//                fuer USE_NEW_LED_ARRAY 0 sind entfallen (USE_NEW_LED_ARRAY ist immer 1). Zeilen mit '// v1.06'.
//                v1.06: Der SPI Code (USE_SPI_COM) ist entfallen: ist USE_SPI_COM gesetzt, meldet der Compiler einen Fehler (SPI wird nicht mehr unterstuetzt). Reste (DISABLE_SPI_DELAY, Send_Disable_Pin_Active) sind entfernt.
//                v1.06: Der Workaround fuer das Blockieren von FastLED.show() (18.01.25, lastFastledSend/GiveGTX_sem) ist entfallen. delayCount/reviveCount bleiben fuer
//                die Anzeige (DISPLAY_FASTLED_FAULTS) erhalten, sie werden nicht mehr gezaehlt.
// Datei-Version: WLAN-Konfiguration 1.02 (2026-11-22): vorhandenes MLLCFG-Protokoll auf USB und WLAN.
/*
 MobaLedLib: LED library for model railways
 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

 Copyright (C) 2018 - 2026  Hardi Stengelin: MobaLedLib@gmx.de
 Copyright (C) 2020 - 2026  Juergen Winkler: MobaLedLib@gmx.at

 This library is free software; you can redistribute it and/or
 modify it under the terms of the GNU Lesser General Public
 License as published by the Free Software Foundation; either
 version 2.1 of the License, or (at your option) any later version.

 This library is distributed in the hope that it will be useful,
 but WITHOUT ANY WARRANTY; without even the implied warranty of
 MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
 Lesser General Public License for more details.

 You should have received a copy of the GNU Lesser General Public
 License along with this library; if not, write to the Free Software
 Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA  02110-1301 USA
 -------------------------------------------------------------------------------------------------------------


 Autogenerate program for the LEDs Arduino                                                 by Hardi   04.09.19:
 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
 The excel program Prog_Generator_MobaLedLib.xlsm is a graphical user interface for the MobaLedLib.
 It could generate the program to control LEDs and other WS281x components without programming
 knowledge. The user simply fills a table with all wanted functions and start the "Send to Arduino"
 button. The Excel program generates the header file "LEDs_AutoProg.h" which is linked together
 with this program and send to the nano.

 This program could read commands from a railway central using DCC, Selectrix or CAN.

 The Excel program is opened by copying the following line into the address bar of
 Windows Explorer:
 %USERPROFILE%\Documents\Arduino\libraries\Mobaledlib\examples\23_B.LEDs_AutoProg\Prog_Generator_MobaLedLib.xlsm




 Hardware:
 ~~~~~~~~~

 - DCC or Selectrix:    (CAN Bus see below)
   ~~~~~~~~~~~~~~~~~
   The project is used with two two Arduino compatible boards (Uno, Nano, Mega, ...) if the
   commands are read from DCC or Selectrix.
   For DCC an opto coupler (6N137), a diode (1n148) and a 1K resistor is needed.
   For Selectrix two 22K resistors and a DIN5 connector is needed.

   The two Arduinos are connected by three wires (TX1-RX1, GND, A1).
   The A1 line is used to disable the serial transmission while the LEDs are updated.

   The DIN pin of the first LED is connected to pin D6 (LED_DO_PIN).
   An optional heartbeat LED could be connected to pin D3 together with a 470 ohm resistor.

                       .-----------------------------------------------------.
                       |         DCC or Selectrix                            |  The DCC or Selectrix program
 Optocoupler is        |           Arduino Nano: +-----+                     |  must be sent to the Arduino
 used for DCC          |            +------------| USB |------------+        |  at first to make sure that the
 only              +5V |            |            +-----+            |        |  TX line is disabled. Otherwise
                    ^  |            | [ ]D13/SCK        MISO/D12[ ] |        |  the LED Arduino can't be flashed
            ______  |  |            | [ ]3.3V           MOSI/D11[ ]~|        |
           |1     |-'  |            | [ ]V.ref     ___    SS/D10[ ]~|        |
 ---[1K]---|      |    |            | [ ]A0       / N \       D9[ ]~|        |
 t      .--|      |----'  .---------| [ ]A1      /  A  \      D8[ ] |        |
 o      |  |______|-.     |         | [ ]A2      \  N  /      D7[ ] |        |            Selectrix DIN5 connector
        |   6N137   |     |         | [ ]A3       \_0_/       D6[ ]~|        *----[22K]---- Pin 1
 r      |          GND    |         | [ ]A4/SDA               D5[ ]~|        |              Pin 2 --- GND
 a     \/ 1N148           |         | [ ]A5/SCL               D4[ ] |-------------[22K]---- Pin 4
 i     --                 |    +5V  | [ ]A6              INT1/D3[ ]~|-HB LED | with 470 ohm resistor (Opt.)
 l      |                 |     ^   | [ ]A7              INT0/D2[ ] |--------'
 -------'                 |     '---| [ ]5V                  GND[ ] |
                          |         | [ ]RST                 RST[ ] |
                          |  .-GND--| [ ]GND   5V MOSI GND   TX1[ ] |--------*---[3.9K]--.
                          |  |      | [ ]Vin   [ ] [ ] [ ]   RX1[ ] |        |           |
                          |  |      |          [ ] [ ] [ ]          |        |          GND
                          |  |      |          MISO SCK RST         |        |
                          |  |      | NANO-V3                       |        |
                          |  |      +-------------------------------+        |
                          |  |                                               |
                          |  |                                               |
                          |  | LED-Arduino Nano: +-----+                     |
                          |  |      +------------| USB |------------+        |
                          |  |      |            +-----+            |        |
                          |  |      | [ ]D13/SCK        MISO/D12[ ] |        |
                          |  |      | [ ]3.3V           MOSI/D11[ ]~|        |
                          |  |      | [ ]V.ref     ___    SS/D10[ ]~|        |  <== This second program must be send
                          |  |      | [ ]A0       / N \       D9[ ]~|        |      to the LED-Arduino
          SEND_DISABLE -> '---------| [ ]A1      /  A  \      D8[ ] |        |      (23_B.DCC_Rail_Decoder_Receiver.ino)
          line               |      | [ ]A2      \  N  /      D7[ ] |        |
                             |      | [ ]A3       \_0_/       D6[ ]~|---LEDs | WS281x
                             |      | [ ]A4/SDA               D5[ ]~|        |
                             |      | [ ]A5/SCL               D4[ ] |        |
                             | +5V  | [ ]A6              INT1/D3[ ]~|        |
                             |  ^   | [ ]A7              INT0/D2[ ] |        |
                             |  '---| [ ]5V                  GND[ ] |        |
                             |      | [ ]RST                 RST[ ] |        |
                             '-GND--| [ ]GND   5V MOSI GND   TX1[ ] |        |
                                    | [ ]Vin   [ ] [ ] [ ]   RX1[ ] |--------'
                                    |          [ ] [ ] [ ]          |
                                    |          MISO SCK RST         |
                                    | NANO-V3                       |
                                    +-------------------------------+
   The +5V supply lines of both arduinos could be connected together if they are powered from one power supply (one USB).


 - CAN Bus:
   ~~~~~~~
   If the program is used with the Maerklin CAN bus only one Arduino compatible board (Uno, Nano, Mega, ...)
   and a MCP2515 CAN Module is needed (~1.50 Eu Google: "mcp2515 CAN Module China").

   The DIN pin of the WS2811 module is connected to pin D6 (LED_DO_PIN).

     .-----------------------------------------------------.
     | Arduino Nano:    +-----+                            |  +--------------------+
     |     +------------| USB |------------+               |  |INT MCP2515 CAN     |
     |     |            +-----+            |               '--|SCK  ____           |
     '--B5-| [ ]D13/SCK        MISO/D12[ ] |---B4-----\/------|SI- |    |CAN     .-|
           | [ ]3.3V           MOSI/D11[ ]~|---B3-----/\------|SO- |    |      H |o|--- CAN H   to the Maerklin MS2
           | [ ]V.ref     ___    SS/D10[ ]~|---B2-------------|CS- |    |      : |o|--- CAN L   Attention: The CAN bus to the MS2 must be isolated !
        C0 | [ ]A0       / N \       D9[ ]~|   B1             |GND |____|      L '-|            Otherwise the components may be damaged.
        C1 | [ ]A1      /  A  \      D8[ ] |   B0         +5V-|VCC            .. J1|            It's also possible to use a common ground.
        C2 | [ ]A2      \  N  /      D7[ ] |   D7             +--------------------+
        C3 | [ ]A3       \_0_/       D6[ ]~|---D6------> LEDs WS281x                            Don't connect the Arduino ground with one
        C4 | [ ]A4/SDA               D5[ ]~|   D5                                               of the rails!
        C5 | [ ]A5/SCL               D4[ ] |   D4
           | [ ]A6              INT1/D3[ ]~|   D3
           | [ ]A7              INT0/D2[ ] |   D2
  +5V------| [ ]5V                  GND[ ] |
        C6 | [ ]RST                 RST[ ] |   C6
  GND------| [ ]GND   5V MOSI GND   TX1[ ] |   D0
           | [ ]Vin   [ ] [ ] [ ]   RX1[ ] |   D1
           |          [ ] [ ] [ ]          |
           |          MISO SCK RST         |
           | NANO-V3                       |
           +-------------------------------+


 Adapter to connect the ESP32 to the Mainboard
 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
 ESP32    LED / DCC Arduino
 25       D9         Right  switch
 26       D8         Middle switch
 12       D7         Left   switch
 27       D6         LED Bus 0
 32       A4         LED Bus 1
 16       D3         LED 1 (Left   switch) or LED Bus 2
 14       D4         LED 2 (Middle switch) or LED Bus 3
 18       D13        LED 3 (Right  switch) or LED Bus 4
 19       D12        LED Bus 5
 23       D11        LED Bus 6
 0        D5         LED Bus 7  (not available on 30 pin ESP32 module)
 13       D2         DCC Signal   with voltage divider 510/1K if Selectrix is used
 15       A0         CLOCK_K    (RX2), with 3,3V -> 5V level shifter
 34       A2         BUTTONS         , with 1K/2K voltage divider
 33       A3         RESET_K         , with 3,3V -> 5V level shifter
 39       A5         Analog buttons or KEY_80, with 1K/2K voltage divider, change to 100k/220k when using as analog buttons
 36       A6         Analog buttons  , with 100K/220K voltage divider
 35       A7         Day & Night     , with 100K/220K voltage divider
 2        -          Onboard LED
 21       -          SDA I2C Display
 22       -          SCL I2C Display
 EN                  1uF Capacitor to GND to fix boot problems at some ESP boards (See: https://github.com/espressif/esptool/wiki/ESP32-Boot-Mode-Selection)
 4        (A1)       CAN Rx or A1 via Jumper or Selectrix, with optional voltage divider
 5        -          CAN Tx
 1        D0         USB Tx
 3        D1         USB Rx

   Voltage divider
        R1
5V   --[1K]--*---->-  ESP (3.3V)
             |
            |2| R2
            |K|
             |
            _|_




 Adapter to connect the Raspberry PICO to the Mainboard

 !! The PICO Leds BUS must have consecutive pin numbers !!
 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
 PICO    LED / DCC Arduino
 8        D9         Right  switch
 9        D8         Middle switch
 10       D7         Left   switch
 0        D6         LED Bus 0
(1)       A4         LED Bus 1
(2)                  LED Bus 2
(3)                  LED Bus 3
(4)                  LED Bus 4
(5)       D12        LED Bus 5
(6)       D11        LED Bus 6
(7)       -          LED Bus 7
 13       D3         LED 1 (Left   switch)
 12       D4         LED 2 (Middle switch)
 11       D5         LED 3 (Right  switch)
 28       D2         DCC Signal   with voltage divider 510/1K if Selectrix is used
 14       A0         CLOCK_K    (RX2), with 3,3V -> 5V level shifter
 16       A2         BUTTONS         , with 1K/2K voltage divider
 15       A3         RESET_K         , with 3,3V -> 5V level shifter
          A5         Analog buttons or KEY_80, with 1K/2K voltage divider, change to 100k/220k when using as analog buttons
          A6         Analog buttons  , with 100K/220K voltage divider
          A7         Day & Night     , with 100K/220K voltage divider
 25       -          Onboard LED
          -          SDA I2C Display
          -          SCL I2C Display
          (A1)       CAN Rx or A1 via Jumper or Selectrix, with optional voltage divider
          -          CAN Tx
          D0         USB Tx
          D1         USB Rx
 40       5V         5V Supply

   Voltage divider
        R1
5V   --[1K]--*---->-  PICO (3.3V)
             |
            |2| R2
            |K|
             |
            _|_

 Revision History:
 ~~~~~~~~~~~~~~~~~
 12.01.20:  - Improved the Check_Mainboard_Buttons() function
 01.05.20:  - Storing the status to the EEPROM (Functions from Juergen)
 05.05.20:  - Wait 1.5 seconds after booting to prevent flickering of the LEDs if the Arduino is detected from the excel program
 13.05.20:  - Started the SPI interface
 17.05.20:  - The SPI communication is no longer necessary since the TX LED Problem could also be
              solved wit a 3.9K resistor between TX and ground.
              The SPI functions are kept in the software but the are normally disabled by not defining USE_SPI_COM
 05.10.20:  - Added the Mainboard LED function
 07.10.20:  - Added DayAndNight Timer
 08.10.20:  - New method "LED_to_Var()" to set variables controlled by the LED values.
 09.10.20:  - Using port writes to speed up the Mainboard_LED function
            - Added additional pins to the Mainboard_LED function. Now nearly every pin could be
              used as LED pin (New channels 0, 5-16). See definition of the LEDx_PINs below
 10.10.20:  - Added the compiler switch "KeepDarknessCtr"
 11.10.20:  - New Mainboard_LED defines which end with the pin number (Example: Mainboard_LED_A0)
 14.11.20:  - Added the experimental ESP32 support
 19.01.21:  - Added DMX support by Juergen
 10.04.21:  - add new FarbTest protocol without need to reset CPU
 21.04.21:  - Juergen: release ESP32 and DMX512 support
 23.04.21:  - ubit: Added ServoMP3 commands
 24.04.21:  - Juergen: add Pico support
 25.04.21:  - Juergen: improve signaling of DCC status using onboard led (ESP & PICO)
 14.09.21:  - Juergen: add signaling of DCC status with ESP32 onboard led
 29.09.21:  - Juergen: add new feature to enable processing of extra commands outside the core library
 12.10.21:  - Juergen: add new feature to control sound modules attached to the mainboard  (currently limited to Arduino Nano and JQ6500)
 02.01.22:  - Juergen add support for DCC receive on LED Arduino
 02.01.22:  - improve ESP32/PICO EEProm handling
 13.02.23:  - Added functions to read ATTiny GBM signals which is enabled by #define USE_ATTiny_CAN_GBM
              - Tested with
                - Single switch macro: Const(#LED, C2, #InCh, 0, 127)
                - 3 input macro: EntrySignal3_RGB(#LED, #InCh)
 21.03.23:  - if SEND_INPUTS is enabled also SwitchA, SwitchD and Variable changes are notified
 26.04.23:  - Avoid loosing triggers if on/off message comes very fast (LNet)
 08.04.23:  - Improve detection of change switches/variables for SEND_INPUTS feature
 12.12.24:  - fix issue: "ESP32 and hieroglyphics for MLL time" To-Dos#20
            - reset the ESP32 watchdog while in color-test loop
 18.12.24:  - for Pico change DCC_SIGNAL_PIN from 22 to 28, DCC_SIGNAL_PIN may also be set externally
 18.01.25:  - add FastLED revive and fault display feature
            - improve ESP32 startup time
 19.01.25:  - limit ESP32 RMT channels to 6
 23.01.25:  - improve counting and display of freezes/delays
            - remove limit ESP32 RMT channels
 22.04.25:  - fix bug with wrong send buffer size for SEND_INPUTS
 08.02.26:  - keep the LED bus alive even if external program doesn't send any data
 28.02.26:  - Norbert: Added define CAN_BAUD_RATE to allow setting CAN bit rate vie entry in Prog Generator
 17.03.26:  - Hardi: New compiler switch NO_SERIAL_OPTPUT which saves 175 bytes RAN and 980 bytes FLASH
 07.05.26:  - Juergen: fixed not working status storage on PICO platform
              extract platform dependent persistence code into separate header file "persistence.h"
	      add support of extensions interface V2
*/

#include <Arduino.h>
#include "MP3.h"
#include "persistence.h"

#ifndef __LEDS_AUTOPROG_H__
  //#define FASTLED_RMT_MAX_CHANNELS 6
  //#define FASTLED_ESP32_I2S
  #include "LEDs_AutoProg.h"   // This file is generated by "Prog_Generator_MobaLedLib.xlsm"
#endif // __LEDS_AUTOPROG_H__

#ifdef USE_SPI_COM                                                                                            // v1.06: SPI wird nicht mehr unterstuetzt
  #error "SPI (USE_SPI_COM) is no longer supported. Remove the option 'USE_SPI_Communication' / SPI wird nicht mehr unterstuetzt."
#endif

#ifndef ESP32  // The pin is not used by the ESP                                                              // 30.10.20: Juergen
  #define SEND_DISABLE_PIN    A1 // Pin A1 is used to stop the DCC, Selectrix, ... Arduino from sending RS232 characters
  #ifdef __AVR__                                                                                              // v6.78
    #define SEND_DISABLE_SETUP()    FastPin<SEND_DISABLE_PIN>::setOutput()                                    // v6.78
    #define SEND_DISABLE_WRITE(On)  { if (On) FastPin<SEND_DISABLE_PIN>::hi(); else FastPin<SEND_DISABLE_PIN>::lo(); } // v6.78
  #else                                                                                                       // v6.78
    #define SEND_DISABLE_SETUP()    pinMode(SEND_DISABLE_PIN, OUTPUT)                                         // v6.78
    #define SEND_DISABLE_WRITE(On)  digitalWrite(SEND_DISABLE_PIN, On)                                        // v6.78
  #endif                                                                                                      // v6.78
#endif

#ifdef ESP32                                                                                                  // 30.10.20: Juergen
  #include "esp_task_wdt.h"																					  // 05.03.21: Juergen - needed to reset watchdog timer while Farbtest is active
  #if defined(USE_PROTOCOL_SELECTRIX)
    #define SX_SIGNAL_PIN 13   // 22.09.24:  Old: 4
    #define SX_CLOCK_PIN  4    // 22.09.24:  Old: 13
    #define SX_STATUS_PIN  2  // Built in LED
    #include "SXInterface.h"
    #define USE_COMM_INTERFACE
  #elif defined(USE_PROTOCOL_LNET)
    #define LNET_RX_PIN 4
    #define LNET_TX_PIN 13
    #define LNET_STATUS_PIN  2  // Built in LED
    #include "LNetInterface.h"
    #define USE_COMM_INTERFACE
  #else
    #define USE_DCC_INTERFACE
    #define DCC_STATUS_PIN  2  // Built in LED
    #include "DCCInterface.h"
    #ifndef DCC_SIGNAL_PIN                                                                // 18.12.2024 DCC_SIGNAL_PIN may be set externally
      #define DCC_SIGNAL_PIN   13
    #endif
    #define USE_COMM_INTERFACE
  #endif
  #include "InMemoryStream.h"

  #ifdef DISPLAY_FASTLED_FAULTS                                                          // 18.01.24 Juergen add fault display feature
    uint32_t delayCount = 0;
    uint32_t reviveCount = 0;
  #endif
#endif
#ifdef USE_DCC_INTERFACE
  #ifndef USE_COMM_INTERFACE
    #define USE_COMM_INTERFACE
  #endif
  #include "DCCInterface.h"
#endif

#ifndef GEN_BUTTON_RELEASE_COM                                                          // 02.05.23 Juergen add default value if undefined
  #define GEN_BUTTON_RELEASE_COM GEN_AUTOMATIC
#endif

#ifdef ARDUINO_RASPBERRY_PI_PICO
  #define USE_DCC_INTERFACE
  #define USE_COMM_INTERFACE
  #define DCC_STATUS_PIN  LED_BUILTIN
  #include "DCCInterface.h"
  #include "InMemoryStream.h"
  #ifndef DCC_SIGNAL_PIN                                                                // 18.12.2024 DCC_SIGNAL_PIN may be set externally
    #define DCC_SIGNAL_PIN   28                                                         // 18.12.2024 change default pin from 22 to 28, good for PICO and PICO zero
  #endif
#endif


#define LED_DO_PIN          6  // Pin D6 is connected to the LED stripe
#define CAN_CS_PIN          10 // Pin D10 is used as chip select for the CAN bus

#define DCC_INPSTRUCT_START 0  // Start number in the InpStructArray[]

#define SERIAL_BAUD     115200 // Should be equal to the DCC_Rail_Decoder_Transmitter.ino program


#if defined(ESP32)                                                                                                  // 30.10.20: Juergen
  #define LED0_PIN    2          // Onboard Led
  #define LED1_PIN    16         // Not used as LED: yellow status LED = .r of the first pixel of LED channel 7 (MLLIdentify.h). Pin 16 = LED channel 2  // v1.03
  #define LED2_PIN    14         // Not used as LED: white  status LED = .g of the first pixel of LED channel 7. Pin 14 = LED channel 3  // v1.03
  #define LED3_PIN    0          // Not used as LED: blue   status LED = .b of the first pixel of LED channel 7. Pin 0  = LED channel 7  // v1.03
  #define LED4_PIN    33         // Green  HB LED between the Nanos
  #define LED5_PIN    34         // Buttons input KEYBRDx, Pin 7
  #define LED6_PIN    4          // KEY_80, Pin 8
  #define LED7_PIN    12         // KEY_80, Pin 2 AND left   button
  #define LED8_PIN    26         // KEY_80, Pin 3 AND middle button
  #define LED9_PIN    25         // KEY_80, Pin 4 AND right  button
  #define LED10_PIN   18         // KEY_80, Pin 5 (Can't be used together with the CAN)
  #define LED11_PIN   23         // KEY_80, Pin 6          "
  #define LED12_PIN   19         // KEY_80, Pin 7          "
  #define LED13_PIN   5          // CLK Pin CAN module     "
  #define LED14_PIN   32         // KEY_80, Pin 11
  #define LED15_PIN   39         // KEY_80, Pin 12
  #define LED16_PIN   15         // KEYBRD, Pin 5
#elif defined(ARDUINO_RASPBERRY_PI_PICO)                                                                            // 24.04.21: Juergen
  #define LED1_PIN    13          // Left   Yellow LED on the mainboard
  #define LED2_PIN    12          // Middle White  LED on the mainboard
  #define LED3_PIN    11          // Right  Blue   LED on the mainboard
#else // Nano
  #define LED0_PIN    2          // LED Bus 2
  #define LED1_PIN    3          // Left   Yellow LED on the mainboard
  #define LED2_PIN    4          // Middle White  LED on the mainboard
  #define LED3_PIN    5          // Right  Blue   LED on the mainboard
  #define LED4_PIN    A3         // Green  HB LED between the Nanos
  #define LED5_PIN    A2         // Buttons input KEYBRDx, Pin 7
  #define LED6_PIN    A1         // KEY_80, Pin 8
  #define LED7_PIN    7          // KEY_80, Pin 2 AND left   button
  #define LED8_PIN    8          // KEY_80, Pin 3 AND middle button
  #define LED9_PIN    9          // KEY_80, Pin 4 AND right  button
  #define LED10_PIN   10         // KEY_80, Pin 5 (Can't be used together with the CAN)
  #define LED11_PIN   11         // KEY_80, Pin 6          "
  #define LED12_PIN   12         // KEY_80, Pin 7          "
  #define LED13_PIN   13         // CLK Pin CAN module     "
  #define LED14_PIN   A4         // KEY_80, Pin 11
  #define LED15_PIN   A5         // KEY_80, Pin 12
  #define LED16_PIN   A0         // KEYBRD, Pin 5
#endif

/*
Abhaengig von der Konfiguration braucht die alte oder die neue Variante mehr Speicher

Sheet: MB Test 2 KEYBRD
Ohne USE_SWITCH_AND_LED_ARRAY
Der Sketch verwendet 19598 Bytes (60%) des Programmspeicherplatzes. Das Maximum sind 32256 Bytes.
Globale Variablen verwenden 672 Bytes (32%) des dynamischen Speichers, 1376 Bytes für lokale Variablen verbleiben. Das Maximum sind 2048 Bytes.

Mit USE_SWITCH_AND_LED_ARRAY
Der Sketch verwendet 19650 Bytes (60%) des Programmspeicherplatzes. Das Maximum sind 32256 Bytes.
Globale Variablen verwenden 672 Bytes (32%) des dynamischen Speichers, 1376 Bytes für lokale Variablen verbleiben. Das Maximum sind 2048 Bytes.
                     -52

Sheet: MB Test 3 KEY_80
Ohne USE_SWITCH_AND_LED_ARRAY
Der Sketch verwendet 19914 Bytes (61%) des Programmspeicherplatzes. Das Maximum sind 32256 Bytes.
Globale Variablen verwenden 672 Bytes (32%) des dynamischen Speichers, 1376 Bytes für lokale Variablen verbleiben. Das Maximum sind 2048 Bytes.

Mit USE_SWITCH_AND_LED_ARRAY
Der Sketch verwendet 19892 Bytes (61%) des Programmspeicherplatzes. Das Maximum sind 32256 Bytes.
Globale Variablen verwenden 672 Bytes (32%) des dynamischen Speichers, 1376 Bytes für lokale Variablen verbleiben. Das Maximum sind 2048 Bytes.
                     22
*/

/* Tests mit SEND_INPUTS
Deaktiviert: Sketch uses 22130 bytes (68%) of program storage space. Maximum is 32256 bytes. Global variables use 1355 bytes (66%) of dynamic memory, leaving 693 bytes for local variables. Maximum is 2048 bytes.
Aktiviert: 	 Sketch uses 22272 bytes (69%) of program storage space. Maximum is 32256 bytes. Global variables use 1355 bytes (66%) of dynamic memory, leaving 693 bytes for local variables. Maximum is 2048 bytes.
Benoetig als 142 byte
*/

#define USE_NEW_LED_ARRAY   1                                                                                 // 09.11.20:

#if defined TEST_TOGGLE_BUTTONS || defined TEST_PUSH_BUTTONS                                                  // 09.11.20:
  #error "The TEST_TOGGLE_BUTTONS and the TEST_PUSH_BUTTONS functions are no longer supported"
#endif

#ifdef READ_LDR                // Enable the darkness detection functions
  #include "Read_LDR.h"        // process the darkness sensor
  #ifndef LDR_PIN              // The LDR pin could be defined in the Prog_Generator
    #if defined(ESP32)
      #define LDR_PIN      35    // Use 35 if the MobaLedLib "LEDs Main Module" is used
    #elif defined(ARDUINO_RASPBERRY_PI_PICO)
      #define LDR_PIN      26    // Use 26 if the MobaLedLib "LEDs Main Module" is used
    #else
      #define LDR_PIN      A7    // Use A7 if the MobaLedLib "LEDs Main Module" is used
    #endif
  #endif
#endif

#ifdef USE_CAN_AS_INPUT
  #ifdef ESP32
	  #include "MLL_CAN/CAN.h"			   // It's a patched copy of the Sandeep Mistry library (0.3.1)

      #ifndef CAN_BAUD_RATE
        #define CAN_BAUD_RATE 250E3
      #endif

  #else
	  #include "mcp_can_nd.h"      // The MCP CAN library must be installed in addition if you got the error message "..fatal error: mcp_can_nd.h: No such file or directory"
								   // Here we use a local version where the debug mode is disabled (#define DEBUG_MODE 0).
								   // The original source could be downloaded from https://github.com/coryjfowler/MCP_CAN_lib
								   // It's important to disable the debug mode because the debug messages use a lot of RAM.
								   // To prevent this use the F() macro in print() functions like used here.
								   // If your program uses to much memory you get the following warning:
								   //   "Low memory available, stability problems may occur."
								   //
								   // The files are listed in the Arduino IDE, but they don't use memory if USE_CAN_AS_INPUT is disabled
	  #include <SPI.h>
	  #include "Add_Message_to_Filter_nd.h"
	  #ifndef LED_HEARTBEAT_PIN
		 #define LED_HEARTBEAT_PIN A3 // The built in LED can't be use because the pin is used as clock port for the SPI bus
	  #endif
      #ifndef CAN_BAUD_RATE
        #define CAN_BAUD_RATE CAN_250KBPS
      #endif
   #endif
#else // not USE_CAN_AS_INPUT
  #ifndef LED_HEARTBEAT_PIN
    #if defined(ESP32)                                                                                              // 30.10.20: Juergen
      #define DCC_STATUS_PIN  2  // Built in LED
    #elif defined(ARDUINO_RASPBERRY_PI_PICO)                                                                        // 24.04.21: Juergen
      #define DCC_STATUS_PIN  LED_BUILTIN
    #else
      // in case of DCC Interface directly running on LED Nano we need the onboard led for the DCC status signaling
      #if !defined(USE_DCC_INTERFACE)
        #define LED_HEARTBEAT_PIN  13 // Built in LED
      #else
        // we are using the DCC interface directly on the LED Arduino
        #ifndef DCC_SIGNAL_PIN
          #define DCC_SIGNAL_PIN   2
          // save some memory
          #undef SEND_DISABLE_PIN
          #undef USE_RS232_OR_SPI_AS_INPUT
          #undef RECEIVE_LED_COLOR_PER_RS232
        #endif
        unsigned long dccLastIdleMs = 0;
      #endif
    #endif
  #endif
#endif



#ifdef MLL_DYNAMIC_CONFIG                                                                                     // v1.01: LED Anzahl aus der Konfigurationsdatei (MLLDynConfig.h), das Feld wird nach MllDynLoad() angelegt
  uint16_t mllNumLeds = 0;
  CRGB *leds = NULL;
#else
CRGB leds[NUM_LEDS];           // Define the array of leds
#endif
//int dcc=0; // Debug                                                                                           // 19.01.21: Juergen

#if defined(ENABLE_STORE_STATUS) && defined(_USE_STORE_STATUS)                                                // 19.05.20: Juergen
  void On_Callback(uint8_t CallbackType, inch_t ValueId, uint8_t OldValue, uint8_t *NewValue);
  typedef bool(*HandleValueEx_t) (uint8_t CallbackType, inch_t ValueId, uint8_t* Value, uint16_t EEPromAddr, inch_t TargetValueId, uint8_t Options);
#endif
#if _USE_EXT_PROC && defined(_ENABLE_EXT_PROC)                                                                // 26.09.21: Juergen
  uint8_t Handle_Command(uint8_t Type, const uint8_t* arguments, bool process);
#endif

#ifdef MLL_DYNAMIC_CONFIG                                                                                     // Konfiguration liegt im Dateisystem (siehe MLLDynConfig.h)
  #include "MLLDynConfig.h"
#else
  #define MLL_EXT_ADDR_TAB   Ext_Addr
  #define MLL_EXT_ADDR_SIZE  sizeof(Ext_Addr)
  #define MLL_STORE_TAB      Store_Values
  #define MLL_STORE_SIZE     sizeof(Store_Values)
  #define MLL_L2V_TAB        LED2Var_Tab
  #define MLL_L2V_COUNT      (sizeof(LED2Var_Tab)/sizeof(LED2Var_Tab_T))
  MobaLedLib_Prepare();
  #if defined(MLL_IDENTIFY)                                                                                   // v1.07: ~MLLIDENT und ~MLLINFO ohne Konfigurationsdatei (ESP32/Pico)
    #include "MLLAdminCommunication.h"                                                                                // v1.07
  #endif                                                                                                      // v1.07
#endif

// Mit Konfigurationsdatei ist USE_EXT_ADDR immer gesetzt, die Adresstabelle kann leer sein. Pin A1 (beim Pico GP27)                 // v7.10
// bleibt dann frei, er darf zum Beispiel an einen Schalter angeschlossen sein.                                                      // v7.10
#ifdef MLL_DYNAMIC_CONFIG                                                                                     // v7.10
  #define SEND_DISABLE_USED  (MLL_EXT_ADDR_SIZE > 0)                                                          // v7.10
#else                                                                                                         // v7.10
  #define SEND_DISABLE_USED  true                                                                             // v7.10
#endif                                                                                                        // v7.10
#define MobaLedLib (*pMobaLedLib)

#if defined LED_HEARTBEAT_PIN && LED_HEARTBEAT_PIN >= 0
  #ifdef __AVR__                                                                                              // v6.78
    // Wie LED_Heartbeat_C aus der MobaLedLib, aber mit festem Pin: braucht digitalWrite() und digitalRead() nicht // v6.78
    class Fast_Heartbeat_C                                                                                    // v6.78
    {                                                                                                         // v6.78
    public:                                                                                                   // v6.78
      Fast_Heartbeat_C() { FastPin<LED_HEARTBEAT_PIN>::setOutput(); }                                         // v6.78
      void Update(uint16_t Period = 1000)                                                                     // v6.78
      {                                                                                                       // v6.78
        uint8_t t4 = millis()>>2;                                                                             // v6.78
        if ((uint8_t)(t4 - HB_Time) >= Period/8)                                                              // v6.78
           {                                                                                                  // v6.78
           HB_Time = t4;                                                                                      // v6.78
           FastPin<LED_HEARTBEAT_PIN>::toggle();                                                              // v6.78
           }                                                                                                  // v6.78
      }                                                                                                       // v6.78
    private:                                                                                                  // v6.78
      uint8_t HB_Time = 0;                                                                                    // v6.78
    };                                                                                                        // v6.78
    Fast_Heartbeat_C LED_HeartBeat;        // Heartbeat-LED: blinkt, solange das Programm läuft               // v6.78
  #else                                                                                                       // v6.78
  LED_Heartbeat_C LED_HeartBeat(LED_HEARTBEAT_PIN); // Initialize the heartbeat LED which is flashing if the program runs.
  #endif                                                                                                      // v6.78
#endif

#if defined MLL_OTA_SAVED_WIFI && defined(USE_OTA)
  char Buffer[3][13] = {};
#elif defined USE_COMM_INTERFACE                                                                              // 12.11.20 Juergen use second buffer for DCC interface communication  // v1.06
  char Buffer[2][13] = {"",""};
#else
  char Buffer[1][13] = {""};
#endif

#ifdef ESP32                                                                                                  // 30.10.20: Juergen
  TaskHandle_t  MLLTaskHnd ;
  #include "esp_log.h"
#endif

#if defined USE_COMM_INTERFACE
#if !defined(__AVR__)
InMemoryStream stream(256);
#endif
#endif
#if defined USE_COMM_INTERFACE
CommInterface* commInterface;
#endif

#if defined(MLL_EXTENSIONS_COUNT)
ExtensionProcessor extensions(mllExtensions,MLL_EXTENSIONS_COUNT);
#endif

#if defined(ENABLE_STORE_STATUS) && defined(_USE_STORE_STATUS)                                                // 19.05.20:  New feature from Juergen
    void StoreStatus(uint16_t EEPromAddr, uint8_t status);                                                    // 01.05.20:
#endif

// Forward defines to help the Arduino builder. They are important for the fast build of the ESP32
void Proc_Color_Cmd(const char *Buffer);
#if defined(MLL_OTA_SAVED_WIFI) && defined(USE_OTA) && defined(RECEIVE_LED_COLOR_PER_RS232)
static bool mllNetworkDirect = false;
#endif
void Receive_LED_Color_per_RS232(Stream &port, bool network = false);
void Update_InputCh_if_Addr_exists(uint16_t ReceivedAddr, uint8_t Direction, uint8_t OutputPower);
bool Get_Char_from_RS232_or_SPI(char &c, uint8_t &Buff_Nr);
void Proc_Received_Char();
void setup();
void Set_Mainboard_LEDs();
void loop();
void MLLTask( void * parameter );
void MLLMainLoop();


//-------------------------------------
void Set_Input(inch_t channel, uint8_t On)                                                   // 18.04.23: additional helper function
//-------------------------------------
{
// the LNet protocol sends on/off messages only once. If off message comes very fast after an on, e.g. if messages are buffered by the communication arduino,
// MobaLedLib will miss the trigger. So we need to do an extra MobaLedLib.update() to handle INP_TURNED_ON and INP_TURNED_OFF cases.
// it has not been reported, but it may also occur with DCC or CAN

    byte inp = MobaLedLib.Get_Input(channel);
    if ((inp==INP_TURNED_OFF && On) || (inp==INP_TURNED_ON && !On))
        {
        MobaLedLib.Update();
        }
    MobaLedLib.Set_Input(channel, On);
}


#if defined RECEIVE_LED_COLOR_PER_RS232 || defined USE_RS232_OR_SPI_AS_INPUT                                  // v6.61
//-----------------------------------------------------------------------------
uint8_t Read_Numbers(const char *p, uint8_t Base, uint16_t *Values, uint8_t Max)                              // v6.61
//-----------------------------------------------------------------------------
// Liest bis zu Max Zahlen (Base 10 oder 16), getrennt durch Leerzeichen, und liefert die Anzahl der gelesenen Zahlen.
// Ersetzt sscanf: das braucht auf dem Nano etwa 1,8 kByte Flash.
{
  uint8_t Cnt = 0;
  while (Cnt < Max)
     {
     while (*p == ' ') p++;
     const char *Start = p;
     uint16_t Val = 0;
     for (;; p++)
         {
         uint8_t Digit = *p - '0';
         if (Digit > 9)
            {
            Digit = (*p | 0x20) - 'a';     // Klein- und Großbuchstaben
            if (Digit > 5) break;
            Digit += 10;
            }
         if (Digit >= Base) break;
         Val = Val * Base + Digit;
         }
     if (p == Start) break;                // Keine Zahl
     Values[Cnt++] = Val;
     }
  return Cnt;
}
#endif                                                                                                        // v6.61

#ifdef START_MSG                                                                                              // v6.78
#ifdef __AVR__                                                                                                // v6.78
  #include <avr/boot.h>                                                                                       // v6.78
  #include <avr/eeprom.h>                                                                                     // v6.78
  #include <util/atomic.h>                                                                                    // v6.78
  char Boot_Type = 0;                      // Bootloader: 'O' = alt, 'N' = neu, 0 = unbekannt                 // v6.78

//---------------------------------------------------                                                         // v6.78
static void Print_Hex_Digit(Print &Out, uint8_t Digit)                                                        // v6.78
//---------------------------------------------------                                                         // v6.78
// Eine Hex-Ziffer. Print::print(Zahl, HEX) braucht auf dem Nano etwa 110 Byte mehr Flash.                    // v6.78
{                                                                                                             // v6.78
  Out.print((char)(Digit + (Digit < 10 ? '0' : 'A' - 10)));                                                   // v6.78
}                                                                                                             // v6.78
#endif                                                                                                        // v6.78
//---------------------------------
void Print_Start_Msg(Print &Out)                                                                              // v6.78
//---------------------------------
// Startmeldung ohne Zeilenende. Nano: das High-Fuse steht als Hex hinter dem Typ: "LEDs_AutoProg Ver 3: AM328(DE) 3.6.0 ..."
// Bei mehr als 512 Byte für den Bootloader folgt Boot_Type: "AM328(DA:O)". Kein Komma: danach beginnen für das Programm die LED Zahlen.
{
  #if defined(boot_lock_fuse_bits_get) && defined(GET_HIGH_FUSE_BITS)                                         // v6.78
    uint8_t HFuse;                                                                                            // v6.78
    eeprom_busy_wait();                    // Während die EEPROM schreibt, lassen sich die Fuses nicht lesen     v6.78
    ATOMIC_BLOCK(ATOMIC_RESTORESTATE) { HFuse = boot_lock_fuse_bits_get(GET_HIGH_FUSE_BITS); }                // v6.78
    uint8_t Spaces = 0;                                                                                       // v6.78
    char c;                                                                                                   // v6.78
    for (const char *p = PSTR(START_MSG); (c = pgm_read_byte(p)) != 0; p++)                                   // v6.78
        {
        if (c == ' ' && ++Spaces == 4)     // Der Typ endet am vierten Leerzeichen                               v6.78
           {
           Out.print('('); Print_Hex_Digit(Out, HFuse >> 4); Print_Hex_Digit(Out, HFuse & 0x0F);              // v6.78
           if (Boot_Type && (HFuse & 0x06) != 0x06) { Out.print(':'); Out.print(Boot_Type); }                 // v6.78
           Out.print(')');                                                                                    // v6.78
           }
        Out.print(c);                                                                                         // v6.78
        }
  #elif defined(MLL_DYNAMIC_CONFIG)        // START_MSG ist eine Funktion (Text aus der Konfigurationsdatei), F() braucht ein Literal  v6.78
    Out.print(START_MSG);                                                                                     // v6.78
  #else                                                                                                       // v6.78
    Out.print(F(START_MSG));                                                                                  // v6.78
  #endif                                                                                                      // v6.78
}
#endif // START_MSG                                                                                           // v6.78

#ifdef RECEIVE_LED_COLOR_PER_RS232
//-------------------------------------
void Proc_Color_Cmd(const char *Buffer)                                                                       // 03.11.19:
//-------------------------------------
{
  // int Led, r, g, b, Leds, cnt; // v6.61 (entfallen)
  // #Lll rr gg bb nn
  // if ((cnt = sscanf(Buffer, "L %x %x %x %x %x", &Led, &r, &g, &b, &Leds)) == 5) // v6.61 (entfallen)
  uint16_t Val[5];                         // Led, r, g, b, Anzahl                                               v6.61
  uint8_t cnt = Read_Numbers(Buffer+1, 16, Val, 5);                                                           // v6.61
  if (cnt == 5)                                                                                               // v6.61
       {
       // for (int i = Led; i < NUM_LEDS && i < Led+Leds; i++)    // 20.01.21:  Old: "i <= 255 && ..": Prevent crash if "Alle LEDs aus" is pressed in Farbtest. // v6.61 (entfallen)
       for (uint16_t i = Val[0]; i < NUM_LEDS && Val[4] > 0; i++, Val[4]--)                                   // v6.61: Die Anzahl darf bis FFFF gehen
           {
           // leds[i].r = r; // v6.61 (entfallen)
           // leds[i].g = g; // v6.61 (entfallen)
           // leds[i].b = b; // v6.61 (entfallen)
           leds[i].r = Val[1];                                                                                // v6.61
           leds[i].g = Val[2];                                                                                // v6.61
           leds[i].b = Val[3];                                                                                // v6.61
           }
       }
  else { Serial.print(F("#Wrong Cnt:'")); Serial.print(Buffer); Serial.print(F("':")); Serial.println((char)('0' + cnt)); } // v6.78: cnt ist hier 0 bis 4

  //Serial.println(Buffer); //
}

#ifdef ESP32                                                                                                  // 30.10.20: Juergen
  void MLLTask(void* parameter);
  void MLLMainLoop();
  void ResetArduino() { ESP.restart();} // Restart the ESP32
#else
  void (* ResetArduino)(void) = 0; // Restart the Arduino
#endif

//--------------------------------
void Receive_LED_Color_per_RS232(Stream &port, bool network)                                                                            // 03.11.19:
//--------------------------------
{
#ifdef SEND_DISABLE_PIN
  SEND_DISABLE_WRITE(1); // Tell the DCC Arduino to be quiet                                                   // v6.78
#endif
  char usbBuffer[32] = "";
  bool usbOverflow = false;
#if defined(MLL_OTA_SAVED_WIFI) && defined(USE_OTA)
#ifdef MLL_DYNAMIC_CONFIG                                                                                     // v1.01
  static CRGB *effectPixels = NULL;
  #define EFFECT_PIXELS_BYTES (mllNumLeds * sizeof(CRGB))
  #define EFFECT_PIXELS_OK    (effectPixels != NULL)
#else
  static CRGB effectPixels[NUM_LEDS];
  #define EFFECT_PIXELS_BYTES sizeof(effectPixels)
  #define EFFECT_PIXELS_OK    true
#endif
  static char networkBuffer[32] = "";
  static bool networkOverflow = false;
  static unsigned long networkLastUpdate = 0;
  if (network && !mllNetworkDirect)
  {
#ifdef MLL_DYNAMIC_CONFIG                                                                                     // v1.01
    if (!effectPixels) effectPixels = (CRGB*)malloc(EFFECT_PIXELS_BYTES + sizeof(CRGB));
    if (effectPixels) memcpy(effectPixels, leds, EFFECT_PIXELS_BYTES);
#else
    memcpy(effectPixels, leds, sizeof(effectPixels));
#endif
    networkBuffer[0] = 0;
    networkOverflow = false;
    mllNetworkDirect = true;
  }
#endif
  unsigned long usbLastUpdate = 0;
#if defined(MLL_OTA_SAVED_WIFI) && defined(USE_OTA)
  char *Buffer = network ? networkBuffer : usbBuffer;
  bool &overflow = network ? networkOverflow : usbOverflow;
  unsigned long &lastLEDUpdate = network ? networkLastUpdate : usbLastUpdate;
#else
  char *Buffer = usbBuffer;
  bool &overflow = usbOverflow;
  unsigned long &lastLEDUpdate = usbLastUpdate;
#endif
#ifndef LEDS_PER_CHANNEL
  uint8_t JustStarted = 1;
#endif
  while (1)
     {
#if defined(MLL_OTA_SAVED_WIFI) && defined(USE_OTA)
     if (network && !static_cast<WiFiClient &>(port).connected())
     {
         if (EFFECT_PIXELS_OK) memcpy(leds, effectPixels, EFFECT_PIXELS_BYTES);                              // v1.01 (vorher: memcpy(leds, effectPixels, sizeof(effectPixels)))
         mllNetworkDirect = false;
         return;
     }
#endif
     #if defined LED_HEARTBEAT_PIN && LED_HEARTBEAT_PIN >= 0                                                  // 13.05.20:
       LED_HeartBeat.Update(300); // Fast Flash
     #endif

     // 08.02.26 Juergen
     // keep the LED bus alive even if external program doesn't send any data
     if ((millis()-lastLEDUpdate) > 900) 
     {
        FastLED.show();                       // Show the LEDs (send the leds[] array to the LED stripe)
        lastLEDUpdate = millis();
     }

     unsigned int processed = 0;
     while (port.available() > 0 && (!network || processed++ < 128))
        {
        char c = port.read();
        switch (c)
           {
           case '#': *Buffer = '\0'; overflow = false; break;
           case '\r': break;
           case '\n': // Proc buffer       (For tests with the serial console of Arduino use "Neue Zeile" and not "..(CR)" )
                      if (overflow) { overflow = false; *Buffer = 0; break; }
#ifndef LEDS_PER_CHANNEL
                      if (JustStarted)
                           JustStarted = 0;
                      else
#endif
					       {
                           switch (*Buffer)
                             {
#ifdef LEDS_PER_CHANNEL
							 case '?':
//                       char s[100]; sprintf(s, "#?%s%s", START_MSG,LEDS_PER_CHANNEL); port.println(s);  // Debug

                             // port.print("#?"); // v6.61 (entfallen)
                             port.print(F("#?"));															   // 13.03.21 Juergen inform farbtest about led count per channel // v6.61
										Print_Start_Msg(port);                             // v6.78
#ifdef MLL_DYNAMIC_CONFIG                                                                                     // v6.61: LEDS_PER_CHANNEL ist eine Funktion, F() braucht ein Literal
                             port.println(LEDS_PER_CHANNEL);
#else                                                                                                         // v6.61
                             port.println(F(LEDS_PER_CHANNEL));                                               // v6.61
#endif                                                                                                        // v6.61
										break;
                             case 'X':
#if defined(MLL_OTA_SAVED_WIFI) && defined(USE_OTA)
                                       if (network)
                                       {
                                         if (EFFECT_PIXELS_OK) memcpy(leds, effectPixels, EFFECT_PIXELS_BYTES);   // v1.01 (vorher: memcpy(leds, effectPixels, sizeof(effectPixels)))
                                         mllNetworkDirect = false;
                                       }
#endif
                                       return;						                                                   // 13.03.21 Juergen stop Receive_LED_Color_per_RS232 without rebooting
#else
                             case 'E': persistence_flush();                                                   // v6.89
                                       ResetArduino(); // Restart the Arduino
#endif
                             case 'L': Proc_Color_Cmd(Buffer);
                             {
                               lastLEDUpdate = 0;   // force an update
                               break;
                             }
                             default:  port.print(F("#Unknown cmd:'")); port.print(Buffer); port.println(F("'"));// Debug
                                       if (network) break;
                                       return;									       // 02.01.22: Juergen avoid hangup
                             }
                           }
#ifdef ESP32
         esp_task_wdt_reset();                                                                                // 14.08.24: Juergen -  reset watchdog timer, even if serial data is always available
#endif
                      break;
           default:   { // Add character to Buffer
                      if (overflow) break;
                      uint8_t len = strlen(Buffer);
                      if (len < sizeof(usbBuffer)-1)
                           {
                           Buffer[len++] = c;
                           Buffer[len]   = '\0';
                           }
                      else {
                           *Buffer = '\0';
                           overflow = true;
                           port.println(F("Buffer overflow")); // Debug
#ifdef ESP32
         esp_task_wdt_reset();                                                                                // 14.08.24: Juergen -  reset watchdog timer, even if serial data is always available
#endif
                           }
                      }
           }
        }
     if (network) return;
     #if defined(USE_DMX_PIN)                                                                                 // 20.01.21:
         dmxInterface.loop();
     #endif
#ifdef ESP32
         esp_task_wdt_reset();                                                                                    // 05.03.21: Juergen -  reset watchdog timer, because we are in an endless loop
         vTaskDelay(10);
         yield();
#endif
     persistence_loop();                                                                                      // v6.89: der Farbtest hält die Hauptschleife an
     }
}
#endif // RECEIVE_LED_COLOR_PER_RS232

#ifdef USE_EXT_ADDR
  /*
   Problem:
   Bei der Lenz Zentrale LZV100 von Rolf wird keine Message beim
   loslassen des Tasters geschickt ;-(
   Das fuehrt dazu, dass die mit den Tasten verknuepften Ausgaenge nicht mehr aus gehen.
   Als Abhilfe wird die letzte Taste und der Zeitpunkt zu dem sie empfangen wurde
   gespeichert. Nach 400ms wird automatisch das Taste losgelassen Ereignis generiert.
   Wenn eine andere Taste empfangen wird wird die alte Taste ebenfalls "losgelassen".
  */
  //#define GEN_BUTTON_RELEASE                                                        // 13.12.22: Juergen - disable GEN_BUTTON_RELEASE by default
  #ifdef GEN_BUTTON_RELEASE
    inch_t   LastChannel;
    uint16_t LastTime = 0;                 // Untere 16 Bit von millis(), 0 = keine Taste gedrückt            // v6.78
  #endif


   //-----------------------------------------------------------------------------------------------
   void Update_InputCh_if_Addr_exists(uint16_t ReceivedAddr, uint8_t Direction, uint8_t OutputPower)
   //-----------------------------------------------------------------------------------------------
   {
     #ifdef USE_CAN_AS_INPUT                                                          // 02.01.2022 Juergen process ADDR_OFFSET here to be more generic
        ReceivedAddr += ADDR_OFFSET;
     #endif
     //Serial.print(F("Update_InputCh_if_Addr_exists ")); Serial.println(ReceivedAddr); // Debug

     inch_t Channel = DCC_INPSTRUCT_START;                                                                    // v6.78
#if defined(MLL_EXTENSIONS_COUNT) && defined (USE_EXTENSIONS_V2)
     ReceivedAddr = extensions.onAccessoryCommand(MobaLedLib, ReceivedAddr, Direction, OutputPower, Channel, MLL_EXT_ADDR_TAB, MLL_EXT_ADDR_SIZE); if (ReceivedAddr==0) return;
#endif
     for (const uint8_t *p = (const uint8_t*)MLL_EXT_ADDR_TAB, *e = p + MLL_EXT_ADDR_SIZE; p < e; )
         {
         uint16_t Raw_Addr = pgm_read_word_near(p); p+=2;
         uint16_t Addr     = Raw_Addr & ADDR_MSK;
         uint16_t InTyp    = Raw_Addr & ~ADDR_MSK;
         uint8_t  InCnt    = pgm_read_byte_near(p); p++;
         //Serial.print("Addr:"); Serial.print(Addr); Serial.print(" InTyp:"); Serial.print(InTyp,HEX); Serial.print(" InCnt:"); Serial.println(InCnt); // Debug
         uint16_t ChkBut = InTyp;

         for (uint8_t In = 0; ; ) // Loop over InCnt
             {
             //Serial.print(In); Serial.print(" "); // Debug
             //Serial.print("In="); Serial.print(In); Serial.print(" ChkBut="); Serial.print(ChkBut,HEX); Serial.print(" Dir "); Serial.println(Direction); // Debug
             if (Addr == ReceivedAddr) // Addr is matching
                  {
                  if  (ChkBut == S_ONOFF // OnOff switch
                       #if defined(USE_ATTiny_CAN_GBM)                                                        // 12.02.23:
                           || ChkBut == O_RET_MSG
                       #endif
                      )
                       {
#ifdef COMMANDS_DEBUG
                       char s[48]; sprintf(s, "OnOff: Addr %i Channel[%i]=%i Pow=%i", Addr, Channel, Direction, OutputPower); Serial.println(s);  // Debug
#endif
                       if (OutputPower > 0)
                            {
                            Set_Input(Channel, Direction > 0);                                                // 18.04.23: Juergen call helper function
                            }
                       return ;
                       }
                  else { // Push Button
                       #if TWO_BUTTONS_PER_ADDRESS // DCC and CAN use the direction to distinguish between "Red" and "Green"
                          if (   (ChkBut == B_RED   && Direction == 0)
                              || (ChkBut == B_GREEN && Direction >  0))
                       #else
                             // If one button per address is used every change generates a button press event
                             // => In this case no "if()" is needed
                       #endif
                             {
#ifdef COMMANDS_DEBUG
                             char s[48]; sprintf(s, "%s Button Addr %i: Channel[%i]=%i", ChkBut==B_RED?"Red":"Green", Addr, Channel,OutputPower); Serial.println(s); // Debug
#endif
                             Set_Input(Channel, OutputPower);                                                   // 18.04.23: Juergen call helper function
                             #if defined(GEN_BUTTON_RELEASE) && defined(USE_EXT_ADDR)                           // 16.04.23: Juergen - add check for USE_EXT_ADDR
                               if (OutputPower)
                                  {
                                  if (LastTime && LastChannel != Channel) Set_Input(LastChannel, 0); // Send release // 18.04.23: Juergen call helper function
                                  LastTime = millis();                                                        // v6.78
                                  if (LastTime == 0) LastTime--;         // 0 bedeutet: keine Taste gedrückt  // v6.78
                                  LastChannel = Channel;
                                  }
                             #endif
                             return ;
                             }
                       }
                  }
             // Addr doesn't match => Check the next possible address / InTyp for this entry
             //Serial.print("Don't match In="); Serial.println(In); // Debug
             Channel++;
             In++;
             if (In < InCnt)
                {
                #if TWO_BUTTONS_PER_ADDRESS
                   switch (ChkBut)                                                                            // 13.02.23:  Hardi: Changed to switch/case
                    {
                    case B_GREEN: ChkBut = B_RED; // No break to continue with the next line
                   #if defined(USE_ATTiny_CAN_GBM)                                                            // 13.02.23:  Hardi
                    case O_RET_MSG:               // No Break to continue with the next line
                   #endif
                    case S_ONOFF: Addr++;                   break;
                    case B_RED:   ChkBut = B_GREEN;         break;
                    }
                #else
                   Addr++;
                #endif
                }
             else break; // Exit the for loop
             }
         }
#ifdef COMMANDS_DEBUG
     char s[35];sprintf(s, "Addr %i not found Dir:%i", ReceivedAddr, Direction); Serial.println(s);  // Debug
#endif
   }

#endif // USE_EXT_ADDR


#if defined(_ENABLE_EXT_PROC) && _USE_EXT_PROC                                                                     // 26.09.21: Juergen


uint8_t Handle_Command(uint8_t Type, const uint8_t* arguments, bool process)
{
  //{ char s[80]; sprintf(s, "Handle Command type %d argumentsMem %d.", Type, arguments); Serial.println(s); Serial.flush();} // Debug

#ifdef _ENABLE_EXT_PROC
  if (Type==SOUND_CHANNEL_TYPE_T) return soundProcessor.handle(arguments, process);
#endif
  return 0;
}
#endif

#if defined(ENABLE_STORE_STATUS) && defined(_USE_STORE_STATUS)                                                     // 19.05.20: Juergen
// if function returns TRUE the calling loop stops

 #ifdef LONG_INP_ADDR                      // ESP32 und Pico                                                        // v6.85
   static bool mllRestoring = false;       // während RestoreStatus() wird nichts gespeichert                       // v6.85
                                                                                                                    // v6.85
   //-----------------------------------------------------------------------------------------------                // v6.85
   static uint8_t StoreBytes(uint8_t Options)        // Bytes im EEPROM für diese Zeile                            // v6.85
   //-----------------------------------------------------------------------------------------------                // v6.85
   {                                                                                                                // v6.85
     if (Options & (IS_COUNTER | IS_PULSE)) return 1;  // Zähler und Taster: ein Byte                               // v6.85
     uint8_t InCnt = Options & InCnt_MSK;                                                                           // v6.85
     return InCnt > 8 ? (InCnt + 7) / 8 : 1;           // Ein/Aus: ein Bit je Eingang                               // v6.85
   }                                                                                                                // v6.85
 #endif                                                                                                             // v6.85

   //-----------------------------------------------------------------------------------------------
   void ForAllStoreValues(uint8_t ValueType, inch_t ValueId, uint8_t* Value, HandleValue_t handler)
   //-----------------------------------------------------------------------------------------------
   {
     uint16_t EEPromAddr = EEPROM_START;
   #ifdef LONG_INP_ADDR                                                                                             // v6.85
     for (const uint8_t *p = (const uint8_t*)MLL_STORE_TAB, *e = p + MLL_STORE_SIZE; p < e; p += 3)                 // v6.85
         {                                                                                                          // v6.85
         // Byteweise lesen: der Kanal hat 16 Bit und liegt nicht immer auf einer geraden Adresse (Pico)            // v6.85
         uint8_t Options = pgm_read_byte_near(p);                                                                   // v6.85
         inch_t  Channel = pgm_read_byte_near(p + 1) | (pgm_read_byte_near(p + 2) << 8);                            // v6.85
         uint8_t Bytes   = StoreBytes(Options);                                                                     // v6.85
         if (EEPromAddr + Bytes > EEPROM_SIZE) break;    // kein Platz mehr im EEPROM                               // v6.85
         if (handler(ValueType, ValueId, Value, EEPromAddr, Channel, Options)) break;                               // v6.85
         EEPromAddr += Bytes;                                                                                       // v6.85
         }                                                                                                          // v6.85
   #else                                                                                                            // v6.85
     uint16_t tmp;
     for (const uint8_t *p = (const uint8_t*)MLL_STORE_TAB, *e = p + MLL_STORE_SIZE; p < e; )
         {
         tmp = pgm_read_word_near(p); p += 2;
         if (handler(ValueType, ValueId, Value, EEPromAddr, tmp>>8, tmp)) break;
         EEPromAddr++;
         }
   #endif                                                                                                           // v6.85
   }

   //--------------------------------------------------------------------------------------------------------------------------------------
   bool Handle_Callback(uint8_t CallbackType, inch_t ValueId, uint8_t* Value, uint16_t EEPromAddr, inch_t TargetValueId, uint8_t Options)
   //--------------------------------------------------------------------------------------------------------------------------------------
   {
     #if defined(DEBUG_STORE_STATUS) && 1
       { char s[80]; sprintf(s, "Handle callback type %d for %d. %d@EEAdr %d=%d options=0x%02X", CallbackType, ValueId, TargetValueId, EEPromAddr, *Value, Options); Serial.println(s); Serial.flush();} // Debug
     #endif
     if (CallbackType == CT_COUNTER_CHANGED || CallbackType == CT_COUNTER_INITIAL)
        {
        if ((Options & IS_COUNTER) != IS_COUNTER) return false;
        if (ValueId != TargetValueId) return false;
        if (CallbackType == CT_COUNTER_INITIAL)
           {
           *Value = PERSISTENCE_READ(EEPromAddr);
           #if defined(DEBUG_STORE_STATUS) && 1
             { char s[80]; sprintf(s, "Initialize Counter %d@EEAdr %d=%d", ValueId, EEPromAddr, *Value); Serial.println(s); Serial.flush();} // Debug
           #endif
           }

        #if defined(DEBUG_STORE_STATUS) && 1
          { char s[80]; sprintf(s, "Store Counter %d@EEAdr %d=%d", ValueId, EEPromAddr, *Value); Serial.println(s); Serial.flush();} // Debug
        #endif
        StoreStatus(EEPromAddr, *Value);
        return true;
        }
     if (CallbackType == CT_CHANNEL_CHANGED)
        {
        bool IsToggle = (Options & IS_PULSE) != IS_PULSE;
        uint8_t InCnt = Options & InCnt_MSK;
        #if defined(DEBUG_STORE_STATUS) && 0
           Serial.print("Store Channel:"); Serial.print(ValueId);      // Debug
           Serial.print(" IsToggle:");     Serial.print(IsToggle);     // Debug
           Serial.print(" InCnt:");        Serial.print(InCnt);        // Debug
           Serial.print(" Tmp:");          Serial.println(tmp);        // Debug
        #endif
        if (ValueId < TargetValueId || ValueId >= TargetValueId + InCnt) return false;
        uint8_t status = 0;

        if (IsToggle)
           {
         #ifdef LONG_INP_ADDR                                                                                       // v6.85
           // Alle Bytes der Zeile: auch die noch nie geschriebenen werden gültig. StoreStatus() schreibt nur Änderungen.  // v6.85
           for (uint8_t first = 0; first < InCnt; first += 8)                                                       // v6.85
               {                                                                                                    // v6.85
               status = 0;                                                                                          // v6.85
               for (uint8_t cnt = InCnt - first < 8 ? InCnt - first : 8; cnt > 0;)                                  // v6.85
                   {                                                                                                // v6.85
                   cnt--;                                                                                           // v6.85
                   byte tmp = MobaLedLib.Get_Input(TargetValueId + first + cnt);                                    // v6.85
                   status = (status << 1) + ((tmp == INP_ON || tmp == INP_TURNED_ON) ? 1 : 0);                      // v6.85
                   }                                                                                                // v6.85
               StoreStatus(EEPromAddr + first / 8, status);  // Bit 0 ist der erste Eingang des Bytes               // v6.85
               }                                                                                                    // v6.85
           return true;                                                                                             // v6.85
         #else                                                                                                      // v6.85
           for (uint8_t cnt = InCnt; cnt > 0;)
               {
               cnt--;
               byte tmp = MobaLedLib.Get_Input(TargetValueId + cnt);
               tmp = (tmp == INP_ON || tmp == INP_TURNED_ON) ? 1 : 0;
               #if defined(DEBUG_STORE_STATUS) && 0
                   char s[80]; sprintf(s, "State of InCh %d=%d", TargetValueId+cnt, tmp); Serial.println(s);  // Debug
               #endif
               status = (status << 1) + tmp;
               }
           #if defined(DEBUG_STORE_STATUS) && 0
               { char s[80]; sprintf(s, "New OnOff State for InCh %d@EEAdr %d=%d", TargetValueId, EEPromAddr, status); Serial.println(s); Serial.flush();} // Debug
           #endif
         #endif                                                                                                     // v6.85
           }
        else // pulse type
           {
           if (*Value != INP_ON && *Value != INP_TURNED_ON) return false;
           status = ValueId - TargetValueId;
           #if defined(DEBUG_STORE_STATUS) && 0
               { char s[80]; sprintf(s, "New Button State for InCh %d@EEAdr %d=%d", TargetValueId, EEPromAddr, status); Serial.println(s); Serial.flush();} // Debug
           #endif
           }
        StoreStatus(EEPromAddr, status);
        return true;
        }

     return false;
   }

   //------------------------------------------------------------------------------------------
   void On_Callback(uint8_t CallbackType, inch_t ValueId, uint8_t OldValue, uint8_t *NewValue)
   //------------------------------------------------------------------------------------------
   {
   #ifdef LONG_INP_ADDR                                                                                             // v6.85
     // Sonst überschreibt das erste wiederhergestellte Byte einer Zeile die noch nicht gelesenen                   // v6.85
     if (mllRestoring && CallbackType == CT_CHANNEL_CHANGED) return;                                                // v6.85
   #endif                                                                                                           // v6.85
     if (     (CallbackType == CT_CHANNEL_CHANGED && ((OldValue > 0) != (*NewValue > 0)))
           || (CallbackType == CT_COUNTER_CHANGED &&  (OldValue != *NewValue))
           ||  CallbackType == CT_COUNTER_INITIAL)
        {
        #if defined(DEBUG_STORE_STATUS) && 1
           if (CallbackType == CT_CHANNEL_CHANGED)
              { char s[80]; sprintf(s, "On_Value_Changed: channel %d changed from %d to %d", ValueId, OldValue, *NewValue); Serial.println(s); Serial.flush();} // Debug
           else if (CallbackType == CT_COUNTER_CHANGED)
                   { char s[80]; sprintf(s, "On_Value_Changed: counter %d changed from %d to %d", ValueId, OldValue, *NewValue); Serial.println(s); Serial.flush();} // Debug
        #endif
        ForAllStoreValues(CallbackType, ValueId, NewValue, Handle_Callback);
        #if defined(DEBUG_STORE_STATUS) && 1
           if (CallbackType == CT_COUNTER_INITIAL)
              {
              char s[80]; sprintf(s, "On_Counter_Init: counter %d set to %d", ValueId, *NewValue); Serial.println(s);
              } // Debug
        #endif
        }
   };

   //-----------------------------------------------------------------------------------------------------------------------------------------
   bool Handle_Restore_Status(uint8_t ValueType, inch_t ValueId, uint8_t* Value, uint16_t EEPromAddr, inch_t TargetValueId, uint8_t Options)
   //-----------------------------------------------------------------------------------------------------------------------------------------
   {
     #if defined(DEBUG_STORE_STATUS) && 1
       { char s[80]; sprintf(s, " restore state for %d@EEAdr %d, options=0x%02X", TargetValueId, EEPromAddr, Options); Serial.println(s); Serial.flush();} // Debug
     #endif
     if ((Options & IS_COUNTER) == IS_COUNTER) return false;

   #ifdef LONG_INP_ADDR                                                                                             // v6.85
     uint8_t InCnt = Options & InCnt_MSK;                                                                           // v6.85
     if ((Options & IS_PULSE) != IS_PULSE)                                                                          // v6.85
        {                                                                                                           // v6.85
        for (uint8_t first = 0; first < InCnt; first += 8)                                                          // v6.85
            {                                                                                                       // v6.85
            uint8_t bits   = InCnt - first < 8 ? InCnt - first : 8;                                                 // v6.85
            uint8_t status = PERSISTENCE_READ(EEPromAddr + first / 8);                                              // v6.85
            if (status >> bits) continue;          // ungültig: Bits ohne Eingang sind gesetzt                      // v6.85
            for (uint8_t cnt = 0; cnt < bits; cnt++)                                                                // v6.85
                {                                                                                                   // v6.85
                Set_Input(TargetValueId + first + cnt, status & 0x01);                                              // v6.85
                status = status >> 1;                                                                               // v6.85
                }                                                                                                   // v6.85
            }                                                                                                       // v6.85
        }                                                                                                           // v6.85
     else {                                                                                                         // v6.85
          uint8_t status = PERSISTENCE_READ(EEPromAddr);   // Nummer des Tasters                                    // v6.85
          if (status < InCnt)                                                                                       // v6.85
             {                                                                                                      // v6.85
             Set_Input(TargetValueId + status, 1);                                                                  // v6.85
             Set_Input(TargetValueId + status, 0);   // Update() vor dem Loslassen, Eingang ist dann TURNED_ON      // v6.85
             }                                                                                                      // v6.85
          }                                                                                                         // v6.85
     return false;                                                                                                  // v6.85
   #else                                                                                                            // v6.85
     uint8_t status = PERSISTENCE_READ(EEPromAddr);
     uint8_t InCnt = Options & InCnt_MSK;
     // Taster: Nummer kleiner InCnt. Ein/Aus: keine Bits ohne Eingang (ab 8 Eingängen ist jedes Byte gültig).      // v6.88
     if ((Options & IS_PULSE) == IS_PULSE ? status >= InCnt : (InCnt < 8 && (status >> InCnt)))                    // v6.88
        {
        #if defined(DEBUG_STORE_STATUS) && 1
          { char s[80]; sprintf(s, " don't restore state, stored status for InCh %d@EEAdr %d=%d is invalid", TargetValueId, EEPromAddr, status); Serial.println(s); Serial.flush();} // Debug
        #endif
        return false;
        }
     #if defined(DEBUG_STORE_STATUS) && 1
       { char s[80]; sprintf(s, " stored status for InCh %d@EEAdr %d=%d", TargetValueId, EEPromAddr, status); Serial.println(s); Serial.flush();} // Debug
     #endif
     if ((Options & IS_PULSE) != IS_PULSE)
          {
          for (uint8_t cnt = 0; cnt < InCnt; cnt++)
              {
              Set_Input(TargetValueId + cnt, status & 0x01);
              status = status >> 1;
              }
          }
     else {
          Set_Input(TargetValueId + status, 1);
          Set_Input(TargetValueId + status, 0);   // Update() vor dem Loslassen, Eingang ist dann TURNED_ON
          }
     return false;
   #endif                                                                                                           // v6.85
   }

   //-----------------------------------------------------------------------------------------------
   void RestoreStatus()
   //-----------------------------------------------------------------------------------------------
   {
     #if defined(DEBUG_STORE_STATUS) && 1
       Serial.println("Restore last state begin"); // Debug
     #endif
   #ifdef LONG_INP_ADDR                                                                                             // v6.85
     mllRestoring = true;                                                                                           // v6.85
   #endif                                                                                                           // v6.85
     ForAllStoreValues(0, 0, 0, Handle_Restore_Status);
   #ifdef LONG_INP_ADDR                                                                                             // v6.85
     mllRestoring = false;                                                                                          // v6.85
   #endif                                                                                                           // v6.85
     #if defined(DEBUG_STORE_STATUS) && 1
       Serial.println("Restore last state done"); // Debug
     #endif
   }

   //------------------------------------------------------------------------------------------------------------------------------------
   void StoreStatus(uint16_t EEPromAddr, uint8_t status) // 17.04.20:
   //------------------------------------------------------------------------------------------------------------------------------------
   {
     #if defined(DEBUG_STORE_STATUS) && 0
       { char s[80];sprintf(s, "store status for EEAdr %i value:%i", EEPromAddr, value); Serial.println(s);}  // Debug
     #endif
     uint8_t eeValue = PERSISTENCE_READ(EEPromAddr);
     #if defined(DEBUG_STORE_STATUS) && 0
       { char s[80]; sprintf(s, " read ActualVal for EEAdr%i=%d", EEPromAddr, eeValue); Serial.println(s); }  // Debug
     #endif
     if (eeValue != status)
        {
        #if defined(DEBUG_STORE_STATUS) && 1
           { char s[80]; sprintf(s, " updating status for EEAdr %d=%d", EEPromAddr, status); Serial.println(s); Serial.flush();} // Debug
        #endif
        PERSISTENCE_WRITE(EEPromAddr, status);
        }
   }
#endif // ENABLE_STORE_STATUS                                                                                 // 01.05.20:


#if defined SEND_INPUTS
#if defined(MLL_DYNAMIC_CONFIG)                                                                                // v1.01: ENABLE_SEND_INPUT schaltet das Senden ein, Start und Anzahl stehen in der Konfigurationsdatei
	#define START_SEND_INPUTS mllStartSend
	#define TOTAL_SEND_INPUTS mllTotalSend
	#if defined(ENABLE_SEND_INPUT)
		#define MLL_SEND_INPUTS_ON
	#endif
#else
	#ifndef START_SEND_INPUTS                                                                            // 27.04.23 Juergen
		#define START_SEND_INPUTS 0
	#endif
	#ifndef TOTAL_SEND_INPUTS
		#define TOTAL_SEND_INPUTS 0
	#endif
	#if TOTAL_SEND_INPUTS != 0                                                                               // v1.01
		#define MLL_SEND_INPUTS_ON
	#endif
#endif
                                                                                                        // 12.11.21 Juergen remove debug output
//	#define STRINGIFY(s) XSTRINGIFY(s)
//	#define XSTRINGIFY(s) #s
//	#pragma message ("START_SEND_INPUTS=" STRINGIFY(START_SEND_INPUTS))
//	#pragma message ("TOTAL_SEND_INPUTS=" STRINGIFY(TOTAL_SEND_INPUTS))

 	void Send_Inputs(char type, bool forceSend)
	{
		#if defined(MLL_SEND_INPUTS_ON)                                                                           // v1.01
		  #if defined(MLL_DYNAMIC_CONFIG)                                                                         // v1.01: Puffer fuer die groesstmoegliche Anzahl, die Laenge wird zur Laufzeit berechnet
			if (TOTAL_SEND_INPUTS == 0) return;
			const uint8_t SEND_LEN = (uint8_t)(((TOTAL_SEND_INPUTS+6)/7)+1);                                    // add one byte for checksum
			static uint8_t send_buffer[(MLL_MAX_SEND_INPUTS+6)/7+3];
			uint16_t i;
		  #else
			#define SEND_LEN (uint8_t)((((TOTAL_SEND_INPUTS+6)/7))+1)                                   // add one byte for checksum
			static uint8_t send_buffer[SEND_LEN+2];
			// uint8_t i;                                                                                   // v1.01 (vorher in der for Schleife)  // v7.07 (entfallen)
			uint16_t i;                                                                                     // v7.07: mit 8 Bit endlos ab 253 Eingängen
		  #endif
			uint8_t outByte = 0;
			uint8_t chkSum = (uint8_t)~(SEND_LEN^0xD0);												    // compiler will make correct value out of it (saves memory)

			send_buffer[0]=0xD0;
			send_buffer[1]=SEND_LEN;
			for (i=0;;) {                                                       // align to 7 bits  // v1.01: i ist oben deklariert (vorher: for (uint8_t i=0;;))
				outByte = outByte<<1;
				if ((MobaLedLib.Get_Input(START_SEND_INPUTS+i) & 0x01) && i<TOTAL_SEND_INPUTS)
					outByte |= 1;
				if ((++i%7)==0) {                                                                       // every 7 bits or with the last bit
					//if (outByte<16)Serial.print("0");
					//Serial.print(outByte,HEX);
                    if (outByte!=send_buffer[i/7+1]) forceSend = true;
                    send_buffer[i/7+1] = outByte;
					chkSum ^= outByte;
					outByte=0;
                    if (i>=TOTAL_SEND_INPUTS) break;
				}
			}
            if (forceSend) {
                send_buffer[SEND_LEN+1] = chkSum;
                Serial.write(send_buffer, SEND_LEN+2);
            }
		#endif
	}
#endif

#if defined USE_RS232_OR_SPI_AS_INPUT
   //----------------------------
   void Proc_Buffer(char *Buffer)                                                                             // 13.05.20:  Added: Buffer
   //----------------------------
   {
     // uint16_t Addr, Direction, OutputPower, State; // v6.61 (entfallen)
     uint16_t Val[3];                                                                                         // v6.61
#if defined COMMANDS_DEBUG
     Serial.print("Buffer received:"); Serial.println(Buffer); // Debug
#endif
     switch (*Buffer)
       {
     //case '@': if (sscanf(Buffer+1, "%i %x %x", &Addr, &Direction, &OutputPower) == 3)                      // 28.11.20: Old
     //case '@': if (sscanf(Buffer+1, "%" SCNu16 " %" SCNu16 " %" SCNu16, &Addr, &Direction, &OutputPower) == 3) // v6.61 (entfallen)
       case '@': if (Read_Numbers(Buffer+1, 10, Val, 3) == 3)     // Addr, Direction, OutputPower                    v6.61
                    {
                    // Update_InputCh_if_Addr_exists(Addr+ADDR_OFFSET, Direction, OutputPower); // v6.61 (entfallen)
                    Update_InputCh_if_Addr_exists(Val[0]+ADDR_OFFSET, Val[1], Val[2]); // v6.61                  // 02.01.22:  remove ADDR_OFFSET, move offset handling to Update_InputCh_if_Addr_exists
                    return ;
                    }
                 break;
     //case '$': if (sscanf(Buffer+1, "%i %x", &Addr, &State) == 2)                                           // 28.11.20: Old
     //case '$': if (sscanf(Buffer+1, "%" SCNu16 " %" SCNu16, &Addr, &State) == 2) // v6.61 (entfallen)
       case '$': if (Read_Numbers(Buffer+1, 10, Val, 2) == 2)     // Addr, State                                     v6.61
                    {
                    // Not implemented yet
                    return;
                    }
                 break;
#ifdef SEND_DISABLE_PIN
       case '!': Serial.println(Buffer);                          // Die Version an den PC weitergeben          // v7.12
                 return;
#endif
#if defined SEND_INPUTS
       case '?': Send_Inputs(Buffer[1], true);
                 return;
#endif
       }
     // Serial.println(" Parse Error"); // v6.61 (entfallen)
     Serial.println(F(" Parse Error"));                                                                         // v6.61
   }
#endif











#ifdef MLL_OTA_SAVED_WIFI
#include "ESP32WifiUsb.h"
#endif

#if defined USE_RS232_OR_SPI_AS_INPUT || defined RECEIVE_LED_COLOR_PER_RS232 || defined MLL_OTA_SAVED_WIFI || defined MLL_DYNAMIC_CONFIG || defined MLL_IDENTIFY  // v1.07
      //--------------------------------------------------------
      bool Get_Char_from_RS232_or_SPI(char &c, uint8_t &Buff_Nr)
      //--------------------------------------------------------
      {
        //PORTB &= ~3; // Disable D8 & D9   Debug Speed Test
        //DDRB  |=  3; // OUTPUT
        //PORTB |=  1;



#if defined USE_COMM_INTERFACE                                         // Juergen: get Data from DCCInterface
#if !defined(__AVR__)											       // 02.01.22: Juergen add support for DCC receive on LED Arduino
    if (stream.available())
    {
      Buff_Nr = 1;                                                     // Juergen: ESP32 doesn't use SPI buffer, so re-use Buffe1
      c = stream.read();
      return 1;
    }
#endif
#endif
#if defined(MLL_OTA_SAVED_WIFI) && defined(USE_OTA)
    if (mllDeviceAuthenticated && mllDeviceClient.connected())                                 // v7.30: auch ohne neue Zeichen (Zeitgrenze der '~'-Zeile)
    {
      if (mllDeviceNewSession)
      {
        *Buffer[2] = 0;
        mllDeviceNewSession = false;
      }
      Buff_Nr = 2;
#if defined(MLL_DYNAMIC_CONFIG) || defined(MLL_IDENTIFY)  // v1.07
      if (MllAdminRead(mllDeviceClient, mllNetLine, c)) return 1;                              // v7.30
#else                                                                                          // v7.30
      if (mllDeviceClient.available())                                                         // v7.30
      {                                                                                        // v7.30
        c = mllDeviceClient.read();                                                            // v7.30
        return 1;                                                                              // v7.30
      }                                                                                        // v7.30
#endif
    }
#endif
#if defined(MLL_DYNAMIC_CONFIG) || defined(MLL_IDENTIFY)  // v1.07
	if (MllAdminRead(Serial, mllSerialLine, c))             // Zeilen mit '~' werden dort verarbeitet       // v7.30
		{
#else                                                       // v7.30
	if (Serial.available() > 0)
		{
		c = Serial.read();
#endif
		Buff_Nr = 0;
#ifdef MLL_OTA_SAVED_WIFI
		if (WifiUsbReceive(c)) return 0;
#endif
		//PORTB |= 3;   // Debug Speed Test
		return 1;
		}
		//PORTB &= ~3;  // Debug Speed Test
		return 0;
	}

   //-----------------------
   void Proc_Received_Char()
   //-----------------------
   // Receive DCC Accessory Turnout messages:
   //  "@ 319 00 01\n":  Addr, Direction, OutputPower
   //
   // and DCC Signal Output messages:
   //  "$ 123 00\n":     Addr, State
   // For tests with the serial monitor use "Neue Zeile" instead of "Zeilenumbruch (CR)"
   {
     #if defined(GEN_BUTTON_RELEASE) && defined(USE_EXT_ADDR)                           // 16.04.23: Juergen - add check for USE_EXT_ADDR
       if (LastTime && (uint16_t)((uint16_t)millis()-LastTime) > 400) // Use 1100 if no repeat is wanted      // v6.78
          {
          Set_Input(LastChannel, 0); // Send release                                    // 18.04.23: Juergen call helper function
          LastTime = 0;
          // Serial.print(F("Release Button Channel[")); Serial.print(LastChannel); Serial.println("]=0"); // Debug
          }
     #endif

     char c;
     uint8_t Buff_Nr;
     while (Get_Char_from_RS232_or_SPI(c, Buff_Nr))
       {
       //Serial.print(c); // Debug
       switch (c)
          {
          #if defined RECEIVE_LED_COLOR_PER_RS232
             case '#':
#if defined(MLL_OTA_SAVED_WIFI) && defined(USE_OTA)
                       if (Buff_Nr==2) Receive_LED_Color_per_RS232(mllDeviceClient, true);
#endif
                       if (Buff_Nr==0) Receive_LED_Color_per_RS232(Serial); // The first '#' is used to enable the serial color change mode  // 03.11.19:  // 13.05.20:  Added: if (Buff_Nr==0)
                       break;
          #endif
          #if defined USE_RS232_OR_SPI_AS_INPUT
            case '@':
#if defined SEND_INPUTS                                                                                       // 28.11.20: Juergen
            case '?':
#endif
#ifdef SEND_DISABLE_PIN
            case '!':                                                                                         // v7.12: Version des DCC-, Selectrix- oder LNet-Arduino
#endif
            case '$': if (*Buffer[Buff_Nr]) Serial.println(F(" Unterm. Error"));                              // 13.05.20:  Added [Buff_Nr] to all Buffer usages in this and the following lines
                      *Buffer[Buff_Nr] = c; Buffer[Buff_Nr][1] = '\0';
                      break;
            default:  // Other characters
                      uint8_t ExpLen;
                      switch(*Buffer[Buff_Nr])
                         {
                         case '@': ExpLen = 11; break;
                         case '$': ExpLen =  8; break;
#ifdef SEND_DISABLE_PIN
                         case '!': ExpLen =  9; break;   // "!DCC 1.62"                                         // v7.12
#endif
#if defined SEND_INPUTS                                                                                       // 28.11.20: Juergen
                         case '?': ExpLen =  2; break;
#endif
                         default : ExpLen =  0;
                         //Serial.print(c); // Enable this line to show status messages from the DCC-Arduino
                         }
                      if (ExpLen)
                         {
                         uint8_t len = strlen(Buffer[Buff_Nr]);
                         if (len < ExpLen)
                              {
                              Buffer[Buff_Nr][len++] = c;
                              Buffer[Buff_Nr][len]   = '\0';
                              }
                         else {
                              if (c != '\n')
                                   Serial.println(F(" Length Error"));
                              else Proc_Buffer(Buffer[Buff_Nr]);
                              *Buffer[Buff_Nr] = '\0';
                              }
                         }
          #endif // USE_RS232_OR_SPI_AS_INPUT
          }
       }
   }
#endif // USE_RS232_OR_SPI_AS_INPUT || RECEIVE_LED_COLOR_PER_RS232 || MLL_DYNAMIC_CONFIG

#ifdef USE_CAN_AS_INPUT
   #ifndef ESP32
	MCP_CAN  CAN(CAN_CS_PIN);
   #endif
   bool CAN_ok = false;

//#if 0 // Moved to the h-File
//#define ATTINY_GBM_MASK_BUFF1    0x1300  // Bits to check
//#define ATTINY_GBM_FILTER_BUFF1  0x0300
//#define ATTINY_GBM_SW_FILTER
//#ifdef ATTINY_GBM_SW_FILTER                                                                                   // 13.02.23:
//  const PROGMEM uint8_t ATTINY_GBM_SW_Filter[] =
//         {
//         0x25, 0x26, 0x04,
//         };
//  //------------------------------------------------
//  uint8_t Is_in_ATTINY_GBM_SW_Filter(uint32_t MsgId)
//  //------------------------------------------------
//  {
//    const uint8_t *p = (const uint8_t*)ATTINY_GBM_SW_Filter;
//    const uint8_t *e = p + sizeof(ATTINY_GBM_SW_Filter);
//    uint8_t MsgID_Byte = MsgId & 0xFF; // Check only the lower byte. The upper byte is always 0x03)
//    for (; p < e; p++)
//        {
//        if (MsgID_Byte == *p) return 1;
//        }
//    return 0;
//  }
//#endif // ATTINY_GBM_SW_FILTER
//#endif
   //-----------------------------------
   void Proc_Accessory(uint8_t *rxBuf)
   //-----------------------------------
   // Process accessory CAN messages
   // See: https://streaming.maerklin.de/public-media/cs2/cs2CAN-Protokoll-2_0.pdf
   {
     uint8_t Pos     = rxBuf[4];  // 0 = Aus, Rund, Rot, Rechts, HP0 / 1 = Ein, Gruen, Gerade, HP1 / 2 = Gelb, Links, HP2 / 3 = Weiss, SH0
     uint8_t Current = rxBuf[5];  // 0 = Ausschalten, 1-31 Einschalten mit Dimmwert (sofern Protokoll dies unterstuetzt), 1 = ein
     uint16_t Loc_ID = ((rxBuf[2]<<8) + rxBuf[3]) & 0x7FF;  // Addresses from 0 - 0x7FF are possible (2048 addresses)
     //Serial.print("Loc_ID:"); Serial.print(Loc_ID+1); Serial.print(" Pos:"); Serial.print(Pos); Serial.print(" Current:"); Serial.println(Current); // Debug
     Update_InputCh_if_Addr_exists(Loc_ID+1, Pos, Current);
   }

   #if defined(USE_ATTiny_CAN_GBM)                                                                            // 12.02.23:
     //-----------------------------------------------------------------
     void Proc_ATTiny_GBM_Return_Messages(uint32_t rxId, uint8_t *rxBuf)
     //-----------------------------------------------------------------
     // The ATTiny GBM (https://github.com/Hardi-St/MobaLedLib_Docu/blob/master/Platinen/GBM_o_LED_CAN.zip)
     // Sends a CAN message with two bytes:
     //  Example: 0x300: 03 00
     // The first bytes contains the bitmask of the channels (Example 03 => Channel 1 and 2 are active)
     // The second byte contains the error mask (line broken)
     // Each module has an own individual message ID. The first MsgId is 300.
     {
       uint8_t j = 0;
       #ifdef ATTINY_GBM_CHECK_ERROR
         for (j = 0; j < 2; j++)
       #endif
            {
            for (uint8_t i = 0; i < 8; i++)
              {
              uint8_t Pos     = rxBuf[j] & (1 << i)?1:0;
              uint16_t Loc_ID = (rxId<<4) - 0x3000 + i + j * 8 ;
              Update_InputCh_if_Addr_exists(Loc_ID, Pos, 1);
              }
            }
     }
   #endif // USE_ATTiny_CAN_GBM
          //
   //----------------
   void Process_CAN()
   //----------------
   {
   uint8_t  len;
   uint32_t rxId;
   uint8_t rxBuf[8];
   #ifdef ESP32
      if (CAN_ok)
		{
        if ((len=CAN.parsePacket())>0)
          {
          //Serial.print("packet with id 0x");
          //Serial.print(CAN.packetId(), HEX);
          rxId = CAN.packetId();
          if (CAN.packetRtr()) return;             // Anforderung ohne Daten                                  // v7.07
          if (len > sizeof(rxBuf)) len = sizeof(rxBuf);                                                       // v7.07
          CAN.readBytes(rxBuf, len);
   #else
   if (CAN_ok && CAN.checkReceive() == CAN_MSGAVAIL)
      {
      if ( CAN.readMsgBuf(&rxId, &len, rxBuf) == CAN_OK)
         {
   #endif
#if defined(COMMANDS_DEBUG) && !defined(NO_SERIAL_OPTPUT)
         Serial.print("CAN: "); Serial.print(rxId,HEX); Serial.print(" Len:"); Serial.print(len); // Debug
		 for (uint8_t i=0;i<len;i++)
		 {
			if (i==0) Serial.print(" Data ");
			if (rxBuf[i]<16) Serial.print("0");
			Serial.print(rxBuf[i], HEX);
			Serial.print(" ");
		 }
		 Serial.println();
#endif
         // if (((rxId>>16) & 0xFF) == 0x16) Proc_Accessory(rxBuf); // Check if it's a accessory message      // v7.07 (entfallen)
         if (rxId & 0x40000000) return;            // MCP_CAN: Anforderung ohne Daten (RTR)                   // v7.07
         if (((rxId>>16) & 0xFF) == 0x16)          // Check if it's a accessory message                       // v7.07
            {                                                                                                 // v7.07
            if (len >= 6) Proc_Accessory(rxBuf);                                                              // v7.07
            }                                                                                                 // v7.07
         #if defined(USE_ATTiny_CAN_GBM)
           else if (len == 2 && Is_in_ATTINY_GBM_SW_Filter(rxId))
              Proc_ATTiny_GBM_Return_Messages(rxId, rxBuf);
         #endif
         }
      }
   }
#endif // USE_CAN_AS_INPUT

#if defined(USE_ESP32_EXTENSIONS) || defined(MLL_OTA_SAVED_WIFI)
#include "ESP32Extensions.h"
#endif

//#include "Eigene_Ergaenzungen.h"
#ifdef USE_CAN_AS_INPUT                                                                                       // 13.02.23:
  #if !defined(ESP32)
     //-------------------------------------------------------------------
     void Set_Mask_a_Filter1(MCP_CAN &CAN, uint32_t Mask, uint32_t Filter)
     //-------------------------------------------------------------------
     // Set the mask and filter for buffer 1
     {
       uint8_t Ext;
       if (Mask > 0x1FFF)
            { // Ext. 29 Bit Messages
            Ext = 1;
            }
       else { // 11 bit messages
            Ext = 0;
            Mask   = Mask   << 16;
            Filter = Filter << 16;
            }
       CAN.init_Mask(1, Ext, Mask);
       for (uint8_t i = 2; i < 6; i++)
           CAN.init_Filt(i, Ext, Filter);
     }
  #endif // !ESP32
#endif // USE_CAN_AS_INPUT

//-----------
void setup(){
//-----------
  #if defined(START_MSG) && defined(__AVR__)                                                                  // v6.78
  // Der alte Bootloader (ATmegaBOOT) springt direkt in den Sketch, seine Einstellung der seriellen Schnittstelle (57600 Baud: U2X0 = 0) steht noch in den Registern.
  // Der neue (Optiboot) startet den Sketch erst nach einem Reset durch den Watchdog, dann ist UBRR0 = 0. Serial.begin() überschreibt die Register.
    if (UBRR0 == 0)                    Boot_Type = 'N';                                                       // v6.78
    else if (!(UCSR0A & (1 << U2X0)))  Boot_Type = 'O';                                                       // v6.78
  #endif                                                                                                      // v6.78
  #if !defined(NO_SERIAL_OPTPUT)                                                                              // 17.03.26:
  Serial.begin(SERIAL_BAUD); // Communication with the DCC-Arduino must be fast
  #if defined(ARDUINO_USB_CDC_ON_BOOT) && (ARDUINO_USB_CDC_ON_BOOT == 1) && defined(ARDUINO_USB_MODE) && (ARDUINO_USB_MODE == 1)  // v6.36: ESP32-S3, Serial = HWCDC (USB-Serial/JTAG)
  Serial.setTxTimeoutMs(1000);  // v6.36: auf den Rechner warten statt nach 100 ms Teile der Antwort zu verwerfen
  #endif  // v6.36
  #endif
  PERSISTENCE_SETUP(EEPROM_SIZE);
#if defined(ESP32)
  esp_log_level_set("*", ESP_LOG_NONE);
#endif

#if defined(CLEAR_STORE_STATUS)                                                                               // 20.05.23: Juergen
  #ifndef EEPROM_SIZE
  #define EEPROM_SIZE 1024
  #endif
  for (uint16_t EEPromAddr = 0; EEPromAddr<EEPROM_SIZE; EEPromAddr++)
  {
    PERSISTENCE_WRITE(EEPromAddr, 0);
  }
  persistence_flush();                                                                                        // v6.89: ein Schreibvorgang für alle Adressen
#endif

  #ifdef MLL_DYNAMIC_CONFIG
    MllDynLoad();                                                                                               // Konfiguration aus dem Dateisystem laden
    #ifdef SETUP_EXTENSIONS                                                                                     // v6.89: das Feld mllExtensions[] füllen, bevor MLLTask startet (extensions.loop() läuft dort)
      SETUP_EXTENSIONS();                                                                                       // v6.89: Extensions mit den Argumenten aus der Konfigurationsdatei anlegen
    #endif                                                                                                      // v6.89
    #if defined(MLL_DYN_MAINBOARD)                                                                              // v1.06: Mainboard LEDs (Pins) aus der Konfiguration
      MllMainboardSetup();
    #endif
    leds = (CRGB*)calloc(mllNumLeds ? mllNumLeds : 1, sizeof(CRGB));                                            // v1.01: LED Anzahl steht in der Konfigurationsdatei
    pMobaLedLib = new MobaLedLib_C(leds, mllNumLeds, mllDyn.config, mllDyn.ram, mllDyn.ramLen
  #else
    #ifdef __AVR__                         // Fester Speicher statt Heap: malloc() und free() entfallen       // v6.78
    static uint8_t MobaLedLib_Mem[sizeof(MobaLedLib_C)] __attribute__((aligned));                             // v6.78
    pMobaLedLib = new (MobaLedLib_Mem) MobaLedLib_C(leds, sizeof(leds)/sizeof(CRGB), Config, Config_RAM, sizeof(Config_RAM) // v6.78
    #else                                                                                                     // v6.78
    MobaLedLibPtr_CreateEx(leds
    #endif                                                                                                    // v6.78
  #endif
  #if _USE_STORE_STATUS
    #if defined(ENABLE_STORE_STATUS)                                                                             // 19.05.20: Juergen
      , On_Callback
  #else
    , NULL
  #endif
#endif
#if _USE_EXT_PROC                                                                                              // 26.09.21: Juergen
  #if defined(_ENABLE_EXT_PROC)
    , Handle_Command
  #else
    , NULL
  #endif
#endif
    );
  #if defined(ENABLE_STORE_STATUS) && defined(_USE_STORE_STATUS)                                              // 19.05.20: Juergen
    RestoreStatus();
  #endif


  #ifdef SETUP_FASTLED // Use a special FastLED Setup macro defined in the LEDs_AutoProg.h                    // 26.04.20:
    SETUP_FASTLED();

    #ifdef COLOR_CORRECTION                                                                                   // 17.04.20:  New feature from Juergen
      controller0.setCorrection(COLOR_CORRECTION); // Attention: Can't be used with Servos, Sound Modules, Charliplexing, ...
    #endif
  #else
	#ifdef USE_WS2811                                                                                     // 19.01.21: Juergen
		CLEDController& controller = FastLED.addLeds<WS2811, LED_DO_PIN, RGB>(leds, NUM_LEDS); // Initialize the FastLED library
	#else
		CLEDController& controller = FastLED.addLeds<NEOPIXEL, LED_DO_PIN>(leds, NUM_LEDS); // Initialize the FastLED library
	#endif

    controller.showColor(CRGB(0, 0, 0), 256, 0);   // v6.38: löscht die LED-Kette ohne leds[] (statt clearLeds(256))

    #ifdef COLOR_CORRECTION                                                                                   // 17.04.20:  New feature from Juergen
      controller.setCorrection(COLOR_CORRECTION); // Attention: Can't be used with Servos, Sound Modules, Charliplexing, ...
    #endif
  #endif
  // 18.01.2025 moved initialization of FASTLed AFTER initialization of FastLED
  //            since FastLED 3.9.8 the LED array is cleared when initializing the controllers.
  //            which also clears initial LED values set by first MobaLedLib.update()
  #ifdef _NEW_INITIALIZE                                                                                      // 18.12.2021 moved initialization out of constructor
    MobaLedLib.Update();   // Must be called once before the inputs are read.
  #endif
  #ifdef ESP32
    FastLED.show();                                                                                           // 18.01.24 Juergen reduced time wrong "green" LEDs are displayed after boot
  #endif

  #if defined(START_MSG) && !defined(NO_SERIAL_OPTPUT)
    Print_Start_Msg(Serial); Serial.println();                                                                // v6.78
  #endif

  #ifdef RECEIVE_LED_COLOR_PER_RS232                                     // Send the number of available LEDs to the Python program
    #if !defined(LEDS_PER_CHANNEL) && !defined(NO_SERIAL_OPTPUT)
	  Serial.print(F("#Color Test LED cnt:")); Serial.println(NUM_LEDS); // Without this message the program fails with the message
	#endif
  #endif                                                                 //   "Error ARDUINO is not answering"

//  #define GCC_VERSION (__GNUC__ * 10000L + __GNUC_MINOR__ * 100L + __GNUC_PATCHLEVEL__)
//  Serial.print(F("GCC_VERSION:")); Serial.println(GCC_VERSION);


  #if defined USE_RS232_OR_SPI_AS_INPUT && defined SEND_DISABLE_PIN
    if (SEND_DISABLE_USED)                                                                                    // v7.10
       {                                                                                                      // v7.10
       SEND_DISABLE_SETUP();                                                                                  // v7.10
       SEND_DISABLE_WRITE(0);                                                                                 // v7.10
       }                                                                                                      // v7.10
  #endif

  #ifdef USE_CAN_AS_INPUT

	// *** Initialize the CAN bus ***
    #ifdef ESP32
		CAN.setPins(4, 5);																						// 08.03.21 Juergen
		if (CAN.begin(CAN_BAUD_RATE))
			 {
			 if (CAN.filterExtended(0x00160000, 0x1FFF0000))													// 13.07.22 Juergen: use library function again
			     {
                 #if !defined(NO_SERIAL_OPTPUT)
                   Serial.println(F("Filter OK!"));
                   Serial.println(F("CAN Init OK!"));
                 #endif
                 CAN_ok = true;
			     }
			 else
			     {
                 #if !defined(NO_SERIAL_OPTPUT)
                   Serial.println(F("Filter failed!"));
                 #endif
                 CAN_ok = false;
			     }
			 }
             #if defined(ATTINY_GBM_FILTER1) || defined(ATTINY_GBM_FILTER2) || defined(ATTINY_GBM_FILTER3) || defined(ATTINY_GBM_FILTER4)
               #error "ATTINY_GBM_FILTER1 Filters are not implemented for the ESP at the moment"
             #endif
	#else
		if (CAN.begin(MCP_STDEXT, CAN_BAUD_RATE, MCP_8MHZ) == CAN_OK) // init CAN bus, baudrate: 250k@8MHz
			 {
             #if !defined(NO_SERIAL_OPTPUT)
               Serial.println(F("CAN Init OK!"));
             #endif
			 CAN_ok = true;
			 CAN.setMode(MCP_NORMAL); // Important to use the filters
             // Der MSP2515 hat zwei Eingangsbuffer.                                                          13.02.23:
             // Zum Filtern der Messages hat Buffer0 hat zwei Filter Register Buffer1 hat 4.
             // Die Eingangsbuffer können entweder 11 Bit oder 21 Bit Messages filtern.
             // - Die Märklin Zubehörbefehle werden im Buffer0 empfangen weil nur eine Message 0016???? empfangen
             //   werden muss.
             // - Beim ATTiny GBM wird pro GBM eine eigene Message verwendet. => Die Filter werden komplizierter.
             //   Die Messages liegen im Bereich von 300 - 6FF.
             // - Die aktuelle Implementierung (Juli 22) von "Add_Message_to_Filter_nd.h" verwendet Buffer0 wenn
             //   mehr als 6 Messages empfangen werden sollen. Das ist ungünstig weil dieser Buffer schon für
             //   die 29 Bit Messages verwendet wird.
             //   => für mehr als 4 Messages bei Buffer1 muss das Programm angepasst werden.
			 // Set the message filters
			 Add_Message_to_Filter(CAN, 0x80000000 | 0x0016FFFF, 0); // Filter 0 initializes the CAN chip
			 Add_Message_to_Filter(CAN, 0x80000000 | 0x00160000, 6); // Filter >= 6 uses also channel 0
             #ifdef ATTINY_GBM_FILTER1
               Add_Message_to_Filter(CAN, ATTINY_GBM_FILTER1, 1);
             #endif
             #ifdef ATTINY_GBM_FILTER2
               Add_Message_to_Filter(CAN, ATTINY_GBM_FILTER2, 3);
             #endif
             #ifdef ATTINY_GBM_FILTER3
               Add_Message_to_Filter(CAN, ATTINY_GBM_FILTER3, 4);
             #endif
             #ifdef ATTINY_GBM_FILTER4
               Add_Message_to_Filter(CAN, ATTINY_GBM_FILTER4, 5);
             #endif
             #if defined(ATTINY_GBM_MASK_BUFF1) && defined(ATTINY_GBM_FILTER_BUFF1)
                 Set_Mask_a_Filter1(CAN, ATTINY_GBM_MASK_BUFF1, ATTINY_GBM_FILTER_BUFF1);
             #endif
			 }                                                       // => Filter is addapte to pass both messages
	#endif
    #if !defined(NO_SERIAL_OPTPUT)
    else Serial.println(F("CAN Init Fail!"));                    //    => Messages matching 0x0016???? are passed
    #endif
  #endif



  #ifdef MLL_DYNAMIC_CONFIG
    MllDynSetStartValues(MobaLedLib);   // Startwerte aus der Konfigurationsdatei
  #else
  Set_Start_Values(MobaLedLib); // The start values are defined in the "MobaLedLib.h" file if entered by the user
  #endif

  #if defined TEST_TOGGLE_BUTTONS || defined TEST_PUSH_BUTTONS
    Setup_Toggle_Buttons();
  #endif

  #ifdef READ_LDR
    Init_DarknessSensor(LDR_PIN); // Attention: The analogRead() function can't be used together with the darkness sensor !
  #endif

  //#else                                                                                                     // 04.11.20:  Disabled
    #ifdef USE_ADDITIONAL_SETUP_PROC
      Additional_Setup_Proc();                                                                                // 31.03.20:
    #endif
  //#endif

  #if defined(DUMP_EEPROM_ON_START) && !defined(NO_SERIAL_OPTPUT)                                             // 01.05.20:
    char tmp[5];

    Serial.println("Dump off EEProm content");
    for (uint16_t eeAddr = 0; eeAddr < 1024; eeAddr++)
    {
        if ((eeAddr&0x0f) == 0)
        {
            Serial.println();
            sprintf(tmp, "%04x", eeAddr);
            Serial.print(tmp);
        }
        uint8_t value = PERSISTENCE_READ(eeAddr);
        sprintf(tmp, " %02x", value);
        Serial.print(tmp);
    }
    Serial.println();
  #endif

#ifdef __AVR__                                                                                                // 18.01.24 Juergen speed up ESP boot time
  while (millis() < 1500);  // Wait to prevent flickering if the Arduino is detected from the excel program  // 05.05.20: // v6.78
#endif

  #if defined(Mainboard_LED0) || defined(Mainboard_LED_D2)
	FastPin<LED0_PIN>::setOutput();
  #endif
  #if defined(Mainboard_LED1) || defined(Mainboard_LED_D3)
	#if !defined(ESP32)  // v1.04: ESP32 mainboard LEDs are status LEDs on LED channel 7 (MLLIdentify.h), no pins
		FastPin<LED1_PIN>::setOutput();
#endif
  #endif
  #if defined(Mainboard_LED2) || defined(Mainboard_LED_D4)
    #if !defined(ESP32)  // v1.04: see LED1
    FastPin<LED2_PIN>::setOutput();
    #endif
  #endif
  #if defined(Mainboard_LED3) || defined(Mainboard_LED_D5)
    #if !defined(ESP32)  // v1.04: see LED1
    FastPin<LED3_PIN>::setOutput();
    #endif
  #endif
  #if defined(Mainboard_LED4) || defined(Mainboard_LED_A3) // Could also be used with the CAN heart beat LED because the LED is overwritten
    FastPin<LED4_PIN>::setOutput();
  #endif
  #if defined(Mainboard_LED5) || defined(Mainboard_LED_A2)
    FastPin<LED5_PIN>::setOutput();
  #endif
  #if defined(Mainboard_LED6) || defined(Mainboard_LED_A1)
    FastPin<LED6_PIN>::setOutput();
  #endif
  #if defined(Mainboard_LED7) || defined(Mainboard_LED_D7)
    FastPin<LED7_PIN>::setOutput();
  #endif
  #if defined(Mainboard_LED8) || defined(Mainboard_LED_D8)
    FastPin<LED8_PIN>::setOutput();
  #endif
  #if defined(Mainboard_LED9) || defined(Mainboard_LED_D9)
    FastPin<LED9_PIN>::setOutput();
  #endif
  #if defined(Mainboard_LED10) || defined(Mainboard_LED_D10)
    FastPin<LED10_PIN>::setOutput();
  #endif
  #if defined(Mainboard_LED11) || defined(Mainboard_LED_D11)
    FastPin<LED11_PIN>::setOutput();
  #endif
  #if defined(Mainboard_LED12) || defined(Mainboard_LED_D12)
    FastPin<LED12_PIN>::setOutput();
  #endif
  #if defined(Mainboard_LED13) || defined(Mainboard_LED_D13)
    FastPin<LED13_PIN>::setOutput();
  #endif
  #if defined(Mainboard_LED14) || defined(Mainboard_LED_A4)
    FastPin<LED14_PIN>::setOutput();
  #endif
  #if defined(Mainboard_LED15) || defined(Mainboard_LED_A5)
    FastPin<LED15_PIN>::setOutput();
  #endif
  #if defined(Mainboard_LED16) || defined(Mainboard_LED_A0)
    FastPin<LED16_PIN>::setOutput();
  #endif
  #if defined(MLL_MB_PINS)                                                                                    // v7.10: GPIOs aus Mainboard_LED mit Pin-Alias
    #define MLL_MB_PIN_SETUP(Pin, Input) pinMode(Pin, OUTPUT);
    MLL_MB_PINS(MLL_MB_PIN_SETUP)
  #endif
#ifdef USE_DCC_INTERFACE
  #ifndef DCC_STATUS_PIN
    #ifdef __AVR__											     // 02.01.22: Juergen add support for DCC receive on LED Arduino
      #define DCC_STATUS_PIN 13
    #else
      #define DCC_STATUS_PIN -1
    #endif
  #endif
  DCCInterface* interf = new DCCInterface();
#ifdef USE_COMM_INTERFACE  										    // 02.01.22: Juergen add support for DCC receive on LED Arduino
  commInterface = interf;
#endif
  persistence_flush();                  // NmraDcc::init ruft EEPROM.begin() auf, Vorgemerktes ginge verloren  // v6.89
  interf->setup(
    DCC_SIGNAL_PIN,
    DCC_STATUS_PIN,
// dual core CPUs use a stream to exchange data between cores
#if !defined(__AVR__)                                                                                      // 02.01.22: Juergen add support for DCC receive on LED Arduino
    stream,
#endif
#ifdef NO_DCC_PULLUP
    false,
#else
    true,
#endif
    GEN_BUTTON_RELEASE_COM                                                                                    // 09.04.23: possible behavior of sending a button release
  );
#endif
#ifdef ARDUINO_ARCH_RP2040
  PERSISTENCE_SETUP(EEPROM_SIZE);  // need to re-init EEPROM because NmraDcc::init does some kind of de-init
#endif

#ifdef ESP32                                                                                                  // 30.10.20: Juergen

  #ifdef USE_SX_INTERFACE
    #ifndef SX_STATUS_PIN
      #define SX_STATUS_PIN -1
    #endif
    SXInterface* interf = new SXInterface();
    commInterface = interf;
    interf->setup(SX_SIGNAL_PIN, SX_CLOCK_PIN, SX_STATUS_PIN, stream);
  #endif

  #ifdef USE_PROTOCOL_LNET
    #ifndef LNET_STATUS_PIN
      #define LNET_STATUS_PIN -1
    #endif
    LNetInterface* interf = new LNetInterface();
    commInterface = interf;
    interf->setup(LNET_RX_PIN, LNET_TX_PIN, LNET_STATUS_PIN, stream, 1);
  #endif
  #if !defined(Mainboard_LED1) && !defined(ESP32)  // v1.04: ESP32 LED1..3 are status LEDs, no pins																				  // 12.11.20: Juergen initialize Mainboard LEDs
		FastPin<LED1_PIN>::setInput();
  #endif
  #if !defined(Mainboard_LED2) && !defined(ESP32)
		FastPin<LED2_PIN>::setInput();
  #endif
  #if !defined(Mainboard_LED3) && !defined(ESP32)
		FastPin<LED3_PIN>::setInput();
  #endif

  #if defined(USE_ESP32_EXTENSIONS) || defined(MLL_OTA_SAVED_WIFI)
     setupESP32Extensions();
  #endif

  xTaskCreatePinnedToCore(MLLTask,"MLL",4096,NULL,1,&MLLTaskHnd,0);
  //xTaskCreatePinnedToCore(CoreTask1,"CPU_1",1000,NULL,1,&Core0TaskHnd,1);
#endif

#if defined(USE_DMX_PIN)                                                                                      // 19.01.21: Juergen
  dmxInterface.setup(USE_DMX_PIN,&(leds[DMX_LED_OFFSET].r), DMX_CHANNEL_COUNT);
#endif

#if defined(MLL_EXTENSIONS_COUNT)
  extensions.setup(MobaLedLib);
#endif
  //Eigene_setup();
}

#if defined READ_LDR && defined READ_LDR_DEBUG && !defined(NO_SERIAL_OPTPUT)
  //---------------------------
  void Debug_Print_LDR_Values()
  //---------------------------
  {
    // Debug print the LDR values
    static uint32_t Last_LDR_Update = 0;                                                                      // v6.88
    if (millis() - Last_LDR_Update >= 1000)                                                                   // v6.88
       {
       Last_LDR_Update = millis();                                                                            // v6.88
       char ds = '-';
       switch (DayState)
         {
         case Unknown: ds ='-';  break;
         case SunRise: ds ='/';  break;
         case SunSet:  ds ='\\'; break;
         }
       char Buf[30];
       sprintf(Buf, "%c Inp:%3i damped:%3i %s", ds, Get_Act_Darkness(), Darkness, AD_Flags.SwitchMode?"SW":"LDR");
       Serial.println(Buf);
       }
  }
#endif // READ_LDR_DEBUG
  #define FAST_SET_MAINBOARDLED(LEDNr)                     \
          if (MobaLedLib.Get_Input(Mainboard_LED##LEDNr))  \
               FastPin<LED##LEDNr##_PIN>::hi();            \
          else FastPin<LED##LEDNr##_PIN>::lo();

//-----------------------
void Set_Mainboard_LEDs()
//-----------------------
{
#if defined(MLL_DYN_MAINBOARD)                                                                                // v1.06: ESP32/Pico: LED 1..3 aus der Tabelle der Konfigurationsdatei (Pin, LED-Nummer, Eingang)
  MllMainboardUpdate(MobaLedLib);                                                                             // v1.06: die uebrigen Mainboard LEDs (0, 4..16) laufen unten weiter
#endif
  #if defined(Mainboard_LED0)
	FAST_SET_MAINBOARDLED(0);
  #endif
  #if defined(Mainboard_LED1)
	#if defined(MLL_DYN_MAINBOARD)  // v1.06: LED 1..3 kommen aus der Tabelle (MllMainboardUpdate)
		// nothing here
#elif defined(MLL_ESP32_STATUS_LEDS)  // v1.04: ESP32 status LED 1 (gelb) = leds[First].r, same routine as the identify blinking (MLLIdentify.h)
		MllStatusLedSet(0, MobaLedLib.Get_Input(Mainboard_LED1) != 0);
#elif !defined(ESP32)
		FAST_SET_MAINBOARDLED(1);
#endif
  #endif
  #if defined(Mainboard_LED2)
	#if defined(MLL_DYN_MAINBOARD)  // v1.06: siehe LED 1
		// nothing here
#elif defined(MLL_ESP32_STATUS_LEDS)  // v1.04: LED 2 (weiss) = leds[First].g
		MllStatusLedSet(1, MobaLedLib.Get_Input(Mainboard_LED2) != 0);
#elif !defined(ESP32)
		FAST_SET_MAINBOARDLED(2);
#endif
  #endif
  #if defined(Mainboard_LED3)
	#if defined(MLL_DYN_MAINBOARD)  // v1.06: siehe LED 1
		// nothing here
#elif defined(MLL_ESP32_STATUS_LEDS)  // v1.04: LED 3 (blau) = leds[First].b
		MllStatusLedSet(2, MobaLedLib.Get_Input(Mainboard_LED3) != 0);
#elif !defined(ESP32)
		FAST_SET_MAINBOARDLED(3);
#endif
  #endif
  #if defined(Mainboard_LED4)
    FAST_SET_MAINBOARDLED(4);
  #endif
  #if defined(Mainboard_LED5)
    FAST_SET_MAINBOARDLED(5);
  #endif
  #if defined(Mainboard_LED6)
    FAST_SET_MAINBOARDLED(6);
  #endif
  #if defined(Mainboard_LED7)
    FAST_SET_MAINBOARDLED(7);
  #endif
  #if defined(Mainboard_LED8)
    FAST_SET_MAINBOARDLED(8);
  #endif
  #if defined(Mainboard_LED9)
    FAST_SET_MAINBOARDLED(9);
  #endif
  #if defined(Mainboard_LED10)
    FAST_SET_MAINBOARDLED(10);
  #endif
  #if defined(Mainboard_LED11)
    FAST_SET_MAINBOARDLED(11);
  #endif
  #if defined(Mainboard_LED12)
    FAST_SET_MAINBOARDLED(12);
  #endif
  #if defined(Mainboard_LED13)
    FAST_SET_MAINBOARDLED(13);
  #endif
  #if defined(Mainboard_LED14)
    FAST_SET_MAINBOARDLED(14);
  #endif
  #if defined(Mainboard_LED15)
    FAST_SET_MAINBOARDLED(15);
  #endif
  #if defined(Mainboard_LED16)
    FAST_SET_MAINBOARDLED(16);
  #endif
  #if defined(MLL_MB_PINS)                                                                                    // v7.10: GPIOs aus Mainboard_LED mit Pin-Alias
    #define MLL_MB_PIN_SET(Pin, Input) digitalWrite(Pin, MobaLedLib.Get_Input(Input) ? HIGH : LOW);
    MLL_MB_PINS(MLL_MB_PIN_SET)
  #endif
















}


#ifdef DayAndNightTimer_Period                                                                                // 07.10.20:

  // Wenn ein InCh angegeben ist, dann startet wechselt der Zaehler bei
  //   einer steigende Flanke in den Nacht Modus (DayState = SunSet)
  //   einer fallende  Flanke in den Nacht Modus (DayState = SunRise)
  // Wenn kein InCh angegeben wurde, dann Startet er immer neu am Ende.

  // Normalerweise wird der Darkness Zaehler bei einer Flanke auf den
  // Eetsprechenden Startwert gesetzt:
  //   steigende Flanke: Darkness = 0;   (Maximale Helligkeit)
  //   fallende  Flanke: Darkness = 255: (Minimale Helligkeit)
  // Wenn KeepDarknessCtr definiert ist, dann wird der Darkness Zaehler
  // bei einer Flanke nicht auf den entsprechenden Startwert gesetzt.
  // Dadurch Ergibt sich kein Sprung im Zaehlerstand.
  // Aber dadurch wird die Zeit "gespiegelt". Aus 18 Uhr wird 6 Uhr.
  // Es kann aber sein, dass dadurch die Synchronisation Probleme macht

  //----------------------------
  void Update_DayAndNightTimer()
  //----------------------------
  {
    #ifdef DayAndNightTimer_InCh // The Day/Night change is triggered by a variable
      uint8_t Inp = MobaLedLib.Get_Input(DayAndNightTimer_InCh);
      static uint8_t OldInp = INP_OFF;  // ToDo: Speichern des letzten Wertes ?
      if (OldInp != Inp) // INP_TURNED_ON / ..OFF can't be used because it's cleared in the lib
         {
         OldInp = Inp;
         if (Inp == INP_ON)
              {
              DayState = SunSet;
              #ifndef KeepDarknessCtr // Normaly the Darkness is set to the start values
                 Darkness = 0;
              #endif
              }
         else {
              DayState = SunRise;
              #ifndef KeepDarknessCtr
                 Darkness = 255;
              #endif
              }
         }
    #endif

    static uint32_t Last_Time_Update = 0;                                                                     // v6.88
    const  uint32_t Period = (uint32_t)DayAndNightTimer_Period;   // ganze ms, float wird am Nano ungenau     // v6.88
    if (millis() - Last_Time_Update >= Period)                    // Differenz: gilt auch über den Überlauf   // v6.88
       {
       Last_Time_Update += Period;                                                                            // v6.88
       uint32_t Late = millis() - Last_Time_Update;                                                           // v7.27
       if (Late > 1000 && Late > Period) Last_Time_Update = millis(); // lange Pause (Farbtest): nicht nachholen      // v7.27
       if (DayState == SunSet)
            {
            if (Darkness < 255)
                 {
                 DayState = SunSet;
                 Darkness++;
                 }
            #ifndef DayAndNightTimer_InCh
              else DayState = SunRise;
            #endif
            }
       else { // DayState = SunRise or Unknown
            if (Darkness > 0)
                 Darkness--;
            #ifndef DayAndNightTimer_InCh
              else DayState = SunSet;
            #endif
            }
       // Serial.print(Darkness); Serial.print(DayState==SunSet?" SunSet  ":" SunRise "); Serial.print(DayState); Serial.print(" ");// Debug
       #if defined(DayAndNightTimer_Debug) && !defined(NO_SERIAL_OPTPUT)
         uint16_t Minutes = ((uint32_t)Darkness * 12*60) / 255;
         if (DayState <= SunSet)
              Minutes =  12*60 + Minutes;
         else Minutes =  12*60 - Minutes;
         char TimeStr[11];
         sprintf(TimeStr, "%3i: %2i:%02i", Darkness, Minutes/60, Minutes%60);
         Serial.println(TimeStr);
       #endif
       }
  }
#endif


#ifdef USE_LED_TO_VAR                                                                                         // 08.10.20:
  //-------------------
  void Update_LED2Var()
  //-------------------
  // Uses 194 bytes + 4 bytes per processed LED
  {
       {
#ifdef LONG_INP_ADDR                                                                                          // v7.07
       for (uint16_t i = 0; i < MLL_L2V_COUNT; i++)   // ESP32 und Pico: auch mehr als 255 Einträge           // v7.07
#else                                                                                                         // v7.07
       for (uint8_t i = 0; i < MLL_L2V_COUNT; i++)
#endif                                                                                                        // v7.07
           {
           const LED2Var_Tab_T *p = &MLL_L2V_TAB[i];
           inch_t Var_Nr          = pgm_read_inch(&p->Var_Nr);                                                // v6.89
#ifdef LONG_LED_ADDR
           uint16_t LED_Nr        = pgm_read_word_near(&p->LED_Nr);
#else
           uint8_t LED_Nr         = pgm_read_byte_near(&p->LED_Nr);
#endif
           uint8_t Offset_and_Typ = pgm_read_byte_near(&p->Offset_and_Typ);
           uint8_t Val            = pgm_read_byte_near(&p->Val);
           uint8_t Offset         = Offset_and_Typ >> 3;
           int8_t  Typ            = Offset_and_Typ & 0x07;
           uint8_t LED_Val        = leds[LED_Nr][Offset];

           uint8_t Res;
           switch (Typ)
              {
              case T_GREATER_THAN:   Res =  (LED_Val >  Val); break;
              case T_LESS_THEN:      Res =  (LED_Val <  Val); break;
              default:                                                                                        // 28.11.20: Juergen
              case T_EQUAL_THEN:     Res =  (LED_Val == Val); break;
              case T_NOT_EQUAL_THEN: Res =  (LED_Val != Val); break;
              case T_BIN_MASK:       Res =  (LED_Val &  Val); break;
              case T_NOT_BIN_MASK:   Res = !(LED_Val &  Val); break;
              }
           MobaLedLib.Set_Input(Var_Nr, Res);
           #if 0 && !defined(NO_SERIAL_OPTPUT) // Debug
              uint32_t PERIOD = 500;
              static uint32_t Disp = PERIOD;
              if (millis() >= Disp)
                 {
                 char s[40];
                 sprintf(s, "%3i: V%-3i L%-3i O%i T%i V%-3i Act%-3i R%i", i, Var_Nr, LED_Nr, Offset, Typ, Val, LED_Val, Res);
                 Serial.println(s);
                 if (i == MLL_L2V_COUNT - 1) Disp += 1000;
                 }
           #endif
           }
       }
  }
#endif // USE_LED_TO_VAR

//-----------
void loop(){
#ifdef MLL_DYNAMIC_CONFIG
  MllCfgPollRestart(); // v1.02 WLAN-Konfiguration: Neustart aus Core 1
#endif
//-----------
#ifdef USE_COMM_INTERFACE
  commInterface->process();
#endif

#ifndef ESP32
  MLLMainLoop();
  #if defined(__AVR__) && defined(USE_DCC_INTERFACE)                    // 02.01.22: Juergen add support for DCC receive on LED Arduino
    // give DCC interface some time to handle interrupts
    // target 50 LED updates per second
    int elapsed = millis()-dccLastIdleMs;
    if (elapsed<20) delay(20-elapsed);
    dccLastIdleMs = millis();
  #endif
#endif



#if defined(USE_ESP32_EXTENSIONS) || defined(MLL_OTA_SAVED_WIFI)
  loopESP32Extensions();
#endif

#ifdef Additional_Loop_Proc2						// 08.10.21: Juergen: add low priority loop, on multi core platforms running on separate core
  Additional_Loop_Proc2();                                                                                        // 26.09.21: Juergen
#endif
#if defined(ESP32) && defined(MLL_EXTENSIONS_COUNT)                                                           // v6.38: loop2() der Erweiterungen auf Kern 1 (ESP32), also nicht im Thread von MobaLedLib.Update()
  extensions.loop2(MobaLedLib);
#endif
}

#ifdef ESP32
//--------------------------------
void MLLTask( void * parameter ) 
{
//--------------------------------
  PERSISTENCE_SETUP(EEPROM_SIZE);
  while(1) {
    MLLMainLoop();
#if defined(USE_ESP32_EXTENSIONS) || defined(MLL_OTA_SAVED_WIFI)
  loopESP32Extensions2();
#endif
    yield();
    delay (1);
  }
}
#endif


//-----------------
void MLLMainLoop(){
  persistence_loop();                   // Geänderte Zustände gesammelt speichern (ESP32 und Pico)            // v6.89
#if defined(MLL_OTA_SAVED_WIFI) && defined(USE_OTA)
  // Keep the TCP client on the same core as the command parser.
  if (isInOTA || otaRestartPending)                                                                             // v6.53: waehrend OTA und bis zum Neustart keine Antworten (die alte Firmware meldete sonst 'MLLCFG not supported')
  {                                                                                                             // v6.53
    mllDeviceClient.stop();                                                                                     // v6.53
    mllDeviceAuthenticated = false;                                                                             // v6.53
  }                                                                                                             // v6.53
  else                                                                                                          // v6.53
    MllDevicePoll();
#endif
//-----------------
  //Eigene_loop();
  #ifdef Additional_Loop_Proc
       {
       Additional_Loop_Proc();                                                                                // 31.03.20:
       }
  #endif

  #if defined LED_HEARTBEAT_PIN && LED_HEARTBEAT_PIN >= 0                                                     // 13.05.20:
    LED_HeartBeat.Update();
  #endif

#if defined(MLL_OTA_SAVED_WIFI) && defined(USE_OTA) && defined(RECEIVE_LED_COLOR_PER_RS232)
  if (mllNetworkDirect)
  {
    Receive_LED_Color_per_RS232(mllDeviceClient, true);
    return;
  }
#endif
  MobaLedLib.Update();                  // Update the LEDs in the configuration

  #ifdef DayAndNightTimer_Period                                                                              // 07.10.20:
    Update_DayAndNightTimer();
  #endif

  #ifdef MLL_OTA_SAVED_WIFI
    WifiUsbPoll();
  #endif
  #if defined USE_RS232_OR_SPI_AS_INPUT || defined RECEIVE_LED_COLOR_PER_RS232 || defined MLL_OTA_SAVED_WIFI || defined MLL_DYNAMIC_CONFIG || defined MLL_IDENTIFY  // v1.07
    Proc_Received_Char();               // Process characters received from the RS232 (DCC, Selectrix, ... Arduino)
  #endif


  #if defined USE_RS232_OR_SPI_AS_INPUT && defined SEND_DISABLE_PIN
    if (SEND_DISABLE_USED) SEND_DISABLE_WRITE(1);  // Stop the sending of the DCC-Arduino because the RS232 interrupts are not processed during the FastLED.show() command // v7.10
  #endif

  #if defined TEST_TOGGLE_BUTTONS || defined TEST_PUSH_BUTTONS
    Check_Mainboard_Buttons();
  #endif


  #ifdef USE_CAN_AS_INPUT
    Process_CAN();                      // Read the messages from the CAN bus and write the InpStructArray[]
  #endif

  Set_Mainboard_LEDs();                 // Turn on/off the LEDs on the mainboard if configured
#if defined(MLL_DYNAMIC_CONFIG) || defined(MLL_IDENTIFY)  // v1.03  // v1.07
  MllIdentUpdate();                     // ~MLLIDENT: blink the mainboard/status LEDs (overrides Set_Mainboard_LEDs() while active, before FastLED.show())  // v1.03
#endif  // v1.03
#ifdef USE_SOUND_PRO                                                                                          // v7.29
  SoundModulePro::beforeShow();         // SOUND_PRO_DEFINITON: next command for the sound modules Pro         // v7.29
#endif                                                                                                        // v7.29
  FastLED.show();                       // Show the LEDs (send the leds[] array to the LED stripe)

#if defined(USE_DMX_PIN)                                                                                      // 19.01.21: Juergen
  dmxInterface.loop();
#endif


  #if defined USE_RS232_OR_SPI_AS_INPUT && defined SEND_DISABLE_PIN
    if (SEND_DISABLE_USED) SEND_DISABLE_WRITE(0);  // Allow the sending of the DCC commands again             // v7.10
  #endif

  #if defined READ_LDR && defined READ_LDR_DEBUG
    Debug_Print_LDR_Values();           // Debug print the LDR values
  #endif

  #ifdef USE_LED_TO_VAR                                                                                       // 08.10.20:
    Update_LED2Var();
  #endif

  #if defined SEND_INPUTS                                                                                     // 28.11.20: Juergen 21.03.23: move after Update_LED2Var to avoid sending two changes
     Send_Inputs('*', false);
  #endif

#if defined(MLL_EXTENSIONS_COUNT)                                                                             // v6.38: loop() der Erweiterungen im Thread von MobaLedLib.Update() (ESP32: MLLTask, Nano/Pico: loop())
  extensions.loop(MobaLedLib);
#endif
}
