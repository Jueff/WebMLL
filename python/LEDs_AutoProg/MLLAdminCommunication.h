// MLLAdminCommunication.h - Administration und Identifikation ueber serielle Schnittstelle (nur ESP32 und Pico)
// Version 1.10 (2026-12-31, Jürgen Winkler): Issue 535 (6.2): Eine '~'-Zeile wird ohne Warten gesammelt, ein einzelnes '~' hält die LED-Schleife nicht mehr an.
//                            Seriell und WLAN haben je einen eigenen Zeilenpuffer. Neu: MllAdminLine, MllAdminRead(). Zeilen mit '// v1.10'. Entfallen: die Warteschleife.
// Version 1.09 (2026-12-28, Harold Linke): ~MLLINFO nennt am ESP32 die MAC-Adresse als Kennung des Geräts (id=246F28ABCDEF), damit webMLL mehrere LichtMaschinen im WLAN unterscheidet (Issue 288). Zeilen mit '// v1.09'.
// Version 1.08 (2026-12-27, Jürgen Winkler): Issue 324: ~MLLRESET schreibt vorgemerkte Zustände vor dem Neustart (persistence.h). Zeilen mit '// v1.08'.
// Version 1.07 (2026-12-27, Jürgen Winkler): Zeitgrenze beim Empfang einer '~'-Zeile überlaufsicher (Issue 373). Zeilen mit '// v6.88'.
// Version 1.06 (2026-12-26, Jürgen Winkler): Neu: ~MLLRESET startet den Pico neu (nur Pico; dort gibt es keine Reset-Leitung über den seriellen Anschluss). Zeilen mit '// v1.06'.
// Version 1.05 (2026-12-25, Jürgen Winkler): ~MLLINFO meldet den Chip getrennt in hw= (Hardware): LichtMaschine Pro platform=PRO hw=ESP32 oder hw=ESP32S3, Pico platform=PICO hw=RP2040.
//                            webMLL versteht auch die alte Form platform=ESP32, ESP32S3 und PICO ohne hw=. Entfallen: MLL_PLATFORM "ESP32" und "ESP32S3". Zeilen mit '// v1.05'.
// Version 1.04 (2026-12-18, Harold Linke): MllReplyLine ruft flush() nur noch fuer Serial auf. Beim WLAN-Stream (WiFiClient, Port 2323) leert flush() im ESP32-Kern 2.x
//                            den EMPFANGSpuffer: die schon angekommenen naechsten Zeilen (~MLLCFG DATA, #?) gingen verloren, die Konfiguration ueber WLAN blieb mit
//                            'Keine Antwort auf DATA' haengen und die WLAN-Verbindung war instabil (seit 1.01). Zeilen mit '// v1.04'.
// Version 1.03 (2026-12-18, Harold Linke): MllReplyLine steht vor der Abfrage MLL_DYNAMIC_CONFIG/MLL_IDENTIFY und ist damit immer da, wenn die Datei eingebunden ist.
//                            ESP32WifiUsb.h und ESP32DeviceConnection.h binden die Datei selbst ein: die minimale ESP32-Firmware (Reiter OTA) hat weder MLL_DYNAMIC_CONFIG
//                            noch MLL_IDENTIFY, dort fehlte MllReplyLine ('MllReplyLine was not declared in this scope'). Zeilen mit '// v1.03'.
// Version 1.02 (2026-12-15, Jürgen Winkler): MllReplyLine nimmt Format und Varargs wie dprintf und formatiert direkt in seinen Puffer.
//                            Die Aufrufer bauen keine eigenen Puffer mehr (entfallen: die sprintf-Puffer in MllCfgProcessLine und MllCommunicationError). Zeilen mit '// v1.02'.
// Version 1.01 (2026-12-14, Jürgen Winkler): ESP32-S3: MLL_PLATFORM liefert ESP32S3 (CONFIG_IDF_TARGET_ESP32S3), ~MLLINFO meldet platform=ESP32S3. MllReplyLine sendet jede Antwortzeile
//                            mit einem einzigen write und flush: die USB-Seriell/JTAG-Schnittstelle (HWCDC) des ESP32-S3 hat bei stueckweisem print/println Teile der Antwort verloren oder erst
//                            spaeter gesendet ('~MLLCFG AC', '~MLLCF'). Entfallen: print/println der Fehler- und Info-Antworten. Zeilen mit '// v1.01'.
// Version 1.00 (2026-11-23): Neu: gemeinsame Empfangsroutine fuer die Protokolle MLLCFG und MLLIDENT (alle Zeilen beginnen mit '~'), Fehler als '~MLLERR <Grund>'
// Author: Jürgen Winkler
//
// Serielles Protokoll (alle Zeilen beginnen mit '~'):
//
// --- Konfiguration (MLLCFG) -----------------------------------------------------------
//   ~MLLCFG INFO                      -> ~MLLCFG INFO proto=2 sig=<Signatur> cfg=<CRC32 der Datei> valid=<0|1> free=<Bytes>
//   ~MLLCFG BEGIN <Laenge> <CRC32>    -> ~MLLCFG READY                      (CRC32 in Hex, ueber die ganze Datei)
//   ~MLLCFG DATA <Position> <Hex>     -> ~MLLCFG ACK <neue Position>
//   ~MLLCFG END                       -> ~MLLCFG OK  (danach Neustart)
//   ~MLLCFG ABORT                     -> ~MLLCFG OK
//   Fehler:                              ~MLLERR <Grund>
//
// --- Info (MLLINFO) -------------------------------------------------------------------
//   ~MLLINFO                          -> ~MLLINFO type=LICHTMASCHINE platform=PRO hw=<ESP32|ESP32S3> ver=<webMLL-Version>   (LichtMaschine Pro)  // v1.05
//                                        dahinter id=<MAC-Adresse, 12 Hexziffern>                                             // v1.09
//                                        ~MLLINFO type=LICHTMASCHINE platform=PICO hw=RP2040 ver=<webMLL-Version>          (Pico)  // v1.05
//
// --- Neustart (MLLRESET), nur Pico ------------------------------------------------------  // v1.06
//   ~MLLRESET                         -> ~MLLRESET OK  (danach Neustart)                    // v1.06
//
// --- Identifikation (MLLIDENT) --------------------------------------------------------
//   ~MLLIDENT 1   Blinken starten bzw. verlaengern (der PC schickt die Zeile jede Sekunde)  (keine Antwort)
//   ~MLLIDENT 0   Blinken beenden                                                         (keine Antwort)
// Kommt MLL_IDENT_TIMEOUT ms lang keine Zeile mehr (serielle Verbindung getrennt, Dialog geschlossen), endet das Blinken.
// Ein Neustart beendet es ebenfalls (der Zustand liegt nur im RAM).
//
// ---------------------------------------------------------------------------------------
// Beide Protokolle werden ueber eine gemeinsame Empfangsroutine verarbeitet:
//   MllAdminRead(port, rx, c)             // in jedem Schleifendurchlauf je Verbindung aufrufen (USB: Serial, WLAN: mllDeviceClient), Antworten gehen an port  // v1.10
//   Gibt true zurueck, wenn c ein Zeichen ist, das zu keiner '~'-Zeile gehoert.                                                                           // v1.10

#ifndef __MLL_ADMIN_COMMUNICATION_H__
#define __MLL_ADMIN_COMMUNICATION_H__


#ifndef MLL_CFG_LINE_MAX  // v1.03: vor der Abfrage (MllReplyLine braucht es immer)
#define MLL_CFG_LINE_MAX     260
#endif

#include <stdarg.h>  // v1.02
#include <stdint.h>  // v1.10

struct MllAdminLine                   // angefangene '~'-Zeile einer Verbindung                      // v1.10
{                                                                                                    // v1.10
  char     Line[MLL_CFG_LINE_MAX];                                                                   // v1.10
  uint16_t n;                                                                                        // v1.10
  bool     Active;                                                                                   // v1.10
  bool     Over;                                                                                     // v1.10
  uint32_t LastChar;                                                                                 // v1.10
};                                                                                                   // v1.10
static MllAdminLine mllSerialLine;    // USB bzw. serielle Schnittstelle                             // v1.10
static MllAdminLine mllNetLine;       // WLAN (TCP-Port 2323)                                        // v1.10

//----------------------------------------
// Eine Antwortzeile senden, Format und Argumente wie bei dprintf (printf-Format mit Varargs), z. B.
//   MllReplyLine(port, "~MLLCFG ACK %lu", (unsigned long)Pos);
// Die Zeile geht als ein einziges write mit '\r\n' und danach flush (nur Serial, v1.04).  // v1.02
static void MllReplyLine(Stream &port, const char *Fmt, ...)  // v1.02
{
  char Buf[MLL_CFG_LINE_MAX];  // v1.02: einziger Puffer fuer Antwortzeilen
  va_list Args;  // v1.02
  va_start(Args, Fmt);  // v1.02
  int n = vsnprintf(Buf, sizeof(Buf) - 2, Fmt, Args);  // v1.02
  va_end(Args);  // v1.02
  if (n < 0) n = 0;  // v1.02
  if ((size_t)n > sizeof(Buf) - 3) n = sizeof(Buf) - 3;  // v1.02
  Buf[n++] = '\r';  // v1.02
  Buf[n++] = '\n';  // v1.02
  port.write((const uint8_t *)Buf, n);  // v1.02
  // port.flush();  // v1.02  // v1.04 (entfallen)
  if (&port == &Serial) port.flush();  // v1.04: nur Serial (wartet, bis gesendet ist); WiFiClient::flush() wuerde empfangene Daten verwerfen
}

// #if defined(MLL_DYNAMIC_CONFIG) || defined(MLL_IDENTIFY)  // v1.03 (entfallen: stand vor MllReplyLine)
#if defined(MLL_DYNAMIC_CONFIG) || defined(MLL_IDENTIFY)  // v1.03: ab hier nur mit Konfigurationsdatei oder Identify

//----------------------------------------
static void MllCommunicationError(Stream &port, const __FlashStringHelper* Reason)
{
  MllReplyLine(port, "~MLLERR %s", (const char *)Reason);  // v1.02: nur ESP32 und Pico, dort ist F() ein normaler Zeiger
}

#include "MLLDynConfig.h"
#include "MLLIdentify.h"

#ifndef MLL_FW_VERSION
  #define MLL_FW_VERSION "unknown"   // wird von webMLL in LEDs_AutoProg.h gesetzt (Version von webMLL, mit der die Firmware gebaut wurde)
#endif

#if defined(ESP32)
  #define MLL_PLATFORM "PRO"  // v1.05
  #include "sdkconfig.h"  // v1.01: CONFIG_IDF_TARGET_ESP32S3
  #if defined(CONFIG_IDF_TARGET_ESP32S3)  // v1.01
    #define MLL_HW_INFO " hw=ESP32S3"  // v1.05
  #else  // v1.01
    #define MLL_HW_INFO " hw=ESP32"  // v1.05
  #endif  // v1.01
#elif defined(ARDUINO_RASPBERRY_PI_PICO) || defined(ARDUINO_ARCH_RP2040)
  #define MLL_PLATFORM "PICO"
  #define MLL_HW_INFO " hw=RP2040"  // v1.05
#else
  #define MLL_PLATFORM "unknown"
  #define MLL_HW_INFO ""  // v1.05
#endif

//----------------------------------------
static void MllInfoReply(Stream &port)
//----------------------------------------
// Antwort auf '~MLLINFO' (LichtMaschine Pro/Pico): "~MLLINFO type=LICHTMASCHINE platform=<PRO|PICO> hw=<ESP32|ESP32S3|RP2040> ver=<webMLL-Version>".  // v1.05
// webMLL erkennt damit das Board, die Plattform und die Version, mit der die Firmware gebaut wurde.
{
#if defined(ESP32)                                                                                   // v1.09
  const uint64_t Mac = ESP.getEfuseMac();  // erstes Byte der MAC-Adresse im niedrigsten Byte
  char Id[13];
  for (uint8_t i = 0; i < 6; i++) snprintf(Id + 2 * i, 3, "%02X", (unsigned)((Mac >> (8 * i)) & 0xFF));
  MllReplyLine(port, "~MLLINFO type=LICHTMASCHINE platform=" MLL_PLATFORM MLL_HW_INFO " ver=%s id=%s", MLL_FW_VERSION, Id);
#else                                                                                                // v1.09
  MllReplyLine(port, "~MLLINFO type=LICHTMASCHINE platform=" MLL_PLATFORM MLL_HW_INFO " ver=%s", MLL_FW_VERSION);  // v1.02  // v1.05
#endif                                                                                               // v1.09
}

#if !defined(MLL_DYNAMIC_CONFIG)
// Stub for MllCfgProcessLine when MLL_DYNAMIC_CONFIG is not defined
static void MllCfgProcessLine(Stream &port, char *Line)
{
  MllCommunicationError(port, F("MLLCFG not supported"));
}
#endif


//----------------------------------------
bool MllAdminReceive(char c, Stream &port, MllAdminLine &rx)                                          // v1.10
//----------------------------------------
// Zentrale Empfangsroutine fuer alle Admin-Kommandos (Prefix '~').
// Wird fuer jedes empfangene Zeichen aufgerufen und wartet nicht: die Zeile wird in rx gesammelt.    // v1.10
// Gibt true zurueck, wenn das Zeichen zu einer '~'-Zeile gehoert.
// Verarbeitet sowohl MLLCFG als auch MLLIDENT Kommandos.
{
  if (!rx.Active)                                                                                    // v1.10
     {                                                                                               // v1.10
     if (c != '~') return false;                                                                     // v1.10
     rx.Active = true;                                                                               // v1.10
     rx.Over = false;                                                                                // v1.10
     rx.n = 0;                                                                                       // v1.10
     rx.LastChar = millis();                                                                         // v1.10
     return true;                                                                                    // v1.10
     }                                                                                               // v1.10
  rx.LastChar = millis();                                                                            // v1.10
  if (c == '\r') return true;                                                                        // v1.10
  if (c != '\n')                                                                                     // v1.10
     {                                                                                               // v1.10
     if (rx.n < sizeof(rx.Line) - 1) rx.Line[rx.n++] = c;                                            // v1.10
     else rx.Over = true;                                                                            // v1.10
     return true;                                                                                    // v1.10
     }                                                                                               // v1.10
  rx.Active = false;                                                                                 // v1.10
  rx.Line[rx.n] = 0;                                                                                 // v1.10
  char *Line = rx.Line;                                                                              // v1.10
  if (rx.Over)                                MllCommunicationError(port, F("line"));                // v1.10
  else if (strncmp(Line, "MLLCFG ", 7) == 0)  MllCfgProcessLine(port, Line + 7);
  else if (strncmp(Line, "MLLIDENT ", 9) == 0) MllIdentProcessLine(port, Line + 9);  // MLLIDENT wird in MllIdentProcessLine verarbeitet
  else if (strcmp(Line, "MLLINFO") == 0)      MllInfoReply(port);                   // ~MLLINFO: Typ und Version der Lichtmaschine
#if defined(ARDUINO_RASPBERRY_PI_PICO) || defined(ARDUINO_ARCH_RP2040)                 // v1.06
  else if (strcmp(Line, "MLLRESET") == 0)                                              // v1.06: ~MLLRESET: Neustart
     {                                                                                 // v1.06
     MllReplyLine(port, "~MLLRESET OK");                                               // v1.06
     delay(100);                                                                       // v1.06: die Antwort noch über USB senden
     persistence_flush();                                                              // v1.08
     rp2040.restart();                                                                 // v1.06
     }                                                                                 // v1.06
#endif                                                                                 // v1.06
  else                                        MllCommunicationError(port, F("cmd"));
  return true;
}

//----------------------------------------
static bool MllAdminRead(Stream &port, MllAdminLine &rx, char &c)                                     // v1.10
//----------------------------------------                                                            // v1.10
// Liest die anstehenden Zeichen einer Verbindung, ohne zu warten.                                    // v1.10
// Gibt true zurueck, wenn c ein Zeichen ist, das zu keiner '~'-Zeile gehoert.                        // v1.10
// Eine angefangene Zeile verfaellt nach 1 s ohne Zeichen.                                            // v1.10
{                                                                                                     // v1.10
  if (!port.available())                                                                              // v1.10
     {                                                                                                // v1.10
     if (rx.Active && millis() - rx.LastChar >= 1000)    // gilt auch ueber den Ueberlauf             // v1.10
        {                                                                                             // v1.10
        rx.Active = false;                                                                            // v1.10
        MllCommunicationError(port, F("line"));                                                       // v1.10
        }                                                                                             // v1.10
     return false;                                                                                    // v1.10
     }                                                                                                // v1.10
  for (uint16_t i = 0; i < MLL_CFG_LINE_MAX && port.available(); i++)                                 // v1.10
     {                                                                                                // v1.10
     c = port.read();                                                                                 // v1.10
     if (!MllAdminReceive(c, port, rx)) return true;                                                  // v1.10
     if (!rx.Active) break;                              // eine '~'-Zeile je Schleifendurchlauf      // v1.10
     }                                                                                                // v1.10
  return false;                                                                                       // v1.10
}                                                                                                     // v1.10

#endif // MLL_DYNAMIC_CONFIG || MLL_IDENTIFY

#endif // __MLL_ADMIN_COMMUNICATION_H__