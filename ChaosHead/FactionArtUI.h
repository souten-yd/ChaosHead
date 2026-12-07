#pragma once
#include "Storage.h"
#include "../runtime/FactionArt.h"

namespace device {
class FactionArtUI {
 uint16_t* poses_=nullptr;

public:
 void release(){free(poses_);poses_=nullptr;}

 void preload(const chaos::StageConfig& stage,bool mounted){
  using namespace chaos;
  release();
  if(!mounted)return;
  bool needed=stage.bossKey==kRidgeMantisKey;
  for(size_t i=0;i<stage.enemyCount&&i<8;i++)needed|=stage.enemyKeys[i]==kRidgeMantisKey;
  if(!needed)return;
  auto* pixels=static_cast<uint16_t*>(psramAllocate(kFactionPoseBytes));
  if(!pixels)return;
  bool ok=false;
  {
   CardLease lease;
   File file=SD.open(kRidgeMantisPath);
   ok=file&&file.size()==kFactionPoseBytes&&
      file.read(reinterpret_cast<uint8_t*>(pixels),kFactionPoseBytes)==kFactionPoseBytes;
  }
  if(ok&&crc32(pixels,kFactionPoseBytes)==kRidgeMantisCrc)poses_=pixels;
  else free(pixels);
 }

 bool draw(M5Canvas& canvas,const chaos::Fighter& unit,int camera)const{
  using namespace chaos;
  if(!poses_||!unit.used||!unit.side||unit.catalogIndex>=kCatalogCount||
     kUnits[unit.catalogIndex].key!=kRidgeMantisKey)return false;
  const int x=int(unit.x)-camera;
  if(x<-kFactionPoseWidth||x>320+kFactionPoseWidth)return true;
  const auto frame=unit.animation.pose();
  if(frame>=kPoseCount)return false;
  constexpr int baseline=154;
  canvas.pushImage(x-kFactionPoseWidth/2,baseline-kFactionPoseHeight+4,
   kFactionPoseWidth,kFactionPoseHeight,
   poses_+size_t(frame)*kFactionPoseWidth*kFactionPoseHeight,uint16_t(0xf81f));
  if(unit.animation.state!=AnimState::Death&&unit.maxHp>0&&(unit.boss||unit.hp<unit.maxHp)){
   const int halfWidth=unit.boss?20:8;
   canvas.fillRect(x-halfWidth,baseline-50,halfWidth*2,3,0x2104);
   canvas.fillRect(x-halfWidth,baseline-50,int(halfWidth*2*unit.hp/unit.maxHp),2,0xfda8);
  }
  return true;
 }
};
}
