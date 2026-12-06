// Shared Combat/Progression code compiled freestanding to WebAssembly.
#include "../runtime/Combat.h"
#include "../runtime/Progression.h"
#ifdef CHAOS_DEMO
#include "../runtime/demo/StoryData.h"  // 20 分デモの版の物語の表（CoreS3 の CHAOS_DEMO と同じ）
#include "../runtime/Demo.h"
#else
#include "../runtime/StoryData.h"
#endif
#include "../runtime/Travel.h"
#include "../runtime/Campaign.h"
#include "../runtime/Title.h"
extern "C" void*memset(void*p,int v,size_t n){auto*q=(volatile unsigned char*)p;for(size_t i=0;i<n;i++)q[i]=v;return p;}
extern "C" void*memcpy(void*d,const void*s,size_t n){auto*a=(volatile unsigned char*)d;auto*b=(const volatile unsigned char*)s;for(size_t i=0;i<n;i++)a[i]=b[i];return d;}
extern "C" void*memmove(void*d,const void*s,size_t n){auto*a=(volatile unsigned char*)d;auto*b=(const volatile unsigned char*)s;if(a<b)for(size_t i=0;i<n;i++)a[i]=b[i];else for(size_t i=n;i;i--)a[i-1]=b[i-1];return d;}
using namespace chaos;
namespace {
#ifdef CHAOS_DEMO
demo::Run demoRun;char demoText[160];
#endif
SaveData saved;Combat game;bool practice=false;title::Menu titleMenu;
story::Save narrative=story::initialSave();story::Player dialogue;nav::Save navigation=nav::initial();nav::Journey journey;
struct ViewUnit{uint32_t used,key,index,side,attack,state,pose,localFrame,elapsed,boss,slot,armor,frame,weaponLevel;float x,hp,maxHp,targetX;uint32_t cooldown,flash;};
static_assert(sizeof(ViewUnit)==80,"browser unit ABI");ViewUnit view[kUnitCapacity];
struct ViewEvent{uint32_t type,key,attack,side;float x;int32_t value;};ViewEvent events[64];
struct ViewProjectile{uint32_t used;float x,targetX;uint32_t remaining,side,attack;};ViewProjectile projectiles[kProjectileCapacity];
}
extern "C" {
void navInitialize(){navigation=nav::initial(saved.unlocked);int p=nav::planetOf(navigation.currentStage);if(nav::baseAllowed(p,saved.fortress)){navigation.bases[p]=saved.fortress;nav::seal(navigation);}}
uint32_t navSaveAddress(){return (uintptr_t)&navigation;}uint32_t navSaveBytes(){return sizeof navigation;}
int navRestore(){if(nav::valid(navigation))return 1;navInitialize();return 0;}
int navBegin(int target){return target>=1&&target<=100&&journey.begin(navigation,target,saved.unlocked);}
void navTick(int dt){if(dt>=0)journey.update(dt);}void navSkip(){journey.skip();}void navCancel(){journey.cancel();}
int navChooseBase(int planet,int base){if(planet<0||planet>=8||base<0||base>=10||!nav::baseAllowed(planet,base)||journey.active())return 0;navigation.bases[planet]=base;nav::seal(navigation);return 1;}
int navBaseAt(int planet){return planet>=0&&planet<8?navigation.bases[planet]:0;}
int navMetric(int field){int from=nav::planetOf(journey.from()),to=nav::planetOf(journey.target());switch(field){case 0:return journey.active();case 1:return int(journey.phase());case 2:return journey.progress();case 3:return journey.from();case 4:return journey.target();case 5:return navigation.currentStage;case 6:return from;case 7:return to;case 8:return nav::planets[from].star;case 9:return nav::planets[to].star;case 10:return navigation.bases[to];case 11:return journey.age();case 12:return journey.legIndex();case 13:return journey.legCount();case 14:return journey.arrived();case 15:return journey.pose().overall;case 16:return journey.pose().route;case 17:return journey.pose().craft;case 18:return journey.pose().drive;case 19:return int(journey.pose().stars);case 20:return int(journey.pose().road);case 21:return int(journey.pose().clock);case 22:return journey.pose().ship;case 23:return journey.pose().glow;default:return 0;}}
uint32_t storySaveAddress(){return (uintptr_t)&narrative;}
uint32_t storySaveBytes(){return sizeof narrative;}
int storyRestore(){if(story::valid(narrative))return 1;narrative=story::initialSave();return 0;}
int storySeen(int id){return id>=0&&story::seen(narrative,id);}
int storyStart(int id,int replay){return id>=0&&id<816&&dialogue.start(story::find(id),narrative,replay);}
void storyTick(int dt){if(dt>=0)dialogue.update(dt);}
void storyNext(){dialogue.next();}
int storySkip(){return dialogue.skip();}
void storyCancel(){dialogue.cancel();}
// 物語の公開範囲と章の流れ（runtime/Campaign.h。CoreS3 と同じ判定）
int storyReleased(int stage){return story::released(stage);}int storyReleasedThrough(){return story::kReleasedThrough;}int storyOpensChapter(int stage){return story::opensChapter(stage);}int storyClosesChapter(int stage){return story::closesChapter(stage);}int storyContinueStage(int unlocked){return story::continueStage(unlocked);}
void storyAuto(int enabled){narrative.autoMode=enabled?1:0;story::seal(narrative);}
int storyMetric(int field){switch(field){case 0:return dialogue.active();case 1:return dialogue.index();case 2:return dialogue.visibleBytes();case 3:return dialogue.mouth();case 4:return dialogue.eye();case 5:return dialogue.completeText();case 6:return narrative.autoMode;case 7:return dialogue.cg();default:return 0;}}
#ifdef CHAOS_DEMO
// 20 分デモ（runtime/Demo.h。流れと戦闘の尺の判定は CoreS3 と同じ物。JS は呼ぶだけ）。保存は一切しない。
void demoBegin(int from){demoRun.begin(uint8_t(from<0?0:from));}void demoMenu(){demoRun.menu();}
int demoPhase(){return int(demoRun.phase());}int demoStep(){return demoRun.step();}int demoStepCount(){return demo::kStepCount;}
void demoTitleCallDone(){demoRun.titleCallDone();}void demoPrologueDone(){demoRun.prologueDone();}void demoStepDone(){demoRun.stepDone();}void demoFinaleDone(){demoRun.finaleDone();}
int demoStepInfo(int field,int index){const auto&s=demo::steps[index>=0&&index<demo::kStepCount?index:demoRun.step()];switch(field){case 0:return s.stage;case 1:return s.fortress;case 2:return int(s.bossAtMs);case 3:return int(s.endAtMs);case 4:return int(s.holdMs);default:return 0;}}
// 文字列を共有の置き場へ写してその番地を返す。kind: 0 タイトルコール曲 1 タイトル曲 2 序章曲 3 終幕曲 4 作戦の曲 5 作戦の大型機の曲 6 作戦の題 7 声の path（a=場面 id, b=行）
uint32_t demoString(int kind,int a,int b){const char*src="";switch(kind){case 0:src=demo::kTitleCallBgm;break;case 1:src=demo::kTitleBgm;break;case 2:src=demo::kPrologueBgm;break;case 3:src=demo::kFinaleBgm;break;
  case 4:src=demo::steps[a>=0&&a<demo::kStepCount?a:0].bgm;break;case 5:src=demo::steps[a>=0&&a<demo::kStepCount?a:0].boss;break;case 6:src=demo::steps[a>=0&&a<demo::kStepCount?a:0].title;break;
  case 7:{const auto*v=demo::voice(uint16_t(a),uint16_t(b));src=v&&v->path?v->path:"";break;}default:break;}
 size_t n=0;while(src&&src[n]&&n<sizeof demoText-1){demoText[n]=src[n];n++;}demoText[n]=0;return (uintptr_t)demoText;}
int demoVoiceMs(int scene,int line){const auto*v=demo::voice(uint16_t(scene),uint16_t(line));return v&&v->path?int(v->ms):0;}
// いまの作戦の戦闘を始める（CoreS3 の startBattle と同じ: デモのデッキ・演習の装備・オートで出撃）
int demoBattle(){const auto&s=demoRun.current();SaveData session=saved;if(s.fortress<10)session.fortress=s.fortress;session.unlocked=100;session.baseLevel=4;session.fortressLevels[session.fortress]=4;
 for(size_t i=0;i<kDeckSize;i++){session.armor[i]=session.frame[i]=session.weaponLevel[i]=3;session.deck[i]=demo::deck[i];session.weapon[i]=255;}sealSave(session);
 practice=true;int ok=game.start(session,kStages[s.stage-1],17+s.stage*971);if(ok){game.energy=9999;game.autoMode=true;game.storyMode=true;}return ok;}
void demoTick(int dt){if(dt<0)return;if(demoRun.phase()==demo::Phase::Sortie)demo::pace(game,demoRun.current());game.update(dt);}
#endif
void initialize(){saved=defaultSave();game.start(saved,kStages[0],17);}
// タイトル画面（runtime/Title.h。CoreS3 と同じ判定）。titleSelect などの戻り値は title::Action の番号。
void titleOpen(){titleMenu.open(saved);}int titleCursor(){return titleMenu.cursor;}int titleConfirming(){return titleMenu.confirming;}
int titleEnabled(int item){return item>=0&&item<title::kItems&&titleMenu.enabled(title::Item(item),saved);}int titleHasProgress(){return title::hasProgress(saved);}int titleContinueStage(){return title::continueStage(saved);}
void titleMove(int dir){titleMenu.move(dir,saved);}int titleSelect(int item){return item<0||item>=title::kItems?0:int(titleMenu.select(title::Item(item),saved));}int titleChoose(){return int(titleMenu.choose(saved));}int titleAnswer(int yes){return int(titleMenu.answer(yes!=0));}
// はじめから: 新しい進行。前の進行を写して残すのは呼ぶ側（ブラウザは localStorage の別の鍵）。
void newGame(){saved=defaultSave();navInitialize();game.start(saved,kStages[0],17);}
uint32_t saveAddress(){return (uintptr_t)&saved;}uint32_t saveBytes(){return sizeof saved;}
int restoreSave(){if(validDeck(saved))return 1;saved=defaultSave();return 0;}
int setting(int field,int index){if(index<0||index>=10)index=0;switch(field){case 0:return saved.unlocked;case 1:return saved.credits;case 2:return saved.fortress;case 3:return saved.baseLevel;case 4:return saved.deck[index];case 5:return saved.weapon[index];case 6:return saved.armor[index];case 7:return saved.frame[index];case 8:return saved.weaponLevel[index];case 9:return saved.technology[index%3];case 10:return saved.activeTech;case 11:return saved.fortressLevels[index];default:return 0;}}
int chooseFortress(int type){return type>=0&&type<10&&setFortress(saved,type);}int chooseUnit(int slot,int key){return slot>=0&&setDeckSlot(saved,slot,key);}int chooseWeapon(int slot,int attack){return slot>=0&&setWeapon(saved,slot,attack);}int buyUpgrade(int category,int slot){return upgrade(saved,category,slot);}
void chooseTech(int tech){if(tech>=0&&tech<3){saved.activeTech=tech;sealSave(saved);}}
int startStage(int id,int training){if(id<1||id>100||!training&&id>saved.unlocked)return 0;SaveData session=saved;practice=training;if(practice){session.baseLevel=4;session.fortressLevels[session.fortress]=4;for(size_t i=0;i<10;i++)session.armor[i]=session.frame[i]=session.weaponLevel[i]=3;sealSave(session);}int ok=game.start(session,kStages[id-1],17+id*971);if(ok&&practice)game.energy=9999;game.autoMode=false;return ok;}
void tick(int dt){if(dt<0)return;game.update(dt);if(!practice)game.claimReward(saved);}
void storyBattle(int enabled){game.storyMode=!practice&&enabled;}
int deploy(int slot){return slot>=0&&game.deploy(slot);}int boost(){return game.boost();}int activate(int type){return type>=0&&type<5&&game.activate(BaseAbility(type));}void toggleAuto(){game.autoMode=!game.autoMode;}
float metric(int i){switch(i){case 0:return game.ownHp;case 1:return game.enemyHp;case 2:return game.energy;case 3:return game.incomeLevel;case 4:return game.elapsed;case 5:return game.done;case 6:return game.won;case 7:return game.abilityActive;case 8:return int(game.ability);case 9:return game.abilityElapsed();case 10:return game.abilityCooldown;case 11:return game.shieldMs;case 12:return game.settings.baseLevel;case 13:return game.stage.id;case 14:return game.settings.fortress;case 15:return game.stage.fortress;case 16:return game.stage.fortressLevel;case 17:return game.salvage;case 18:return game.activeCount();case 19:return game.autoMode;case 20:return game.stage.baseHp;case 21:return game.stage.background;case 22:return game.stage.faction;case 23:return game.abilityTarget;case 24:return game.settings.activeTech;case 25:return game.settings.technology[game.settings.activeTech];case 26:return game.ownMaxHp;default:return 0;}}
int deployError(){return int(game.lastDeployError);}
int sideUnits(int side){return side==0||side==1?int(game.sideUnits(side)):0;}
uint32_t battleStat(int i){const auto&s=game.stats;switch(i){case 0:return s.deployed;case 1:return s.lost;case 2:return s.kills;case 3:return s.bossKills;case 4:return s.spentEnergy;case 5:return s.earnedEnergy;case 6:return s.boosts;case 7:return s.abilities;case 8:return s.blockedEnemySpawns;case 9:return s.blockedDeploys;case 10:return s.whiffs;case 11:return s.retargets;case 12:return s.peakUnits;default:return 0;}}
int deckCooldown(int slot){return slot>=0&&slot<10?game.deckCooldown[slot]:0;}
uint32_t unitAddress(){for(size_t i=0;i<64;i++){auto&u=game.units[i];view[i]={u.used,uint32_t(u.used?combatUnit(u.catalogIndex).key:kNoKey),u.catalogIndex,u.side,u.attack,uint32_t(u.animation.state),u.animation.pose(),u.animation.localFrame(),u.animation.elapsed,u.boss,u.slot,u.armor,u.frame,u.weaponLevel,u.x,u.hp,u.maxHp,u.targetX,u.cooldown,u.flash};}return (uintptr_t)view;}
int drainEvents(){int n=0;Event e;while(n<64&&game.popEvent(e)){events[n++]={uint32_t(e.type),e.key,e.attack,e.side,e.x,e.value};}return n;}uint32_t eventAddress(){return (uintptr_t)events;}
uint32_t projectileAddress(){for(size_t i=0;i<24;i++){auto&p=game.projectiles[i];projectiles[i]={p.used,p.x,p.targetX,p.remaining,p.side,p.attack};}return (uintptr_t)projectiles;}
}
