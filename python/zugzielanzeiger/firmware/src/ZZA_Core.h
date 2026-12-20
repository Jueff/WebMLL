// Datei-Version: 1.00 (2026-12-18) - ZZA_Core.h
// Author: moosbewohner. Licence: LGPL-2.1-or-later.
// v1.00: Gemeinsame, direkt durch den Compiler geprüfte Adress- und Zeitregeln.
#pragma once // v1.00
#include <stdint.h> // v1.00
constexpr uint16_t ZZA_LastTextAddress(uint16_t first, uint16_t lastIndex) { // v1.00
    return first + lastIndex/2; // v1.00
} // v1.00
constexpr uint16_t ZZA_FirstTextAddress(uint16_t start, uint8_t tracks) { // v1.00
    return start + 2 + 2*((tracks+1)/2); // v1.00
} // v1.00
constexpr bool ZZA_Due(uint32_t now, uint32_t deadline) { // v1.00
    return int32_t(now-deadline)>=0; // v1.00
} // v1.00
constexpr bool ZZA_RepeatedDcc(uint16_t oldAddress, uint8_t oldDirection, uint32_t oldTime, // v1.00
                             uint16_t address, uint8_t direction, uint32_t now) { // v1.00
    return oldAddress==address && oldDirection==direction && uint32_t(now-oldTime)<500; // v1.00
} // v1.00
static_assert(ZZA_LastTextAddress(304,0)==304 && ZZA_LastTextAddress(304,1)==304, "1/2 texts"); // v1.00
static_assert(ZZA_LastTextAddress(304,2)==305 && ZZA_LastTextAddress(304,3)==305, "3/4 texts"); // v1.00
static_assert(ZZA_FirstTextAddress(100,1)==104 && ZZA_FirstTextAddress(100,2)==104, "1/2 tracks"); // v1.00
static_assert(ZZA_FirstTextAddress(100,3)==106 && ZZA_FirstTextAddress(100,32)==134, "3/32 tracks"); // v1.00
static_assert(!ZZA_Due(0xfffffff0,10) && ZZA_Due(20,10), "millis rollover deadline"); // v1.00
static_assert(ZZA_RepeatedDcc(100,0,1000,100,0,1100), "duplicate command"); // v1.00
static_assert(!ZZA_RepeatedDcc(100,0,1000,101,0,1100), "different address"); // v1.00
static_assert(!ZZA_RepeatedDcc(100,0,1000,100,1,1100), "different direction"); // v1.00
static_assert(ZZA_RepeatedDcc(100,0,0xfffffff0,100,0,20), "millis rollover duplicate"); // v1.00
