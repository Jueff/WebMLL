// Datei-Version: 1.00 (2026-12-17) - ZZA_IdentityNetwork.h
// Author: moosbewohner, nach ESP32DeviceConnection.h von Jürgen Winkler.
// Licence: LGPL-2.1-or-later.
// v1.00: Studio-Gerätekanal TCP 2323 mit bestehendem HMAC-SHA256-Handshake.
// ZZA-Administration: Identifikation, Diagnose und geprüfte Konfiguration; keine LichtMaschinen-Befehle.
#pragma once // v1.00
#include <WiFi.h> // v1.00
#include <mbedtls/md.h> // v1.00
#include <esp_system.h> // v1.00
#include "ZZA_Identity.h" // v1.00

static WiFiServer zzaIdentityServer(2323); // v1.00
static WiFiClient zzaIdentityClient; // v1.00
static ZZA_AdminParser zzaWlanAdmin; // v1.00
static bool zzaIdentityListening = false, zzaAuthenticated = false; // v1.00
static uint32_t zzaAuthDeadline = 0, zzaClientLastByte = 0; // v1.00
static char zzaNonce[33], zzaAuthReply[65]; // v1.00
static size_t zzaAuthSize = 0; // v1.00

static const char *ZZA_IdentityPassword() { // v1.00
#ifdef ZZA_OTA_PASSWORD // v1.00
    return ZZA_OTA_PASSWORD; // v1.00
#else // v1.00
    return ""; // v1.00
#endif // v1.00
} // v1.00

static void ZZA_PollIdentityNetwork() { // v1.00
    if (WiFi.status() != WL_CONNECTED) { // v1.00
        if (zzaIdentityListening) { ZZA_ConfigAbort(&zzaIdentityClient); zzaIdentityClient.stop(); zzaIdentityServer.end(); } // v1.00
        zzaIdentityListening = zzaAuthenticated = false; // v1.00
        zzaWlanAdmin.reset(); // v1.00
        return; // v1.00
    } // v1.00
    if (!zzaIdentityListening) { zzaIdentityServer.begin(); zzaIdentityListening = true; } // v1.00
    if (!zzaIdentityClient.connected()) {
        ZZA_ConfigAbort(&zzaIdentityClient); // v1.00 // v1.00
        zzaAuthenticated = false; // v1.00
        if (!zzaIdentityServer.hasClient()) return; // v1.00
        zzaIdentityClient = zzaIdentityServer.available(); // v1.00
        zzaWlanAdmin.reset(); // v1.00
        for (size_t i = 0; i < 32; i += 8) // v1.00
            snprintf(zzaNonce + i, 9, "%08lx", static_cast<unsigned long>(esp_random())); // v1.00
        zzaIdentityClient.println(zzaNonce); // v1.00
        zzaAuthDeadline = millis() + 5000; // v1.00
        zzaClientLastByte = millis(); // v1.00
        zzaAuthSize = 0; // v1.00
    } // v1.00
    if ((!zzaAuthenticated && int32_t(millis() - zzaAuthDeadline) >= 0) || // v1.00
        (zzaAuthenticated && uint32_t(millis() - zzaClientLastByte) > 10000)) { // v1.00
        zzaIdentityClient.stop(); // v1.00
        return; // v1.00
    } // v1.00
    // Maximal 128 Bytes je Aufruf: Display, DCC und OTA nicht durch Eingaben verdrängen.
    for (unsigned budget = 128; budget && zzaIdentityClient.available(); --budget) { // v1.00
        const char ch = zzaIdentityClient.read(); // v1.00
        zzaClientLastByte = millis(); // v1.00
        if (zzaAuthenticated) { zzaWlanAdmin.receive(ch, zzaIdentityClient); continue; } // v1.00
        if (ch == '\r') continue; // v1.00
        if (ch == '\n' && zzaAuthSize == 64) { // v1.00
            uint8_t digest[32]; // v1.00
            const char *key = ZZA_IdentityPassword(); // v1.00
            const auto *algorithm = mbedtls_md_info_from_type(MBEDTLS_MD_SHA256); // v1.00
            if (mbedtls_md_hmac(algorithm, reinterpret_cast<const uint8_t *>(key), strlen(key), // v1.00
                reinterpret_cast<const uint8_t *>(zzaNonce), 32, digest) == 0) { // v1.00
                const char hex[] = "0123456789abcdef"; // v1.00
                uint8_t diff = 0; // v1.00
                for (size_t i = 0; i < sizeof(digest); ++i) { // v1.00
                    diff |= zzaAuthReply[i*2] ^ hex[digest[i] >> 4]; // v1.00
                    diff |= zzaAuthReply[i*2+1] ^ hex[digest[i] & 15]; // v1.00
                } // v1.00
                if (!diff) { zzaAuthenticated = true; zzaIdentityClient.println("OK"); continue; } // v1.00
            } // v1.00
        } // v1.00
        else if (ch != '\n' && zzaAuthSize < 64) { zzaAuthReply[zzaAuthSize++] = ch; continue; } // v1.00
        zzaIdentityClient.stop(); // v1.00
        return; // v1.00
    } // v1.00
} // v1.00
