// Datei-Version: 1.00 (2026-12-18) - ZZA_Runtime.h
// Author: moosbewohner. Licence: LGPL-2.1-or-later.
// v1.00: Zwei LittleFS-Speicherplätze, SHA256, NVS-Umschaltung, begrenzte Pakete.
#pragma once // v1.00
#include "ZZA_Core.h" // v1.00
#include <LittleFS.h> // v1.00
#include <Preferences.h> // v1.00
#include <mbedtls/sha256.h> // v1.00

static constexpr uint32_t ZZA_MAX_PACKAGE = 192 * 1024, ZZA_MAX_TEXT = 96 * 1024; // v1.00
struct __attribute__((packed)) ZZA_PackageHeader { // v1.00
    char magic[4]; uint16_t version, count, first, textFirst; // v1.00
    uint32_t jsonSize, textSize; uint8_t signature[32]; // v1.00
}; // v1.00
static_assert(sizeof(ZZA_PackageHeader) == 52, "ZZA wire header"); // v1.00
static const char *zzaSlots[] = {"/zza-a.bin", "/zza-b.bin"}; // v1.00
static bool zzaFS = false; // v1.00
static int zzaSlot = -1; // v1.00
static String zzaConfigDigest; // v1.00
static const char *ZZA_ConfigDigest() { // v1.00
    if(zzaConfigDigest.length())return zzaConfigDigest.c_str(); // v1.00
    if(sizeof(ZZA_CompiledPackage)<84)return "compiled"; // v1.00
    uint8_t digest[32];mbedtls_sha256_ret(ZZA_CompiledPackage,sizeof(ZZA_CompiledPackage),digest,0); // v1.00
    char hex[65];for(unsigned i=0;i<32;++i)snprintf(hex+i*2,3,"%02x",digest[i]); // v1.00
    zzaConfigDigest=hex;return zzaConfigDigest.c_str(); // v1.00
} // v1.00
static Rail_Cfg_T zzaRuntimeRails[32]; // v1.00
static char *zzaRuntimeMessages = nullptr; // v1.00
static File zzaReceiving; // v1.00
static Stream *zzaUploadOwner = nullptr; // v1.00
static uint32_t zzaExpectedSize = 0, zzaReceivedSize = 0, zzaUploadLast = 0; // v1.00
static String zzaExpectedDigest; // v1.00
static bool zzaRestartPending = false; // v1.00
static uint32_t zzaRestartAt = 0; // v1.00

static int ZZA_Hex(char c) { // v1.00
    return c >= '0' && c <= '9' ? c-'0' : c >= 'a' && c <= 'f' ? c-'a'+10 : -1; // v1.00
} // v1.00
static String ZZA_Hash(File &file, uint32_t size) { // v1.00
    mbedtls_sha256_context ctx; mbedtls_sha256_init(&ctx); // v1.00
    mbedtls_sha256_starts_ret(&ctx, 0); file.seek(0); // v1.00
    uint8_t block[256], digest[32]; uint32_t left = size; // v1.00
    while (left) { // v1.00
        size_t got = file.read(block, min(uint32_t(sizeof(block)), left)); // v1.00
        if (!got) { mbedtls_sha256_free(&ctx); return ""; } // v1.00
        mbedtls_sha256_update_ret(&ctx, block, got); left -= got; // v1.00
    } // v1.00
    mbedtls_sha256_finish_ret(&ctx, digest); mbedtls_sha256_free(&ctx); // v1.00
    char out[65]; for (unsigned i=0; i<32; ++i) snprintf(out+i*2, 3, "%02x", digest[i]); // v1.00
    return String(out); // v1.00
} // v1.00
static bool ZZA_Validate(File &file, ZZA_PackageHeader &h) { // v1.00
    if (!file || file.size() < sizeof(h)+32 || file.size() > ZZA_MAX_PACKAGE) return false; // v1.00
    file.seek(0); if (file.read(reinterpret_cast<uint8_t *>(&h), sizeof(h)) != sizeof(h)) return false; // v1.00
    if (memcmp(h.magic,"ZZC1",4) || h.version!=1 || !h.count || h.count>32 || // v1.00
        !h.first || h.first>2048 || h.textFirst>2048 || h.textFirst<h.first || // v1.00
        !h.textSize || h.textSize>ZZA_MAX_TEXT || // v1.00
        uint64_t(sizeof(h))+uint64_t(h.count)*6+h.jsonSize+h.textSize+32 != file.size()) return false; // v1.00
    for (unsigned i=0; i<32; ++i) // v1.00
        if (h.signature[i] != ((ZZA_Hex(ZZA_RUNTIME_SIGNATURE[i*2])<<4)|ZZA_Hex(ZZA_RUNTIME_SIGNATURE[i*2+1]))) return false; // v1.00
    uint32_t used=0; unsigned groups=0; char tracks[32][4]={}; // v1.00
    for (unsigned i=0; i<h.count; ++i) { // v1.00
        uint8_t rail[6]; if (file.read(rail,6)!=6 || rail[4] || !rail[1] || (rail[5]!='L' && rail[5]!='R')) return false; // v1.00
#if USE_I2C_MUX // v1.00
        if (rail[0]>31) return false; // v1.00
#else // v1.00
        if(rail[0]!=4 && rail[0]!=5 && rail[0]!=13 && rail[0]!=15 && rail[0]!=16 && rail[0]!=17 && rail[0]!=18 && rail[0]!=19 && rail[0]!=23)return false; // v1.00
#endif // v1.00
        if (used & (uint32_t(1)<<rail[0])) return false; // v1.00
        used |= uint32_t(1)<<rail[0]; // v1.00
        bool seen=false;for(unsigned g=0;g<groups;++g)if(!memcmp(tracks[g],rail+1,4))seen=true; // v1.00
        if(!seen)memcpy(tracks[groups++],rail+1,4); // v1.00
    } // v1.00
#if !RAIL_NR_GROUPS // v1.00
    groups=h.count; // v1.00
#endif // v1.00
    if(h.textFirst!=ZZA_FirstTextAddress(h.first,groups))return false; // v1.00
    file.seek(sizeof(h)+h.count*6+h.jsonSize); // v1.00
    unsigned messages=0; // v1.00
    for(uint32_t i=0;i<h.textSize;++i){int ch=file.read();if(ch<0)return false; // v1.00
        if(i==0 && ch!=167)return false; // v1.00
        if(ch==167)++messages; // v1.00
        if(ch==0 && i!=h.textSize-1)return false; // v1.00
    } // v1.00
    if(!messages || messages>2000 || ZZA_LastTextAddress(h.textFirst,messages-1)>2048)return false; // v1.00
    String hash=ZZA_Hash(file,file.size()-32); if(hash.length()!=64)return false; // v1.00
    uint8_t stored[32]; if(file.read(stored,32)!=32)return false; // v1.00
    for(unsigned i=0;i<32;++i)if(stored[i]!=((ZZA_Hex(hash[i*2])<<4)|ZZA_Hex(hash[i*2+1])))return false; // v1.00
    file.seek(file.size()-33); if(file.read()!=0)return false; // v1.00
    return true; // v1.00
} // v1.00
static void ZZA_LoadRuntime() { // v1.00
    zzaFS=LittleFS.begin(false); // Never format an existing filesystem automatically. // v1.00
    if(!zzaFS) { Serial.println("ZZA: LittleFS unavailable; compiled configuration active"); return; } // v1.00
    Preferences prefs; if(!prefs.begin("zza-config",false))return; // v1.00
    if(prefs.getString("build","")!=ZZA_COMPILED_ID) { // v1.00
        prefs.putUChar("active",255);prefs.putString("build",ZZA_COMPILED_ID);prefs.end();return; // v1.00
    } // v1.00
    int slot=prefs.getUChar("active",255); prefs.end(); if(slot>1)return; // v1.00
    File file=LittleFS.open(zzaSlots[slot],"r"); ZZA_PackageHeader h; // v1.00
    if(!ZZA_Validate(file,h)) { Serial.println("ZZA: saved configuration invalid; compiled fallback active"); return; } // v1.00
    char *text=new(std::nothrow) char[h.textSize]; if(!text)return; // v1.00
    file.seek(sizeof(h)); // v1.00
    for(unsigned i=0;i<h.count;++i) { // v1.00
        uint8_t rail[6]; file.read(rail,6); zzaRuntimeRails[i].MUX_Channel=rail[0]; // v1.00
        memcpy(zzaRuntimeRails[i].RailNr,rail+1,4); zzaRuntimeRails[i].RailSide=rail[5]; // v1.00
    } // v1.00
    file.seek(sizeof(h)+h.count*6+h.jsonSize); // v1.00
    if(file.read(reinterpret_cast<uint8_t *>(text),h.textSize)!=h.textSize){delete[] text;return;} // v1.00
    zzaRuntimeMessages=text; Rail_Cfg=zzaRuntimeRails; Text_Messages=text; // v1.00
    zzaOLEDCount=h.count; zzaFirstDCC=h.first; zzaFirstTextDCC=h.textFirst; // v1.00
    zzaSlot=slot; zzaConfigDigest=ZZA_Hash(file,file.size()); // v1.00
} // v1.00
static void ZZA_ConfigAbort(Stream *owner=nullptr) { // v1.00
    if(owner && zzaUploadOwner!=owner)return; // v1.00
    if(zzaReceiving)zzaReceiving.close(); // v1.00
    zzaUploadOwner=nullptr; zzaReceivedSize=zzaExpectedSize=0; // v1.00
} // v1.00
static void ZZA_RuntimePoll() { // v1.00
    if(zzaUploadOwner && uint32_t(millis()-zzaUploadLast)>30000)ZZA_ConfigAbort(); // v1.00
    if(zzaRestartPending && int32_t(millis()-zzaRestartAt)>=0)ESP.restart(); // v1.00
} // v1.00
static bool ZZA_RuntimeCommand(const char *line, Stream &port) { // v1.00
    if(!strncmp(line,"ZZABEGIN ",9)) { // v1.00
        if(zzaRestartPending || (zzaUploadOwner && zzaUploadOwner!=&port)){port.println("~ZZAERR BUSY");return true;} // v1.00
        unsigned long size=0; char digest[65]={}, extra; // v1.00
        if(sscanf(line+9,"%lu %64s %c",&size,digest,&extra)!=2 || strlen(digest)!=64 || // v1.00
            size<sizeof(ZZA_PackageHeader)+32 || size>ZZA_MAX_PACKAGE){port.println("~ZZAERR SIZE");return true;} // v1.00
        for(unsigned i=0;i<64;++i)if(ZZA_Hex(digest[i])<0){port.println("~ZZAERR HASH");return true;} // v1.00
        ZZA_ConfigAbort(); // v1.00
        // First use may create the filesystem, but only on the explicit upload command.
        if(!zzaFS)zzaFS=LittleFS.begin(true); // v1.00
        if(!zzaFS){port.println("~ZZAERR STORAGE");return true;} // v1.00
        int next=zzaSlot==0?1:0; zzaReceiving=LittleFS.open(zzaSlots[next],"w"); // v1.00
        if(!zzaReceiving){port.println("~ZZAERR STORAGE");return true;} // v1.00
        zzaUploadOwner=&port; zzaExpectedSize=size; zzaExpectedDigest=digest; // v1.00
        zzaUploadLast=millis(); port.println("~ZZA READY"); return true; // v1.00
    } // v1.00
    if(!strncmp(line,"ZZADATA ",8)) { // v1.00
        unsigned long offset=0; char hex[193]={},extra; // v1.00
        if(zzaUploadOwner!=&port || sscanf(line+8,"%lu %192s %c",&offset,hex,&extra)!=2 || offset!=zzaReceivedSize){port.println("~ZZAERR ORDER");return true;} // v1.00
        size_t n=strlen(hex); if(!n || n%2 || zzaReceivedSize+n/2>zzaExpectedSize){port.println("~ZZAERR SIZE");return true;} // v1.00
        uint8_t bytes[96]; for(unsigned i=0;i<n/2;++i){int a=ZZA_Hex(hex[i*2]),b=ZZA_Hex(hex[i*2+1]);if(a<0||b<0){port.println("~ZZAERR HEX");return true;}bytes[i]=(a<<4)|b;} // v1.00
        if(zzaReceiving.write(bytes,n/2)!=n/2){ZZA_ConfigAbort();port.println("~ZZAERR STORAGE");return true;} // v1.00
        zzaReceivedSize+=n/2; zzaUploadLast=millis();port.printf("~ZZA ACK %u\n",zzaReceivedSize);return true; // v1.00
    } // v1.00
    if(!strcmp(line,"ZZAABORT")){ZZA_ConfigAbort(&port);port.println("~ZZA ABORTED");return true;} // v1.00
    if(!strcmp(line,"ZZACOMMIT")) { // v1.00
        if(zzaUploadOwner!=&port || zzaReceivedSize!=zzaExpectedSize){port.println("~ZZAERR INCOMPLETE");return true;} // v1.00
        zzaReceiving.flush(); zzaReceiving.close(); int next=zzaSlot==0?1:0; // v1.00
        File file=LittleFS.open(zzaSlots[next],"r");ZZA_PackageHeader h; // v1.00
        bool valid=ZZA_Validate(file,h) && ZZA_Hash(file,file.size())==zzaExpectedDigest; // v1.00
        file.close(); if(!valid){ZZA_ConfigAbort();port.println("~ZZAERR VALIDATION");return true;} // v1.00
        Preferences prefs;if(!prefs.begin("zza-config",false)){ZZA_ConfigAbort();port.println("~ZZAERR STORAGE");return true;} // v1.00
        bool saved=prefs.putString("build",ZZA_COMPILED_ID)>0 && prefs.putUChar("active",next)==1;prefs.end(); // v1.00
        if(!saved){ZZA_ConfigAbort();port.println("~ZZAERR STORAGE");return true;} // v1.00
        port.print("~ZZA SAVED ");port.println(zzaExpectedDigest);ZZA_ConfigAbort(); // v1.00
        zzaRestartPending=true;zzaRestartAt=millis()+500;return true; // v1.00
    } // v1.00
    if(!strncmp(line,"ZZAREAD ",8)) { // v1.00
        unsigned long offset=0;char extra; // v1.00
        if(sscanf(line+8,"%lu %c",&offset,&extra)!=1){port.println("~ZZAERR OFFSET");return true;} // v1.00
        if(zzaSlot<0) { // v1.00
            if(sizeof(ZZA_CompiledPackage)<84 || offset>=sizeof(ZZA_CompiledPackage)){port.println("~ZZAERR NO_CONFIG");return true;} // v1.00
            size_t n=min(size_t(96),sizeof(ZZA_CompiledPackage)-size_t(offset)); // v1.00
            port.printf("~ZZA DATA %u %lu ",unsigned(sizeof(ZZA_CompiledPackage)),offset); // v1.00
            for(unsigned i=0;i<n;++i)port.printf("%02x",ZZA_CompiledPackage[offset+i]);port.println();return true; // v1.00
        } // v1.00
        File file=LittleFS.open(zzaSlots[zzaSlot],"r");if(!file || offset>=file.size()){port.println("~ZZAERR OFFSET");return true;} // v1.00
        file.seek(offset);uint8_t bytes[96];size_t n=file.read(bytes,min(size_t(96),size_t(file.size()-offset))); // v1.00
        port.printf("~ZZA DATA %u %lu ",unsigned(file.size()),offset); // v1.00
        for(unsigned i=0;i<n;++i)port.printf("%02x",bytes[i]);port.println();return true; // v1.00
    } // v1.00
    return false; // v1.00
} // v1.00
