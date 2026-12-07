#pragma once
#include "Storage.h"
#include "../runtime/ArcIndexArt.h"

namespace device {
class ArcIndexUI {
 uint16_t* poses_=nullptr;
public:
 void release(){free(poses_);poses_=nullptr;}

 void preload(const chaos::SaveData& save, bool mounted){
  release();
  if(!mounted)return;
  bool required=false;
  for(size_t i=0;i<chaos::kDeckSize;i++)
   if(save.deck[i]==chaos::kArcIndexKey&&(save.weapon[i]==255||save.weapon[i]==0))required=true;
  if(!required)return;
  auto* pixels=static_cast<uint16_t*>(psramAllocate(chaos::kArcIndexBytes));
  if(!pixels)return;
  bool ok=false;
  {
   CardLease lease;
   File file=SD.open(chaos::kArcIndexPath);
   ok=file&&file.size()==chaos::kArcIndexBytes&&
      file.read(reinterpret_cast<uint8_t*>(pixels),chaos::kArcIndexBytes)==chaos::kArcIndexBytes;
  }
  if(ok&&chaos::crc32(pixels,chaos::kArcIndexBytes)==chaos::kArcIndexCrc){poses_=pixels;loadWatch.bytes(chaos::kArcIndexBytes);}
  else free(pixels);
 }

 bool draw(M5Canvas& canvas,const chaos::Fighter& unit,int camera)const{
  using namespace chaos;
  if(!poses_||!unit.used||unit.attack!=0||unit.side||unit.catalogIndex>=kCatalogCount||
     kUnits[unit.catalogIndex].key!=kArcIndexKey)return false;
  const int x=int(unit.x)-camera;
  constexpr int y=127;
  if(x<-kArcIndexWidth||x>320+kArcIndexWidth)return true;
  const auto frame=unit.animation.pose();
  if(frame>=kArcIndexFrames)return false;
  canvas.pushImage(x-kArcIndexWidth/2,y-kArcIndexHeight/2,kArcIndexWidth,kArcIndexHeight,
   poses_+size_t(frame)*kArcIndexWidth*kArcIndexHeight,uint16_t(0xf81f));
  if(unit.animation.state==AnimState::Attack&&unit.animation.localFrame()>=3&&unit.animation.localFrame()<=4){
   const int target=int(unit.targetX)-camera;
   canvas.drawLine(x+8,y,target,134,0xbbff);
   canvas.drawLine(x+8,y+1,target,135,0xffff);
  }
  if(unit.animation.state!=AnimState::Death&&unit.maxHp>0&&unit.hp<unit.maxHp){
   canvas.fillRect(x-10,y-28,20,2,0x2104);
   canvas.fillRect(x-10,y-28,int(20*unit.hp/unit.maxHp),2,0x6f9f);
  }
  return true;
 }
};
}
