#include <cassert>
#include <cstring>
#include <iostream>
#include <vector>
#include <fstream>
#include <filesystem>
#include "../runtime/Combat.h"
#include "../runtime/Progression.h"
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
 // retain: 指定の種類・番号の範囲だけ残す（CoreS3 の着地の読み込みが、画面に出ている自軍の要塞の絵を残すのに使う）。
 // 残した物は中身の場所が動かず読み直さない・捨てた分は使う量から引く・鍵は外れる。根拠: 2026-12-07 の依頼（読み込みの間も航行の画面・PSRAM を余分に持たない）
 {AssetRecord recs[5];for(int i=0;i<5;i++){recs[i]=rec;recs[i].kind=uint16_t(i==4?AssetKind::Body:AssetKind::Fortress);recs[i].id=uint16_t(i==4?7:18+i);}
  AssetCache c(source,64);c.records(recs,5);for(int i=0;i<4;i++)assert(c.load(AssetKind::Fortress,uint16_t(18+i)));assert(c.load(AssetKind::Body,7)&&c.count()==5&&c.used()==20);
  const void*kept20=c.get(AssetKind::Fortress,20)->data,*kept21=c.get(AssetKind::Fortress,21)->data;c.lock(true);int before=source.reads;
  c.retain(AssetKind::Fortress,20,29);assert(c.count()==2&&c.used()==8&&!c.get(AssetKind::Fortress,18)&&!c.get(AssetKind::Fortress,19)&&!c.get(AssetKind::Body,7));
  assert(c.get(AssetKind::Fortress,20)->data==kept20&&c.get(AssetKind::Fortress,21)->data==kept21&&!memcmp(kept21,source.bytes.data(),4));
  assert(c.load(AssetKind::Fortress,21)&&source.reads==before);assert(c.load(AssetKind::Body,7)&&source.reads==before+1&&c.count()==3&&c.used()==12); // 残した物は読まない・鍵は外れていて他は読める
  c.retain(AssetKind::Rig,0,65535);assert(c.count()==0&&c.used()==0);}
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
 // Each side is capped so the opponent and the boss are never starved of pool slots.
 assert(game.start(save,kStages[0]));for(size_t i=0;i<kSideLimit;i++)assert(game.spawn(save.deck[0]));assert(!game.spawn(save.deck[0]));for(size_t i=0;i<kSideLimit;i++)assert(game.spawn(kStages[0].enemyKeys[0]));assert(!game.spawn(kStages[0].enemyKeys[0]));assert(game.spawn(kStages[0].bossKey,true));assert(game.activeCount()==kSideLimit*2+1);
 game.energy=9999;assert(!game.deploy(1)&&game.lastDeployError==DeployError::Capacity&&game.energy==9999);assert(!game.activate(BaseAbility::Blackhole));save.baseLevel=4;save.fortressLevels[save.fortress]=4;sealSave(save);assert(game.start(save,kStages[0]));game.energy=999;assert(game.activate(BaseAbility::Blackhole));float enemy=game.enemyHp;for(int i=0;i<150;i++)game.update(32);assert(game.enemyHp<enemy);
 assert(game.start(save,kStages[0]));game.enemyHp=0;game.update(32);assert(game.done&&game.won);int credits=save.credits;assert(game.claimReward(save)&&save.credits==credits+kStages[0].reward&&save.unlocked==2);assert(!game.claimReward(save));assert(validDeck(save));
 // Regression: a target slot reused by a new unit must not be hit by the old attack.
 {assert(game.start(save,kStages[0]));assert(game.spawn(save.deck[0]));assert(game.spawn(kStages[0].enemyKeys[0]));auto&ally=game.units[0];auto&foe=game.units[1];ally.x=500;foe.x=520;for(int i=0;i<4&&ally.animation.state!=AnimState::Attack;i++)game.update(16);assert(ally.animation.state==AnimState::Attack&&ally.target.index==1);
  UnitHandle old=ally.target;foe.used=false;assert(game.spawn(save.deck[1]));assert(game.units[1].side==0&&game.units[1].generation!=old.generation);assert(game.resolve(old)==nullptr);float friendHp=game.units[1].hp;game.units[1].x=520;for(int i=0;i<40;i++)game.update(16);assert(game.units[1].hp==friendHp);}
 // Regression: the target dies mid-swing -> the strike retargets a valid opponent in range or whiffs; never hurts a corpse.
 {auto s=save;s.weapon[0]=uint8_t(Attack::Machinegun);sealSave(s);assert(game.start(s,kStages[0]));assert(game.spawn(s.deck[0]));assert(game.spawn(kStages[0].enemyKeys[0]));assert(game.spawn(kStages[0].enemyKeys[0]));auto&ally=game.units[0];ally.x=500;game.units[1].x=520;game.units[2].x=540;game.units[2].hp=game.units[2].maxHp=10000;
  for(int i=0;i<4&&ally.animation.state!=AnimState::Attack;i++)game.update(16);assert(ally.animation.state==AnimState::Attack);int victim=ally.target.index;assert(victim==1);game.units[1].hp=0.01f;game.update(110);game.update(110);game.update(110);assert(game.units[1].animation.state==AnimState::Death);assert(game.units[2].hp<10000&&game.stats.retargets>=1);}
 // Regression: a target knocked/moved out of range is not hit from afar.
 {assert(game.start(save,kStages[0]));assert(game.spawn(save.deck[0]));assert(game.spawn(kStages[0].enemyKeys[0]));auto&ally=game.units[0];auto&foe=game.units[1];ally.x=500;foe.x=520;foe.hp=foe.maxHp=10000;for(int i=0;i<4&&ally.animation.state!=AnimState::Attack;i++)game.update(16);assert(ally.animation.state==AnimState::Attack&&ally.hits==0);foe.x=900;float hp=foe.hp;for(int i=0;i<30;i++)game.update(16);assert(foe.hp==hp&&game.stats.whiffs>=1);}
 // Rapid fire must not stun-lock a unit: it still gets to attack.
 {auto s=save;s.weapon[0]=uint8_t(Attack::Machinegun);sealSave(s);assert(game.start(s,kStages[0]));assert(game.spawn(kStages[0].enemyKeys[0]));assert(game.spawn(s.deck[0]));game.units[0].x=520;game.units[0].hp=game.units[0].maxHp=1e6f;game.units[1].x=500;game.units[1].hp=game.units[1].maxHp=1e6f;bool attacked=false;for(int i=0;i<200&&!attacked;i++){game.update(16);attacked=game.units[0].animation.state==AnimState::Attack;}assert(attacked);}
 // Victory and defeat animations follow each side.
 {assert(game.start(save,kStages[0]));assert(game.spawn(save.deck[0]));assert(game.spawn(kStages[0].enemyKeys[0]));game.units[0].x=300;game.units[1].x=900;game.enemyHp=0;game.update(16);assert(game.done&&game.won&&game.units[0].animation.state==AnimState::Victory&&game.units[1].animation.state==AnimState::Defeat);
  assert(game.start(save,kStages[0]));assert(game.spawn(save.deck[0]));assert(game.spawn(kStages[0].enemyKeys[0]));game.units[0].x=300;game.units[1].x=900;game.ownHp=0;game.update(16);assert(game.done&&!game.won&&game.units[0].animation.state==AnimState::Defeat&&game.units[1].animation.state==AnimState::Victory);
  Animation d;d.restart(AnimState::Defeat);d.tick(5000);assert(d.finished()&&d.pose()==22);}
 // The boss appears even when both sides have saturated the pool.
 {assert(game.start(save,kStages[29]));game.autoMode=false;for(size_t i=0;i<kSideLimit;i++){assert(game.spawn(save.deck[0]));assert(game.spawn(kStages[29].enemyKeys[0]));}for(auto&u:game.units)if(u.used){u.x=u.side?1000:200;u.hp=u.maxHp=1e7f;}game.enemyHp=kStages[29].baseHp*kStages[29].bossPercent/100.f-1;game.update(16);bool boss=false;for(auto&u:game.units)boss|=u.used&&u.boss;assert(boss);}
 // Run a deterministic full battle with ordinary deployment/income.
 auto normal=defaultSave();assert(game.start(normal,kStages[0],17));game.autoMode=true;for(int i=0;i<16000&&!game.done;i++){game.update(32);Event event;while(game.popEvent(event)){};}assert(game.done);std::cout<<"Stage 1 simulation: "<<(game.won?"victory":"defeat")<<" in "<<game.elapsed<<" ms\n";
 assert(game.start(normal,kStages[1],17));for(int i=0;i<16000&&!game.done;i++){game.update(32);Event e;while(game.popEvent(e)){};}assert(game.done&&!game.won&&game.ownHp==0);
 // ---- Campaign balance invariants (fixed seeds, auto-battle, dt 33 ms; the full study is tools/simulate_campaign.py) ----
 {
  auto fight=[&](const SaveData&sv,int stage,uint32_t seed){assert(game.start(sv,kStages[stage-1],seed));game.autoMode=true;for(int i=0;i<18000&&!game.done;i++){game.update(33);Event e;while(game.popEvent(e)){}}if(!game.done){game.done=true;game.won=false;}return game.won;};
  // Catalog: every unit is priced for its strength (hp x damage per energy^2 stays within a narrow band) and stays inside sane limits.
  {float lo=1e9f,hi=0;std::vector<float> idx;for(size_t i=0;i<kCatalogCount;i++){const auto&d=kUnits[i];assert(d.cost>=30&&d.cost<=260&&d.hp>=30&&d.damage>=5&&d.speed>=20&&d.speed<=90&&d.range>0);float v=(float)d.hp*d.damage/(float(d.cost)*d.cost);idx.push_back(v);lo=v<lo?v:lo;hi=v>hi?v:hi;}
   float mid=idx[0];std::vector<float> sorted=idx;for(size_t i=0;i<sorted.size();i++)for(size_t j=i+1;j<sorted.size();j++)if(sorted[j]<sorted[i]){float t=sorted[i];sorted[i]=sorted[j];sorted[j]=t;}mid=sorted[sorted.size()/2];assert(lo>=mid*0.6f&&hi<=mid*1.3f);
   // Bodies matter: fast fliers are fragile, tracks are tough and slow (compared with bipeds of the same role).
   float flyHp=0,trackHp=0,bipedHp=0,flySpeed=0,trackSpeed=0,bipedSpeed=0;int nf=0,nt=0,nb=0;for(size_t i=0;i<kCatalogCount;i++){const auto&d=kUnits[i];float r=float(d.hp)/d.cost;if(d.locomotion==uint8_t(Locomotion::Fly)){flyHp+=r;flySpeed+=d.speed;nf++;}else if(d.locomotion==uint8_t(Locomotion::Tracks)){trackHp+=r;trackSpeed+=d.speed;nt++;}else if(d.locomotion==uint8_t(Locomotion::Biped)){bipedHp+=r;bipedSpeed+=d.speed;nb++;}}
   assert(flyHp/nf<bipedHp/nb&&trackHp/nt>bipedHp/nb&&flySpeed/nf>bipedSpeed/nb&&trackSpeed/nt<bipedSpeed/nb);}
  // The two heavy weapons are not free upgrades: they recover slower than the common weapons.
  assert(kAttackRecovery[uint8_t(Attack::Strongest)]>=2*kAttackRecovery[uint8_t(Attack::Beam)]&&kAttackRecovery[uint8_t(Attack::Finisher)]>=kAttackRecovery[uint8_t(Attack::Strongest)]);
  // Stage 1 is a tutorial: the untouched starting deck wins it on several seeds.
  {int wins=0;for(uint32_t seed=1;seed<=4;seed++)wins+=fight(defaultSave(),1,seed*17);assert(wins>=3);}
  // Upgrades are needed: the untouched deck cannot clear a mid-campaign stage that the maxed deck clears.
  SaveData maxed=defaultSave();maxed.credits=1000000;for(bool again=true;again;){again=false;for(int c=0;c<7;c++)for(size_t sl=0;sl<kDeckSize;sl++)if(upgrade(maxed,c,sl))again=true;}assert(validDeck(maxed)&&maxed.baseLevel==4&&maxed.weaponLevel[0]==3&&maxed.technology[2]==3);
  {int bare=0,full=0;for(uint32_t seed=1;seed<=6;seed++){bare+=fight(defaultSave(),30,seed);full+=fight(maxed,30,seed);}assert(bare==0&&full>=4);}
  // The last stage is beatable with full equipment (some seed wins), and is not a pushover.
  {int wins=0;for(uint32_t seed=1;seed<=12;seed++)wins+=fight(maxed,100,seed);std::cout<<"Stage 100 with full equipment: "<<wins<<"/12 seeds won\n";assert(wins>=3&&wins<12);}
  // The autopilot copes with any deck: replacing any one slot by any other friendly unit still wins stage 1 (50 pseudo-random cases).
  {uint32_t r=12345;auto next=[&]{r=r*1664525u+1013904223u;return r>>8;};int won=0,cases=0;
   while(cases<50){size_t slot=next()%kDeckSize;const auto&d=kUnits[next()%kCatalogCount];if(d.side)continue;SaveData sv=defaultSave();if(!setDeckSlot(sv,slot,d.key))continue;cases++;bool w=fight(sv,1,uint32_t(cases*37+5));won+=w;if(!w)std::cerr<<"swap slot "<<slot<<" key "<<d.key<<" lost\n";}
   std::cout<<"Stage 1 with one swapped slot: "<<won<<"/50 won\n";if(won<50)std::cerr<<"WON "<<won<<"\n";assert(won==50);}
  // Campaign pace: with a deck-focused purchase order, stages 1..10 are cleared in a few attempts on several seeds (total attempts bounded).
  {static const double weight[kDeckSize]={1,.9,0,.1,0,0,0,0,0,0};int totalAttempts=0;
   for(uint32_t salt=0;salt<4;salt++){SaveData sv=defaultSave();
    auto buyBest=[&]{double best=1e18;int bc=-1;size_t bs=0;auto consider=[&](int c,size_t sl){int p=upgradePrice(sv,c,sl);if(!p)return;double w=(c>=1&&c<=3)?0.1+0.9*weight[sl]:0.7;if(p/w<best-1e-9){best=p/w;bc=c;bs=sl;}};consider(0,0);for(int c=1;c<=3;c++)for(size_t sl=0;sl<kDeckSize;sl++)consider(c,sl);for(int c=4;c<7;c++)consider(c,0);if(bc<0)return false;return upgrade(sv,bc,bs);};
    for(int stage=1;stage<=10;stage++){int attempts=0;bool won=false;while(!won){assert(++attempts<=8);won=fight(sv,stage,uint32_t(salt*7919+stage*131+attempts*7+1));game.claimReward(sv);while(buyBest()){}}totalAttempts+=attempts;assert(sv.unlocked>=stage+1);}}
   std::cout<<"Stages 1-10, 4 seeds: "<<totalAttempts<<" attempts for 40 clears\n";assert(totalAttempts<=70);}
 }
 if(argc>1){
  std::filesystem::path root(argv[1]);std::ifstream f(root/"ChaosHead/manifest.bin",std::ios::binary);ManifestHeader h{};assert(f.read((char*)&h,sizeof h));std::vector<AssetRecord> records(h.count);assert(h.count<=2048);assert(f.read((char*)records.data(),records.size()*sizeof(AssetRecord)));assert(validManifest(h,records.data(),records.size()*sizeof(AssetRecord),kCatalogCrc));DiskSource disk;disk.root=root.string();AssetCache cache(disk,4*1024*1024);cache.records(records.data(),records.size());uint16_t scratch[96*96];size_t rigs=0;
  for(const auto&r:records)if(r.kind==uint16_t(AssetKind::Rig)){cache.clear();auto*c=cache.load(AssetKind::Rig,r.id);assert(c&&validRig(c->data,c->bytes));auto*rh=(const RigHeader*)c->data;for(size_t part=0;part<rh->partCount;part++)for(uint8_t pose=0;pose<35;pose++)assert(rigPartPixels(c->data,part,pose,scratch,96*96));rigs++;}assert(rigs==500);std::cout<<"All 500 articulated files and every component pose decoded\n";
 }
 std::cout<<"Runtime tests passed: IDs, saves, stages, cache, corruption, animation, combat, pools and rewards\n";
}
