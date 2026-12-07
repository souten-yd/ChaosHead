#pragma once
#include <M5Unified.h>
#include <SD.h>
#include <SPI.h>
#include <esp_heap_caps.h>
#include "Perf.h"
#include "Net.h"
#include "LauncherEnv.h"
#include "../runtime/AssetCache.h"
#include "../runtime/generated/Images.h"
#include "../runtime/generated/Stages.h"
namespace device {
// All card operations run on the main task between complete LCD transactions.
// M5GFX 0.3.1 CoreS3 cs_control() releases shared GPIO35 (LCD D/C / SD MISO).
struct CardLease {CardLease(){M5.Display.waitDMA();M5.Display.endWrite();}};
inline void*psramAllocate(size_t n){return heap_caps_malloc(n,MALLOC_CAP_SPIRAM|MALLOC_CAP_8BIT);}
// 読めた量の通知先。戦闘の前の読み込み（RuntimeApp.cpp の startBattle）の間だけ差す。ほかの時は空で、何もしない（戦闘中の流れは変わらない）。
// 知らせるのは「1 個読み終わった後」だけ。読む順番・中身・確かめ方は変えない。SD でも HTTP でも同じ（両機種共通）。
struct LoadWatch{void(*fn)(size_t)=nullptr;void bytes(size_t n)const{if(fn)fn(n);}};
inline LoadWatch loadWatch;
// 素材の取り寄せ先。SD があれば SD → ネットがあれば HTTP → 無ければ基本の絵（Storage::begin が決め、ランチャーの cdenv に従う）
enum class AssetMode:uint8_t{None,Sd,Http};
inline AssetMode&assetMode(){static AssetMode m=AssetMode::None;return m;}
inline bool httpMode(){return assetMode()==AssetMode::Http;}
// 読めた数と量（読み込み画面の添え書き用。startBattle が頭で 0 に戻す）。進み具合の割合は runtime/LoadProgress.h の Meter が決める
struct LoadProgress{uint32_t files=0,bytes=0;};
inline LoadProgress&loadProgress(){static LoadProgress p;return p;}
inline void loadTick(size_t n){auto&p=loadProgress();p.files++;p.bytes+=uint32_t(n);loadWatch.bytes(n);}
// 素材ファイル 1 つをちょうど n バイト読む（SD でも HTTP でも同じ呼び方。サイズ違い・不在は false）。CRC は呼び側が確かめる
inline bool fileRead(const char*path,void*out,size_t n){
 if(httpMode()){uint32_t start=micros();bool ok=net().assets.readFile(path,out,n);perf().add(PsSd,micros()-start);if(ok)loadTick(n);return ok;}
 bool ok;{CardLease lease;File f=SD.open(path,FILE_READ);ok=f&&f.size()==n&&f.read((uint8_t*)out,n)==n;f.close();}if(ok)loadTick(n);return ok;
}
class Storage:public chaos::AssetSource {
 chaos::AssetRecord*records_=nullptr;size_t count_=0;
public:
 bool mounted=false,manifestReady=false;char status[64]="NO SD";uint32_t maxReadMicros=0;
 chaos::AssetCache images;
 Storage():images(*this,4*1024*1024,psramAllocate,free){}
 bool read(const chaos::AssetRecord&r,void*out,size_t n)override{
  if(!mounted||!chaos::safePath(r.path)||n!=r.bytes)return false;
  if(httpMode()){uint32_t t0=micros();bool ok=net().assets.read(r,out,n);uint32_t el=micros()-t0;if(el>maxReadMicros)maxReadMicros=el;perf().add(PsSd,el);if(ok)loadTick(n);return ok;}
  bool ok;uint32_t elapsed;{CardLease lease;uint32_t start=micros();File f=SD.open(r.path,FILE_READ);ok=f&&f.size()==n&&f.read((uint8_t*)out,n)==n;f.close();elapsed=micros()-start;}if(elapsed>maxReadMicros)maxReadMicros=elapsed;perf().add(PsSd,elapsed);if(ok)loadTick(n);return ok;
 }
 uint32_t generation=0,lastBeginMs=0;
 bool beginSd(){
  CardLease lease;mounted=false;
  SPI.begin(36,35,37,4);mounted=SD.begin(4,SPI,20000000);if(!mounted){strcpy(status,"NO SD / BASIC ART");return false;}
  File f=SD.open("/ChaosHead/manifest.bin",FILE_READ);chaos::ManifestHeader h{};
  if(!f||f.read((uint8_t*)&h,sizeof h)!=sizeof h||memcmp(h.magic,"CHMF",4)||h.version!=1||!h.count||h.count>2048||h.recordBytes!=h.count*sizeof(chaos::AssetRecord)||f.size()!=sizeof h+h.recordBytes){f.close();strcpy(status,"INVALID MANIFEST");return false;}
  records_=(chaos::AssetRecord*)psramAllocate(h.recordBytes);if(!records_){f.close();strcpy(status,"MANIFEST MEMORY FAIL");return false;}
  if(f.read((uint8_t*)records_,h.recordBytes)!=h.recordBytes||!chaos::validManifest(h,records_,h.recordBytes,chaos::kCatalogCrc)){f.close();free(records_);records_=nullptr;strcpy(status,"MANIFEST / VERSION FAIL");return false;}f.close();count_=h.count;images.records(records_,count_);manifestReady=true;strcpy(status,"SD ASSETS READY");assetMode()=AssetMode::Sd;return true;
 }

 // HTTP: Wi-Fi をつなぎ、台帳（manifest.bin）を取る。失敗しても基本の絵で遊べる（status に理由）
 bool beginHttp(uint32_t wifiWaitMs){
  auto&n=net();mounted=false;if(!n.configure()){snprintf(status,sizeof status,"%s",n.status);return false;}
  n.assets.resetOffline();if(!n.ensureWifi(wifiWaitMs)){snprintf(status,sizeof status,"%s",n.status);return false;}
  assetMode()=AssetMode::Http;mounted=true;chaos::ManifestHeader h{};const char*why="";auto*rec=chaos::fetchManifest(n.assets,psramAllocate,free,chaos::kCatalogCrc,h,why);snprintf(status,sizeof status,"%s",why);
  if(!rec){assetMode()=AssetMode::None;mounted=false;return false;}records_=rec;count_=h.count;images.records(records_,count_);manifestReady=true;return true;
 }
 // 再呼び出し可（sdinit・差し替え後・再試行）。前の台帳と cache を捨て、cdenv（ランチャーの申告）に従って SD → HTTP の順に試す。
 bool begin(uint32_t wifiWaitMs=12000){
  if(assetMode()==AssetMode::Sd){CardLease l;SD.end();}manifestReady=false;mounted=false;assetMode()=AssetMode::None;images.clear();images.records(nullptr,0);if(records_){free(records_);records_=nullptr;}count_=0;generation++;lastBeginMs=millis();
  LauncherEnv e=readLauncherEnv();char sdWhy[64]="";
  if(e.sd){if(beginSd())return true;snprintf(sdWhy,sizeof sdWhy,"%s",status);manifestReady=false;mounted=false;assetMode()=AssetMode::None;if(records_){free(records_);records_=nullptr;}count_=0;images.records(nullptr,0);}
  if(e.net){if(beginHttp(wifiWaitMs))return true;return false;}
  strcpy(status,e.sd&&sdWhy[0]?sdWhy:"NO SD / NO NETWORK / BASIC ART");return false;
 }
 // 起動時につながらなかった・サーバーが落ちていたときの再試行（ハンガーへ戻るたびに 10 秒以上あけて 1 回。SD の機種では何もしない）
 void retryIfNeeded(){if(manifestReady||millis()-lastBeginMs<10000)return;LauncherEnv e=readLauncherEnv();if(!e.net||e.sd)return;begin(3000);}
 const chaos::AssetRecord*records()const{return records_;}size_t count()const{return count_;}
 chaos::StageConfig stage(uint16_t id){
  auto fallback=chaos::kStages[chaos::clampi(id,1,100)-1];if(!manifestReady)return fallback;
  const auto*asset=images.load(chaos::AssetKind::Stage,id);if(!asset||asset->bytes!=sizeof(chaos::StageConfig)){strcpy(status,"STAGE FALLBACK");return fallback;}
  chaos::StageConfig candidate;memcpy(&candidate,asset->data,sizeof candidate);if(!chaos::validStage(candidate)||candidate.id!=id){strcpy(status,"INVALID STAGE / FALLBACK");return fallback;}return candidate;
 }
 // 読む対象を数えるだけの空走（dry_）と、実際に読む本番を同じ手順で回す。空走は台帳の大きさだけを足す（読み込み画面の棒の分母）
 bool dry_=false;uint32_t dryBytes_=0;struct Seen{uint16_t kind,id;} seen_[160];size_t seenN_=0;
 bool want(chaos::AssetKind kind,uint16_t id){
  if(!dry_)return images.load(kind,id)!=nullptr;
  const auto*r=images.record(kind,id);if(!r)return false;for(size_t i=0;i<seenN_;i++)if(seen_[i].kind==uint16_t(kind)&&seen_[i].id==id)return true;
  if(seenN_<sizeof seen_/sizeof seen_[0])seen_[seenN_++]={uint16_t(kind),id};if(!images.get(kind,id))dryBytes_+=r->bytes;return true;
 }
 uint32_t plan(const chaos::SaveData&s,const chaos::StageConfig&c){dry_=true;dryBytes_=0;seenN_=0;prepare(s,c);dry_=false;return dryBytes_;}
 void prepareUnit(uint16_t key,uint8_t attack,uint8_t level){if(!manifestReady)return;int n=chaos::unitIndex(key);if(n<0)return;
  if(!want(chaos::AssetKind::Rig,key))want(chaos::AssetKind::Body,key);
  uint16_t weapon=(chaos::kUnits[n].faction*7+attack)*4+level;want(chaos::AssetKind::Weapon,weapon);
 }
 void prepareFortress(uint8_t type,uint8_t level,uint8_t side){
  static constexpr uint8_t minLevel[]={0,1,0,2,3,3,2,2,4,4};if(!manifestReady||type>=10||level>4||side>1)return;
  for(uint8_t p=0;p<10;p++)if(level>=minLevel[p])want(chaos::AssetKind::Fortress,type*20+side*10+p);
 }
 void prepare(const chaos::SaveData&s,const chaos::StageConfig&c){
  if(!manifestReady)return;for(size_t i=0;i<chaos::kDeckSize;i++){int n=chaos::unitIndex(s.deck[i]);if(n>=0)prepareUnit(s.deck[i],s.weapon[i]==255?chaos::kUnits[n].attack:s.weapon[i],s.weaponLevel[i]);}
  for(size_t i=0;i<c.enemyCount;i++){int n=chaos::unitIndex(c.enemyKeys[i]);if(n>=0)prepareUnit(c.enemyKeys[i],chaos::kUnits[n].attack,0);}
  if(c.bossPercent)prepareUnit(c.bossKey,uint8_t(chaos::Attack::Finisher),0);
  prepareFortress(s.fortress,s.baseLevel,0);prepareFortress(c.fortress,c.fortressLevel,1);want(chaos::AssetKind::Background,c.background);
 }
};
}
