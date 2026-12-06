#pragma once
#include <SD.h>
#include <SPI.h>
#include <esp_heap_caps.h>
class Assets {
 static constexpr int frameBytes=48*48*2, frames=8;
 uint16_t* units[2][40]={};
 uint16_t* bg=nullptr;
 bool mounted=false;
 uint16_t* load(const char* path,size_t bytes){
  File f=SD.open(path,FILE_READ);
  if(!f||f.size()!=bytes)return nullptr;
  auto p=(uint16_t*)heap_caps_malloc(bytes,MALLOC_CAP_SPIRAM|MALLOC_CAP_8BIT);
  if(!p)return nullptr;
  if(f.read((uint8_t*)p,bytes)!=bytes){free(p);return nullptr;}
  return p;
 }
 public:
 bool begin(){SPI.begin(36,35,37,4);mounted=SD.begin(4,SPI,20000000);return mounted;}
 void clear(){for(auto &side:units)for(auto &p:side){free(p);p=nullptr;}free(bg);bg=nullptr;}
 bool prepare(int stage,int unlocked){
  clear();if(!mounted)return false;
  char path[96];bool ok=true;
  snprintf(path,sizeof path,"/ChaosHead/stages/%03d.rgb",stage);
  bg=load(path,640*132*2);ok=bg!=nullptr;
  for(int side=0;side<2;side++){int count=min(40,side?4+stage:4+(unlocked-1)*2);
   for(int t=0;t<count;t++){snprintf(path,sizeof path,"/ChaosHead/units/%s/%02d.rgb",side?"enemy":"ally",t);units[side][t]=load(path,frameBytes*frames);ok=ok&&units[side][t];}}
  if(!ok)clear();return ok;
 }
 bool background(M5Canvas& c,int camera){if(!bg)return false;int offset=(camera/2)%320;for(int y=0;y<132;y++)c.pushImage(0,25+y,320,1,bg+y*640+offset);return true;}
 bool draw(M5Canvas& c,int x,int y,int t,int side,int frame){auto p=units[side][t];if(!p)return false;c.pushImage(x-24,y-48,48,48,p+(frame%frames)*48*48,(uint16_t)0xf81f);return true;}
};
