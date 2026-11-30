// MLLAdminCommunication.h - Administration und Identifikation ueber serielle Schnittstelle (ESP32, Pico und Nano)
// Version 1.01 (2026-11-30): Info-Abfrage '#I' (alle Boards, Kurzform): "#I p=<AM|ESP32|PICO> [t=<U|M>] v=<webMLL-Version>" (ohne type: immer Lichtmaschine). Die Nano (AM328) hat keine '~'-Befehle mehr,
//                            nur '#I' (Eingabepuffer und Befehlsbehandlung von Receive_LED_Color_per_RS232). ~MLLINFO bleibt fuer ESP32 und Pico (alte webMLL).
//                            #define NO_MLLINFO entfernt die Info-Antwort ganz. Zeilen mit '// v1.01'.
// Version 1.00 (2026-11-23): Neu: gemeinsame Empfangsroutine fuer die Protokolle MLLCFG und MLLIDENT (alle Zeilen beginnen mit '~'), Fehler als '~MLLERR <Grund>'
// Author: Jürgen Winkler
//
// Serielles Protokoll (ESP32 und Pico: Zeilen beginnen mit '~'; Nano: nur '#I'):
//
// --- Info (#I, alle Boards; webMLL fragt damit ab) ------------------------------------
//   #I                                -> #I p=<AM|ESP32|PICO> [t=<U|M>] v=<webMLL-Version>
//   (Der Nano verarbeitet '#' ueber Receive_LED_Color_per_RS232; die Firmware muss vorher '#?' erhalten haben, sonst ueberspringt sie die erste Zeile.)
//
// --- Konfiguration (MLLCFG, ESP32 und Pico) -------------------------------------------
//   ~MLLCFG INFO                      -> ~MLLCFG INFO proto=2 sig=<Signatur> cfg=<CRC32 der Datei> valid=<0|1> free=<Bytes>
//   ~MLLCFG BEGIN <Laenge> <CRC32>    -> ~MLLCFG READY                      (CRC32 in Hex, ueber die ganze Datei)
//   ~MLLCFG DATA <Position> <Hex>     -> ~MLLCFG ACK <neue Position>
//   ~MLLCFG END                       -> ~MLLCFG OK  (danach Neustart)
//   ~MLLCFG ABORT                     -> ~MLLCFG OK
//   Fehler:                              ~MLLERR <Grund>
//
// --- Info, alte Form (ESP32 und Pico) ---------------------------------------------------
//   ~MLLINFO                          -> ~MLLINFO type=LICHTMASCHINE platform=<ESP32|PICO> ver=<webMLL-Version>
//
// --- Identifikation (MLLIDENT, ESP32 und Pico) ----------------------------------------
//   ~MLLIDENT 1   Blinken starten bzw. verlaengern (der PC schickt die Zeile jede Sekunde)  (keine Antwort)
//   ~MLLIDENT 0   Blinken beenden                                                         (keine Antwort)
// Kommt MLL_IDENT_TIMEOUT ms lang keine Zeile mehr (serielle Verbindung getrennt, Dialog geschlossen), endet das Blinken.
// Ein Neustart beendet es ebenfalls (der Zustand liegt nur im RAM).
//
// ---------------------------------------------------------------------------------------
// Die '~'-Zeilen werden ueber MllAdminReceive(char c, Stream &port) verarbeitet (ESP32 und Pico, USB: Serial, WLAN: mllDeviceClient).
// Gibt true zurueck, wenn das Zeichen zu einer '~'-Zeile gehoert. Der Nano hat keine solche Empfangsroutine (kein '~' im Eingabestrom).

#ifndef __MLL_ADMIN_COMMUNICATION_H__
#define __MLL_ADMIN_COMMUNICATION_H__

#ifndef MLL_FW_VERSION
  #define MLL_FW_VERSION "unknown"   // wird von webMLL in LEDs_AutoProg.h gesetzt (Version von webMLL, mit der die Firmware gebaut wurde)
#endif

#if defined(ESP32)
  #define MLL_PLATFORM "ESP32"
#elif defined(ARDUINO_RASPBERRY_PI_PICO) || defined(ARDUINO_ARCH_RP2040)
  #define MLL_PLATFORM "PICO"
#elif defined(__AVR__)                                                             // v1.01: Nano (AM328)
    #define MLL_PLATFORM "AM"                                                        // v1.01 (AM328: Nano, Uno, Mini)
#else
  #define MLL_PLATFORM "unknown"
#endif

#if !defined(NO_MLLINFO)                                                           // v1.01: #define NO_MLLINFO entfernt die Info-Antwort
//----------------------------------------
static void MllInfoShort(Stream &port)
//----------------------------------------
// Antwort auf '#I' (alle Boards): "#I p=<AM|ESP32|PICO> [t=<U|M>] v=<webMLL-Version>"   // v1.01
{
#if defined(MLL_BOARD_TYPE)                                                        // v1.01: Typ aus der Board-Einstellung (t=U Uno, t=M Mini; Nano ohne t=)
  port.print(F("#I p=" MLL_PLATFORM " t=" MLL_BOARD_TYPE " v="));
#else
  port.print(F("#I p=" MLL_PLATFORM " v="));
#endif                                // v1.01
  port.println(F(MLL_FW_VERSION));                                                 // v1.01
}
#endif                                                                             // v1.01

#if defined(MLL_DYNAMIC_CONFIG) || defined(MLL_IDENTIFY)                           // v1.01: nur ESP32 und Pico (~-Befehle)

#ifndef MLL_CFG_LINE_MAX
#define MLL_CFG_LINE_MAX     260
#endif

//----------------------------------------
static void MllCommunicationError(Stream &port, const __FlashStringHelper* Reason)
{
  port.print(F("~MLLERR "));
  port.println(Reason);
}

#include "MLLDynConfig.h"
#if defined(MLL_IDENTIFY)
#include "MLLIdentify.h"
#endif

#if !defined(NO_MLLINFO)                                                           // v1.01
//----------------------------------------
static void MllInfoReply(Stream &port)
//----------------------------------------
// Antwort auf '~MLLINFO' (ESP32/Pico, alte webMLL): "~MLLINFO type=LICHTMASCHINE platform=<ESP32|PICO> ver=<webMLL-Version>".
{
  port.print(F("~MLLINFO type=LICHTMASCHINE platform=" MLL_PLATFORM " ver="));
  port.println(F(MLL_FW_VERSION));
}
#endif                                                                             // v1.01

#if !defined(MLL_DYNAMIC_CONFIG)
// Stub for MllCfgProcessLine when MLL_DYNAMIC_CONFIG is not defined
static void MllCfgProcessLine(Stream &port, char *Line)
{
  MllCommunicationError(port, F("MLLCFG not supported"));
}
#endif


//----------------------------------------
bool MllAdminReceive(char c, Stream &port)
//----------------------------------------
// Zentrale Empfangsroutine fuer alle Admin-Kommandos (Prefix '~').
// Wird fuer jedes empfangene Zeichen aufgerufen.
// Gibt true zurueck, wenn das Zeichen zu einer '~'-Zeile gehoert.
// Verarbeitet sowohl MLLCFG als auch MLLIDENT Kommandos.
{
  if (c != '~') return false;
  static char Line[MLL_CFG_LINE_MAX];
  size_t n = 0;
  bool Over = false, Complete = false;
  unsigned long Deadline = millis() + 1000;
  while (millis() < Deadline)
     {
     if (!port.available()) { delay(1); continue; }  // WLAN und Watchdog bedienen
     char x = port.read();
     Deadline = millis() + 1000;
     if (x == '\n') { Complete = true; break; }
     if (x == '\r') continue;
     if (n < sizeof(Line) - 1) Line[n++] = x;
     else Over = true;
     }
  Line[n] = 0;
  if (!Complete || Over)                      MllCommunicationError(port, F("line"));
  else if (strncmp(Line, "MLLCFG ", 7) == 0)  MllCfgProcessLine(port, Line + 7);
#if defined(MLL_IDENTIFY)                                                          // v1.01
  else if (strncmp(Line, "MLLIDENT ", 9) == 0) MllIdentProcessLine(port, Line + 9);  // MLLIDENT wird in MllIdentProcessLine verarbeitet
#endif                                                                             // v1.01
#if !defined(NO_MLLINFO)                                                           // v1.01
  else if (strcmp(Line, "MLLINFO") == 0)      MllInfoReply(port);                   // ~MLLINFO: alte Form fuer alte webMLL
#endif                                                                             // v1.01
  else                                        MllCommunicationError(port, F("cmd"));
  return true;
}

#endif // MLL_DYNAMIC_CONFIG || MLL_IDENTIFY

#endif // __MLL_ADMIN_COMMUNICATION_H__
