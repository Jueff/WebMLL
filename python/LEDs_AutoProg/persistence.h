#pragma once
// Version 1.01 (2026-12-27, Jürgen Winkler): Issue 324: ESP32 und Pico schreiben geänderte Zustände gesammelt in den Flash statt nach jeder Änderung. eeprom_write() merkt die Änderung nur vor,
//                            persistence_loop() schreibt sie, persistence_flush() schreibt sofort (vor einem Neustart und vor EEPROM.begin()). Nano: eeprom_update_byte() schreibt nur geänderte
//                            Bytes, die neuen Funktionen sind dort leer. Entfallen: EEPROM.commit() bei jeder Änderung, eeprom_write_byte(). Zeilen mit '// v6.88'.

#define EEPROM_START 64                                                                                   // 18.05.23:  reserve first 32 byte for global storage
#define EEPROM_SIZE 1024			// maximum size of the eeprom same as for ATMEGA328

#if defined(ESP32)
  #include "EEPROM.h"
  #if defined(NO_SERIAL_OPTPUT)                                                                              // 17.03.26:
    #define PERSISTENCE_SETUP(size) persistence_flush(); EEPROM.begin(size);                                  // v6.88: begin() liest neu aus dem Flash, Vorgemerktes vorher schreiben
  #else
    #define PERSISTENCE_SETUP(size) persistence_flush(); if (!EEPROM.begin(size)) Serial.println("failed to initialize EEPROM");  // v6.88
  #endif  
#elif defined(ARDUINO_RASPBERRY_PI_PICO)
  #include "EEPROM.h"
  #define PERSISTENCE_SETUP(size) persistence_flush(); EEPROM.begin(size);                                    // v6.88
#else
  #define PERSISTENCE_SETUP(size) ;
#endif

#define PERSISTENCE_WRITE(addr, data) eeprom_write(addr, data)

#if !defined(ESP32) && !defined(ARDUINO_RASPBERRY_PI_PICO)
#define PERSISTENCE_READ(addr) eeprom_read(addr)

uint8_t eeprom_read(int addr)
{
  eeprom_busy_wait();
  return eeprom_read_byte((const uint8_t*)addr);
}
void eeprom_write(int addr, uint8_t data)
{
  eeprom_busy_wait();
  eeprom_update_byte((uint8_t*)addr, data);                                                                   // v6.88: schreibt nur bei geändertem Wert
}
inline void persistence_flush() {}                                                                            // v6.88: Nano: das EEPROM ist schon beschrieben
inline void persistence_loop()  {}                                                                            // v6.88

#else
#define PERSISTENCE_READ(addr) EEPROM.read(addr)

#ifndef PERSISTENCE_IDLE_MS                                                                                   // v6.88
  #define PERSISTENCE_IDLE_MS  2000      // schreiben, wenn sich so lange nichts mehr geändert hat            // v6.88
#endif                                                                                                        // v6.88
#ifndef PERSISTENCE_MAX_MS                                                                                    // v6.88
  #define PERSISTENCE_MAX_MS  10000      // Mindestabstand zweier Schreibvorgänge und längste Wartezeit       // v6.88
#endif                                                                                                        // v6.88

static volatile bool persistDirty = false;                     // Änderung vorgemerkt                         // v6.88
static uint32_t persistFirst, persistLast;                     // erste und letzte vorgemerkte Änderung       // v6.88
static uint32_t persistCommit = 0UL - PERSISTENCE_MAX_MS;      // letzter Schreibvorgang                      // v6.88

void eeprom_write(int addr, uint8_t data)
{
  if (EEPROM.read(addr) == data) return;                                                                      // v6.88
  EEPROM.write(addr, data);
  persistLast = millis();                                                                                     // v6.88
  if (!persistDirty) { persistFirst = persistLast; persistDirty = true; }                                     // v6.88
}

void persistence_flush()                 // Vorgemerktes sofort schreiben                                     // v6.88
{                                                                                                             // v6.88
  if (!persistDirty) return;                                                                                  // v6.88
  persistDirty = false;                                                                                       // v6.88
  EEPROM.commit();                                                                                            // v6.88
  persistCommit = millis();                                                                                   // v6.88
}                                                                                                             // v6.88

void persistence_loop()                  // einmal je Durchlauf der Hauptschleife                             // v6.88
{                                                                                                             // v6.88
  if (!persistDirty) return;                                                                                  // v6.88
  uint32_t now = millis();                                                                                    // v6.88
  if (now - persistFirst >= PERSISTENCE_MAX_MS ||                                                             // v6.88
      (now - persistLast >= PERSISTENCE_IDLE_MS && now - persistCommit >= PERSISTENCE_MAX_MS)) persistence_flush(); // v6.88
}                                                                                                             // v6.88

#endif
