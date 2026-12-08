// Shared Combat/Progression code compiled freestanding to WebAssembly.
#include "../runtime/Combat.h"
#include "../runtime/Progression.h"
#include "../runtime/StoryData.h"
#include "../runtime/Travel.h"
#include "../runtime/Campaign.h"
#include "../runtime/Play.h"
#include "../runtime/Title.h"
#include "../runtime/Settings.h"
extern "C" void*memset(void*p,int v,size_t n){auto*q=(volatile unsigned char*)p;for(size_t i=0;i<n;i++)q[i]=v;return p;}
extern "C" void*memcpy(void*d,const void*s,size_t n){auto*a=(volatile unsigned char*)d;auto*b=(const volatile unsigned char*)s;for(size_t i=0;i<n;i++)a[i]=b[i];return d;}
extern "C" void*memmove(void*d,const void*s,size_t n){auto*a=(volatile unsigned char*)d;auto*b=(const volatile unsigned char*)s;if(a<b)for(size_t i=0;i<n;i++)a[i]=b[i];else for(size_t i=n;i;i--)a[i-1]=b[i-1];return d;}
using namespace chaos;
namespace {
SaveData saved;Combat game;bool practice=false;title::Menu titleMenu;play::Streak streak;play::BattleCues cues;uint16_t unlockedAtStart=1;
// 出撃ごとに乱数の種を変える（CoreS3 は millis() で毎回違う）。最初の出撃は従来と同じ種なので、試験の 1 回目は再現する。
// 以前は作戦ごとに固定で、自動出撃で負けた作戦は何度出ても同じ負けを繰り返した（作戦 49 の物語の通し試験）。
uint32_t sorties=0;
story::Save narrative=story::initialSave();story::Player dialogue;nav::Save navigation=nav::initial();nav::Journey journey;
// 設定（runtime/Settings.h。CoreS3 と同じ項目・同じ保存の形）。ブラウザは明るさ・傾き・ランチャーを持たない（caps 0）
settings::Menu config;uint8_t configBytes[settings::kBytes];bool configStoryChanged=false;
// 文字送り・自動送りは物語の保存（narrative）が正。設定で変えたときだけそちらへ書く
void configToStory(){uint8_t ms=settings::textSpeedLevel(narrative.textSpeed)!=config.data.textSpeed?settings::kTextSpeedMs[config.data.textSpeed]:narrative.textSpeed;if(ms==narrative.textSpeed&&narrative.autoMode==config.data.autoAdvance)return;narrative.textSpeed=ms;narrative.autoMode=config.data.autoAdvance;story::seal(narrative);configStoryChanged=true;}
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
// 設定。settingsAddress の settingsBytes バイトが保存の受け渡し口（localStorage の中身をここへ写して settingsRestore、settingsStore の後ここから読む）。
// item は settings::Item の番号、settingsPress の戻り値は settings::Action の番号。
uint32_t settingsAddress(){return (uintptr_t)configBytes;}uint32_t settingsBytes(){return settings::kBytes;}
void settingsOpen(){config.mirrorStory(narrative.textSpeed,narrative.autoMode);config.open(0);}
int settingsRestore(int n){bool ok=settings::decode(configBytes,n<0?0:n>int(settings::kBytes)?settings::kBytes:size_t(n),config.data);config.dirty=false;settingsOpen();return ok;}
int settingsStore(){settings::encode(config.data,configBytes);config.dirty=false;return settings::kBytes;}
int settingsValue(int item){return item>=0&&item<int(settings::Item::Count)?config.value(settings::Item(item)):-1;}
int settingsVisible(int item){return item>=0&&item<int(settings::Item::Count)&&config.visible(settings::Item(item));}
int settingsSet(int item,int value){if(item<0||item>=int(settings::Item::Count)||!config.set(settings::Item(item),value))return 0;configToStory();return 1;}
int settingsPress(int item,int dir){if(item<0||item>=int(settings::Item::Count))return 0;settings::Action a=config.press(settings::Item(item),dir);if(a==settings::Action::Changed||a==settings::Action::ResetDone)configToStory();return int(a);}
int settingsDirty(){return config.dirty;}int settingsResetArm(){return config.resetArm;}void settingsDisarm(){config.resetArm=0;}
int settingsTextSpeedMs(){return narrative.textSpeed;}
// 設定が物語の保存を書き換えたか（1 回読むと消える。ブラウザはこのとき物語の保存を localStorage へ書く）
int settingsStoryChanged(){bool c=configStoryChanged;configStoryChanged=false;return c;}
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
int selectDrillStage(int id){return drillStage(id>=1&&id<=kStageCount?uint16_t(id):0);}
int startStage(int id,int training){if(id<1||id>100||!training&&id>saved.unlocked)return 0;SaveData session=saved;practice=training;if(practice){session.baseLevel=4;session.fortressLevels[session.fortress]=4;for(size_t i=0;i<10;i++)session.armor[i]=session.frame[i]=session.weaponLevel[i]=3;sealSave(session);}const auto stage=practice?drillFormation(kStages[id-1]):kStages[id-1];int ok=game.start(session,stage,17+id*971+sorties++*7919u,practice);if(ok){cues.start();unlockedAtStart=saved.unlocked;}if(ok&&practice)game.energy=9999;game.autoMode=false;return ok;}
void tick(int dt){if(dt<0)return;game.update(dt);if(!practice&&game.claimReward(saved))streak.record(game.won,false);}
// 遊びの手触り（runtime/Play.h。CoreS3 と同じ判定）
int playFirstAppearance(int stage){return play::firstAppearance(uint16_t(stage));}
int playCues(){return cues.poll(game);}
int playFirstClear(){return !practice&&game.done&&game.won&&play::firstClear(game.stage.id,unlockedAtStart);}
int playStreak(){return streak.wins;}
void playAbandon(){if(!game.done)streak.abandon(practice);}
int playGrade(){return practice?0:play::grade(game.won,game.ownHp,game.ownMaxHp,game.stats.deployed,game.stats.lost);}
int playCanUpgrade(){return play::canUpgrade(saved);}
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
