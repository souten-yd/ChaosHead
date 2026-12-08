#pragma once
#include "Storage.h"
#include "../runtime/IllustratedArt.h"
#include "../runtime/StoryFortressArt.h"

namespace device {
class FactionArtUI {
 // An enemy and its stage-specific variant can coexist in the cache.
 static constexpr size_t kSlots=2*(8+1)+chaos::kDeckSize;
 static constexpr size_t kBudget=3*1024*1024;
 struct Slot { const chaos::FactionArt* art; uint16_t* pixels; };
 Slot slots_[kSlots]{};
 size_t loaded_=0,bytesLoaded_=0;
 uint16_t stage_=0;
 const chaos::StoryFortressArt* fortress_=nullptr;
 uint16_t* fortressPixels_=nullptr;
 float fortressHp_=0;
 uint32_t fortressHitAt_=0;
 bool fortressHit_=false;

 void loadFortress(uint16_t stage){
  for(const auto& art:chaos::kStoryFortressArt){
   if(art.stage!=stage)continue;
   const size_t bytes=size_t(art.width)*art.height*art.frames*2;
   if(bytes>kBudget-bytesLoaded_)return;
   auto* pixels=static_cast<uint16_t*>(psramAllocate(bytes));
   if(!pixels)return;
   if(fileRead(art.path,pixels,bytes)&&chaos::crc32(pixels,bytes)==art.crc){
    fortress_=&art;
    fortressPixels_=pixels;
    bytesLoaded_+=bytes;
   }else free(pixels);
   return;
  }
 }

 void load(uint16_t key,uint16_t stage=0,bool regular=false){
  using namespace chaos;
  if(loaded_==kSlots)return;
  for(size_t i=0;i<loaded_;i++)if(slots_[i].art->key==key&&slots_[i].art->stage==stage&&slots_[i].art->regular==regular)return;
  const FactionArt* art=nullptr;
  for(const auto&entry:kIllustratedArt)if(entry.key==key&&entry.stage==stage&&entry.regular==regular){art=&entry;break;}
  if(!art)return;
  const size_t bytes=size_t(art->frames)*kFactionPoseWidth*kFactionPoseHeight*2;
  if(bytes>kBudget-bytesLoaded_)return;
  auto* pixels=static_cast<uint16_t*>(psramAllocate(bytes));
  if(!pixels)return;
  const bool ok=fileRead(art->path,pixels,bytes);
  if(ok&&crc32(pixels,bytes)==art->crc){
   slots_[loaded_++]={art,pixels};
   bytesLoaded_+=bytes;
  }else free(pixels);
 }

public:
 void release(){
  for(size_t i=0;i<loaded_;i++)free(slots_[i].pixels);
  free(fortressPixels_);
  fortressPixels_=nullptr;
  fortress_=nullptr;
  fortressHit_=false;
  loaded_=bytesLoaded_=0;
 }

 void preload(const chaos::StageConfig& stage,const chaos::SaveData& save,bool mounted){
  release();
  if(!mounted)return;
  stage_=stage.id;
  fortressHp_=stage.baseHp;
  loadFortress(stage.id);
  load(stage.bossKey,stage.id);
  load(stage.bossKey);
  for(size_t i=0;i<stage.enemyCount&&i<8;i++){
   load(stage.enemyKeys[i],stage.id,true);
   load(stage.enemyKeys[i]);
  }
  for(size_t i=0;i<chaos::kDeckSize;i++)load(save.deck[i]);
 }

 bool drawFortress(M5Canvas& canvas,int x,float hp,uint32_t now,int baseline=154){
  if(!fortress_)return false;
  if(hp<fortressHp_){
   fortressHitAt_=now;
   fortressHit_=true;
  }
  fortressHp_=hp;
  const uint32_t age=now-fortressHitAt_;
  if(age>=240)fortressHit_=false;
  const int recoil=fortressHit_&&age<100?3-int(age/34):0;
  const bool flash=fortressHit_&&age<160&&(age/40)%2==0;
  const unsigned frame=flash?1:hp<=0?2:0;
  const int left=x+70-fortress_->width/2+recoil;
  const int sink=hp<=0?(age<240?int(age/30):8):0;
  if(left<320&&left+fortress_->width>0){
   const size_t stride=size_t(fortress_->width)*fortress_->height;
   canvas.pushImage(left,baseline-fortress_->height+sink,fortress_->width,fortress_->height,
    fortressPixels_+frame*stride,uint16_t(0xf81f));
  }
  return true;
 }

 bool draw(M5Canvas& canvas,const chaos::Fighter& unit,int camera,bool& customAttack,int& attackX,int& attackY,const chaos::FactionArt*& equipmentArt)const{
  using namespace chaos;
  if(!loaded_||!unit.used||unit.catalogIndex>=kCatalogCount)return false;
  const auto key=kUnits[unit.catalogIndex].key;

  const Slot* slot=nullptr;
  for(size_t i=0;i<loaded_;i++){
   const auto& candidate=slots_[i];
   if(candidate.art->key!=key)continue;
   if(candidate.art->stage==stage_&&candidate.art->regular!=unit.boss){slot=&candidate;break;}
   if(candidate.art->stage==0)slot=&candidate;
  }
  if(!slot)return false;
  const auto& art=*slot->art;
  const bool alternate=(art.alternateMask&(1u<<unit.attack))!=0;
  if(!unit.side&&!art.hasEquipment()&&((unit.attack!=kUnits[unit.catalogIndex].attack&&!alternate)||unit.armor||unit.frame||unit.weaponLevel))return false;
  const int x=int(unit.x)-camera;
  if(x<-kFactionPoseWidth||x>320+kFactionPoseWidth)return true;
  const bool alternatePose=alternate&&unit.animation.state==AnimState::Attack;
  const bool finisher=alternatePose&&kUnits[unit.catalogIndex].organic;
  customAttack=finisher;
  unsigned frame=unit.animation.pose();
  if(alternatePose){
   unsigned clip=kPoseCount;
   for(unsigned attack=0;attack<unit.attack;attack++)if(art.alternateMask&(1u<<attack))clip+=kClips[2].count;
   frame=clip+unit.animation.localFrame();
  }
  if(frame>=art.frames)return false;
  constexpr int baseline=154;
  if(!unit.side&&art.hasEquipment())equipmentArt=&art;
  if(unit.attack==uint8_t(Attack::Beam)&&(art.beamX||art.beamY)){
   attackX=x+(unit.side?-art.beamX:art.beamX);
   attackY=baseline+art.beamY;
  }
  canvas.pushImage(x-kFactionPoseWidth/2,baseline-kFactionPoseHeight+4,
   kFactionPoseWidth,kFactionPoseHeight,
   slot->pixels+size_t(frame)*kFactionPoseWidth*kFactionPoseHeight,uint16_t(0xf81f));
  if(finisher&&unit.animation.localFrame()>=4&&unit.animation.localFrame()<=6){
   const int step=unit.animation.localFrame()-3;
   const int center=x+(int(unit.targetX)-camera-x)*step/3;
   canvas.drawEllipse(center,baseline-7,4+step*3,2+step,0xfe31);
  }
  if(unit.animation.state!=AnimState::Death&&unit.maxHp>0&&(unit.boss||unit.hp<unit.maxHp)){
   const int halfWidth=unit.boss?20:8;
   canvas.fillRect(x-halfWidth,baseline-50,halfWidth*2,3,0x2104);
   canvas.fillRect(x-halfWidth,baseline-50,int(halfWidth*2*unit.hp/unit.maxHp),2,0xfda8);
  }
  return true;
 }
};
}
