#include <cassert>
#include <cstring>
#include <iostream>
#include <vector>
#include <fstream>
#include <filesystem>
#include "../runtime/Combat.h"
#include "../runtime/AssetCache.h"
using namespace chaos;
struct MemorySource:AssetSource {std::vector<uint8_t> bytes;int reads=0;bool fail=false;bool read(const AssetRecord&r,void*p,size_t n)override{reads++;if(fail||n!=bytes.size()||n!=r.bytes)return false;memcpy(p,bytes.data(),n);return true;}};
struct DiskSource:AssetSource {std::string root;bool read(const AssetRecord&r,void*p,size_t n)override{std::ifstream f(root+r.path,std::ios::binary|std::ios::ate);if(!f||size_t(f.tellg())!=n)return false;f.seekg(0);return bool(f.read((char*)p,n));}};
void*neverAllocate(size_t){return nullptr;}
int main(int argc,char**argv){
 assert(kCatalogCount==500);int allies=0,enemies=0;for(size_t i=0;i<500;i++){assert(unitIndex(kUnits[i].key)==int(i));if(kUnits[i].side)enemies++;else allies++;}assert(allies==200&&enemies==300);
 auto save=defaultSave();assert(validDeck(save));for(auto&s:kStages)assert(validStage(s));
 auto legacy=migrateLegacy(97,12345,(const int32_t[4]){24,13,7,19});assert(legacy.unlocked==97&&legacy.credits==12345&&legacy.legacyUpgrades[0]==24&&legacy.baseLevel==3);assert(validDeck(legacy));
 auto corrupt=save;corrupt.deck[1]=corrupt.deck[0];sealSave(corrupt);assert(!validDeck(corrupt));corrupt=save;corrupt.weapon[0]=9;sealSave(corrupt);assert(!validDeck(corrupt));corrupt=save;corrupt.credits++;assert(!validDeck(corrupt));
 Animation a;a.restart(AnimState::Death);a.tick(600);assert(!a.finished());a.tick(100);assert(a.finished()&&a.pose()==30);a.restart(AnimState::Move);a.tick(10000);assert(!a.finished()&&a.pose()>=4&&a.pose()<12);
 MemorySource source;source.bytes={1,2,3,4};AssetRecord rec{};rec.kind=uint16_t(AssetKind::Body);rec.id=0;rec.bytes=4;rec.crc=crc32(source.bytes.data(),4);strcpy(rec.path,"/ChaosHead/test.rgb");
 {AssetCache c(source,4);c.records(&rec,1);assert(c.load(AssetKind::Body,0)&&c.used()==4);int before=source.reads;c.lock(true);assert(c.load(AssetKind::Body,0)&&source.reads==before);assert(!c.load(AssetKind::Body,1)&&c.error==AssetError::Locked&&source.reads==before);c.clear();assert(c.used()==0);}
 {AssetCache c(source,3);c.records(&rec,1);assert(!c.load(AssetKind::Body,0)&&c.error==AssetError::Budget);}
 {AssetCache c(source,4,neverAllocate);c.records(&rec,1);assert(!c.load(AssetKind::Body,0)&&c.error==AssetError::Allocation);}
 {source.fail=true;AssetCache c(source,4);c.records(&rec,1);assert(!c.load(AssetKind::Body,0)&&c.used()==0);source.fail=false;}
 {source.bytes[0]++;AssetCache c(source,4);c.records(&rec,1);assert(!c.load(AssetKind::Body,0)&&c.error==AssetError::Checksum);source.bytes[0]--;}
 ManifestHeader mh{};memcpy(mh.magic,"CHMF",4);mh.version=1;mh.count=1;mh.recordBytes=sizeof rec;mh.catalogCrc=kCatalogCrc;mh.crc=crc32(&rec,sizeof rec);assert(validManifest(mh,&rec,sizeof rec,kCatalogCrc));rec.path[0]='.';assert(!validManifest(mh,&rec,sizeof rec,kCatalogCrc));strcpy(rec.path,"/ChaosHead/test.rgb");
 assert(!validRig(source.bytes.data(),source.bytes.size()));uint8_t bad[64]{};WavInfo wav;assert(!parseWav(bad,sizeof bad,sizeof bad,wav));
 Combat game;assert(game.start(save,kStages[0]));assert(!game.deploy(10));assert(game.deploy(0));int energy=game.energy;assert(!game.deploy(0)&&game.energy==energy);
 // Direction must remain signed when the timestep is uint32_t.
 assert(game.start(save,kStages[0]));assert(game.spawn(kStages[0].enemyKeys[0]));float enemyX=game.units[0].x;game.update(32);assert(game.units[0].x<enemyX);
 assert(game.start(save,kStages[0]));assert(game.spawn(save.deck[0]));float allyX=game.units[0].x;game.update(32);assert(game.units[0].x>allyX);
 // All seven families inflict actual damage on an opponent, not only draw effects.
 for(uint8_t attack=0;attack<7;attack++){auto s=save;s.weapon[0]=attack;sealSave(s);assert(game.start(s,kStages[0]));assert(game.spawn(s.deck[0]));assert(game.spawn(kStages[0].enemyKeys[0]));game.units[0].x=500;game.units[1].x=520;game.units[1].hp=10000;game.units[1].maxHp=10000;float before=game.units[1].hp;for(int i=0;i<40;i++)game.update(32);assert(game.units[1].hp<before);}
 // A destroyed slot remains occupied until the death clip has completed.
 assert(game.start(save,kStages[0]));assert(game.spawn(save.deck[0]));game.units[0].hp=0;game.units[0].animation.restart(AnimState::Death);game.update(600);assert(game.units[0].used);for(int i=0;i<8;i++)game.update(100);assert(!game.units[0].used);
 // Biological bosses evolve organically and emit a distinct second-phase event.
 assert(game.start(save,kStages[29]));assert(game.spawn(kStages[29].bossKey,true));assert(kUnits[game.units[0].catalogIndex].organic&&game.units[0].armor>=1);game.units[0].x=520;game.units[0].maxHp=100;game.units[0].hp=52;assert(game.spawn(save.deck[0]));game.units[1].x=500;for(int i=0;i<12;i++)game.update(32);assert(game.units[0].enraged);bool phase=false;Event ev;while(game.popEvent(ev))if(ev.type==EventType::BossPhase)phase=true;assert(phase);
 // Fixed pool cannot exceed its capacity, and ultimate weapons have real gating.
 assert(game.start(save,kStages[0]));for(size_t i=0;i<64;i++)assert(game.spawn(save.deck[0]));assert(!game.spawn(save.deck[0]));assert(!game.activate(BaseAbility::Blackhole));save.baseLevel=4;save.fortressLevels[save.fortress]=4;sealSave(save);assert(game.start(save,kStages[0]));game.energy=999;assert(game.activate(BaseAbility::Blackhole));float enemy=game.enemyHp;for(int i=0;i<150;i++)game.update(32);assert(game.enemyHp<enemy);
 assert(game.start(save,kStages[0]));game.enemyHp=0;game.update(32);assert(game.done&&game.won);int credits=save.credits;assert(game.claimReward(save)&&save.credits==credits+kStages[0].reward&&save.unlocked==2);assert(!game.claimReward(save));assert(validDeck(save));
 // Run a deterministic full battle with ordinary deployment/income.
 auto normal=defaultSave();assert(game.start(normal,kStages[0],17));game.autoMode=true;for(int i=0;i<16000&&!game.done;i++){game.update(32);Event event;while(game.popEvent(event)){};}assert(game.done);std::cout<<"Stage 1 simulation: "<<(game.won?"victory":"defeat")<<" in "<<game.elapsed<<" ms\n";
 assert(game.start(normal,kStages[1],17));for(int i=0;i<16000&&!game.done;i++){game.update(32);Event e;while(game.popEvent(e)){};}assert(game.done&&!game.won&&game.ownHp==0);
 if(argc>1){
  std::filesystem::path root(argv[1]);std::ifstream f(root/"ChaosHead/manifest.bin",std::ios::binary);ManifestHeader h{};assert(f.read((char*)&h,sizeof h));std::vector<AssetRecord> records(h.count);assert(h.count<=2048);assert(f.read((char*)records.data(),records.size()*sizeof(AssetRecord)));assert(validManifest(h,records.data(),records.size()*sizeof(AssetRecord),kCatalogCrc));DiskSource disk;disk.root=root.string();AssetCache cache(disk,4*1024*1024);cache.records(records.data(),records.size());uint16_t scratch[96*96];size_t rigs=0;
  for(const auto&r:records)if(r.kind==uint16_t(AssetKind::Rig)){cache.clear();auto*c=cache.load(AssetKind::Rig,r.id);assert(c&&validRig(c->data,c->bytes));auto*rh=(const RigHeader*)c->data;for(size_t part=0;part<rh->partCount;part++)for(uint8_t pose=0;pose<35;pose++)assert(rigPartPixels(c->data,part,pose,scratch,96*96));rigs++;}assert(rigs==500);std::cout<<"All 500 articulated files and every component pose decoded\n";
 }
 std::cout<<"Runtime tests passed: IDs, saves, stages, cache, corruption, animation, combat, pools and rewards\n";
}
