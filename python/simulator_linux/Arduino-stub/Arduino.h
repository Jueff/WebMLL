// v6.28: Serial (Logfile) und random() ergänzt
#ifndef __ARDUINO_H__
#define __ARDUINO_H__

#include <iostream>

#include <cstdint>
#include <chrono>
#include <time.h>
#include <math.h>
#include <ctime>

#ifdef _WIN32
#define uint8_t unsigned char
#define uint16_t unsigned short
#define uint32_t unsigned long
#else
#include <stdint.h>
#endif

#define OUTPUT 1
typedef bool boolean;  // v6.28: Arduino-Typ (fehlte im Stub, P_ScheduleMLX nutzt ihn)

using namespace std;

#include <stdio.h>
#include <stdarg.h>

long millis();

uint8_t digitalRead(uint8_t pin);
void digitalWrite(uint8_t pin, uint8_t value);
void pinMode(uint8_t pin, uint8_t mode);

// v6.28: Stub für den Simulator ohne Windows. Serial schreibt ins Logfile (Umgebung MLL_SIM_LOG), random() wie in Arduino. Keine Streaming-Bibliothek.
#include <cstddef>
#include <ostream>
#include <sstream>
#include <string>

class SimSerial  // v6.28
{
  public:
    void begin(unsigned long) {}  // v6.28
    void flush();  // v6.28
    size_t write(uint8_t c);  // v6.28
    size_t write(const char* s);  // v6.28
    size_t print(uint8_t v) { return print((unsigned int)v); }  // v6.28: Zahl, nicht Zeichen
    template<typename T> size_t print(const T& v)  // v6.28
    {
      std::ostringstream o;  // v6.28
      o << v;  // v6.28
      Put(o.str());  // v6.28
      return o.str().size();  // v6.28
    }
    size_t println();  // v6.28
    template<typename T> size_t println(const T& v)  // v6.28
    {
      size_t n = print(v);  // v6.28
      return n + println();  // v6.28
    }
    template<typename T> SimSerial& operator<<(const T& v)  // v6.28
    {
      print(v);  // v6.28
      return *this;  // v6.28
    }
    SimSerial& operator<<(uint8_t v) { print((unsigned int)v); return *this; }  // v6.28
    SimSerial& operator<<(std::ostream& (*manip)(std::ostream&));  // v6.28: endl gibt Zeilenende, flush nichts
    void Put(const std::string& s);  // v6.28
  private:
    std::string pending;  // v6.28
};
extern SimSerial Serial;  // v6.28
long random(long max);  // v6.28
long random(long min, long max);  // v6.28
extern std::string SimSerialPrefix;  // v6.28: Name der gerade laufenden Extension (Zeilenprefix in der Logdatei)
extern std::string SimLogFile;  // v6.28: Logdatei von webMLL (SetSimLogFile der Wrapper-Bibliothek)

#define PROGMEM
//uint8_t inline pgm_read_byte_near(const void* add) { return *(uint8_t*)add; }
//uint8_t inline pgm_read_word_near(const void* add) { return *(uint16_t*)add; }
//uint8_t inline pgm_read_dword_near(const void* add) { return *(uint32_t*)add; }

#define pgm_read_byte_near *(uint8_t*)
#define pgm_read_word_near *(uint16_t*)
#define pgm_read_dword_near *(uint32_t*)

#endif