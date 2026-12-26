#pragma once

#include "Arduino.h"

// v6.78 (2026-12-25, Jürgen Winkler): Speicher sparen: Farben und Abstände liegen im Flash, die Zwischenfarben werden mit 16 statt 32 Bit gerechnet (gleiches Ergebnis)

class Adafruit_ST77xx;

class TftMll
{
  
public:
  TftMll(Adafruit_ST77xx* pDisplay, uint16_t posX, uint16_t posY, uint8_t size, uint8_t circleSize, uint8_t steps);
  void draw();
  static uint16_t makeColor565(uint32_t rgbColor);

protected:
  Adafruit_ST77xx* pDisplay;
  uint16_t posX;
  uint16_t posY;
  uint8_t size;
  uint8_t steps;
  uint8_t circleSize;
  uint32_t colors[12];
  uint8_t targetIndex;
  uint8_t step;
  uint8_t index;
  const int8_t* pOffsetX;   // im Flash  // v6.78
  const int8_t* pOffsetY;   // im Flash  // v6.78

  static const uint32_t rgbColor[12];   // v6.78
};