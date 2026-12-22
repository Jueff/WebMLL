#include "TftMll.h"

#include <Adafruit_ST77xx.h>

uint32_t TftMll::rgbColor[12] = 
  { 
    0x8EFBFC, 
    0x517CF3,
    0x3516F3, 
    0x7A27F1,
    0xE43AF6,
    0xDE3D7D,
    0xDF3C2B,
    0xE88A3D,
    0xFBFF60,
    0xA9FD58,
    0x73DA49,
    0x8AFA92
  };

TftMll::TftMll(Adafruit_ST77xx* pDisplay, uint16_t posX, uint16_t posY, uint8_t size, uint8_t circleSize, uint8_t steps)
{
  targetIndex = 1;
  step = steps+1;
  this->pDisplay = pDisplay;
  this->posX = posX;
  this->posY = posY;
  this->size = size;
  this->circleSize = circleSize;  
  this->steps = steps;
}

uint16_t TftMll::makeColor565(uint32_t rgbColor)
{
  
  uint8_t r = ((rgbColor>>16)&0xff);
  uint8_t g = ((rgbColor>>8)&0xff);
  uint8_t b = ((rgbColor>>0)&0xff);
  return ((r / 8) << 11) | ((g / 4) << 5) | (b / 8);
}

void TftMll::draw()
{
  step++;
  if (step>=steps)
  {
    step = 0;
    for (int i=0; i<12; i++)
    {
      uint8_t currentTarget = (targetIndex + i)%12;
      colors[i] = rgbColor[currentTarget%12];
    }
    if (targetIndex==0)
    {
      targetIndex = 11;
    }
    else
    {
      targetIndex--;
    }
  }
  
  for (int i=0; i<12; i++)
  {
    uint8_t currentTarget = (targetIndex + i)%12;
    int32_t currentR = (colors[i]>>16)&0xff;
    int32_t currentG = (colors[i]>>8)&0xff;
    int32_t currentB = colors[i]&0xff;

    int32_t targetR = (rgbColor[currentTarget]>>16)&0xff;
    int32_t targetG = (rgbColor[currentTarget]>>8)&0xff;
    int32_t targetB = rgbColor[currentTarget]&0xff;
    
    int32_t diffR = ((targetR-currentR)*1000*step) / (steps*1000);
    int32_t diffG = ((targetG-currentG)*1000*step) / (steps*1000);
    int32_t diffB = ((targetB-currentB)*1000*step) / (steps*1000);
    
    currentR += diffR;
    currentG += diffG;
    currentB += diffB;
   
    uint32_t color = (currentR<<16) + (currentG<<8) + currentB;
    uint8_t percent = size;
      
    int32_t offsetX = ((int32_t)*(pOffsetX+i)*1000*percent) / 100000;
    int32_t offsetY = ((int32_t)*(pOffsetY+i)*1000*percent) / 100000;
    
    pDisplay->fillCircle(posX+offsetX,posY+offsetY,circleSize,makeColor565(color));
  }
}
