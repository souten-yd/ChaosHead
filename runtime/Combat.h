#pragma once
#include "generated/Stages.h"
namespace chaos {
enum class EventType:uint8_t { Deploy,Attack,Hit,Death,Boss,Victory,Defeat,Charge,Fire,UltimateImpact,BossPhase };
struct Event {EventType type;uint16_t key;uint8_t attack,side;float x;int value;};
struct Fighter {
 bool used=false,boss=false,delivered=false,enraged=false;uint16_t catalogIndex=0;uint8_t side=0,attack=0,armor=0,frame=0,weaponLevel=0,slot=255,hits=0;
 float x=0,hp=0,maxHp=0,targetX=0;int16_t target=-1;uint32_t cooldown=0,flash=0;Animation animation{};
};
struct Particle {float x=0,y=0,vx=0,vy=0;uint16_t color=0;uint16_t life=0;};
struct Projectile {bool used=false;float x=0,targetX=0;uint32_t remaining=0;int damage=0;uint8_t side=0,attack=0;};
enum class BaseAbility:uint8_t {Artillery,Shield,Salvo,Particle,Blackhole};
class Combat {
 uint32_t rng_=1,spawnClock_=0,incomeClock_=0,autoClock_=0;Event events_[64]{};uint8_t eventHead_=0,eventTail_=0;
 bool bossSpawned_=false,rewardClaimed_=false;uint32_t abilityElapsed_=0;bool abilityFire_=false,abilityHit_=false;
 uint32_t random(){rng_^=rng_<<13;rng_^=rng_>>17;rng_^=rng_<<5;return rng_;}
 void emit(EventType type,const Fighter*u=nullptr,int value=0){uint8_t next=(eventTail_+1)%64;if(next==eventHead_){droppedEvents++;if(type==EventType::Attack||type==EventType::Hit||type==EventType::Deploy||type==EventType::Death&&!value)return;eventHead_=(eventHead_+1)%64;}events_[eventTail_]={type,uint16_t(u?kUnits[u->catalogIndex].key:kNoKey),uint8_t(u?u->attack:uint8_t(ability)),uint8_t(u?u->side:0),u?u->x:abilityTarget,value};eventTail_=next;}
 int slotFor(uint16_t key)const{for(size_t i=0;i<kDeckSize;i++)if(settings.deck[i]==key)return i;return -1;}
 float damageOf(const Fighter&u)const{const auto&d=kUnits[u.catalogIndex];float legacy=!u.side?clampi(settings.legacyUpgrades[0],0,50)*4.f+clampi(settings.legacyUpgrades[2],0,50)*2.f:0;float damage=(d.damage+legacy)*(1+.25f*u.weaponLevel+.1f*u.frame);if(u.side)damage*=1+stage.id*.008f;if(!u.side)damage*=1+.08f*settings.technology[0];if(u.boss)damage*=2.2f;return damage;}
 void hurt(Fighter&v,float damage){if(!v.used||v.animation.state==AnimState::Death)return;damage*=1.f/(1+.2f*v.armor);v.hp-=damage;v.flash=100;emit(EventType::Hit,&v,int(damage));
  if(v.hp<=0){v.hp=0;v.animation.restart(AnimState::Death);v.cooldown=0;emit(EventType::Death,&v,v.boss?1:0);if(v.side){energy=clampi(energy+12,0,9999);salvage+=v.boss?80:8;}}
  else {if(v.boss&&!v.enraged&&v.hp<v.maxHp*.5f){v.enraged=true;v.armor=clampi(v.armor+1,0,3);v.frame=clampi(v.frame+1,0,3);emit(EventType::BossPhase,&v);}if(v.animation.state!=AnimState::Attack)v.animation.restart(AnimState::Hit);}
 }
 void hurtBase(uint8_t side,float damage){if(side==0&&shieldMs)damage*=.25f;float&hp=side?enemyHp:ownHp;hp=maximum(0,hp-damage);}
 void area(uint8_t side,float x,float radius,float damage){bool any=false;for(auto&v:units)if(v.used&&v.side!=side&&v.animation.state!=AnimState::Death&&absolute(v.x-x)<=radius){hurt(v,damage);any=true;}
  if(absolute((side?80.f:1120.f)-x)<radius+50)hurtBase(side?0:1,damage);(void)any;
 }
 void strike(Fighter&u){float damage=damageOf(u);bool target=u.target>=0&&u.target<int(kUnitCapacity)&&units[u.target].used&&units[u.target].animation.state!=AnimState::Death;
  float x=target?units[u.target].x:(u.side?80.f:1120.f);static constexpr int range[]={95,82,27,23,120,145,105};if(!target&&absolute(x-u.x)>range[u.attack]*(1+.06f*u.weaponLevel)){emit(EventType::Attack,&u);return;}u.targetX=x;
  switch(Attack(u.attack)){
   case Attack::Machinegun:damage/=3;break;
   case Attack::Sword:area(u.side,x,24,damage*.9f);emit(EventType::Attack,&u);return;
   case Attack::Ram:damage*=1.3f;if(target&&!units[u.target].boss)units[u.target].x+=u.side?-8:8;break;
   case Attack::Special:{for(auto&p:projectiles)if(!p.used){p={true,u.x,x,uint32_t(180+absolute(x-u.x)*2),int(damage),u.side,u.attack};emit(EventType::Attack,&u);return;}break;}
   case Attack::Strongest:{int hit=0;for(auto&v:units)if(v.used&&v.side!=u.side&&v.animation.state!=AnimState::Death&&(v.x-u.x)*(u.side?-1:1)>=0&&absolute(v.x-u.x)<165){hurt(v,damage*1.7f);if(++hit==3)break;}if(!hit)hurtBase(u.side?0:1,damage*1.7f);emit(EventType::Attack,&u);return;}
   case Attack::Finisher:area(u.side,x,52,damage*1.6f);emit(EventType::Attack,&u);return;
   default:damage*=1.1f;break;
  }
  if(target)hurt(units[u.target],damage);else hurtBase(u.side?0:1,damage);if(u.attack!=uint8_t(Attack::Machinegun)||u.hits==1)emit(EventType::Attack,&u);
 }
 void finish(){if(done||ownHp>0&&enemyHp>0)return;done=true;abilityActive=false;for(auto&p:projectiles)p.used=false;won=enemyHp<=0&&ownHp>0;for(auto&u:units)if(u.used&&u.animation.state!=AnimState::Death)u.animation.restart(won?AnimState::Victory:AnimState::Idle);emit(won?EventType::Victory:EventType::Defeat);}
public:
 SaveData settings=defaultSave();StageConfig stage=kStages[0];Fighter units[kUnitCapacity]{};Particle particles[kParticleCapacity]{};Projectile projectiles[kProjectileCapacity]{};
 int energy=180,incomeLevel=0,salvage=0;uint32_t elapsed=0,deckCooldown[kDeckSize]{},abilityCooldown=0,shieldMs=0,droppedEvents=0;
 float ownHp=1000,ownMaxHp=1000,enemyHp=1000;bool done=false,won=false,autoMode=false,abilityActive=false;BaseAbility ability=BaseAbility::Artillery;float abilityTarget=1120;
 bool start(const SaveData&s,const StageConfig&config,uint32_t seed=1){
  if(!validDeck(s)||!validStage(config))return false;
  settings=s;stage=config;rng_=seed?seed:1;for(auto&u:units)u=Fighter{};for(auto&p:particles)p=Particle{};for(auto&p:projectiles)p=Projectile{};for(auto&v:deckCooldown)v=0;
  energy=180;incomeLevel=salvage=0;elapsed=spawnClock_=incomeClock_=autoClock_=0;ownMaxHp=1000+s.baseLevel*300+clampi(s.legacyUpgrades[3],0,50)*180.f;ownHp=ownMaxHp;enemyHp=config.baseHp;done=won=abilityActive=autoMode=false;bossSpawned_=rewardClaimed_=false;eventHead_=eventTail_=0;abilityCooldown=shieldMs=droppedEvents=0;abilityElapsed_=0;return true;
 }
 bool spawn(uint16_t key,bool boss=false){int n=unitIndex(key);if(n<0)return false;const auto&d=kUnits[n];for(auto&u:units)if(!u.used){u=Fighter{};u.used=true;u.catalogIndex=n;u.side=d.side;u.boss=boss;u.x=d.side?1055.f:145.f;u.attack=boss?uint8_t(Attack::Finisher):d.attack;
   // Wildlife ranks represent chitin and muscle evolution; renderers never attach machinery.
   if(d.side){u.armor=clampi(stage.fortressLevel+(boss?1:0),0,3);u.frame=clampi(stage.id/25,0,3);}
   int slot=slotFor(key);if(!d.side&&slot>=0){u.slot=slot;u.attack=settings.weapon[slot]==255?d.attack:settings.weapon[slot];u.armor=settings.armor[slot];u.frame=settings.frame[slot];u.weaponLevel=settings.weaponLevel[slot];}
   u.maxHp=(d.hp+(!d.side?clampi(settings.legacyUpgrades[1],0,50)*18.f+clampi(settings.legacyUpgrades[2],0,50)*12.f:0))*(1+.3f*u.armor+.1f*u.frame)*(boss?7.f:1.f);if(!u.side)u.maxHp*=1+.08f*settings.technology[1];if(d.side)u.maxHp*=1+stage.id*.01f;u.hp=u.maxHp;u.animation.restart(AnimState::Idle);emit(boss?EventType::Boss:EventType::Deploy,&u);return true;}return false;
 }
 bool deploy(size_t slot){if(done||slot>=kDeckSize||deckCooldown[slot])return false;int n=unitIndex(settings.deck[slot]);if(n<0||kUnits[n].side||energy<kUnits[n].cost)return false;if(!spawn(settings.deck[slot]))return false;energy-=kUnits[n].cost;deckCooldown[slot]=1100+kUnits[n].family*90;return true;}
 bool boost(){int cost=100+incomeLevel*60;if(done||incomeLevel>=8||energy<cost)return false;energy-=cost;incomeLevel++;return true;}
 bool activate(BaseAbility next){if(done||abilityActive||abilityCooldown)return false;
  int level=next==BaseAbility::Artillery?0:next==BaseAbility::Shield?2:4;int cost=next==BaseAbility::Artillery?80:next==BaseAbility::Shield?120:260;
  if(settings.baseLevel<level||energy<cost)return false;energy-=cost;ability=next;abilityCooldown=next==BaseAbility::Artillery?8000:20000;
  if(next==BaseAbility::Shield){shieldMs=6500;emit(EventType::Fire);return true;}
  abilityTarget=1120;for(const auto&u:units)if(u.used&&u.side&&u.animation.state!=AnimState::Death&&u.x<abilityTarget)abilityTarget=u.x;
  if(next==BaseAbility::Artillery){area(0,abilityTarget,28,95+settings.baseLevel*25);emit(EventType::Fire);return true;}
  abilityActive=true;abilityElapsed_=0;abilityFire_=abilityHit_=false;emit(EventType::Charge);return true;
 }
 uint32_t abilityElapsed()const{return abilityElapsed_;}
 bool popEvent(Event&out){if(eventHead_==eventTail_)return false;out=events_[eventHead_];eventHead_=(eventHead_+1)%64;return true;}
 size_t activeCount()const{size_t n=0;for(const auto&u:units)if(u.used)n++;return n;}
 void update(uint32_t dt){dt=dt>100?100:dt;elapsed+=dt;
  for(auto&u:units)if(u.used){u.animation.tick(dt);u.flash=u.flash>dt?u.flash-dt:0;if(u.animation.state==AnimState::Death&&u.animation.finished()){u.used=false;continue;}}
  for(auto&p:particles)if(p.life){p.life=p.life>dt?p.life-dt:0;p.x+=p.vx*dt/1000;p.y+=p.vy*dt/1000;p.vy+=18*dt/1000.f;}
  if(done)return;
  for(auto&c:deckCooldown)c=c>dt?c-dt:0;abilityCooldown=abilityCooldown>dt?abilityCooldown-dt:0;shieldMs=shieldMs>dt?shieldMs-dt:0;
  incomeClock_+=dt;while(incomeClock_>=1000){incomeClock_-=1000;energy=clampi(energy+stage.income+incomeLevel*4,0,9999);}
  spawnClock_+=dt;if(spawnClock_>=stage.spawnEveryMs){spawnClock_%=stage.spawnEveryMs;spawn(stage.enemyKeys[random()%stage.enemyCount]);}
  if(stage.bossPercent&&!bossSpawned_&&enemyHp*100<=stage.baseHp*stage.bossPercent){if(spawn(stage.bossKey,true))bossSpawned_=true;}
  autoClock_+=dt;if(autoMode&&autoClock_>=500){autoClock_=0;for(size_t j=0;j<kDeckSize;j++){size_t i=(random()+j)%kDeckSize;if(deploy(i))break;}}
  for(auto&p:projectiles)if(p.used){if(p.remaining<=dt){area(p.side,p.targetX,22,p.damage);p.used=false;}else{p.x+=(p.targetX-p.x)*dt/p.remaining;p.remaining-=dt;}}
  if(abilityActive){abilityElapsed_+=dt;if(abilityElapsed_>=3200&&!abilityFire_){abilityFire_=true;emit(EventType::Fire);}if(abilityElapsed_>=4300&&!abilityHit_){abilityHit_=true;float damage=ability==BaseAbility::Blackhole?620:ability==BaseAbility::Particle?520:450;area(0,abilityTarget,ability==BaseAbility::Blackhole?120:70,damage);emit(EventType::UltimateImpact);}if(abilityElapsed_>=7500)abilityActive=false;}
  for(size_t i=0;i<kUnitCapacity;i++){
   auto&u=units[i];if(!u.used||u.animation.state==AnimState::Death)continue;
   u.cooldown=u.cooldown>dt?u.cooldown-dt:0;
   if(u.animation.state==AnimState::Hit){if(u.animation.finished())u.animation.restart(AnimState::Idle);else continue;}
   if(u.animation.state==AnimState::Attack){
    uint8_t wanted=u.attack==uint8_t(Attack::Machinegun)?uint8_t(clampi(int(u.animation.elapsed/100),0,3)):uint8_t(u.animation.elapsed>=250?1:0);
    while(u.hits<wanted){u.hits++;strike(u);}
    if(u.animation.finished()){u.animation.restart(AnimState::Idle);u.cooldown=uint32_t(500-u.frame*70);}
    continue;
   }
   int target=-1;float dist=1e9;for(size_t j=0;j<kUnitCapacity;j++){const auto&v=units[j];float ahead=(v.x-u.x)*(u.side?-1:1);float gap=absolute(v.x-u.x);if(v.used&&v.side!=u.side&&v.animation.state!=AnimState::Death&&ahead>=-8&&gap<dist){target=j;dist=gap;}}
   static constexpr int ranges[]={95,82,27,23,120,145,105};float range=ranges[u.attack]*(1+.06f*u.weaponLevel+(!u.side?.06f*settings.technology[0]:0));float base=u.side?80.f:1120.f;bool nearBase=absolute(base-u.x)<=range;
   if((target>=0&&dist<=range)||nearBase){if(!u.cooldown){u.target=target>=0&&dist<=range?target:-1;u.targetX=u.target>=0?units[u.target].x:base;u.hits=0;u.animation.restart(AnimState::Attack);}else u.animation.enter(AnimState::Idle);}
   else {u.animation.enter(AnimState::Move);u.x+=(u.side?-1.f:1.f)*(kUnits[u.catalogIndex].speed+u.frame*5+(!u.side?settings.technology[2]*3:0))*(float(dt)/1000.f);u.x=clampf(u.x,50,1150);}
  }
  finish();
 }
 bool claimReward(SaveData&save){if(!done||rewardClaimed_)return false;rewardClaimed_=true;int64_t total=int64_t(save.credits)+salvage+(won?stage.reward:0);save.credits=total>1000000000?1000000000:int32_t(total);if(won&&stage.id==save.unlocked&&save.unlocked<kStageCount)save.unlocked++;sealSave(save);return true;}
};
}
