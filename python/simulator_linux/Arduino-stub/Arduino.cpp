#include "Arduino.h"

#include <stdio.h>
#include <stdarg.h>
#include <ctype.h>
// v6.28: Windows.h entfernt (kollidiert mit dem Typ boolean des Stubs); millis() überall über std::chrono
#include <ostream>
#include <chrono>  // v6.28
#include <ctime>  // v6.28
#include <sstream>
#include <string>

using std::chrono::system_clock;

using namespace std;


long millis() 
{
    auto ret = (long)std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now().time_since_epoch()).count();  // v6.28

    /*TCHAR s[256];
    swprintf(s, 256, L"millis = %d\n", ret);
    OutputDebugString((LPCWSTR)s);
    */
    return ret;
}

uint8_t digitalRead(uint8_t pin) { return 0; }
void digitalWrite(uint8_t pin, uint8_t value) {}
void pinMode(uint8_t pin, uint8_t mode) {}

// v6.28: Serial und random() für den Simulator
#include <cstdlib>  // v6.28
#include <cstring>  // v6.28
#include <cstdio>  // v6.28

SimSerial Serial;  // v6.28

std::string SimSerialPrefix;  // v6.28: Name der laufenden Extension, vor setup()/loop() gesetzt (leer = webMLL-Kern)
std::string SimLogFile;  // v6.28: von SetSimLogFile gesetzt (Windows: 8.3-Kurzpfad, wegen fopen mit ANSI-Pfad)

// v6.28: eine Zeile in das Logfile von webMLL (SetSimLogFile, sonst Umgebungsvariable MLL_SIM_LOG) und auf die Konsole
// v6.28: Zeilenprefix Name der Extension bzw. Simulator fuer den Kern
// v6.28: Format wie webMLL: Datei "Zeitstempel INFO Name: Text", Konsole "INFO Name: Text"
static void SimSerialLine(const std::string& s)  // v6.28
{
  std::string who = SimSerialPrefix.empty() ? std::string("Simulator") : SimSerialPrefix;  // v6.28
  // v6.28: Zeitstempel wie das Logging von webMLL (Datum, Uhrzeit, Millisekunden)
  auto now = std::chrono::system_clock::now();  // v6.28
  std::time_t tt = std::chrono::system_clock::to_time_t(now);  // v6.28
  int ms = (int)(std::chrono::duration_cast<std::chrono::milliseconds>(now.time_since_epoch()).count() % 1000);  // v6.28
  char ts[32] = "";  // v6.28
  std::strftime(ts, sizeof(ts), "%Y-%m-%d %H:%M:%S", std::localtime(&tt));  // v6.28
  char msBuf[8];  // v6.28
  snprintf(msBuf, sizeof(msBuf), ",%03d", ms);  // v6.28
  std::string fileLine = std::string(ts) + msBuf + " INFO " + who + ": " + s + "\n";  // v6.28
  std::string conLine = "INFO " + who + ": " + s + "\n";  // v6.28
  fputs(conLine.c_str(), stdout);  // v6.28: Konsole
  fflush(stdout);  // v6.28
  const char* path = SimLogFile.empty() ? getenv("MLL_SIM_LOG") : SimLogFile.c_str();  // v6.28
  if (path == NULL || *path == 0) return;  // v6.28
  FILE* f = fopen(path, "a");  // v6.28
  if (f == NULL) return;  // v6.28
  fputs(fileLine.c_str(), f);  // v6.28: Logdatei
  fclose(f);  // v6.28
}

void SimSerial::Put(const std::string& s)  // v6.28
{
  for (size_t i = 0; i < s.size(); i++)  // v6.28
  {
    if (s[i] == '\n') { SimSerialLine(pending); pending.clear(); }  // v6.28
    else if (s[i] != '\r') pending += s[i];  // v6.28
  }
}

void SimSerial::flush()  // v6.28
{
  if (!pending.empty()) { SimSerialLine(pending); pending.clear(); }  // v6.28
}

size_t SimSerial::println() { Put("\n"); return 1; }  // v6.28
size_t SimSerial::write(uint8_t c) { Put(std::string(1, (char)c)); return 1; }  // v6.28
size_t SimSerial::write(const char* s) { Put(s); return strlen(s); }  // v6.28

SimSerial& SimSerial::operator<<(std::ostream& (*manip)(std::ostream&))  // v6.28
{
  std::ostringstream o;  // v6.28
  o << manip;  // v6.28: endl ergibt "\n", flush ergibt nichts
  Put(o.str());  // v6.28
  return *this;  // v6.28
}

long random(long max)  // v6.28: 0 bis max-1 wie Arduino
{
  if (max <= 0) return 0;  // v6.28
  return (long)(rand() % max);  // v6.28
}

long random(long min, long max)  // v6.28: min bis max-1 wie Arduino
{
  if (min >= max) return min;  // v6.28
  return min + (long)(rand() % (max - min));  // v6.28
}
