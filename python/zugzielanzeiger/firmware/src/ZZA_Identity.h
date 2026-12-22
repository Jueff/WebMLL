// Datei-Version: 1.01 (2026-12-20) - ZZA_Identity.h
// Author: moosbewohner. Licence: LGPL-2.1-or-later.
// Studio-Protokoll von Jürgen Winkler: ~MLLINFO und ~MLLIDENT 1/0.
// v1.01: Eigene Plattform ZZA aus Lichtmaschinen_prop.json statt der Hardwarefamilie ESP32.
// v1.00: Getrennte, begrenzte Parser für USB/WLAN; zeitbegrenztes Identifikationsblinken.
#pragma once // v1.00
#include <Arduino.h> // v1.00
#include <string.h> // v1.00

static uint32_t zzaIdentifyUntil = 0; // v1.00
static bool zzaIdentifyActive = false; // v1.00

static void ZZA_Info(Stream &port, const char *prefix = "~MLLINFO") { // v1.00
    port.print(prefix); // v1.00
    port.println(" type=ZUGZIELANZEIGER platform=ZZA ver=1.03"); // v1.01
} // v1.00

class ZZA_AdminParser { // v1.00
    char line[256] = {}; // v1.00
    uint16_t size = 0; // v1.00
    bool active = false, overflow = false; // v1.00
    uint32_t lastByte = 0; // v1.00
public: // v1.00
    void reset() { size = 0; active = overflow = false; } // v1.00
    bool receive(char ch, Stream &port, bool allowStart = true) { // v1.00
        if (active && uint32_t(millis() - lastByte) > 2500) reset(); // v1.00
        if (!active) { // v1.00
            if (ch != '~' || !allowStart) return false; // v1.00
            active = true; // v1.00
            lastByte = millis(); // v1.00
            return true; // v1.00
        } // v1.00
        lastByte = millis(); // v1.00
        if (ch != '\r' && ch != '\n') { // v1.00
            if (size < sizeof(line)-1) line[size++] = ch; // v1.00
            else overflow = true; // v1.00
            return true; // v1.00
        } // v1.00
        line[size] = 0; // v1.00
        if (!overflow && !strcmp(line, "MLLINFO")) ZZA_Info(port); // v1.00
        else if (!overflow && !strcmp(line, "MLLIDENTITY")) ZZA_Info(port, "~MLLIDENTITY"); // v1.00
        else if (!overflow && (!strcmp(line, "MLLIDENT 1") || !strcmp(line, "MLLIDENTITY 1"))) { // v1.00
            zzaIdentifyUntil = millis() + 1800; // v1.00
            zzaIdentifyActive = true; // v1.00
        } // v1.00
        else if (!overflow && (!strcmp(line, "MLLIDENT 0") || !strcmp(line, "MLLIDENTITY 0"))) { // v1.00
            zzaIdentifyActive = false; // v1.00
        } // v1.00
        else if (!overflow && ZZA_ExtendedCommand(line,port)) {} // v1.00
        else port.println("~MLLERR COMMAND"); // v1.00
        reset(); // v1.00
        return true; // v1.00
    } // v1.00
}; // v1.00

static ZZA_AdminParser zzaUsbAdmin; // v1.00

static bool ZZA_IdentifyLED() { // v1.00
    if (zzaIdentifyActive && int32_t(millis() - zzaIdentifyUntil) >= 0) zzaIdentifyActive = false; // v1.00
    if (!zzaIdentifyActive) return false; // v1.00
#ifdef LED_HEARTBEAT_PIN // v1.00
    digitalWrite(LED_HEARTBEAT_PIN, (millis()/125) & 1); // v1.00
#endif // v1.00
    return true; // v1.00
} // v1.00
