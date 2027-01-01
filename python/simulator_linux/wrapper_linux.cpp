// MobaLedLibWrapper fuer Linux (ohne Fenster)
// Datei-Version: 1.04 (2027-01-01) - wrapper_linux.cpp
// 1.04: Zaehler in Update_LED2Var so breit wie die Grenze (CodeQL 2). Zeilen mit // v1.04
// 1.03: Issue 535: Die Kopie der Konfiguration aus CreateEx wird freigegeben; Update_LED2Var liest nicht mehr hinter dem
//       LED-Feld, solche Einträge werden übergangen. Entfallen: lokale Variable myConfig in CreateEx. Zeilen mit // v1.03
// 1.02: Issue 442: Zaehler in Update_LED2Var mit 16 Bit (Pull Request 481, Jueff)
// Abgeleitet von Wrapper.cpp (Copyright (C) 2022 Juergen Winkler, LGPL 2.1 oder neuer).
// Die Simulation ist unveraendert; das Win32-Fenster entfaellt, die LED-Farben holt der
// Aufrufer ueber GetLedColor/GetLedColors und zeichnet sie selbst.
#include <MobaLedLib.h>
#include <mutex>
#include <cstring>
#include <cstdlib>

// v1.01: Extensions fuer den Simulator, erzeugt von sim_extensions.cpp (M38_Extensions / sim_ext_gen.py)
void SimExtensionsSetup(MobaLedLib_C& m);  // v1.01
void SimExtensionsLoop(MobaLedLib_C& m);  // v1.01

#define EXPORT extern "C" __attribute__((visibility("default")))
#define NUM_LEDS 256
#define T_EQUAL_THEN     0
#define T_NOT_EQUAL_THEN 1
#define T_LESS_THEN      2
#define T_GREATER_THAN   3
#define T_BIN_MASK       4
#define T_NOT_BIN_MASK   5

typedef struct __attribute__((__packed__)) {
    uint8_t Var_Nr;
    uint8_t LED_Nr;
    uint8_t Offset_and_Typ;
    uint8_t Val;
} LED2Var_Tab_T;

static CRGB* pLeds = new CRGB[NUM_LEDS];
static unsigned char* myConfig = NULL;   // Kopie der Konfiguration aus CreateEx, gehört zu pMobaLedLib   // v1.03
static unsigned char* l2vConfig = NULL;
static int l2vConfigLength = 0;
static uint8_t MyConfigRam[2048];
static std::recursive_mutex lock_;
static bool windowOpen = false;

MobaLedLib_Prepare();

MobaLedLib_Configuration()
{
    RGB_Heartbeat(0)
    RGB_Heartbeat(1)
    ConstRGB(8, SI_1, 0, 0, 0, 127, 127, 127)
    EndCfg
};

static void Update_LED2Var()
{
    if (l2vConfig == NULL) return;
    // for (uint16_t i = 0; i < l2vConfigLength / sizeof(LED2Var_Tab_T); i++)  // v1.04 (entfallen)
    for (size_t i = 0; i < l2vConfigLength / sizeof(LED2Var_Tab_T); i++)       // v1.04
    {
        const LED2Var_Tab_T* p = (LED2Var_Tab_T*)(l2vConfig + i * sizeof(LED2Var_Tab_T));
        uint8_t Var_Nr = p->Var_Nr;
        uint8_t LED_Nr = p->LED_Nr;
        uint8_t Offset_and_Typ = p->Offset_and_Typ;
        uint8_t Val = p->Val;
        uint8_t Offset = Offset_and_Typ >> 3;
        int8_t  Typ = Offset_and_Typ & 0x07;
        size_t Index = LED_Nr * sizeof(CRGB) + Offset;                      // v1.03
        if (Index >= NUM_LEDS * sizeof(CRGB)) continue;   // hinter dem Feld // v1.03
        uint8_t LED_Val = ((const uint8_t*)pLeds)[Index];                    // v1.03
        uint8_t Res;
        switch (Typ)
        {
        case T_GREATER_THAN:   Res = (LED_Val > Val); break;
        case T_LESS_THEN:      Res = (LED_Val < Val); break;
        default:
        case T_EQUAL_THEN:     Res = (LED_Val == Val); break;
        case T_NOT_EQUAL_THEN: Res = (LED_Val != Val); break;
        case T_BIN_MASK:       Res = (LED_Val & Val); break;
        case T_NOT_BIN_MASK:   Res = !(LED_Val & Val); break;
        }
        if (pMobaLedLib != NULL) pMobaLedLib->Set_Input(Var_Nr, Res);
    }
}

EXPORT int GetWrapperVersion() { return 10100; }   // gleiche Schnittstelle wie die Windows-DLL (1.01.00)

EXPORT const unsigned char* CreateSampleConfig()
{
    std::lock_guard<std::recursive_mutex> g(lock_);
    memset(pLeds, 0, NUM_LEDS * sizeof(CRGB));
    if (pMobaLedLib != NULL) delete pMobaLedLib;
    free(myConfig);                                                                        // v1.03
    myConfig = NULL;                                                                       // v1.03
    pMobaLedLib = new MobaLedLib_C(pLeds, NUM_LEDS, Config, MyConfigRam, sizeof(MyConfigRam), NULL, NULL);
    if (pMobaLedLib != NULL) SimExtensionsSetup(*pMobaLedLib);  // v1.01
    return &pLeds[0].r;
}

EXPORT const unsigned char* CreateEx(unsigned char* config, int configLenght, unsigned char* led2var, int led2varLength)
{
    std::lock_guard<std::recursive_mutex> g(lock_);
    memset(pLeds, 0, NUM_LEDS * sizeof(CRGB));
    unsigned char* newConfig = (unsigned char*)malloc(configLenght);                       // v1.03
    memcpy(newConfig, config, configLenght);                                               // v1.03
    free(l2vConfig);
    l2vConfig = (unsigned char*)malloc(led2varLength > 0 ? led2varLength : 1);
    if (led2var != NULL && led2varLength > 0) memcpy(l2vConfig, led2var, led2varLength);
    l2vConfigLength = led2varLength;
    if (pMobaLedLib != NULL) delete pMobaLedLib;
    free(myConfig);                  // erst nach dem delete: die alte Bibliothek zeigt darauf  // v1.03
    myConfig = newConfig;                                                                  // v1.03
    pMobaLedLib = new MobaLedLib_C(pLeds, NUM_LEDS, myConfig, MyConfigRam, sizeof(MyConfigRam), NULL, NULL);
    if (pMobaLedLib != NULL) SimExtensionsSetup(*pMobaLedLib);  // v1.01
    return &pLeds[0].r;
}

EXPORT const unsigned char* Create(unsigned char* config, int configLenght) { return CreateEx(config, configLenght, NULL, 0); }

EXPORT void Update()
{
    std::lock_guard<std::recursive_mutex> g(lock_);
    if (pMobaLedLib != NULL) pMobaLedLib->Update();
    if (pMobaLedLib != NULL) SimExtensionsLoop(*pMobaLedLib);  // v1.01
    Update_LED2Var();
}

EXPORT int GetLedColor(unsigned char ledNr)
{
    if (pMobaLedLib == NULL) return 0;
    return pLeds[ledNr].r + (pLeds[ledNr].g << 8) + (pLeds[ledNr].b << 16);
}

// neu: Farben von count LEDs ab first als RGB-Tripel in buf (3*count Bytes); liefert die Anzahl
EXPORT int GetLedColors(unsigned char first, int count, unsigned char* buf)
{
    std::lock_guard<std::recursive_mutex> g(lock_);
    if (pMobaLedLib == NULL || buf == NULL) return 0;
    int n = 0;
    for (int i = 0; i < count && first + i < NUM_LEDS; i++, n++)
    {
        buf[3 * i] = pLeds[first + i].r; buf[3 * i + 1] = pLeds[first + i].g; buf[3 * i + 2] = pLeds[first + i].b;
    }
    return n;
}

EXPORT void SetInput(unsigned char channel, unsigned char On)
{
    std::lock_guard<std::recursive_mutex> g(lock_);
    if (pMobaLedLib != NULL) pMobaLedLib->Set_Input(channel, On);
}

EXPORT unsigned char GetInput(unsigned char channel)
{
    std::lock_guard<std::recursive_mutex> g(lock_);
    if (pMobaLedLib == NULL) return 0;
    return pMobaLedLib->Get_Input(channel);
}

// Fensterfunktionen: es gibt kein Fenster; der Zustand wird nur gemerkt (die Anzeige macht der Aufrufer)
// v1.02: Logdatei von webMLL fuer die Serial-Ausgabe der Extensions (nur Simulator-Bibliothek)
EXPORT void SetSimLogFile(const char* path) { SimLogFile = path ? path : ""; }
EXPORT void ShowLEDWindow(unsigned char, unsigned char, unsigned char, unsigned char, int, int, bool) { windowOpen = true; }
EXPORT void CloseLEDWindow() { windowOpen = false; }
EXPORT bool IsLEDWindowVisible() { return windowOpen; }
EXPORT int GetLEDWindowRect(void* rect) { return 0; }   // kein Fenster -> keine Position (int: Aufrufer liest long)
