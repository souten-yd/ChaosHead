#pragma once
#include <M5Unified.h>
#include <SD.h>
#include <SPI.h>
#include <esp_heap_caps.h>
#include "Perf.h"
#include "../runtime/AssetCache.h"
#include "../runtime/generated/Images.h"
#include "../runtime/generated/Stages.h"
namespace device {
// All card operations run on the main task between complete LCD transactions.
// M5GFX 0.3.1 CoreS3 cs_control() releases shared GPIO35 (LCD D/C / SD MISO).
struct CardLease {CardLease(){M5.Display.waitDMA();M5.Display.endWrite();}};
inline void*psramAllocate(size_t n){return heap_caps_malloc(n,MALLOC_CAP_SPIRAM|MALLOC_CAP_8BIT);}
// 読めた量の通知先。戦闘の前の読み込み（RuntimeApp.cpp の startBattle）の間だけ差す。ほかの時は空で、何もしない（戦闘中の流れは変わらない）。
// 知らせるのは「1 個読み終わった後」だけ。読む順番・中身・確かめ方は変えない。
struct LoadWatch{void(*fn)(size_t)=nullptr;void bytes(size_t n)const{if(fn)fn(n);}};
inline LoadWatch loadWatch;
class Storage:public chaos::AssetSource {
 chaos::AssetRecord*records_=nullptr;size_t count_=0;
public:
 bool mounted=false,manifestReady=false;char status[64]="NO SD";uint32_t maxReadMicros=0;
 chaos::AssetCache images;
 Storage():images(*this,4*1024*1024,psramAllocate,free){}
 bool read(const chaos::AssetRecord&r,void*out,size_t n)override{
  if(!mounted||!chaos::safePath(r.path)||n!=r.bytes)return false;CardLease lease;uint32_t start=micros();File f=SD.open(r.path,FILE_READ);bool ok=f&&f.size()==n&&f.read((uint8_t*)out,n)==n;f.close();uint32_t elapsed=micros()-start;if(elapsed>maxReadMicros)maxReadMicros=elapsed;perf().add(PsSd,elapsed);if(ok)loadWatch.bytes(n);return ok;
 }
 bool begin(){
  // 再呼び出し可（sdinit コマンド・SD の差し替え後）。前の台帳と cache を捨ててから読み直す
  CardLease lease;if(mounted){SD.end();mounted=false;}manifestReady=false;images.clear();images.records(nullptr,0);if(records_){free(records_);records_=nullptr;}count_=0;
  SPI.begin(36,35,37,4);mounted=SD.begin(4,SPI,20000000);if(!mounted){strcpy(status,"NO SD / BASIC ART");return false;}
  File f=SD.open("/ChaosHead/manifest.bin",FILE_READ);chaos::ManifestHeader h{};
  if(!f||f.read((uint8_t*)&h,sizeof h)!=sizeof h||memcmp(h.magic,"CHMF",4)||h.version!=1||!h.count||h.count>2048||h.recordBytes!=h.count*sizeof(chaos::AssetRecord)||f.size()!=sizeof h+h.recordBytes){f.close();strcpy(status,"INVALID MANIFEST");return false;}
  records_=(chaos::AssetRecord*)psramAllocate(h.recordBytes);if(!records_){f.close();strcpy(status,"MANIFEST MEMORY FAIL");return false;}
  if(f.read((uint8_t*)records_,h.recordBytes)!=h.recordBytes||!chaos::validManifest(h,records_,h.recordBytes,chaos::kCatalogCrc)){f.close();free(records_);records_=nullptr;strcpy(status,"MANIFEST / VERSION FAIL");return false;}f.close();count_=h.count;images.records(records_,count_);manifestReady=true;strcpy(status,"SD ASSETS READY");return true;
 }
 const chaos::AssetRecord*records()const{return records_;}size_t count()const{return count_;}
 chaos::StageConfig stage(uint16_t id){
  auto fallback=chaos::kStages[chaos::clampi(id,1,100)-1];if(!manifestReady)return fallback;
  const auto*asset=images.load(chaos::AssetKind::Stage,id);if(!asset||asset->bytes!=sizeof(chaos::StageConfig)){strcpy(status,"STAGE FALLBACK");return fallback;}
  chaos::StageConfig candidate;memcpy(&candidate,asset->data,sizeof candidate);if(!chaos::validStage(candidate)||candidate.id!=id){strcpy(status,"INVALID STAGE / FALLBACK");return fallback;}return candidate;
 }
 void prepareUnit(uint16_t key,uint8_t attack,uint8_t level){if(!manifestReady)return;int n=chaos::unitIndex(key);if(n<0)return;
  if(!images.load(chaos::AssetKind::Rig,key))images.load(chaos::AssetKind::Body,key);
  uint16_t weapon=(chaos::kUnits[n].faction*7+attack)*4+level;images.load(chaos::AssetKind::Weapon,weapon);
 }
 void prepareFortress(uint8_t type,uint8_t level,uint8_t side){
  static constexpr uint8_t minLevel[]={0,1,0,2,3,3,2,2,4,4};if(!manifestReady||type>=10||level>4||side>1)return;
  for(uint8_t p=0;p<10;p++)if(level>=minLevel[p])images.load(chaos::AssetKind::Fortress,type*20+side*10+p);
 }
 void prepare(const chaos::SaveData&s,const chaos::StageConfig&c){
  if(!manifestReady)return;for(size_t i=0;i<chaos::kDeckSize;i++){int n=chaos::unitIndex(s.deck[i]);if(n>=0)prepareUnit(s.deck[i],s.weapon[i]==255?chaos::kUnits[n].attack:s.weapon[i],s.weaponLevel[i]);}
  for(size_t i=0;i<c.enemyCount;i++){int n=chaos::unitIndex(c.enemyKeys[i]);if(n>=0)prepareUnit(c.enemyKeys[i],chaos::kUnits[n].attack,0);}
  if(c.bossPercent)prepareUnit(c.bossKey,uint8_t(chaos::Attack::Finisher),0);
  prepareFortress(s.fortress,s.baseLevel,0);prepareFortress(c.fortress,c.fortressLevel,1);images.load(chaos::AssetKind::Background,c.background);
 }
};
}
