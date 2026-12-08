#pragma once
#include "generated/Stages.h"
#include "StoryBoss.h"
#include "BossDrills.h"
namespace chaos {
enum class EventType:uint8_t { Deploy,Attack,Hit,Death,Boss,Victory,Defeat,Charge,Fire,UltimateImpact,BossPhase,Retreat };
struct Event {EventType type;uint16_t key;uint8_t attack,side;float x;int value;};
// A pool index alone is not an identity: slots are reused after the death clip.
// Targets carry the slot's generation so a reused slot is never attacked by mistake.
struct UnitHandle {int16_t index=-1;uint16_t generation=0;bool valid()const{return index>=0;}};
struct Fighter {
 bool used=false,boss=false,delivered=false,enraged=false;uint16_t catalogIndex=0,generation=0;uint8_t side=0,attack=0,armor=0,frame=0,weaponLevel=0,slot=255,hits=0;
 float x=0,hp=0,maxHp=0,targetX=0;UnitHandle target{};uint32_t cooldown=0,flash=0,stagger=0;Animation animation{};
};
struct Particle {float x=0,y=0,vx=0,vy=0;uint16_t color=0;uint16_t life=0;};
struct Projectile {bool used=false;float x=0,targetX=0;uint32_t remaining=0;int damage=0;uint8_t side=0,attack=0;};
enum class BaseAbility:uint8_t {Artillery,Shield,Salvo,Particle,Blackhole};
enum class DeployError:uint8_t {None,Finished,InvalidSlot,Cooldown,Energy,Capacity};
// Per-battle counters for balance simulation and diagnostics.
struct BattleStats {uint32_t deployed=0,lost=0,kills=0,bossKills=0,spentEnergy=0,earnedEnergy=0,boosts=0,abilities=0,blockedEnemySpawns=0,blockedDeploys=0,whiffs=0,retargets=0,peakUnits=0;};
// Normal units of one side may occupy at most kSideLimit slots (dying units included),
// so the opposing side and the boss always find a free slot.
constexpr size_t kSideLimit=30;
static_assert(kSideLimit*2+1<=kUnitCapacity,"boss reserve");
constexpr int kAttackRange[]={95,82,27,23,120,145,105};
// Balance table per attack family (Beam,Machinegun,Sword,Ram,Special,Strongest,Finisher): damage scale and extra recovery after the 500 ms swing.
constexpr float kAttackPower[]={1.1f,1.2f,1.15f,5.0f,.65f,.9f,.95f};
constexpr float kRamKnockback=3.f;
// Autopilot spreads deployments over the whole deck: a slot's value is divided by (1 + kAutoSpread * its units on the field);
// it waits up to kAutoWaitSeconds of income for a slot that is kAutoWaitGain times better than the best affordable one.
constexpr float kAutoSpread=1.f,kAutoWaitSeconds=8.f,kAutoWaitGain=1.f;
// Credits scrapped from each destroyed enemy (a defeat still pays the salvage).
constexpr int kKillSalvage=3,kBossSalvage=40;
// Enemy growth per stage number (on top of the stage line-up, fortress level armor and frame).
constexpr float kStageDamageGrowth=.004f,kStageHpGrowth=.005f;
constexpr uint16_t kAttackRecovery[]={500,500,350,400,1100,2500,3200};
// Reuse the operation's spawn order and stats when exercising newer enemy designs.
inline StageConfig drillFormation(StageConfig stage){
 const uint16_t boss=drillBossKey(stage.id);
 if(stage.bossPercent&&boss!=kNoKey)stage.bossKey=boss;
 for(size_t i=0;i<stage.enemyCount&&i<8;i++){
  for(size_t n=kBaseCatalogCount;n<kCatalogCount;n++){
   if(kUnits[n].side&&fallbackArtKey(n)==stage.enemyKeys[i]&&!isAdditionalDrillBoss(kUnits[n].key)){
    stage.enemyKeys[i]=kUnits[n].key;
    break;
   }
  }
 }
 return stage;
}
inline uint16_t drillStage(uint16_t selected){
 if(selected<1||selected>kStageCount)return 5;
 const auto&stage=kStages[selected-1];
 if(bossDrill(selected,stage.bossKey))return selected;
 const auto drill=drillFormation(stage);
 if(drill.bossKey!=stage.bossKey)return selected;
 for(size_t i=0;i<stage.enemyCount;i++)if(drill.enemyKeys[i]!=stage.enemyKeys[i])return selected;
 return 5;
}
class Combat {
 uint32_t rng_=1,spawnClock_=0,incomeClock_=0,autoClock_=0;Event events_[64]{};uint8_t eventHead_=0,eventTail_=0;
 bool bossSpawned_=false,rewardClaimed_=false,charonSpawned_=false,practice_=false;uint32_t abilityElapsed_=0;bool abilityFire_=false,abilityHit_=false;uint16_t generation_[kUnitCapacity]{};
 const BossDrill* drillFor(const Fighter&u)const{
  return practice_&&u.boss&&!storyMode?bossDrill(stage.id,combatUnit(u.catalogIndex).key):nullptr;
 }
 uint32_t random(){rng_^=rng_<<13;rng_^=rng_>>17;rng_^=rng_<<5;return rng_;}
 void emit(EventType type,const Fighter*u=nullptr,int value=0){uint8_t next=(eventTail_+1)%64;if(next==eventHead_){droppedEvents++;if(type==EventType::Attack||type==EventType::Hit||type==EventType::Deploy||(type==EventType::Death&&!value))return;eventHead_=(eventHead_+1)%64;}events_[eventTail_]={type,uint16_t(u?combatUnit(u->catalogIndex).key:kNoKey),uint8_t(u?u->attack:uint8_t(ability)),uint8_t(u?u->side:0),u?u->x:abilityTarget,value};eventTail_=next;}
 int slotFor(uint16_t key)const{for(size_t i=0;i<kDeckSize;i++)if(settings.deck[i]==key)return i;return -1;}
 static bool alive(const Fighter&v){return v.used&&v.animation.state!=AnimState::Death&&v.animation.state!=AnimState::Retreat;}
 float rangeOf(const Fighter&u)const{return kAttackRange[u.attack]*(1+.06f*u.weaponLevel+(!u.side?.06f*settings.technology[0]:0));}
 float damageOf(const Fighter&u)const{const auto&d=combatUnit(u.catalogIndex);float legacy=!u.side?clampi(settings.legacyUpgrades[0],0,50)*4.f+clampi(settings.legacyUpgrades[2],0,50)*2.f:0;float damage=(d.damage+legacy)*(1+.25f*u.weaponLevel+.1f*u.frame);if(u.side)damage*=1+stage.id*kStageDamageGrowth;if(!u.side)damage*=1+.08f*settings.technology[0];if(u.boss)damage*=2.2f;return damage;}
 UnitHandle handleOf(size_t i)const{return UnitHandle{int16_t(i),units[i].generation};}
 // Nearest living opponent in front of u (small tolerance behind) within maxGap.
 UnitHandle nearestOpponent(const Fighter&u,float maxGap,float*gapOut=nullptr)const{UnitHandle best{};float dist=maxGap;for(size_t j=0;j<kUnitCapacity;j++){const auto&v=units[j];if(!alive(v)||v.side==u.side)continue;float ahead=(v.x-u.x)*(u.side?-1:1),gap=absolute(v.x-u.x);if(ahead>=-8&&gap<=dist){best=handleOf(j);dist=gap;}}if(gapOut)*gapOut=dist;return best;}
 void hurt(Fighter&v,float damage){if(!alive(v))return;damage*=1.f/(1+.2f*v.armor);v.hp-=damage;v.flash=100;emit(EventType::Hit,&v,int(damage));
  if(v.catalogIndex==kCharonIndex&&storyMode&&stage.id!=100&&v.hp<=v.maxHp*.25f){v.hp=maximum(v.hp,1.f);v.target={};v.animation.restart(AnimState::Retreat);emit(EventType::Retreat,&v);return;}
  if(v.hp<=0){v.hp=0;v.animation.restart(AnimState::Death);v.cooldown=0;v.target={};emit(EventType::Death,&v,v.boss?1:0);if(v.side){energy=clampi(energy+12,0,9999);stats.earnedEnergy+=12;salvage+=v.boss?kBossSalvage:kKillSalvage;stats.kills++;if(v.boss)stats.bossKills++;}else stats.lost++;}
  else {if(v.boss&&!v.enraged&&v.hp<v.maxHp*.5f){if(v.catalogIndex==kCharonIndex)v.attack=uint8_t(Attack::Finisher);v.enraged=true;v.armor=clampi(v.armor+1,0,3);v.frame=clampi(v.frame+1,0,3);emit(EventType::BossPhase,&v);}
   // Flinch at most once per 700 ms: rapid fire must not lock a unit in Hit forever.
   if(v.animation.state!=AnimState::Attack&&!v.stagger&&!v.boss){v.animation.restart(AnimState::Hit);v.stagger=700;}}
 }
 void hurtBase(uint8_t side,float damage){if(side==0&&shieldMs)damage*=.25f;float&hp=side?enemyHp:ownHp;hp=maximum(0,hp-damage);}
 void area(uint8_t side,float x,float radius,float damage){for(auto&v:units)if(alive(v)&&v.side!=side&&absolute(v.x-x)<=radius)hurt(v,damage);
  if(absolute((side?80.f:1120.f)-x)<radius+50)hurtBase(side?0:1,damage);
 }
 void strike(Fighter&u){float damage=damageOf(u),range=rangeOf(u),base=u.side?80.f:1120.f;
  // Re-validate the locked target: it may have died, its slot may hold a new unit, or it may have left range.
  Fighter*t=resolve(u.target);if(t){float ahead=(t->x-u.x)*(u.side?-1:1);if(absolute(t->x-u.x)>range*1.25f||ahead<-16)t=nullptr;}
  if(!t&&u.target.valid()){u.target=nearestOpponent(u,range);t=resolve(u.target);stats.retargets++;}
  bool baseInRange=absolute(base-u.x)<=range*1.25f;
  if(!t&&!baseInRange){stats.whiffs++;if(u.hits==1)emit(EventType::Attack,&u);return;}
  float x=t?t->x:base;u.targetX=x;
  switch(Attack(u.attack)){
   case Attack::Machinegun:damage*=kAttackPower[1]/3;break;
   case Attack::Sword:area(u.side,x,24,damage*kAttackPower[2]);emit(EventType::Attack,&u);return;
   case Attack::Ram:damage*=kAttackPower[3];if(t&&!t->boss)t->x=clampf(t->x+(u.side?-kRamKnockback:kRamKnockback),50,1150);break;
   case Attack::Special:{for(auto&p:projectiles)if(!p.used){p={true,u.x,x,uint32_t(180+absolute(x-u.x)*2),int(damage*kAttackPower[4]),u.side,u.attack};emit(EventType::Attack,&u);return;}break;}
   case Attack::Strongest:{int hit=0;for(auto&v:units)if(alive(v)&&v.side!=u.side&&(v.x-u.x)*(u.side?-1:1)>=0&&absolute(v.x-u.x)<165){hurt(v,damage*kAttackPower[5]);if(++hit==3)break;}if(!hit)hurtBase(u.side?0:1,damage*kAttackPower[5]);emit(EventType::Attack,&u);return;}
   case Attack::Finisher:area(u.side,x,52,damage*(u.boss?1.6f:kAttackPower[6]));emit(EventType::Attack,&u);return;
   default:damage*=kAttackPower[0];break;
  }
  if(t)hurt(*t,damage);else hurtBase(u.side?0:1,damage);if(u.attack!=uint8_t(Attack::Machinegun)||u.hits==1)emit(EventType::Attack,&u);
 }
 // Winners celebrate, losers brace; dying units finish their death clip.
 void finish(){if(done||(ownHp>0&&enemyHp>0))return;if(storyMode&&stage.id==100&&ownHp>0){if(!charonSpawned_)return;for(const auto&u:units)if(alive(u)&&u.catalogIndex==kCharonIndex)return;}done=true;abilityActive=false;for(auto&p:projectiles)p.used=false;won=enemyHp<=0&&ownHp>0;uint8_t winner=won?0:1;
  if(won&&storyMode&&stage.id!=100)for(auto&u:units)if(alive(u)&&u.catalogIndex==kCharonIndex){u.target={};u.animation.restart(AnimState::Retreat);emit(EventType::Retreat,&u);}
  for(auto&u:units)if(alive(u)){u.target={};u.animation.restart(u.side==winner?AnimState::Victory:AnimState::Defeat);}emit(won?EventType::Victory:EventType::Defeat);}
 size_t sideCount(uint8_t side)const{size_t n=0;for(const auto&u:units)if(u.used&&u.side==side&&!u.boss)n++;return n;}
 // Deterministic auto-deployment: income, battle state, unit role, cost and cooldowns.
 struct Situation {int enemies=0,allies=0;float enemyFront=1200,allyFront=0,enemyHp=0,allyHp=0,enemyDps=0,allyDps=0;bool boss=false;int cluster=0;float clusterX=1120;};
 Situation assess()const{Situation s;for(const auto&u:units){if(!alive(u))continue;float dps=damageOf(u);if(u.side){s.enemies++;s.enemyFront=u.x<s.enemyFront?u.x:s.enemyFront;s.enemyHp+=u.hp;s.enemyDps+=dps;s.boss|=u.boss;}else{s.allies++;s.allyFront=maximum(s.allyFront,u.x);s.allyHp+=u.hp;s.allyDps+=dps;}}
  for(const auto&u:units){if(!alive(u)||!u.side)continue;int n=0;for(const auto&v:units)if(alive(v)&&v.side&&absolute(v.x-u.x)<=60)n++;if(n>s.cluster){s.cluster=n;s.clusterX=u.x;}}return s;}
 float roleValue(size_t slot,const Situation&s)const{int n=unitIndex(settings.deck[slot]);if(n<0)return 0;const auto&d=kUnits[n];uint8_t attack=settings.weapon[slot]==255?d.attack:settings.weapon[slot];
  static constexpr float hitFactor[]={1.1f,1.f,.9f,1.3f,1.f,1.f,1.f},areaFactor[]={1,1,1.6f,1,1.4f,1.5f,1.5f}; // Strongest/Finisher recover slowly (kAttackRecovery), so their old 1.7x/1.6x bias is gone.
  float damage=d.damage*(1+.25f*settings.weaponLevel[slot]+.1f*settings.frame[slot])*hitFactor[attack],hp=d.hp*(1+.3f*settings.armor[slot]+.1f*settings.frame[slot]);
  float value=damage*(s.enemies>=4?areaFactor[attack]:1.f);
  if(s.boss)value*=attack==uint8_t(Attack::Strongest)||attack==uint8_t(Attack::Beam)?1.35f:1.f;
  value=value*.6f+hp*.05f;
  if(s.enemyFront<360)value*=1+(kAttackRange[attack]>=90?.3f:0)+(d.speed>=30?.2f:0);
  return value/float(d.cost);}
 void autopilot(){
  Situation s=assess();bool danger=s.enemyFront<320,calm=s.enemies==0||s.enemyFront>620;
  // Base weapon: shield when the base is under fire, otherwise the strongest ready weapon on clustered or breaching enemies.
  if(!abilityActive&&!abilityCooldown){
   if(settings.baseLevel>=2&&danger&&ownHp<ownMaxHp*.6f&&activate(BaseAbility::Shield)){}
   else if(s.cluster>=3||(danger&&s.enemies>=2)||(s.boss&&s.enemyFront<600)){static constexpr BaseAbility order[]={BaseAbility::Blackhole,BaseAbility::Particle,BaseAbility::Salvo,BaseAbility::Artillery};for(auto a:order)if(activate(a))break;}
  }
  // Raise income while the front is quiet and the investment pays back within the battle.
  int boostCost=100+incomeLevel*60;
  if(incomeLevel<8&&energy>=boostCost&&(calm||energy>=boostCost+200)&&!danger&&elapsed<240000){if(boost())return;}
  if(sideCount(0)>=kSideLimit)return;
  int best=-1,bestAny=-1;float bestValue=0,bestAnyValue=0;int onField[kDeckSize]{};for(const auto&u:units)if(alive(u)&&!u.side&&u.slot<kDeckSize)onField[u.slot]++;
  for(size_t i=0;i<kDeckSize;i++){int n=unitIndex(settings.deck[i]);if(n<0)continue;float v=roleValue(i,s)/(1.f+kAutoSpread*onField[i]);
   if(!deckCooldown[i]&&energy>=kUnits[n].cost&&v>bestValue){bestValue=v;best=int(i);}
   if(v>bestAnyValue&&deckCooldown[i]<2500){bestAnyValue=v;bestAny=int(i);}}
  if(best<0)return;
  // Save energy for a clearly better unit that becomes affordable soon, unless the base is threatened.
  if(!danger&&bestAny>=0&&bestAny!=best&&bestAnyValue>bestValue*kAutoWaitGain){int n=unitIndex(settings.deck[bestAny]);float rate=float(stage.income+incomeLevel*4);if(rate>0&&(kUnits[n].cost-energy)/rate<kAutoWaitSeconds)return;}
  // Do not flood when ahead: keep a reserve once our line clearly outweighs theirs.
  if(!danger&&s.allies>s.enemies+6&&energy<300)return;
  deploy(best);
 }
public:
 SaveData settings=defaultSave();StageConfig stage=kStages[0];Fighter units[kUnitCapacity]{};Particle particles[kParticleCapacity]{};Projectile projectiles[kProjectileCapacity]{};
 int energy=180,incomeLevel=0,salvage=0;uint32_t elapsed=0,deckCooldown[kDeckSize]{},abilityCooldown=0,shieldMs=0,droppedEvents=0;
 float ownHp=1000,ownMaxHp=1000,enemyHp=1000;bool done=false,won=false,autoMode=false,abilityActive=false,storyMode=false;BaseAbility ability=BaseAbility::Artillery;float abilityTarget=1120;
 DeployError lastDeployError=DeployError::None;BattleStats stats{};
 Fighter*resolve(UnitHandle h){if(h.index<0||h.index>=int(kUnitCapacity))return nullptr;auto&v=units[h.index];return alive(v)&&v.generation==h.generation?&v:nullptr;}
 const Fighter*resolve(UnitHandle h)const{return const_cast<Combat*>(this)->resolve(h);}
 bool start(const SaveData&s,const StageConfig&config,uint32_t seed=1,bool practice=false){
  if(!validDeck(s)||!validStage(config))return false;
  settings=s;stage=config;practice_=practice;rng_=seed?seed:1;for(auto&u:units)u=Fighter{};for(auto&p:particles)p=Particle{};for(auto&p:projectiles)p=Projectile{};for(auto&v:deckCooldown)v=0;
  energy=180;incomeLevel=salvage=0;elapsed=spawnClock_=incomeClock_=autoClock_=0;ownMaxHp=1000+s.baseLevel*300+clampi(s.legacyUpgrades[3],0,50)*180.f;ownHp=ownMaxHp;enemyHp=config.baseHp;done=won=abilityActive=autoMode=false;bossSpawned_=rewardClaimed_=charonSpawned_=false;storyMode=false;eventHead_=eventTail_=0;abilityCooldown=shieldMs=droppedEvents=0;abilityElapsed_=0;lastDeployError=DeployError::None;stats=BattleStats{};return true;
 }
 bool spawn(uint16_t key,bool boss=false){int n=key==kCharonKey?(storyMode?int(kCharonIndex):-1):unitIndex(key);if(n<0)return false;const auto&d=combatUnit(n);if(!boss&&sideCount(d.side)>=kSideLimit)return false;
  for(size_t i=0;i<kUnitCapacity;i++){auto&u=units[i];if(u.used)continue;u=Fighter{};u.used=true;generation_[i]=uint16_t(generation_[i]+1?generation_[i]+1:1);u.generation=generation_[i];u.catalogIndex=n;u.side=d.side;u.boss=boss;u.x=key==kCharonKey&&stage.id==100?1150.f:d.side?1055.f:145.f;u.attack=key==kCharonKey?uint8_t(Attack::Strongest):boss?uint8_t(Attack::Finisher):d.attack;
   if(const auto*drill=drillFor(u))u.attack=uint8_t(drill->sequence[0]);
   // Wildlife ranks represent chitin and muscle evolution; renderers never attach machinery.
   if(d.side){u.armor=clampi(stage.fortressLevel+(boss?1:0),0,3);u.frame=clampi(stage.id/25,0,3);}
   int slot=slotFor(key);if(!d.side&&slot>=0){u.slot=slot;u.attack=settings.weapon[slot]==255?d.attack:settings.weapon[slot];u.armor=settings.armor[slot];u.frame=settings.frame[slot];u.weaponLevel=settings.weaponLevel[slot];}
   u.maxHp=(d.hp+(!d.side?clampi(settings.legacyUpgrades[1],0,50)*18.f+clampi(settings.legacyUpgrades[2],0,50)*12.f:0))*(1+.3f*u.armor+.1f*u.frame)*(boss?7.f:1.f);if(!u.side)u.maxHp*=1+.08f*settings.technology[1];if(d.side)u.maxHp*=1+stage.id*kStageHpGrowth;u.hp=u.maxHp;u.animation.restart(AnimState::Idle);emit(boss?EventType::Boss:EventType::Deploy,&u);
   size_t active=activeCount();if(active>stats.peakUnits)stats.peakUnits=active;return true;}return false;
 }
 bool deploy(size_t slot){
  DeployError e=done?DeployError::Finished:slot>=kDeckSize?DeployError::InvalidSlot:deckCooldown[slot]?DeployError::Cooldown:DeployError::None;int n=-1;
  if(e==DeployError::None){n=unitIndex(settings.deck[slot]);if(n<0||kUnits[n].side)e=DeployError::InvalidSlot;else if(energy<kUnits[n].cost)e=DeployError::Energy;else if(sideCount(0)>=kSideLimit)e=DeployError::Capacity;}
  if(e==DeployError::None&&!spawn(settings.deck[slot]))e=DeployError::Capacity;
  lastDeployError=e;if(e!=DeployError::None){if(e==DeployError::Capacity)stats.blockedDeploys++;return false;}
  energy-=kUnits[n].cost;stats.spentEnergy+=kUnits[n].cost;stats.deployed++;deckCooldown[slot]=1100+kUnits[n].family*90;return true;}
 bool boost(){int cost=100+incomeLevel*60;if(done||incomeLevel>=8||energy<cost)return false;energy-=cost;stats.spentEnergy+=cost;stats.boosts++;incomeLevel++;return true;}
 bool activate(BaseAbility next){if(done||abilityActive||abilityCooldown)return false;
  int level=next==BaseAbility::Artillery?0:next==BaseAbility::Shield?2:4;int cost=next==BaseAbility::Artillery?80:next==BaseAbility::Shield?120:260;
  if(settings.baseLevel<level||energy<cost)return false;energy-=cost;stats.spentEnergy+=cost;stats.abilities++;ability=next;abilityCooldown=next==BaseAbility::Artillery?8000:20000;
  if(next==BaseAbility::Shield){shieldMs=6500;emit(EventType::Fire);return true;}
  abilityTarget=1120;for(const auto&u:units)if(alive(u)&&u.side&&u.x<abilityTarget)abilityTarget=u.x;if(storyMode&&stage.id==100){float closest=1200;bool found=false;for(const auto&u:units)if(alive(u)&&u.side&&u.x<closest){closest=u.x;found=true;}if(found)abilityTarget=closest;}
  if(next==BaseAbility::Artillery){area(0,abilityTarget,28,95+settings.baseLevel*25);emit(EventType::Fire);return true;}
  abilityActive=true;abilityElapsed_=0;abilityFire_=abilityHit_=false;emit(EventType::Charge);return true;
 }
 uint32_t abilityElapsed()const{return abilityElapsed_;}
 bool popEvent(Event&out){if(eventHead_==eventTail_)return false;out=events_[eventHead_];eventHead_=(eventHead_+1)%64;return true;}
 size_t activeCount()const{size_t n=0;for(const auto&u:units)if(u.used)n++;return n;}
 size_t sideUnits(uint8_t side)const{return sideCount(side);}
 void update(uint32_t dt){dt=dt>100?100:dt;elapsed+=dt;
  for(auto&u:units)if(u.used){u.animation.tick(dt);u.flash=u.flash>dt?u.flash-dt:0;u.stagger=u.stagger>dt?u.stagger-dt:0;if(u.animation.state==AnimState::Retreat){u.x+=160.f*dt/1000.f;if(u.animation.finished())u.used=false;continue;}if(u.animation.state==AnimState::Death&&u.animation.finished()){u.used=false;continue;}}
  for(auto&p:particles)if(p.life){p.life=p.life>dt?p.life-dt:0;p.x+=p.vx*dt/1000;p.y+=p.vy*dt/1000;p.vy+=18*dt/1000.f;}
  if(done)return;
  for(auto&c:deckCooldown)c=c>dt?c-dt:0;abilityCooldown=abilityCooldown>dt?abilityCooldown-dt:0;shieldMs=shieldMs>dt?shieldMs-dt:0;
  incomeClock_+=dt;while(incomeClock_>=1000){incomeClock_-=1000;int gain=stage.income+incomeLevel*4;energy=clampi(energy+gain,0,9999);stats.earnedEnergy+=gain;}
  spawnClock_+=dt;if(spawnClock_>=stage.spawnEveryMs&&!(storyMode&&stage.id==100&&enemyHp<=0)){spawnClock_%=stage.spawnEveryMs;if(!spawn(stage.enemyKeys[random()%stage.enemyCount]))stats.blockedEnemySpawns++;}
  if(stage.bossPercent&&!bossSpawned_&&enemyHp*100<=stage.baseHp*stage.bossPercent){bool special=storyMode&&charonEncounter(stage.id);if(spawn(special?kCharonKey:stage.bossKey,true)){bossSpawned_=true;if(special)charonSpawned_=true;}}
  if(storyMode&&!stage.bossPercent&&charonEncounter(stage.id)&&!charonSpawned_&&elapsed>=15000){if(spawn(kCharonKey,true))charonSpawned_=true;}
  autoClock_+=dt;if(autoMode&&autoClock_>=400){autoClock_=0;autopilot();}
  for(auto&p:projectiles)if(p.used){if(p.remaining<=dt){area(p.side,p.targetX,22,p.damage);p.used=false;}else{p.x+=(p.targetX-p.x)*dt/p.remaining;p.remaining-=dt;}}
  if(abilityActive){abilityElapsed_+=dt;if(abilityElapsed_>=3200&&!abilityFire_){abilityFire_=true;emit(EventType::Fire);}if(abilityElapsed_>=4300&&!abilityHit_){abilityHit_=true;float damage=ability==BaseAbility::Blackhole?620:ability==BaseAbility::Particle?520:450;area(0,abilityTarget,ability==BaseAbility::Blackhole?120:70,damage);emit(EventType::UltimateImpact);}if(abilityElapsed_>=7500)abilityActive=false;}
  for(size_t i=0;i<kUnitCapacity;i++){
   auto&u=units[i];if(!alive(u))continue;
   u.cooldown=u.cooldown>dt?u.cooldown-dt:0;
   if(u.animation.state==AnimState::Hit){if(u.animation.finished())u.animation.restart(AnimState::Idle);else continue;}
   if(u.animation.state==AnimState::Attack){
    // Track the locked target so projectiles and beams follow a moving unit.
    if(const Fighter*t=resolve(u.target))u.targetX=t->x;
    uint8_t wanted=u.attack==uint8_t(Attack::Machinegun)?uint8_t(clampi(int(u.animation.elapsed/100),0,3)):uint8_t(u.animation.elapsed>=250?1:0);
    while(u.hits<wanted&&alive(u)){u.hits++;strike(u);}
    if(u.animation.finished()){
     u.animation.restart(AnimState::Idle);
     if(const auto*drill=drillFor(u)){
      const uint8_t step=drill->index(u.attack);
      u.cooldown=drill->recovery[step];
      u.attack=uint8_t(drill->sequence[(step+1)%3]);
     }else u.cooldown=uint32_t((u.boss?500:kAttackRecovery[u.attack])-u.frame*70);
     u.target={};
    }
    continue;
   }
   float range=rangeOf(u),dist=1e9f;UnitHandle target=nearestOpponent(u,1e9f,&dist);float base=u.side?80.f:1120.f;bool nearBase=absolute(base-u.x)<=range;
   if((target.valid()&&dist<=range)||nearBase){if(!u.cooldown){u.target=target.valid()&&dist<=range?target:UnitHandle{};const Fighter*t=resolve(u.target);u.targetX=t?t->x:base;u.hits=0;u.animation.restart(AnimState::Attack);}else u.animation.enter(AnimState::Idle);}
   else {u.animation.enter(AnimState::Move);u.x+=(u.side?-1.f:1.f)*(combatUnit(u.catalogIndex).speed+u.frame*5+(!u.side?settings.technology[2]*3:0))*(float(dt)/1000.f);u.x=clampf(u.x,50,1150);}
  }
  finish();
 }
 bool claimReward(SaveData&save){if(!done||rewardClaimed_)return false;rewardClaimed_=true;int64_t total=int64_t(save.credits)+salvage+(won?stage.reward:0);save.credits=total>1000000000?1000000000:int32_t(total);if(won&&stage.id==save.unlocked&&save.unlocked<kStageCount)save.unlocked++;sealSave(save);return true;}
};
}
