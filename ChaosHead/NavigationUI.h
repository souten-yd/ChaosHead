#pragma once
#include "Storage.h"
#include "../runtime/Travel.h"
#include "../runtime/NavArt.h"
#include <Preferences.h>

namespace device {
class NavigationUI {
 Preferences prefs_;
 bool writable_=true;
 uint16_t* sprites_[2]{};

 void ship(M5Canvas& canvas,int index,int x,int y) const {
  const auto& asset=chaos::nav::art[index];
  if(!sprites_[index]){
   canvas.fillTriangle(x-12,y+4,x+12,y,x-12,y-4,0x9cf3);
   return;
  }
  unsigned frame=(journey.age()/130)%8;
  canvas.pushImage(x-int(asset.width)/2,y-int(asset.height)/2,asset.width,asset.height,
                   sprites_[index]+frame*asset.width*asset.height,uint16_t(0xf81f));
 }
public:
 chaos::nav::Save save=chaos::nav::initial();
 chaos::nav::Journey journey;

 void begin(uint16_t legacyStage,uint8_t fortress){
  using namespace chaos::nav;
  save=initial(legacyStage);
  auto planet=planetOf(save.currentStage);
  if(baseAllowed(planet,fortress)){save.bases[planet]=fortress;seal(save);}
  writable_=prefs_.begin("chaostravel",false);
  if(!writable_||!prefs_.isKey("data"))return;
  Save stored{};
  if(prefs_.getBytesLength("data")==sizeof stored&&
     prefs_.getBytes("data",&stored,sizeof stored)==sizeof stored&&valid(stored))save=stored;
  else writable_=false;
 }

 bool persist(){return writable_&&prefs_.putBytes("data",&save,sizeof save)==sizeof save;}

 void release(){
  for(auto& sprite:sprites_){free(sprite);sprite=nullptr;}
 }

 void preload(){
  release();
  for(unsigned i=0;i<2;i++){
   const auto& asset=chaos::nav::art[i];
   if(!asset.path||asset.bytes!=asset.width*asset.height*16||asset.bytes>40960)continue;
   auto* pixels=static_cast<uint16_t*>(psramAllocate(asset.bytes));
   if(!pixels)continue;
   bool valid=false;
   {
    CardLease lease;
    File file=SD.open(asset.path);
    valid=file&&file.size()==asset.bytes&&file.read(reinterpret_cast<uint8_t*>(pixels),asset.bytes)==asset.bytes;
   }
   if(valid&&chaos::crc32(pixels,asset.bytes)==asset.crc)sprites_[i]=pixels;
   else free(pixels);
  }
 }

 void draw(M5Canvas& canvas) const {
  using namespace chaos::nav;
  constexpr uint16_t ink=0xbeb9;
  static const char* labels[]={"待機","基地で地上移動","小型艇で上昇","アステリアへ乗船",
   "軌道離脱","アステリアで巡航","恒星間跳躍","目的地へ接近","小型艇で離船",
   "大気圏降下","現地基地に搭乗","到着"};
  const auto phase=journey.phase();
  const int progress=journey.progress();
  const auto& origin=planets[planetOf(journey.from())];
  const auto& target=planets[planetOf(journey.target())];
  const auto& a=stars[origin.star];
  const auto& b=stars[target.star];
  canvas.fillScreen(0x0843);
  canvas.setFont(&fonts::lgfxJapanGothic_12);
  canvas.setTextSize(1);
  canvas.setTextDatum(top_left);
  canvas.setTextColor(ink);
  for(int i=0;i<52;i++){
   int x=(i*73+320-(phase==Phase::Jump?progress/5:0))%320;
   canvas.drawFastHLine(x,(i*41)%168,phase==Phase::Jump?8:1,0x52ca);
  }
  if(phase>=Phase::Depart&&phase<=Phase::Approach){
   canvas.drawLine(a.x,a.y,b.x,b.y,0x52ca);
   for(const auto& star:stars){
    canvas.fillCircle(star.x,star.y,2,ink);
    canvas.drawString(star.name,star.x>260?260:star.x,star.y+5);
   }
   int p=phase==Phase::Depart?0:phase==Phase::Approach?1000:
         phase==Phase::Cruise?(origin.star==target.star?progress:progress/3):333+progress*2/3;
   ship(canvas,0,a.x+(b.x-a.x)*p/1000,a.y+(b.y-a.y)*p/1000);
  }else if(phase==Phase::Dock||phase==Phase::Undock){
   ship(canvas,0,190,79);
   ship(canvas,1,60+110*(phase==Phase::Dock?progress:1000-progress)/1000,105);
  }else if(phase==Phase::Launch||phase==Phase::Descent){
   canvas.fillCircle(160,299,185,0x2250);
   ship(canvas,1,157,140-100*(phase==Phase::Launch?progress:1000-progress)/1000);
  }else{
   canvas.fillRect(0,151,320,32,0x31a8);
   for(int i=0;i<13;i++)canvas.drawFastHLine((i*33+330-progress/10)%330,160,15,0x7bef);
   if(phase==Phase::Board)ship(canvas,1,160,90+40*progress/1000);
  }
  canvas.fillRect(0,183,320,57,0x1082);
  canvas.drawString(labels[static_cast<unsigned>(phase)],8,186);
  char route[96];
  snprintf(route,sizeof route,"%s → %s / %03u",origin.name,target.name,unsigned(journey.target()));
  canvas.drawString(route,8,202);
  canvas.fillRect(8,218,304,2,0x52ca);
  canvas.fillRect(8,218,304*progress/1000,2,ink);
  canvas.drawString("中止",20,225);
  canvas.drawString("到着まで省略",202,225);
  canvas.setFont(nullptr);
 }
};
}
