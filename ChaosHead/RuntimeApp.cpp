#include <M5Unified.h>
#include <esp_arduino_version.h>
#include "../runtime/Combat.h"
#include "../runtime/Progression.h"
#include "../runtime/Play.h"
#include "../runtime/LoadProgress.h"
#include "Storage.h"
#include "SaveStore.h"
#include "AudioBank.h"
#include "Ui.h"
#include "Renderer.h"
#include "Redesign.h"
#include "Perf.h"
#include "Opt.h"
#include "Present.h"
#include "Tilt.h"
#include "StoryUI.h"
#include "../runtime/StoryAudio.h"
#include "ArcIndexUI.h"
#include "FactionArtUI.h"
#include "StoryPerf.h"
#include "StoryFlow.h"
#include "TitleScreen.h"
#include "SettingsScreen.h"
#include "SdRemote.h"
#ifdef CHAOS_LAUNCHER
#include "launcher_shim.h"
#endif
static_assert(ESP_ARDUINO_VERSION_MAJOR==3&&ESP_ARDUINO_VERSION_MINOR==3&&ESP_ARDUINO_VERSION_PATCH==13,"ChaosHead requires Arduino-ESP32 3.3.13");
namespace {
using namespace chaos;
#include "Version.h"
constexpr const char*kFirmwareVersion=CHAOS_VERSION;
device::StoryUI storyPlayer;device::StoryPerf storyPerf;bool storyEnabled=true,storyImportant=false,storyOutcome=false,transitChecked=false,endingReplay=false;
// Prisma の Arc Index（関節つきの姿勢の絵を戦闘の間だけ PSRAM に持つ）
device::ArcIndexUI arcIndex;
device::FactionArtUI factionArt;
// 章の扉と終わり・航行（判定は runtime/Campaign.h、ブラウザと共通）。rehearsal はシリアルの試験用: 保存を書かず、解放範囲を仮に広げ、演習の装備で戦う
device::ChapterCard chapterCard;device::Voyage voyage;bool chapterClosed=false,rehearsal=false;uint16_t rehearsalUnlocked=0;
device::Storage storage;device::SaveStore saveStore;device::AudioBank audio(storage);M5Canvas canvas(&M5.Display);device::Renderer renderer(storage,canvas);Combat battle;SaveData save;chaos::play::Streak streak;chaos::play::BattleCues cues;uint16_t unlockedAtStart=1;device::Presenter presenter(canvas);device::Tilt tilt;
enum class Screen:uint8_t{Hangar,Deck,Equipment,Battle,Diagnostics,Redesign,Travel,Title,Settings};device::RedesignTrial trial;Screen screen=Screen::Hangar;device::TitleScreen titleScreen;bool forceOpening=false;
// bench / soak の状態（シリアルの bench・soak コマンドが使う。実プレイでは None）
enum class TestMode:uint8_t{None,Bench,Soak};
struct TestState{TestMode mode=TestMode::None;uint32_t startMs=0,endMs=0,lastReportMs=0,battleStartMs=0,doneAtMs=0,battles=0;uint16_t stage=1;uint8_t ability=0;uint32_t lcdChecks=0,lcdBad=0;size_t lcdWorst=0;} test;
uint16_t selectedStage=1,friendly[200]{};size_t friendlyCount=0,rosterPage=0,slot=0,deckPage=0;int factionFilter=-1;BaseAbility selectedAbility=BaseAbility::Artillery;
bool ready=false,practice=false,diagOverlay=false,presentSkip=false,diagFromSettings=false;float camera=0;int forceHud=0;uint32_t lastIntervalUs=0,frameNo=0,fixedSeed=0,lastFrame=0,lastFrameUs=0,workUs=0,loadMs=0,manualCameraUntil=0,imageReadsAtBattle=0,frameCapMs=33;char banner[64]="";
constexpr size_t kDeckPages=(kDeckSize+3)/4;
const char*attackName[]={"Beam","MG","Sword","Ram","Missile","Rail","Finisher"};const char*baseNames[]={"ART","SHLD","SALVO","PART","B-H"};
void message(const char*s){snprintf(banner,sizeof banner,"%s",s);}
ui::Kit kit{canvas};using ui::Tone;
void text(int x,int y,const char*s,uint16_t color=ui::kInk,int size=1){kit.label(x,y,s,color,size);}
void button(int x,int y,int w,int h,const char*label,Tone tone=Tone::Normal){kit.button(x,y,w,h,label,tone);}
bool inside(int x,int y,int bx,int by,int w,int h){return x>=bx&&x<bx+w&&y>=by&&y<by+h;}
uint16_t unlockedNow(){return rehearsal&&rehearsalUnlocked?rehearsalUnlocked:save.unlocked;}
void persist(){if(rehearsal)return;if(!saveStore.store(save))message("SAVE FAILED / ORIGINAL PRESERVED");}
uint8_t effectiveAttack(size_t i){int n=unitIndex(save.deck[i]);return n<0?0:save.weapon[i]==255?kUnits[n].attack:save.weapon[i];}
void prepareHangar(){endingReplay=false;arcIndex.release();factionArt.release();storyPlayer.clear();if(voyage.active())voyage.cancel();trial.release();audio.stop();storage.images.clear();renderer.flushRle();storage.prepareFortress(save.fortress,save.baseLevel,0);forceOpening=false;screen=Screen::Hangar;}
void filtered(){friendlyCount=0;for(size_t i=0;i<kCatalogCount;i++)if(!kUnits[i].side&&(factionFilter<0||kUnits[i].faction==factionFilter))friendly[friendlyCount++]=i;if(rosterPage>=(friendlyCount+3)/4)rosterPage=0;}
void prepareRoster(){storage.images.clear();renderer.flushRle();for(size_t i=0;i<4;i++){size_t j=rosterPage*4+i;if(j<friendlyCount){auto&d=kUnits[friendly[j]];storage.prepareUnit(d.key,d.attack,0);}}}
void enterDeck(){audio.stop();screen=Screen::Deck;filtered();prepareRoster();}
bool bossMusic=false;
uint16_t appliedSceneAudio=65535;

void prepareStoryAudio(int faction,uint16_t stage,bool opening,bool replay=false){
 int16_t tracks[4]{};
 size_t count=0;
 for(const auto& cue:story::audioCues){
  const auto* scene=story::find(cue.scene);
  if(!scene||cue.track<0)continue;
  const bool use=replay?(cue.scene==796||cue.scene==798):
   (faction<0?(scene->trigger==story::Trigger::Transit&&scene->stage==stage):
    ((scene->stage==stage&&scene->trigger!=story::Trigger::Transit)||(opening&&cue.scene==800)));
  if(!use)continue;
  bool duplicate=false;
  for(size_t i=0;i<count;i++)duplicate|=tracks[i]==cue.track;
  if(!duplicate&&count<4)tracks[count++]=cue.track;
 }
 audio.prepare(faction,tracks,count);
 appliedSceneAudio=65535;
}

void updateAudio(){
 if(screen!=Screen::Battle&&!storyPlayer.active())return;
 device::Timed t(device::PsAudio);
 const auto id=storyPlayer.activeSceneId();
 if(id!=appliedSceneAudio){
  const auto* cue=story::audioCue(id);
  if(cue){
   audio.select(cue->track);
   if(cue->effect)audio.play(cue->effect);
  }else if(id==65535&&screen==Screen::Battle&&!battle.done){
   audio.select(battle.stage.faction*5+(bossMusic?3:1));
  }
  appliedSceneAudio=id;
 }
 audio.update();
}

// ---- 戦闘の前の読み込みの進み具合（配分と間引きは runtime/LoadProgress.h。読む順番と中身は変えない）----
// 航行から着いたとき（landing）: 航行の画面のまま、進み具合で要塞を進める。それ以外: LOADING の板に細い帯を足す。
// 描き直しは Pacer が間引く（80ms・2%・描き直しの合計は読み込みの 1 割以内）。診断の画面と status に load / paint を出す。
chaos::load::Meter loadMeter;chaos::load::Pacer loadPacer;bool loadLanding=false;int loadBar=0;uint32_t loadPaintMs=0,loadFrames=0;
void paintLoad(bool last){
 const uint16_t p=loadMeter.permille();const uint32_t t0=micros();if(!loadPacer.due(t0,p,last))return;
 if(loadLanding){voyage.land(p);voyage.draw(canvas,renderer,save);presenter.push();presenter.settle();} // 転送の終わりまでを描き直しの時間に数える
 else{int w=ui::loadBarWidth(p);if(w>loadBar){M5.Display.fillRect(ui::kLoadBarX+loadBar,ui::kLoadBarY,w-loadBar,ui::kLoadBarH,ui::kSand);loadBar=w;}} // 伸びた分だけ画面へ直接塗る
 const uint32_t t1=micros();loadPacer.painted(t1,t1-t0,p);
}
void loadedBytes(size_t n){loadMeter.add(uint32_t(n));paintLoad(false);}
void startBattle(bool training,uint16_t stageOverride=0,bool landing=false){
 arcIndex.release();factionArt.release();
 if(!landing&&voyage.active())voyage.cancel(); // 航行の途中から直接入る道（シリアルの battle など）: 乗り物の絵を戦闘へ持ち込まない
 audio.stop();
 if(landing){
  // 画面に出ている自軍の要塞の絵だけ残す（戦闘でも同じ絵を使うので、置き場の使う量は増えない）。乗り物の絵は beginLoading が解放する
  storage.images.retain(chaos::AssetKind::Fortress,uint16_t(save.fortress*20),uint16_t(save.fortress*20+9));renderer.flushRle();
  voyage.beginLoading();presenter.settle();voyage.draw(canvas,renderer,save);presenter.push();presenter.settle();
 }else{
  storage.images.clear();renderer.flushRle();ui::loadingPlate(canvas);presenter.settle();canvas.pushSprite(0,0);presenter.invalidate();
 }
 uint32_t start=millis();
 uint16_t stageId=stageOverride?stageOverride:training?5:selectedStage;practice=training;storyPlayer.enabled=!training&&storyEnabled&&chaos::story::released(stageId);storyImportant=storyOutcome=chapterClosed=false;auto c=storage.stage(stageId);SaveData session=save;if(training||rehearsal){session.baseLevel=4;session.fortressLevels[session.fortress]=4;for(size_t i=0;i<kDeckSize;i++)session.armor[i]=session.frame[i]=session.weaponLevel[i]=3;sealSave(session);}
 {using chaos::load::Step;loadMeter.begin(chaos::load::plan(session,c,storyPlayer.enabled,forceOpening||!storyPlayer.openingSeen(),storage.mounted,storage.manifestReady));loadPacer.begin(micros());loadLanding=landing;loadBar=0;device::loadWatch.fn=loadedBytes;
 loadMeter.enter(Step::Story);if(storyPlayer.enabled)storyPlayer.prepare(stageId,forceOpening||!storyPlayer.openingSeen());else storyPlayer.clear();
 loadMeter.enter(Step::Images);storage.prepare(session,c);
 loadMeter.enter(Step::ArcIndex);arcIndex.preload(session,storage.mounted);
 loadMeter.enter(Step::FactionArt);factionArt.preload(c,storage.mounted);bossMusic=false;
 loadMeter.enter(Step::Audio);if(storyPlayer.enabled)prepareStoryAudio(c.faction,stageId,forceOpening||!storyPlayer.openingSeen());else audio.prepare(c.faction);
 device::loadWatch.fn=nullptr;loadMeter.finish();paintLoad(true); // 100% = 着地の絵（1 割の枠に収まるときだけ描く）
 loadPaintMs=loadPacer.paintUs/1000;loadFrames=loadPacer.frames;
 // 到着: 航行を閉じて到着の作戦を保存する（従来どおり、戦闘を始められなくても到着は残る）。読み込み中に描いた分の写しを捨てて従来と同じ状態から戦闘へ
 if(landing){voyage.finishLoading();renderer.flushRle();}}
 storage.images.lock(true);if(!battle.start(session,c,fixedSeed?fixedSeed:(millis()|1))){message("INVALID STAGE / DECK");prepareHangar();return;}battle.storyMode=storyPlayer.enabled;if(training||rehearsal)battle.energy=9999;cues.start();unlockedAtStart=save.unlocked;
 loadMs=millis()-start;imageReadsAtBattle=storage.images.readCount;camera=0;deckPage=0;selectedAbility=BaseAbility::Artillery;screen=Screen::Battle;banner[0]=0;lastFrame=millis();lastFrameUs=micros();if(test.mode!=TestMode::Soak)device::perf().reset();if(!training&&chaos::play::firstAppearance(stageId)){snprintf(banner,sizeof banner,"FIRST CONTACT: %s",chaos::play::factionShort(c.faction));}{bool opening=forceOpening;forceOpening=false;if(storyPlayer.enabled){if(opening||!storyPlayer.openingSeen())storyPlayer.play(8);else if(!storyPlayer.play(0))storyPlayer.play(1);}}
}
// 出撃（ブラウザの start と同じ順）: 公開中の章なら 章の扉（最初の作戦）→ 航行 → 戦闘。公開範囲の外は物語なしの戦闘。
void beginTravel(uint16_t stage){
 if(!voyage.start(stage,unlockedNow(),save.fortress)){startBattle(false,stage);return;}
 audio.stop();storage.images.clear();renderer.flushRle();uint8_t from=voyage.baseAt(chaos::nav::planetOf(voyage.journey().from())),to=voyage.baseAt(chaos::nav::planetOf(stage));
 storage.prepareFortress(from,save.fortressLevels[from],0);if(to!=from)storage.prepareFortress(to,save.fortressLevels[to],0);voyage.loadArt();selectedStage=stage;storyPlayer.clear();storyPlayer.enabled=true;transitChecked=false;screen=Screen::Travel;
}
void sortie(uint16_t stage,bool afterCard=false){
 selectedStage=stage;if(!storyEnabled||!chaos::story::released(stage)){startBattle(false,stage);return;}
 if(!afterCard&&chaos::story::opensChapter(stage)){chapterCard.open(stage,false);return;}
 beginTravel(stage);
}
// 到着: 着いた惑星の現地基地に乗り換えてから出撃（ブラウザの tickTravel と同じ）
// 呼ばれるのは着地の始まり（voyage.landingReady）。残りの走りは startBattle の読み込みが進め、読み込みの終わりで到着を保存する
void arrive(){uint16_t target=voyage.target();uint8_t base=voyage.baseAt(chaos::nav::planetOf(target));bool changed=base!=save.fortress&&setFortress(save,base);if(changed)persist();startBattle(false,target,true);if(changed&&screen==Screen::Battle)snprintf(banner,sizeof banner,"LOCAL BASE: FORTRESS %02u",unsigned(base+1));}
// ---- 設定（描画と保存は SettingsScreen.h・並ぶ項目と値の変わり方は runtime/Settings.h。ブラウザと共通）----
device::SettingsScreen settingsScreen;Screen settingsReturn=Screen::Hangar;uint8_t appliedBrightness=3;
uint8_t settingsCaps(){
#ifdef CHAOS_LAUNCHER
 return chaos::settings::kCapDevice|chaos::settings::kCapLauncher;
#else
 return chaos::settings::kCapDevice;
#endif
}
// 設定の値を機器へ反映する。初期値（音量 6・明るさ 3・感度 2）は従来の固定値と同じなので、変えなければ何も変わらない
void applySettings(){
 const auto&d=settingsScreen.menu.data;tilt.on=d.tilt;tilt.sens=d.tiltSens;tilt.offset=d.tiltOffsetMilli*.001f;storyEnabled=d.story;diagOverlay=d.showLoad;audio.setLevels(d.bgm,d.sfx);
 static constexpr uint8_t kBrightness[chaos::settings::kBrightnessLevels+1]={0,40,80,127,180,255}; // 3 = M5GFX の既定（127）
 if(d.brightness!=appliedBrightness){appliedBrightness=d.brightness;M5.Display.setBrightness(kBrightness[d.brightness]);}
}
// 設定を NVS（chaoscfg）へ。文字送り・自動送りは物語の保存（chaosstory）が正なので、変えたときだけそちらへ書く
void saveSettings(){
 auto&m=settingsScreen.menu;bool speed=chaos::settings::textSpeedLevel(storyPlayer.textSpeedMs())!=m.data.textSpeed;
 if(speed||storyPlayer.autoMode()!=bool(m.data.autoAdvance))storyPlayer.setPrefs(speed?chaos::settings::kTextSpeedMs[m.data.textSpeed]:storyPlayer.textSpeedMs(),m.data.autoAdvance);
 if(!m.dirty)return;if(device::SettingsStore::save(m.data))m.dirty=false;else message("SETTINGS NOT SAVED");
}
// 起動時: 設定の保存が無ければ、旧い傾きの設定（chaostilt）を写す（読むだけ。次に設定を保存するまで毎回ここを通る）
void loadSettings(){
 auto&m=settingsScreen.menu;if(!device::SettingsStore::load(m.data)){tilt.load();m.data=chaos::settings::adoptLegacyTilt(tilt.on,tilt.sens,tilt.offset);}
 m.mirrorStory(storyPlayer.textSpeedMs(),storyPlayer.autoMode());m.open(settingsCaps());applySettings();
}
// 設定の画面の外（診断の画面・シリアル・格納庫の隠しボタン）で変えた値を設定へ写して保存する
void commitRuntimeSettings(){auto&m=settingsScreen.menu;m.mirrorStory(storyPlayer.textSpeedMs(),storyPlayer.autoMode());/* 会話の画面の「オート」を古い写しで上書きしない */m.data.tilt=tilt.on;m.data.tiltSens=tilt.sens;m.data.story=storyEnabled;m.setTiltOffset(tilt.offset);m.build();settingsScreen.invalidate();saveSettings();}
void prepareHangar();
void openSettings(Screen from){auto&m=settingsScreen.menu;settingsReturn=from==Screen::Title?Screen::Title:Screen::Hangar;m.mirrorStory(storyPlayer.textSpeedMs(),storyPlayer.autoMode());m.open(settingsCaps());settingsScreen.open();diagFromSettings=false;screen=Screen::Settings;}
void closeSettings(){saveSettings();diagFromSettings=false;if(settingsReturn==Screen::Title)screen=Screen::Title;else prepareHangar();}
bool calibrateTilt();
void settingsTouch(int x,int y){
 using chaos::settings::Action;using chaos::settings::Item;using Zone=device::SettingsScreen::Zone;auto&m=settingsScreen.menu;Zone z=device::SettingsScreen::hit(x,y);if(z==Zone::None)return;settingsScreen.clearNote();
 if(z==Zone::Prev){m.move(-1);return;}if(z==Zone::Next){m.move(1);return;}
 Item it=m.current();Action a=m.change(z==Zone::Down?-1:1);
 if(a==Action::Changed||a==Action::ResetDone){applySettings();if(audio.muted&&(it==Item::Bgm||it==Item::Sfx)){audio.setMuted(false);device::saveMute(false);} /* 音量を変えたら試験用の無音も解く */ if(a==Action::ResetDone)settingsScreen.note("初期値に戻しました");}
 else if(a==Action::Calibrate)settingsScreen.note(calibrateTilt()?"今の持ち方を基準にしました":"センサーを読めません");
 else if(a==Action::Diagnostics){diagFromSettings=true;screen=Screen::Diagnostics;}
 else if(a==Action::Launcher){
#ifdef CHAOS_LAUNCHER
  saveSettings();audio.stop();M5.Speaker.stop();launcher::back();
#endif
 }
 else if(a==Action::Close)closeSettings();
}
// タイトル（描画は TitleScreen.h・選べる項目と結果は runtime/Title.h）
void openTitle(){arcIndex.release();factionArt.release();storyPlayer.clear();if(voyage.active())voyage.cancel();trial.release();audio.stop();storage.images.clear();renderer.flushRle();forceOpening=false;titleScreen.open(save);screen=Screen::Title;}
// 「はじめから」: 前の進行を save2prev へ写してから新しいセーブを書き、作戦 1 へ出撃してプロローグ（シーン 800）を再生する
void startNewGame(){
 if(!rehearsal&&chaos::title::hasProgress(save)&&!saveStore.archivePrevious()){message("SAVE FAILED / ORIGINAL PRESERVED");return;}
 save=defaultSave();persist();selectedStage=1;voyage.begin(save.unlocked,save.fortress);forceOpening=true;sortie(1);
}
void titleTouch(int x,int y){
 int h=titleScreen.hit(x,y);if(h<0)return;using chaos::title::Action;Action a;
 if(titleScreen.menu.confirming)a=titleScreen.menu.answer(h==0);else a=titleScreen.menu.select(chaos::title::Item(h),save);
 if(a==Action::StartNew)startNewGame();else if(a==Action::Continue){selectedStage=chaos::title::continueStage(save);prepareHangar();}else if(a==Action::Settings)openSettings(Screen::Title);
}
void chapterDone(){if(!chapterCard.ending)sortie(chapterCard.stage,true);}
void effects(){Event e;while(battle.popEvent(e)){
 int n=unitIndex(e.key);bool organic=n>=0&&kUnits[n].organic;
 if(e.type==EventType::Attack){const char*machine[]={"beam_fire","machinegun_burst","sword_swing","ram_impact","missile_launch","rail_fire","ultimate_fire"};const char*animal[]={"organic_beam","organic_spore","organic_claw","organic_ram","organic_acid","organic_roar","organic_ultimate_fire"};audio.play(organic?animal[e.attack]:machine[e.attack]);}
 else if(e.type==EventType::Hit||e.type==EventType::Death){audio.play(e.type==EventType::Death?(organic?"organic_destroy":"unit_destroy"):(organic?"organic_hit":"unit_hit"));if(e.type==EventType::Death&&e.value)audio.play("boss_destroy",true);bool death=e.type==EventType::Death;renderer.impact(e.x,e.side?ui::kSand:ui::kRust,death);
  // 破片: 撃破は 5 個（大型機 14 個）を上へ散らす。機械は鋼と橙、生物は淡い緑。被弾は火花 2 個。
  int count=death?(e.value?14:5):2;for(auto&p:battle.particles)if(!p.life){p={e.x+float(random(-6,7)),float(death?random(126,140):134),float(random(-42,43)),float(death?random(-58,-14):random(-30,2)),uint16_t(organic?(count&1?ui::kOlive:ui::kDim):(count&1?ui::kAmber:ui::kDim)),uint16_t(death?750:220)};if(!--count)break;}}
 else if(e.type==EventType::Boss){bossMusic=true;storyPlayer.play(3);audio.boss();audio.play("boss_enter",true);}
 else if(e.type==EventType::Retreat){storyPlayer.play(7);message("CHARON RETREAT / TRACK RECORDED");}
 else if(e.type==EventType::BossPhase)audio.play("boss_phase",true);
 else if(e.type==EventType::Victory)audio.play("victory",true);
 else if(e.type==EventType::Defeat)audio.play("defeat",true);
 else if(e.type==EventType::Charge)audio.play(battle.ability==BaseAbility::Blackhole?"blackhole_charge":battle.ability==BaseAbility::Particle?"particle_charge":"ultimate_charge",true);
 else if(e.type==EventType::Fire)audio.play(battle.ability==BaseAbility::Shield?"shield_on":battle.ability==BaseAbility::Artillery?"base_artillery":battle.ability==BaseAbility::Blackhole?"blackhole_fire":battle.ability==BaseAbility::Particle?"particle_fire":"ultimate_fire",true);
 else if(e.type==EventType::UltimateImpact)audio.play(battle.ability==BaseAbility::Blackhole?"blackhole_impact":battle.ability==BaseAbility::Particle?"particle_impact":"ultimate_impact",true);
 }}
void diagnostics(int y=30,int dy=12){
 auto&p=device::perf();char b[100];const float k=.001f;auto ram=device::heapNow(MALLOC_CAP_SPIRAM),in=device::heapNow(MALLOC_CAP_INTERNAL|MALLOC_CAP_8BIT);
 snprintf(b,sizeof b,"FPS %.1f ms avg %.1f max %.1f p95 %.1f p99 %.1f",double(p.fps()),double(p.interval.avg()*k),double(p.interval.max*k),double(p.interval.pct(.95f)*k),double(p.interval.pct(.99f)*k));text(160,y,b,ui::kSand);
 float fr=p.interval.n?float(p.interval.n):1.f;snprintf(b,sizeof b,"avg ms upd %.1f drw %.1f push %.1f sd %.1f aud %.1f",double(p.secSum[0]/fr*k),double(p.secSum[1]/fr*k),double(p.secSum[2]/fr*k),double(p.secSum[3]/fr*k),double(p.secSum[4]/fr*k));text(160,y+dy,b);
 snprintf(b,sizeof b,"max ms upd %.1f drw %.1f push %.1f sd %.1f aud %.1f",double(p.secMax[0]*k),double(p.secMax[1]*k),double(p.secMax[2]*k),double(p.secMax[3]*k),double(p.secMax[4]*k));text(160,y+dy*2,b);
 snprintf(b,sizeof b,"PSRAM KiB free %u min %u big %u",unsigned(ram.free/1024),unsigned((p.psramFreeMin==SIZE_MAX?ram.free:p.psramFreeMin)/1024),unsigned(ram.largest/1024));text(160,y+dy*3,b);
 snprintf(b,sizeof b,"RAM KiB free %u min %u big %u",unsigned(in.free/1024),unsigned((p.intFreeMin==SIZE_MAX?in.free:p.intFreeMin)/1024),unsigned(in.largest/1024));text(160,y+dy*4,b);
 snprintf(b,sizeof b,"ART %u/%u KiB / %u items  SFX %u KiB",unsigned(storage.images.used()/1024),unsigned(storage.images.budget()/1024),unsigned(storage.images.count()),unsigned(audio.memory()/1024));text(160,y+dy*5,b);
 snprintf(b,sizeof b,"image SD %lu / blocked %lu",(unsigned long)(storage.images.readCount-imageReadsAtBattle),(unsigned long)storage.images.rejectedBattleReads);text(160,y+dy*6,b,(storage.images.readCount-imageReadsAtBattle)?ui::kRust:ui::kInk);
 snprintf(b,sizeof b,"audio gaps %lu / errors %lu",(unsigned long)audio.queueGaps,(unsigned long)audio.readErrors);text(160,y+dy*7,b);
 snprintf(b,sizeof b,"present %s  RLE %s %lu/%lu  cap %lu",device::Presenter::name(presenter.mode()),renderer.rleEnabled()?"on":"off",(unsigned long)renderer.rleHits,(unsigned long)renderer.rleMisses,(unsigned long)frameCapMs);text(160,y+dy*8,b);
 snprintf(b,sizeof b,"work %lu us / load %lu ms / paint %lu ms x%lu",(unsigned long)workUs,(unsigned long)loadMs,(unsigned long)loadPaintMs,(unsigned long)loadFrames);text(160,y+dy*9,b);text(160,y+dy*10,storage.status,ui::kAmber);}
const char*kEnvNames[]={"CITY","DESERT","SNOW","VOLCANO"};
const char*kFactionShort[]={"HUMAN","HUMAN","WILDLIFE","PRISM","ORBIT","VERDANT","HYBRID","IRON","CRYSTAL","ABYSS","SWARM","NULL"};
// 機体の絵を 1 体だけ描く（待機の 1 コマ目）。戦闘中は読み込み済みのリグだけを使う。
void thumb(int n,int cx,int baseline,uint8_t attack,uint8_t weaponLevel=0,uint32_t elapsed=0){Fighter p;p.used=true;p.catalogIndex=n;p.x=cx;p.attack=attack;p.weaponLevel=weaponLevel;p.animation.elapsed=elapsed;renderer.unit(p,0,0,baseline);}
// 出撃カード: 絵・枠番号・コスト・再出撃のワイプ・出せない理由（待ち秒 / 不足 E / 上限）
void deployCard(int x,size_t index){
 const int y=195,w=66,h=43;char b[16];int n=unitIndex(save.deck[index]);if(n<0){kit.plate(x,y,w,h,ui::kPanel,ui::kOff);return;}
 const auto&d=kUnits[n];uint32_t wait=battle.deckCooldown[index];bool poor=battle.energy<int(d.cost),full=battle.sideUnits(0)>=kSideLimit,ready=!wait&&!poor&&!full&&!battle.done;
 canvas.fillRect(x,y,w,h,ready?ui::kPanelHi:ui::kPanel);canvas.setClipRect(x+1,y+1,w-2,h-2);thumb(n,x+36,y+h-4,effectiveAttack(index),battle.settings.weaponLevel[index]);canvas.clearClipRect();
 if(wait){uint32_t total=1100+d.family*90;int cover=int((h-2)*(wait>total?total:wait)/total);kit.hatch(x+1,y+1,w-2,h-2-cover);canvas.fillRect(x+1,y+h-1-cover,w-2,cover,ui::kBg);canvas.drawFastHLine(x+1,y+h-1-cover,w-2,ui::kSteel);snprintf(b,sizeof b,"%u.%u",unsigned(wait/1000),unsigned(wait%1000/100));text(x+w/2,y+h-9,b,ui::kInk);}
 else if(poor){kit.hatch(x+1,y+1,w-2,h-2);snprintf(b,sizeof b,"E-%d",int(d.cost)-battle.energy);canvas.fillRect(x+1,y+h-14,w-2,11,ui::kBg);text(x+w/2,y+h-8,b,ui::kRust);}
 else if(full){kit.hatch(x+1,y+1,w-2,h-2);canvas.fillRect(x+1,y+h-14,w-2,11,ui::kBg);text(x+w/2,y+h-8,"FULL",ui::kAmber);}
 canvas.drawRect(x,y,w,h,ready?ui::kSand:ui::kLine);
 canvas.fillRect(x,y,11,10,ready?ui::kSand:ui::kLine);snprintf(b,sizeof b,"%u",unsigned((index+1)%10));text(x+6,y+5,b,ready?ui::kBg:ui::kInk);
 snprintf(b,sizeof b,"%u",unsigned(d.cost));int tw=int(strlen(b))*6+4;canvas.fillRect(x+w-tw-1,y+1,tw,10,ui::kBg);kit.right(x+w-3,y+6,b,poor?ui::kRust:ui::kSand);
}
void drawBattle(){
 {device::Timed t(device::PsBg);renderer.background(battle.stage.background,int(camera));canvas.setClipRect(0,25,320,140);}
 {device::Timed t(device::PsFort);renderer.fortress(battle.settings.fortress,battle.settings.baseLevel,0,-int(camera));renderer.fortress(battle.stage.fortress,battle.stage.fortressLevel,1,1056-int(camera));}
 {device::Timed t(device::PsUnits);for(const auto&u:battle.units){if(u.used&&u.catalogIndex==kCharonIndex)storyPlayer.drawBoss(canvas,u,int(camera));else if(factionArt.draw(canvas,u,int(camera))){const int x=int(u.x)-int(camera);if(x>=-72&&x<=392)renderer.unitAttackEffect(u,int(camera),x-9,126);}else if(!arcIndex.draw(canvas,u,int(camera)))renderer.unit(u,int(camera),battle.settings.technology[battle.settings.activeTech]?battle.settings.activeTech+1:0);}}
 {device::Timed t(device::PsFx);for(const auto&p:battle.projectiles)if(p.used&&!(device::opt.cull&&(p.x-camera<-4||p.x-camera>324)))canvas.fillCircle(int(p.x-camera),128,2,ui::kAmber);
 int lodSkip=device::opt.lod&&lastIntervalUs>50000?1:0,pi=0;for(const auto&p:battle.particles)if(p.life){if(lodSkip&&(pi++&1))continue;int px=int(p.x-camera),py=int(p.y);if(device::opt.cull&&(px<-2||px>321))continue;if(p.life>300)canvas.fillRect(px,py<152?py:152,2,2,p.color);else canvas.drawPixel(px,py<153?py:153,p.color);}
 renderer.impacts(int(camera));
 renderer.ability(battle,int(camera));if(battle.shieldMs)canvas.drawEllipse(142-int(camera),125,8,25,ui::kSteel);canvas.clearClipRect();}
 bool hudSkip=device::opt.hud2&&(frameNo&1)&&!diagOverlay&&!banner[0]&&!battle.done&&!forceHud;if(forceHud>0)forceHud--;
 if(hudSkip)return;
 device::Timed hudTime(device::PsHud);
 // 上段: 作戦番号・エネルギー・出撃数、その下に両拠点の体力
 char b[80];canvas.fillRect(0,0,320,25,ui::kPanel);canvas.drawFastHLine(0,24,320,ui::kLine);
 snprintf(b,sizeof b,"%s %03d",practice?"DRILL":"OP",battle.stage.id);kit.left(8,8,b,ui::kDim);snprintf(b,sizeof b,"E %d",battle.energy);text(160,8,b,ui::kSand);
 snprintf(b,sizeof b,"U %u/%u",unsigned(battle.sideUnits(0)),unsigned(kSideLimit));kit.right(296,8,b,battle.sideUnits(0)>=kSideLimit?ui::kAmber:ui::kDim);text(307,8,"D",diagOverlay?ui::kAmber:ui::kLine);
 kit.gauge(8,17,145,5,battle.ownHp/battle.ownMaxHp,ui::kOlive);kit.gauge(167,17,145,5,battle.enemyHp/battle.stage.baseHp,ui::kRust);canvas.fillRect(158,16,4,7,ui::kLine);
 // 中段: 収入強化・AUTO・要塞兵装・切り替え・帰還
 int boostCost=100+battle.incomeLevel*60;if(battle.incomeLevel>=8)snprintf(b,sizeof b,"INCOME MAX");else snprintf(b,sizeof b,"INC+ E%d",boostCost);button(2,166,74,25,b,battle.incomeLevel>=8||battle.energy<boostCost?Tone::Off:Tone::Normal);
 button(80,166,74,25,battle.autoMode?"AUTO ON":"AUTO OFF",battle.autoMode?Tone::On:Tone::Normal);
 if(battle.abilityCooldown){snprintf(b,sizeof b,"%s %u",baseNames[uint8_t(selectedAbility)],unsigned(battle.abilityCooldown/1000+1));button(158,166,60,25,b,Tone::Off);}else button(158,166,60,25,baseNames[uint8_t(selectedAbility)],battle.abilityActive?Tone::Warn:Tone::Primary);
 button(220,166,24,25,">");button(248,166,70,25,"RETREAT");
 // 下段: 出撃カード 4 枚とページ送り
 button(0,195,24,43,"<");button(296,195,24,43,">");for(size_t i=0;i<4;i++){size_t index=deckPage*4+i;int x=26+i*68;if(index>=kDeckSize){canvas.fillRect(x,195,66,43,ui::kPanel);canvas.drawRect(x,195,66,43,ui::kOff);continue;}deployCard(x,index);}
 if(diagOverlay){kit.plate(12,28,296,132);diagnostics(36,11);}
 if(banner[0]&&!diagOverlay&&!battle.done){int w=int(strlen(banner))*6+12;canvas.fillRect(160-w/2,152,w,12,ui::kBg);text(160,158,banner,ui::kAmber);}
 if(battle.done){kit.plate(53,65,214,90,ui::kPanel,battle.won?ui::kSand:ui::kRust);text(160,82,battle.won?"OPERATION COMPLETE":"FORTRESS LOST",battle.won?ui::kSand:ui::kRust);
  snprintf(b,sizeof b,"KILL %lu  LOST %lu  SENT %lu",(unsigned long)battle.stats.kills,(unsigned long)battle.stats.lost,(unsigned long)battle.stats.deployed);text(160,98,b,ui::kInk);
  if(practice)snprintf(b,sizeof b,"CR %d (DRILL: NO REWARD)",save.credits);else{char rank=battle.won?char(chaos::play::grade(true,battle.ownHp,battle.ownMaxHp,battle.stats.deployed,battle.stats.lost)):0;int n=snprintf(b,sizeof b,"CR %d",save.credits);if(battle.won){if(chaos::play::firstClear(battle.stage.id,unlockedAtStart))n+=snprintf(b+n,sizeof b-n,"  1ST CLEAR");if(streak.wins>=2)n+=snprintf(b+n,sizeof b-n,"  x%u",unsigned(streak.wins));if(rank)snprintf(b+n,sizeof b-n,"  RANK %c",rank);}}text(160,112,b,ui::kDim);button(92,124,136,25,"CONTINUE",Tone::Primary);}
}
void drawHangar(){char b[96];
 snprintf(b,sizeof b,"CR %d",save.credits);kit.header("CHAOS HEAD",b);
#ifdef CHAOS_LAUNCHER
 button(4,2,72,20,"LAUNCHER");
#endif
 // 続きから（解放済みの最新の作戦が公開中の章のとき。ブラウザと同じ判定）
 if(int next=storyEnabled?chaos::story::continueStage(unlockedNow()):0){button(160,2,78,20,"");snprintf(b,sizeof b,"続きから %02d",next);device::jpText(canvas,199,12,b,ui::kSand);}
 const auto&st=kStages[selectedStage-1];snprintf(b,sizeof b,"OPERATION %03u / %03u",selectedStage,unlockedNow());kit.left(8,33,b,ui::kInk);
 snprintf(b,sizeof b,"%s / %s",kEnvNames[st.background&3],kFactionShort[st.faction<12?st.faction:0]);kit.right(st.bossPercent?282:312,33,b,ui::kDim);if(st.bossPercent)kit.right(312,33,"BOSS",ui::kAmber);
 button(8,42,62,26,"PREV",selectedStage>1?Tone::Normal:Tone::Off);snprintf(b,sizeof b,"SORTIE  /  CR %ld",(long)st.reward);button(80,42,160,26,b,Tone::Primary);button(250,42,62,26,"NEXT",selectedStage<unlockedNow()?Tone::Normal:Tone::Off);
 kit.plate(44,72,232,78,ui::kBg);canvas.fillRect(45,141,230,8,ui::kPanel);canvas.drawFastHLine(45,141,230,ui::kLine);renderer.fortress(save.fortress,save.baseLevel,0,88,147);
 // 物語: 公開中の章なら作戦の題、制作中の章なら「戦闘のみ」。物語 OFF なら従来どおり要塞の番号
 const auto*chapter=storyEnabled?chaos::story::chapterOf(selectedStage):nullptr;
 if(chapter&&chaos::story::released(selectedStage)){snprintf(b,sizeof b,"「%s」",chaos::story::stageTitle(selectedStage));device::jpText(canvas,50,80,b,ui::kSand,middle_left);snprintf(b,sizeof b,"F%02u",save.fortress+1);kit.right(238,80,b,ui::kDim);}
 else if(chapter){char name[24];device::chapterName(name,sizeof name,chapter->number);snprintf(b,sizeof b,"%sは制作中・戦闘のみ",name);device::jpText(canvas,50,80,b,ui::kDim,middle_left);}
 else{snprintf(b,sizeof b,"FORTRESS %02u",save.fortress+1);kit.left(50,80,b,ui::kDim);}kit.pips(243,77,save.baseLevel,4);button(8,94,30,40,"<");button(282,94,30,40,">");
 int price=upgradePrice(save,0);if(price)snprintf(b,sizeof b,"REFIT BASE / CR %d",price);else snprintf(b,sizeof b,"BASE AT MAX");button(8,152,148,32,b,!price||save.credits<price?Tone::Off:Tone::Normal);button(164,152,148,32,"DECK / 10 UNITS");
 button(8,192,96,32,"EQUIP");button(112,192,96,32,"SETUP");button(216,192,96,32,"DRILL");if(storyPlayer.endingSeen())button(8,225,98,15,"ENDING REPLAY");if(banner[0])text(208,233,banner,ui::kAmber);
}
void draw(){presentSkip=false;if(storyPlayer.active()){storyPlayer.draw(canvas);return;}if(chapterCard.active){chapterCard.draw(canvas);return;}if(screen==Screen::Travel){voyage.draw(canvas,renderer,save);return;}if(screen==Screen::Settings){presentSkip=!settingsScreen.draw(canvas,kit,audio.muted);return;}if(!(screen==Screen::Battle&&device::opt.hud2&&(frameNo&1)&&!diagOverlay&&!banner[0]&&!battle.done&&!forceHud))canvas.fillScreen(ui::kBg);char b[96];
 if(screen==Screen::Battle){drawBattle();return;}
 if(screen==Screen::Redesign){text(160,10,"REDESIGN TRIAL",ui::kSand,1);text(160,22,trial.labels[trial.plan],ui::kInk);trial.draw(canvas,millis());text(160,184,trial.status,ui::kDim);snprintf(b,sizeof b,"PAGE %d/%d",trial.page+1,trial.pages());button(8,196,72,38,"PLAN <");button(84,196,72,38,"PLAN >");button(160,196,72,38,b);button(236,196,76,38,"BACK");return;}
 if(screen==Screen::Diagnostics){text(160,12,"CORES3 / ARDUINO 3.3.13  v" CHAOS_VERSION,ui::kDim);diagnostics(30,12);snprintf(b,sizeof b,"SENS %u/%u",tilt.sens+1,device::Tilt::kLevels);button(8,170,96,26,"TILT CAL");button(112,170,96,26,b);button(216,170,96,26,tilt.on?"TILT ON":"TILT OFF",tilt.on?Tone::On:Tone::Off);button(8,206,96,28,"DESIGN");button(112,206,96,28,"BACK",Tone::Primary);button(216,206,96,28,audio.muted?"SOUND OFF":"SOUND ON",audio.muted?Tone::Off:Tone::On);return;}
 if(screen==Screen::Title){titleScreen.draw(canvas,kit,save);return;}
 if(screen==Screen::Hangar){drawHangar();return;}
 // デッキ・装備の共通の見出し
 canvas.fillRect(0,0,320,21,ui::kPanel);canvas.drawFastHLine(0,21,320,ui::kLine);canvas.fillRect(0,0,3,21,ui::kSand);snprintf(b,sizeof b,"%s  SLOT %02u / 10",screen==Screen::Deck?"DECK":"EQUIPMENT",unsigned(slot+1));kit.left(8,10,b,ui::kSand);snprintf(b,sizeof b,"CR %d",save.credits);kit.right(314,10,b,ui::kSand);
 button(8,27,56,26,"BACK");button(70,27,30,26,"<");button(106,27,30,26,">");
 if(screen==Screen::Deck){snprintf(b,sizeof b,"FILTER: %s",factionFilter<0?"ALL":kFactionShort[factionFilter]);button(142,27,170,26,b);
  for(size_t i=0;i<4;i++){size_t j=rosterPage*4+i;if(j>=friendlyCount)break;const auto&d=kUnits[friendly[j]];int x=8+i*78;bool chosen=save.deck[slot]==d.key;
   kit.plate(x,63,70,91,chosen?ui::kPanelHi:ui::kPanel,chosen?ui::kSand:ui::kLine);canvas.drawFastHLine(x+4,139,62,ui::kLine);
   canvas.setClipRect(x+1,64,68,89);thumb(friendly[j],x+35,138,d.attack,0,millis()%1000);canvas.clearClipRect();
   snprintf(b,sizeof b,"%02u:%02u",d.faction,d.id);kit.left(x+4,71,b,ui::kDim);snprintf(b,sizeof b,"E%u",unsigned(d.cost));kit.right(x+66,71,b,ui::kSand);text(x+35,147,attackName[d.attack],chosen?ui::kSand:ui::kInk);}
  snprintf(b,sizeof b,"SET %02u:%02u   %u UNITS",save.deck[slot]>>8,save.deck[slot]&255,unsigned(friendlyCount));text(160,165,b,ui::kDim);button(8,180,40,28,"<");snprintf(b,sizeof b,"PAGE %u / %u",unsigned(rosterPage+1),unsigned((friendlyCount+3)/4));text(160,194,b);button(272,180,40,28,">");button(80,214,160,22,"EQUIPMENT");
  if(banner[0]){canvas.fillRect(0,157,320,14,ui::kBg);text(160,165,banner,ui::kAmber);}return;}
 // 装備: 兵装の切り替え・個別改造 3 種・文明技術 3 種・適用する技術
 snprintf(b,sizeof b,"WEAPON: %s   (TAP TO CHANGE)",attackName[effectiveAttack(slot)]);button(8,65,304,32,b,Tone::Primary);
 const char*names[]={"WEAPON","ARMOR","FRAME"};for(int i=0;i<3;i++){uint8_t lv=i==0?save.weaponLevel[slot]:i==1?save.armor[slot]:save.frame[slot];int price=upgradePrice(save,i+1,slot),x=8+i*104;bool off=!price||save.credits<price;
  kit.plate(x,110,96,42,off?ui::kPanel:ui::kPanelHi,off?ui::kOff:ui::kLine);text(x+48,120,names[i],off?ui::kDim:ui::kInk);kit.pips(x+38,128,lv,3);if(price)snprintf(b,sizeof b,"CR %d",price);else snprintf(b,sizeof b,"MAX");text(x+48,144,b,off?ui::kDim:ui::kSand);}
 const char*tech[]={"PRISM","ORBIT","VERDANT"};for(int i=0;i<3;i++){int price=upgradePrice(save,i+4),x=8+i*104;bool off=!price||save.credits<price,active=save.activeTech==i;
  kit.plate(x,165,96,33,off?ui::kPanel:ui::kPanelHi,active?ui::kSand:off?ui::kOff:ui::kLine);text(x+34,176,tech[i],active?ui::kSand:off?ui::kDim:ui::kInk);kit.pips(x+66,174,save.technology[i],3,ui::kSteel);if(price)snprintf(b,sizeof b,"CR %d",price);else snprintf(b,sizeof b,"MAX");text(x+48,189,b,ui::kDim);}
 snprintf(b,sizeof b,"ACTIVE TECH: %s",tech[save.activeTech]);button(8,216,304,22,b);if(banner[0]){canvas.fillRect(0,99,320,10,ui::kBg);text(160,104,banner,ui::kAmber);}
}
bool calibrateTilt(){float sum=0;int n=0;for(int i=0;i<10;i++){if(M5.Imu.update()){sum+=M5.Imu.getImuData().accel.x;n++;}delay(5);}if(!n)return false;tilt.offset=sum/n;commitRuntimeSettings();return true;}
const char*deployReason(){switch(battle.lastDeployError){case DeployError::Cooldown:return "COOLDOWN";case DeployError::Energy:return "NOT ENOUGH ENERGY";case DeployError::Capacity:return "SIDE LIMIT REACHED";case DeployError::Finished:return "BATTLE FINISHED";case DeployError::InvalidSlot:return "INVALID SLOT";default:return "DEPLOYMENT NOT READY";}}
void touch(int x,int y){if(storyPlayer.active()){storyPlayer.input(x,y);return;}if(chapterCard.active){if(chapterCard.tap())chapterDone();return;}
  if(screen==Screen::Settings){settingsTouch(x,y);return;}if(screen==Screen::Title){titleTouch(x,y);return;}if(screen==Screen::Travel){if(y>=183&&y<213){if(x>=196&&x<252)prepareHangar();else if(x>=256)voyage.skip();}return;}if(screen==Screen::Hangar&&y<25&&x>240){storyEnabled=!storyEnabled;commitRuntimeSettings();message(storyEnabled?"STORY ON / DRAFT":"STORY OFF");return;}forceHud=3;
 if(screen==Screen::Redesign){if(y>=196){if(x<160){trial.plan=(trial.plan+(x<80?device::RedesignTrial::kPlans-1:1))%device::RedesignTrial::kPlans;trial.load();}else if(x<236)trial.page=(trial.page+1)%trial.pages();else{trial.release();screen=Screen::Diagnostics;}}return;}
 if(screen==Screen::Diagnostics){if(y>=205){if(x<108){audio.stop();storage.images.clear();screen=Screen::Redesign;trial.load();}else if(x<212){if(diagFromSettings){screen=Screen::Settings;settingsScreen.open();}else prepareHangar();}else{audio.setMuted(!audio.muted);device::saveMute(audio.muted);}}else if(y>=170&&y<196){if(x<108){if(calibrateTilt())message("TILT ZEROED");}else if(x<212){tilt.sens=(tilt.sens+1)%device::Tilt::kLevels;commitRuntimeSettings();}else{tilt.on=!tilt.on;commitRuntimeSettings();}}return;}
 if(screen==Screen::Hangar){
  if(y>=225&&x<108&&storyPlayer.endingSeen()){
   presenter.settle();
   endingReplay=storyPlayer.beginEndingReplay();
   if(endingReplay)prepareStoryAudio(-1,100,false,true);
   return;
  }
#ifdef CHAOS_LAUNCHER
  if(x<76&&y<24){audio.stop();M5.Speaker.stop();launcher::back();}
#endif
 if(y<24&&x>=160&&x<240){if(int next=storyEnabled?chaos::story::continueStage(unlockedNow()):0)sortie(uint16_t(next));return;}
 if(y>=42&&y<68){if(x<75)selectedStage=selectedStage>1?selectedStage-1:1;else if(x>245)selectedStage=selectedStage<unlockedNow()?selectedStage+1:unlockedNow();else sortie(selectedStage);}else if(y>=94&&y<134&&(x<40||x>280)){setFortress(save,(save.fortress+(x<40?9:1))%10);persist();prepareHangar();}else if(y>=152&&y<184){if(x<160){if(upgrade(save,0)){persist();prepareHangar();message("FORTRESS UPGRADED");}else message("NOT ENOUGH CR / MAX LEVEL");}else enterDeck();}else if(y>=192&&y<224){if(x<108)screen=Screen::Equipment;else if(x<212)openSettings(Screen::Hangar);else startBattle(true);}return;}
 if(screen==Screen::Deck||screen==Screen::Equipment){if(y>=27&&y<53){if(x<65){prepareHangar();return;}if(x<140){slot=(slot+(x<104?9:1))%kDeckSize;if(screen==Screen::Deck)prepareRoster();return;}if(screen==Screen::Deck){static constexpr int filters[]={-1,0,3,4,5,6};int n=0;while(n<6&&filters[n]!=factionFilter)n++;factionFilter=filters[(n+1)%6];rosterPage=0;filtered();prepareRoster();}return;}
  if(screen==Screen::Deck){if(y>=63&&y<154&&x>=8){size_t choice=(x-8)/78+rosterPage*4;if(choice<friendlyCount){if(setDeckSlot(save,slot,kUnits[friendly[choice]].key)){persist();message("DECK SAVED");}else message("ALREADY IN ANOTHER SLOT");}}else if(y>=180&&y<208&&(x<50||x>270)){size_t pages=(friendlyCount+3)/4;rosterPage=(rosterPage+(x<50?pages-1:1))%pages;prepareRoster();}else if(y>=214)screen=Screen::Equipment;return;}
  if(y>=65&&y<97){uint8_t a=save.weapon[slot];setWeapon(save,slot,a==255?0:a==6?255:a+1);persist();}
  else if(y>=110&&y<152){int i=(x-8)/104;if(x>=8&&i>=0&&i<3){if(upgrade(save,i+1,slot)){persist();message("PART UPGRADED");}else message("NOT ENOUGH CR / MAX LEVEL");}}
  else if(y>=165&&y<198){int i=(x-8)/104;if(x>=8&&i>=0&&i<3){if(upgrade(save,i+4)){persist();message("TECHNOLOGY EXCHANGED");}else message("NOT ENOUGH CR / MAX LEVEL");}}
  else if(y>=216){save.activeTech=(save.activeTech+1)%3;persist();}return;
 }
 if(battle.done){if(inside(x,y,92,124,136,25)){selectedStage=clampi(battle.stage.id+(battle.won?1:0),1,unlockedNow());prepareHangar();}return;}
 if(y<16&&x>290){diagOverlay=!diagOverlay;return;}
 if(y>=166&&y<191){if(x<78){if(!battle.boost())message("ENERGY BOOST UNAVAILABLE");}else if(x<156)battle.autoMode=!battle.autoMode;else if(x<220){if(!battle.activate(selectedAbility))message("WEAPON NOT READY / LOW ENERGY");else banner[0]=0;}else if(x<246){int max=battle.settings.baseLevel>=4?5:battle.settings.baseLevel>=2?2:1;selectedAbility=BaseAbility((uint8_t(selectedAbility)+1)%max);}else{if(!practice&&!rehearsal)streak.abandon(false);prepareHangar();}return;}
 if(y>=195){if(x<25)deckPage=(deckPage+kDeckPages-1)%kDeckPages;else if(x>=296)deckPage=(deckPage+1)%kDeckPages;else{size_t i=(x-26)/68+deckPage*4;if(i<kDeckSize&&!battle.deploy(i))message(deployReason());else banner[0]=0;}return;}
 if(y>=25&&y<160){if(x<40)camera=clampf(camera-100,0,880);else if(x>280)camera=clampf(camera+100,0,880);manualCameraUntil=millis()+2500;}
}
}
namespace {
const char*screenName(){switch(screen){case Screen::Hangar:return "hangar";case Screen::Deck:return "deck";case Screen::Equipment:return "equip";case Screen::Battle:return "battle";case Screen::Redesign:return "redesign";case Screen::Travel:return "travel";case Screen::Title:return "title";case Screen::Settings:return "settings";default:return "diag";}}
void appendf(String&out,const char*fmt,...){char b[480];va_list ap;va_start(ap,fmt);vsnprintf(b,sizeof b,fmt,ap);va_end(ap);out+=b;}
// 計測を 1 行の JSON にする（stats / bench / soak が使う）。時間はミリ秒。区間の avg は 1 フレームあたり（Audio は中の SD 読み込みも含む）
String statsJson(){
 auto&p=device::perf();String o;o.reserve(1800);const double k=.001;auto ram=device::heapNow(MALLOC_CAP_SPIRAM),in=device::heapNow(MALLOC_CAP_INTERNAL|MALLOC_CAP_8BIT);
#ifdef CHAOS_LAUNCHER
 const int launcherEnv=1;
#else
 const int launcherEnv=0;
#endif
 appendf(o,"{\"fw\":\"%s\",\"launcher\":%d,\"screen\":\"%s\",\"stage\":%u,\"battle\":%d,\"present\":\"%s\",\"cap_ms\":%lu,",kFirmwareVersion,launcherEnv,screenName(),unsigned(screen==Screen::Battle?battle.stage.id:selectedStage),screen==Screen::Battle?1:0,device::Presenter::name(presenter.mode()),(unsigned long)frameCapMs);
 appendf(o,"\"since_ms\":%lu,\"frames\":%lu,\"fps\":%.2f,\"load_ms\":%lu,\"load_paint_ms\":%lu,\"load_frames\":%lu,",(unsigned long)(millis()-p.sinceMs),(unsigned long)p.interval.n,double(p.fps()),(unsigned long)loadMs,(unsigned long)loadPaintMs,(unsigned long)loadFrames);
 appendf(o,"\"interval_ms\":{\"avg\":%.2f,\"max\":%.2f,\"p95\":%.2f,\"p99\":%.2f},",p.interval.avg()*k,p.interval.max*k,p.interval.pct(.95f)*k,p.interval.pct(.99f)*k);
 appendf(o,"\"work_ms\":{\"avg\":%.2f,\"max\":%.2f,\"p95\":%.2f,\"p99\":%.2f},\"sections_ms\":{",p.work.avg()*k,p.work.max*k,p.work.pct(.95f)*k,p.work.pct(.99f)*k);
 double fr=p.interval.n?double(p.interval.n):1.0;for(int i=0;i<device::PsCount;i++)appendf(o,"%s\"%s\":{\"avg\":%.3f,\"max\":%.2f,\"calls\":%lu}",i?",":"",device::kPerfSectionName[i],p.secSum[i]/fr*k,p.secMax[i]*k,(unsigned long)p.secCalls[i]);
 appendf(o,"},\"psram\":{\"free\":%u,\"min_ever\":%u,\"min_since_reset\":%u,\"largest\":%u,\"largest_min_since_reset\":%u},",unsigned(ram.free),unsigned(ram.minEver),unsigned(p.psramFreeMin==SIZE_MAX?ram.free:p.psramFreeMin),unsigned(ram.largest),unsigned(p.psramLargestMin==SIZE_MAX?ram.largest:p.psramLargestMin));
 appendf(o,"\"internal\":{\"free\":%u,\"min_ever\":%u,\"min_since_reset\":%u,\"largest\":%u,\"largest_min_since_reset\":%u},",unsigned(in.free),unsigned(in.minEver),unsigned(p.intFreeMin==SIZE_MAX?in.free:p.intFreeMin),unsigned(in.largest),unsigned(p.intLargestMin==SIZE_MAX?in.largest:p.intLargestMin));
 appendf(o,"\"battle_image_sd_reads\":%lu,\"blocked_image_reads\":%lu,\"image_sd_reads_total\":%lu,\"sd_read_max_ms\":%.2f,\"art_kib\":%u,\"art_items\":%u,\"sfx_kib\":%u,",(unsigned long)(screen==Screen::Battle?storage.images.readCount-imageReadsAtBattle:0),(unsigned long)storage.images.rejectedBattleReads,(unsigned long)storage.images.readCount,storage.maxReadMicros*k,unsigned(storage.images.used()/1024),unsigned(storage.images.count()),unsigned(audio.memory()/1024));
 appendf(o,"\"units\":%u,\"peak_units\":%lu,\"deployed\":%lu,\"blocked_deploys\":%lu,\"audio_gaps\":%lu,\"audio_errors\":%lu,\"sd\":\"%s\",",screen==Screen::Battle?unsigned(battle.activeCount()):0u,(unsigned long)battle.stats.peakUnits,(unsigned long)battle.stats.deployed,(unsigned long)battle.stats.blockedDeploys,(unsigned long)audio.queueGaps,(unsigned long)audio.readErrors,storage.status);
 double tiles=presenter.frames?double(presenter.frames)*150.0:1.0;appendf(o,"\"present_stats\":{\"frames\":%lu,\"dirty_tile_ratio\":%.3f,\"kib_per_frame\":%.1f,\"full_fallbacks\":%lu},",(unsigned long)presenter.frames,presenter.dirtyTiles/tiles,presenter.frames?presenter.pushedBytes/1024.0/presenter.frames:0.0,(unsigned long)presenter.fullFallbacks);
 appendf(o,"\"rle\":{\"on\":%d,\"hits\":%lu,\"misses\":%lu,\"resets\":%lu,\"used_kib\":%u,\"budget_kib\":%u,\"entries\":%u},",renderer.rleEnabled()?1:0,(unsigned long)renderer.rleHits,(unsigned long)renderer.rleMisses,(unsigned long)renderer.rleResets,unsigned(renderer.rleBytes()/1024),unsigned(renderer.rleBudgetBytes()/1024),unsigned(renderer.rleEntryCount()));
 appendf(o,"\"opt\":{\"cull\":%d,\"bgcache\":%d,\"hud2\":%d,\"hot\":%d,\"lod\":%d,\"substep\":%d,\"hot_hits\":%lu,\"hot_misses\":%lu,\"bg_hits\":%lu,\"bg_misses\":%lu},\"mute\":%d,\"tilt\":{\"on\":%d,\"sens\":%u,\"offset\":%.3f},\"test\":{\"mode\":\"%s\",\"elapsed_s\":%lu,\"battles\":%lu,\"stage\":%u,\"lcd_checks\":%lu,\"lcd_bad\":%lu,\"lcd_worst\":%lu}}",device::opt.cull,device::opt.bgcache,device::opt.hud2,device::opt.hot,device::opt.lod,device::opt.substep,(unsigned long)renderer.hotHits,(unsigned long)renderer.hotMisses,(unsigned long)renderer.bgHits,(unsigned long)renderer.bgMisses,audio.muted?1:0,tilt.on?1:0,unsigned(tilt.sens),double(tilt.offset),test.mode==TestMode::Bench?"bench":test.mode==TestMode::Soak?"soak":"none",(unsigned long)(test.mode==TestMode::None?0:(millis()-test.startMs)/1000),(unsigned long)test.battles,unsigned(test.stage),(unsigned long)test.lcdChecks,(unsigned long)test.lcdBad,(unsigned long)test.lcdWorst);
 return o;
}
// 固定シナリオ: 練習の装備で最終ステージ。戦闘計算の実コストを測るため本物のユニットを 64 体まで補充し続け、
// 画面に収まる位置へ寄せ（描画の最大負荷）、粒子を満杯にし、要塞の装備を撃てるたびに撃つ。基地は壊れず、報酬・セーブは動かない。
size_t lcdCompare(bool print);
void benchDrive(uint32_t now){
 battle.energy=9999;battle.ownHp=battle.ownMaxHp;battle.enemyHp=battle.stage.baseHp;battle.autoMode=false;manualCameraUntil=now+5000;camera=0;
 static uint32_t turn=0;int enemies=battle.stage.enemyCount?battle.stage.enemyCount:1;
 for(int k=0;k<8&&battle.activeCount()<kUnitCapacity;k++,turn++){uint16_t key=(turn&1)?battle.settings.deck[(turn/2)%kDeckSize]:battle.stage.enemyKeys[(turn/2)%enemies];battle.spawn(key);}
 int a=0,e=0;for(auto&u:battle.units)if(u.used&&u.animation.state!=AnimState::Death)u.x=u.side?float(170+(e++*7)%140):float(10+(a++*7)%140);
 static uint32_t rs=1;auto rnd=[&](int lo,int hi){rs^=rs<<13;rs^=rs>>17;rs^=rs<<5;return lo+int(rs%uint32_t(hi-lo));};for(auto&p:battle.particles)if(!p.life)p={float(rnd(10,310)),140,float(rnd(-24,25)),float(rnd(-30,2)),uint16_t(rnd(0,2)?ui::kAmber:ui::kSteel),700};
 if(!battle.abilityActive&&!battle.abilityCooldown){selectedAbility=BaseAbility(test.ability++%5);battle.activate(selectedAbility);}
}
void startSoakBattle(uint32_t now){test.stage=test.stage%100+1;test.battles++;test.battleStartMs=now;test.doneAtMs=0;startBattle(true,test.stage);}
void testDrive(uint32_t now){
 if(test.mode==TestMode::None)return;
 if(test.mode==TestMode::Bench){
  if(screen!=Screen::Battle){Serial.println("ERR bench aborted");test.mode=TestMode::None;return;}
  if(now>=test.endMs){Serial.print("BENCH ");Serial.println(statsJson());test.mode=TestMode::None;prepareHangar();return;}
  benchDrive(now);return;
 }
 if(now>=test.endMs){Serial.print("SOAK_DONE ");Serial.println(statsJson());test.mode=TestMode::None;prepareHangar();return;}
 if(now-test.lastReportMs>=30000){test.lastReportMs=now;if(screen==Screen::Battle){size_t d=lcdCompare(false);test.lcdChecks++;if(d){test.lcdBad++;if(d>test.lcdWorst)test.lcdWorst=d;}}Serial.print("SOAK ");Serial.println(statsJson());}
 if(screen!=Screen::Battle){startSoakBattle(now);return;}
 battle.autoMode=true;if(!battle.abilityActive&&!battle.abilityCooldown&&battle.energy>300)battle.activate(BaseAbility(test.ability++%3));
 if(battle.done){if(!test.doneAtMs)test.doneAtMs=now;else if(now-test.doneAtMs>1500)startSoakBattle(now);}
 else if(now-test.battleStartMs>180000)startSoakBattle(now);
}
// 現在のフレームバッファ（canvas）を 320x240 RGB565 リトルエンディアンの生バイナリで送る。
// 形式: "SHOT 320 240 rgb565le <バイト数>\n" + 生バイト + "\nSHOTEND <crc32>\n"（crc32 は生バイトの CRC-32）
void sendShot(bool lcd=false){
 presenter.settle();if(lcd){M5.Display.waitDMA();M5.Display.endWrite();}Serial.printf("SHOT 320 240 rgb565le %u\n",320*240*2);Serial.flush();uint8_t row[320*3],out[320*2];uint32_t crc=~0u;
 for(int y=0;y<240;y++){if(lcd)M5.Display.readRectRGB(0,y,320,1,row);else canvas.readRectRGB(0,y,320,1,row);for(int x=0;x<320;x++){uint16_t v=uint16_t((row[x*3]&0xf8)<<8|(row[x*3+1]&0xfc)<<3|row[x*3+2]>>3);/* readRectRGB は R,G,B の順（実機で確認） */out[x*2]=v&255;out[x*2+1]=v>>8;}crc=device::sdremote::crcUpdate(crc,out,sizeof out);if(!device::sdremote::writeAll(out,sizeof out)){return;}}
 Serial.printf("\nSHOTEND %08x\n",unsigned(~crc));
}
// canvas と LCD の GRAM（readRectRGB で読み戻し）を比べる。RGB565 に丸めて一致しない画素を数える。画面は動かさない（前のフレームの転送を待ってから読む）
size_t lcdCompare(bool print){
 presenter.settle();M5.Display.waitDMA();M5.Display.endWrite();uint8_t a[320*3],b[320*3];size_t exact=0,big=0,zero=0,total=320*240;int x0=999,y0=999,x1=-1,y1=-1;int shown=0;
 for(int y=0;y<240;y++){canvas.readRectRGB(0,y,320,1,a);M5.Display.readRectRGB(0,y,320,1,b);
  for(int x=0;x<320;x++){const uint8_t*p=a+x*3,*q=b+x*3;if(!q[0]&&!q[1]&&!q[2])zero++;
   bool d565=(p[0]>>3)!=(q[0]>>3)||(p[1]>>2)!=(q[1]>>2)||(p[2]>>3)!=(q[2]>>3);int m=0;for(int k=0;k<3;k++){int e=abs(int(p[k])-int(q[k]));if(e>m)m=e;}
   if(d565){exact++;if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y;if(print&&shown<4){shown++;Serial.printf("  diff (%d,%d) canvas(bgr)=%02x%02x%02x lcd=%02x%02x%02x\n",x,y,p[0],p[1],p[2],q[0],q[1],q[2]);}}
   if(m>16)big++;}}
 if(print)Serial.printf("OK lcdcmp total=%u differing_565=%u differing_over16=%u lcd_black=%u bbox=%d,%d..%d,%d\n",unsigned(total),unsigned(exact),unsigned(big),unsigned(zero),x0,y0,x1,y1);
 return exact;
}
bool sdBusy(){if(screen==Screen::Battle||test.mode!=TestMode::None){Serial.println("ERR battle or test running");return true;}return false;}
void helpText(){Serial.println("OK commands: ping help tap x y | hold x y ms | swipe x1 y1 x2 y2 [ms] | screen hangar|title|deck|equip|battle|diag|redesign|settings | settings | stage N | battle N [real] | auto on|off | stats | perfreset | shot | bench [sec] | soak minutes|stop | imu | present full|diff|dma | rle on [KiB]|off | mute on|off | story | rehearse on [unlocked]|off | cap ms | tilt cal|sens N|on|off|status | sdinfo | sdls [dir] [-r] | sdput path size crc32hex | sdget path | sdsha path | sdrm path | sdinit");}
void handleCommand(char*line){
 char*arg[8];int n=0;char*save_=nullptr;for(char*t=strtok_r(line," \t",&save_);t&&n<8;t=strtok_r(nullptr," \t",&save_))arg[n++]=t;if(!n)return;
 auto is=[&](const char*s){return !strcmp(arg[0],s);};auto num=[&](int i,long d=0){return i<n?strtol(arg[i],nullptr,0):d;};
 if(is("ping")){Serial.printf("OK pong %s\n",kFirmwareVersion);}
 else if(is("help")){helpText();}
 else if(is("tap")&&n>=3){touch(int(num(1)),int(num(2)));Serial.println("OK");}
 else if(is("hold")&&n>=3){touch(int(num(1)),int(num(2)));Serial.println("OK press only (the app acts on press; there is no long-press)");}
 else if(is("swipe")&&n>=5){if(!storyPlayer.active()&&screen==Screen::Battle){camera=clampf(camera-float(num(3)-num(1)),0,880);manualCameraUntil=millis()+2500;Serial.println("OK camera panned");}else Serial.println("OK ignored (battlefield pan only)");}
 else if(is("screen")&&n>=2){const char*w=arg[1];if(!strcmp(w,"hangar"))prepareHangar();else if(!strcmp(w,"title"))openTitle();else if(!strcmp(w,"deck"))enterDeck();else if(!strcmp(w,"equip")){screen=Screen::Equipment;}else if(!strcmp(w,"diag")){diagFromSettings=false;screen=Screen::Diagnostics;}else if(!strcmp(w,"settings")){if(screen!=Screen::Title){prepareHangar();openSettings(Screen::Hangar);}else openSettings(Screen::Title);}else if(!strcmp(w,"redesign")){audio.stop();storage.images.clear();screen=Screen::Redesign;trial.load();}else if(!strcmp(w,"battle"))startBattle(true);else{Serial.println("ERR screen");return;}Serial.println("OK");}
 else if(is("stage")&&n>=2){selectedStage=uint16_t(clampi(int(num(1)),1,unlockedNow()));Serial.printf("OK stage %u (unlocked %u)\n",selectedStage,unlockedNow());}
 else if(is("battle")&&n>=2){bool real=n>=3&&!strcmp(arg[2],"real");int id=clampi(int(num(1)),1,real?save.unlocked:100);startBattle(!real,uint16_t(id));Serial.printf("OK battle %d %s\n",id,real?"real":"training/no reward");}
 else if(is("auto")&&n>=2){if(screen!=Screen::Battle){Serial.println("ERR not in battle");return;}battle.autoMode=!strcmp(arg[1],"on");Serial.printf("OK auto %s\n",battle.autoMode?"on":"off");}
 else if(is("stats")){Serial.println(statsJson());}
 else if(is("perfreset")){device::perf().reset();presenter.frames=presenter.dirtyTiles=presenter.pushedBytes=presenter.fullFallbacks=0;Serial.println("OK");}
 else if(is("shot")){sendShot(n>=2&&!strcmp(arg[1],"lcd"));}
 else if(is("lcdcmp")){lcdCompare(true);}
 else if(is("bench")){float sec=n>=2?float(atof(arg[1])):30.f;sec=sec<5?5:sec>600?600:sec;test=TestState{};test.mode=TestMode::Bench;test.startMs=millis();startBattle(true,100);test.startMs=millis();test.endMs=test.startMs+uint32_t(sec*1000);if(screen!=Screen::Battle){test.mode=TestMode::None;Serial.println("ERR battle did not start");return;}device::perf().reset();Serial.printf("OK bench %.0f s (stage 100, practice loadout, no reward/save)\n",double(sec));}
 else if(is("soak")){if(n>=2&&!strcmp(arg[1],"stop")){if(test.mode==TestMode::Soak){Serial.print("SOAK_STOP ");Serial.println(statsJson());test.mode=TestMode::None;prepareHangar();}else Serial.println("OK not running");return;}
  float minutes=n>=2?float(atof(arg[1])):30.f;minutes=minutes<.1f?.1f:minutes>720?720:minutes;test=TestState{};test.mode=TestMode::Soak;test.stage=0;test.startMs=test.lastReportMs=millis();test.endMs=test.startMs+uint32_t(minutes*60000);startSoakBattle(test.startMs);if(screen!=Screen::Battle){test.mode=TestMode::None;Serial.println("ERR battle did not start");return;}device::perf().reset();Serial.printf("OK soak %.1f min (practice loadout, stages 1..100 in turn, no reward/save, report every 30 s)\n",double(minutes));}
 else if(is("imu")){bool ok=M5.Imu.update();auto d=M5.Imu.getImuData();Serial.printf("{\"ok\":%d,\"accel\":[%.3f,%.3f,%.3f],\"gyro\":[%.2f,%.2f,%.2f],\"tilt\":{\"on\":%d,\"sens\":%u,\"offset\":%.3f,\"camera_delta\":%.2f}}\n",ok?1:0,double(d.accel.x),double(d.accel.y),double(d.accel.z),double(d.gyro.x),double(d.gyro.y),double(d.gyro.z),tilt.on?1:0,unsigned(tilt.sens),double(tilt.offset),double(tilt.delta(d.accel.x)));}
 else if(is("present")&&n>=2){device::PresentMode m=!strcmp(arg[1],"diff")?device::PresentMode::Diff:!strcmp(arg[1],"dma")?device::PresentMode::Dma:!strcmp(arg[1],"dbuf")?device::PresentMode::Dbuf:!strcmp(arg[1],"dbufdiff")?device::PresentMode::DbufDiff:device::PresentMode::Full;if(!strcmp(arg[1],"full")||!strcmp(arg[1],"diff")||!strcmp(arg[1],"dma")||!strcmp(arg[1],"dbuf")||!strcmp(arg[1],"dbufdiff")){if(presenter.setMode(m))Serial.printf("OK present %s\n",device::Presenter::name(m));else Serial.println("ERR memory");}else Serial.println("ERR present full|diff|dma");}
 else if(is("rle")&&n>=2){if(!strcmp(arg[1],"on")){size_t kib=size_t(num(2,512));kib=kib<64?64:kib>2048?2048:kib;Serial.println(renderer.setRleCache(true,kib*1024)?"OK rle on":"ERR memory");}else{renderer.setRleCache(false);Serial.println("OK rle off");}}
 else if(is("fastblit")&&n>=2){renderer.setFast(!strcmp(arg[1],"on"));Serial.printf("OK fastblit %s\n",renderer.fastBlit()?"on":"off");}
 else if(is("drawcmp")){ // 同じ状態を従来経路と直接描画で描き、画素の違いを数える（戦闘中・停止中でも可。状態は進めない）
  bool was=renderer.fastBlit();presenter.settle();size_t bytes=320*240*2;uint8_t*ref=(uint8_t*)heap_caps_malloc(bytes,MALLOC_CAP_SPIRAM|MALLOC_CAP_8BIT);if(!ref){Serial.println("ERR memory");return;}
  bool self=n>=2&&!strcmp(arg[1],"self"),optcmp=n>=2&&!strcmp(arg[1],"opt");device::Opts saved=device::opt;
  if(optcmp){device::opt=device::Opts{};frameNo=0;draw();memcpy(ref,canvas.getBuffer(),bytes);device::opt=saved;frameNo=0;draw();frameNo=0;draw();}
  else{renderer.setFast(self);draw();memcpy(ref,canvas.getBuffer(),bytes);renderer.setFast(true);draw();}const uint16_t*a=(const uint16_t*)ref,*b=(const uint16_t*)canvas.getBuffer();size_t diff=0,first=SIZE_MAX;for(size_t i=0;i<320*240;i++)if(a[i]!=b[i]){diff++;if(first==SIZE_MAX)first=i;}
  free(ref);renderer.setFast(was);Serial.printf("OK drawcmp differing_pixels=%u first=%d,%d\n",unsigned(diff),first==SIZE_MAX?-1:int(first%320),first==SIZE_MAX?-1:int(first/320));}
 // 物語の流れの状態（試験用）。rehearse on [解放の上限]: 保存を書かずに物語の流れを試す（演習の装備・報酬なし）。off で NVS から読み直す
 else if(is("story")){const auto&j=voyage.journey();Serial.printf("{\"screen\":\"%s\",\"story\":%d,\"released_through\":%u,\"continue\":%d,\"unlocked\":%u,\"rehearsal\":%d,\"card\":{\"active\":%d,\"ending\":%d,\"stage\":%u},\"travel\":{\"active\":%d,\"phase\":%u,\"leg\":%u,\"legs\":%u,\"from\":%u,\"target\":%u,\"nav_stage\":%u},\"scene\":%d,\"line\":%d,\"enabled\":%d,\"battle\":{\"stage\":%u,\"done\":%d,\"won\":%d},\"fortress\":%u,\"portrait_bytes\":%u,\"load_failures\":%lu,\"nav_art_failures\":%lu}\n",screenName(),storyEnabled?1:0,unsigned(chaos::story::kReleasedThrough),chaos::story::continueStage(unlockedNow()),unsigned(unlockedNow()),rehearsal?1:0,chapterCard.active?1:0,chapterCard.ending?1:0,unsigned(chapterCard.stage),voyage.active()?1:0,unsigned(j.phase()),unsigned(j.legIndex()),unsigned(j.legCount()),unsigned(j.from()),unsigned(j.target()),unsigned(voyage.current()),storyPlayer.sceneId(),storyPlayer.lineIndex(),storyPlayer.enabled?1:0,unsigned(battle.stage.id),battle.done?1:0,battle.won?1:0,unsigned(save.fortress),unsigned(storyPlayer.memory()),(unsigned long)storyPlayer.loadFailures,(unsigned long)voyage.loadFailures);}
 else if(is("rehearse")&&n>=2){if(!strcmp(arg[1],"on")){rehearsal=true;rehearsalUnlocked=uint16_t(clampi(int(num(2,save.unlocked)),1,100));storyPlayer.hold(true);voyage.hold(true,save.unlocked,save.fortress);Serial.printf("OK rehearse on (unlocked %u, no NVS writes)\n",rehearsalUnlocked);}
  else{if(screen==Screen::Battle||screen==Screen::Travel)prepareHangar();rehearsal=false;rehearsalUnlocked=0;chapterCard.active=false;save=saveStore.load();storyPlayer.hold(false);voyage.hold(false,save.unlocked,save.fortress);selectedStage=clampi(selectedStage,1,save.unlocked);prepareHangar();Serial.println("OK rehearse off (saves reloaded)");}}
 else if(is("mute")&&n>=2){bool m=!strcmp(arg[1],"on");audio.setMuted(m);device::saveMute(m);Serial.printf("OK mute %s (saved)\n",m?"on":"off");}
 else if(is("opt")){
  if(n>=3){bool on=!strcmp(arg[2],"on");auto&o=device::opt;
   if(!strcmp(arg[1],"cull"))o.cull=on;else if(!strcmp(arg[1],"hud2"))o.hud2=on;else if(!strcmp(arg[1],"lod"))o.lod=on;else if(!strcmp(arg[1],"substep"))o.substep=on;
   else if(!strcmp(arg[1],"bgcache")){if(!renderer.setBgCache(on,size_t(num(3,60)))){Serial.println("ERR memory (internal RAM)");return;}o.bgcache=on;}
   else if(!strcmp(arg[1],"hot")){size_t kib=size_t(num(3,40));if(!renderer.setHot(on,kib*1024)){Serial.println("ERR memory (internal RAM)");return;}o.hot=on;}
   else{Serial.println("ERR opt cull|bgcache|hud2|hot|lod|substep on|off");return;}}
  auto&o=device::opt;Serial.printf("OK opt cull=%d bgcache=%d hud2=%d hot=%d lod=%d substep=%d\n",o.cull,o.bgcache,o.hud2,o.hot,o.lod,o.substep);}
 #ifdef CHAOS_PROBE
 else if(is("probe")){if(n>=2)device::probe=int(num(1));Serial.printf("OK probe %d\n",device::probe);}
 #endif
 else if(is("seed")&&n>=2){fixedSeed=uint32_t(strtoul(arg[1],nullptr,0));randomSeed(fixedSeed);Serial.printf("OK seed %lu (0 = clock)\n",(unsigned long)fixedSeed);}
 else if(is("lcdfreq")){ // 実験: LCD の SPI 書き込みクロック。引数なしで現在値。変更後は lcdcmp で GRAM を確かめる（見た目の確認は人の目）
  auto*bus=(lgfx::Bus_SPI*)M5.Display.getPanel()->getBus();auto cfg=bus->config();
  if(n>=2){presenter.settle();M5.Display.waitDMA();M5.Display.endWrite();cfg.freq_write=uint32_t(num(1))*1000000u;bus->config(cfg);bus->init();}
  Serial.printf("OK lcdfreq write=%lu Hz read=%lu Hz\n",(unsigned long)bus->config().freq_write,(unsigned long)bus->config().freq_read);}
 else if(is("cap")&&n>=2){frameCapMs=uint32_t(clampi(int(num(1)),0,200));Serial.printf("OK cap %lu ms%s\n",(unsigned long)frameCapMs,frameCapMs?"":" (unlimited)");}
 else if(is("tilt")&&n>=2){
  if(!strcmp(arg[1],"cal")){Serial.println(calibrateTilt()?"OK zeroed":"ERR imu");}
  else if(!strcmp(arg[1],"sens")&&n>=3){int v=int(num(2));tilt.sens=uint8_t(clampi(v,1,device::Tilt::kLevels)-1);commitRuntimeSettings();Serial.println("OK");}
  else if(!strcmp(arg[1],"on")||!strcmp(arg[1],"off")){tilt.on=!strcmp(arg[1],"on");commitRuntimeSettings();Serial.println("OK");}
  else if(!strcmp(arg[1],"reset")){tilt=device::Tilt{};commitRuntimeSettings();Serial.println("OK");}
  else Serial.printf("OK tilt on=%d sens=%u/%u offset=%.3f\n",tilt.on?1:0,tilt.sens+1,device::Tilt::kLevels,double(tilt.offset));}
 else if(is("settings")){const auto&m=settingsScreen.menu;const auto&d=m.data;Serial.printf("{\"version\":%u,\"bgm\":%u,\"sfx\":%u,\"brightness\":%u,\"story\":%u,\"text_speed\":%u,\"text_ms\":%u,\"auto\":%u,\"tilt\":%u,\"tilt_sens\":%u,\"tilt_offset_milli\":%d,\"show_load\":%u,\"dirty\":%d,\"cursor\":%u,\"items\":%u,\"item\":%u,\"reset_arm\":%u}\n",unsigned(d.version),unsigned(d.bgm),unsigned(d.sfx),unsigned(d.brightness),unsigned(d.story),unsigned(d.textSpeed),unsigned(storyPlayer.textSpeedMs()),unsigned(d.autoAdvance),unsigned(d.tilt),unsigned(d.tiltSens),int(d.tiltOffsetMilli),unsigned(d.showLoad),m.dirty?1:0,unsigned(m.cursor),unsigned(m.count),unsigned(m.current()),unsigned(m.resetArm));}
 else if(is("sdinfo")){if(sdBusy())return;Serial.printf("{\"mounted\":%d,\"manifest\":%d,\"records\":%u,\"status\":\"%s\",\"total\":%llu,\"used\":%llu}\n",storage.mounted?1:0,storage.manifestReady?1:0,unsigned(storage.count()),storage.status,storage.mounted?(unsigned long long)SD.totalBytes():0ull,storage.mounted?(unsigned long long)SD.usedBytes():0ull);}
 else if(is("sdls")){if(sdBusy())return;if(!storage.mounted){Serial.println("ERR no sd");return;}bool rec=false;const char*dir="/ChaosHead";for(int i=1;i<n;i++){if(!strcmp(arg[i],"-r"))rec=true;else dir=arg[i];}device::CardLease lease;device::sdremote::list(dir,rec);}
 else if(is("sdput")&&n>=4){if(sdBusy())return;if(!storage.mounted){Serial.println("ERR no sd");return;}device::sdremote::put(arg[1],uint32_t(strtoul(arg[2],nullptr,0)),uint32_t(strtoul(arg[3],nullptr,16)));}
 else if(is("sdget")&&n>=2){if(sdBusy())return;if(!storage.mounted){Serial.println("ERR no sd");return;}device::sdremote::get(arg[1]);}
 else if(is("sdsha")&&n>=2){if(sdBusy())return;if(!storage.mounted){Serial.println("ERR no sd");return;}device::sdremote::sha(arg[1]);}
 else if(is("sdrm")&&n>=2){if(sdBusy())return;if(!storage.mounted){Serial.println("ERR no sd");return;}device::sdremote::remove(arg[1]);}
 else if(is("sdinit")){if(sdBusy())return;storage.begin();prepareHangar();Serial.printf("OK %s\n",storage.status);}
 else Serial.println("ERR unknown (help)");
}
void pollConsole(){static char line[200];static size_t len=0;while(Serial.available()){int c=Serial.read();if(c=='\r')continue;if(c=='\n'){line[len]=0;if(len){char copy[200];memcpy(copy,line,len+1);len=0;handleCommand(copy);}}else if(len<sizeof line-1)line[len++]=char(c);else len=0;}}
}
void runtimeSetup(){
#ifdef CHAOS_LAUNCHER
 launcher::begin("chaoshead",kFirmwareVersion);  // 1 回きりの起動: 以後のリセットはランチャーへ戻る（自分の OTA は持たない）
#endif
 auto cfg=M5.config();M5.begin(cfg);Serial.setRxBufferSize(8192);Serial.begin(115200);M5.Display.setRotation(0);if(M5.Display.width()!=320||M5.Display.height()!=240)M5.Display.setRotation(1);canvas.setColorDepth(16);canvas.setPsram(false);/* 実測（12/06）: PSRAM のフレームバッファは描画が 144ms（60 体）。内部 RAM に置き、足りなければ PSRAM へ戻す */canvas.setSwapBytes(true)/* SD の RGB565 はリトルエンディアン＝そのままの値。false だと表示器の順として扱われ色が崩れた（実機で確認） */;
 if(!canvas.createSprite(320,240)){canvas.setPsram(true);}
 if(!canvas.getBuffer()&&!canvas.createSprite(320,240)){M5.Display.fillScreen(0);M5.Display.setCursor(5,30);M5.Display.print("Framebuffer allocation failed");return;}
 presenter.setMode(device::PresentMode::DbufDiff); // 既定: 差分＋二重バッファ DMA（実測で最速。present full で従来の全画面に戻せる）
 storyPlayer.begin();loadSettings();audio.muted=device::loadMute();save=saveStore.load();selectedStage=save.unlocked;voyage.begin(save.unlocked,save.fortress);storage.begin();prepareHangar();openTitle();if(saveStore.migrated)message("LEGACY SAVE PRESERVED");else if(saveStore.recovered)message("SAVE BACKUP RECOVERED");ready=true;lastFrame=millis();lastFrameUs=micros();Serial.printf("framebuffer %s\n",esp_ptr_external_ram(canvas.getBuffer())?"PSRAM":"internal");Serial.printf("ChaosHead %s Arduino %s / PSRAM %u / %s\n",kFirmwareVersion,ESP_ARDUINO_VERSION_STR,unsigned(ESP.getPsramSize()),storage.status);
}
void runtimeLoop(){
 if(!ready){delay(100);return;}
 pollConsole();M5.update();auto detail=M5.Touch.getDetail();if(detail.wasPressed())touch(detail.x,detail.y);
 // 設定を開く・閉じる（SplashBox と同じ）: 電源キーを 1 回押す。設定の中では、下の帯の左と右を同時に押しても閉じる
 if(M5.BtnPWR.wasClicked()&&!storyPlayer.active()&&!chapterCard.active&&test.mode==TestMode::None){if(screen==Screen::Settings)closeSettings();else if(screen==Screen::Title||screen==Screen::Hangar)openSettings(screen);}
 if(screen==Screen::Settings&&M5.Touch.getCount()>=2){auto a=M5.Touch.getDetail(0),b=M5.Touch.getDetail(1);if(device::SettingsScreen::closeCombo(a.x,a.y,b.x,b.y))closeSettings();}
 if(!storyPlayer.active()&&screen==Screen::Battle&&!battle.done&&detail.isDragging()&&detail.base_y>=25&&detail.base_y<160&&detail.base_x>=40&&detail.base_x<280){camera=clampf(camera-float(detail.deltaX()),0,880);manualCameraUntil=millis()+2500;}
#ifdef CHAOS_LAUNCHER
 static bool confirmed=false;if(!confirmed&&millis()>30000){confirmed=true;launcher::confirm();}  // 30 秒動いた＝正常に起動できたとランチャーへ知らせる
#endif
 uint32_t now=millis();if(frameCapMs&&now-lastFrame<frameCapMs){updateAudio();delay(1);return;}
 uint32_t dt=now-lastFrame;if(!dt)dt=1;lastFrame=now;uint32_t start=micros(),interval=start-lastFrameUs;lastFrameUs=start;lastIntervalUs=interval;frameNo++;
 testDrive(now);
 if(chapterCard.active&&chapterCard.update(dt))chapterDone();
 if(screen==Screen::Title)titleScreen.update(dt);
 // 航行（Travel.h の Pose が正）。恒星間の巡航に入ったら、その作戦の船内の会話（transit）を 1 度だけ挟む。会話の間は航行を止める
 if(screen==Screen::Travel&&!storyPlayer.active()){if(storyPlayer.completedTrigger==uint8_t(story::Trigger::Transit))audio.stop();storyPlayer.completedTrigger=255;voyage.update(dt);if(!transitChecked&&voyage.journey().phase()==nav::Phase::Cruise){transitChecked=true;presenter.settle();if(storyPlayer.playTransit(voyage.journey().target()))prepareStoryAudio(-1,voyage.journey().target(),false);}else if(voyage.landingReady())arrive();}
 bool narrativeFrame=storyPlayer.active();if(narrativeFrame)storyPlayer.update(dt);
 else if(screen==Screen::Battle&&storyPlayer.enabled&&storyPlayer.completedTrigger!=255){uint8_t done=storyPlayer.completedTrigger;storyPlayer.completedTrigger=255;if(done==8)storyPlayer.play(0);else if(done==0)storyPlayer.play(1);else if(done==4)storyPlayer.play(6);if(!storyPlayer.active())storyPlayer.nextQueued();narrativeFrame=storyPlayer.active();}
 // 章の終わり: 公開中の章の最後の作戦に勝ち、勝利・帰投の会話が済んだら（ブラウザの result と同じ順）
 if(screen==Screen::Battle&&!narrativeFrame&&!chapterClosed&&!chapterCard.active&&storyOutcome&&battle.done&&battle.won&&!practice&&storyPlayer.enabled&&!storyPlayer.pending()&&storyPlayer.completedTrigger==255&&chaos::story::closesChapter(battle.stage.id)){chapterClosed=true;chapterCard.open(battle.stage.id,true);}
 // エンディングの回想（Codex）: 最終勝利の会話のあと後日談を続け、終わったら格納庫へ戻る
 if(endingReplay&&!storyPlayer.active()&&storyPlayer.completedTrigger!=255){
  const uint8_t trigger=storyPlayer.completedTrigger;
  storyPlayer.completedTrigger=255;
  if(trigger==4&&storyPlayer.play(6,true))narrativeFrame=true;
  else{
   endingReplay=false;
   presenter.settle();
   audio.stop();
   storyPlayer.clear();
  }
 }
 uint64_t storyPush=device::perf().secSum[device::PsPush],storyAudio=device::perf().secSum[device::PsAudio];
 if(screen==Screen::Battle&&!narrativeFrame){
  {device::Timed t(device::PsUpdate);if(!battle.done){if(device::opt.substep){uint32_t left=dt;int guard=0;while(left&&guard++<8){uint32_t step=left>33?33:left;battle.update(step);left-=step;}}else battle.update(dt);effects();if(uint8_t cue=cues.poll(battle)){if(cue&chaos::play::BossSoon)message("LARGE UNIT SIGNAL RISING");if(cue&chaos::play::Finish)message("ENEMY BASE CRITICAL / PUSH");if(cue&chaos::play::Danger)message("DANGER / FORTRESS CRITICAL");}if(!practice&&!rehearsal&&battle.claimReward(save)){streak.record(battle.won,false);persist();}}else battle.update(dt);}
  if(storyPlayer.enabled){if(battle.done&&!storyOutcome){storyOutcome=true;storyPlayer.play(battle.won?4:5);}else if(!battle.done&&!storyImportant&&battle.elapsed>=12000){storyImportant=true;storyPlayer.play(2);}}
  if(test.mode==TestMode::None&&tilt.on&&M5.Imu.update()){auto data=M5.Imu.getImuData();float d=tilt.delta(data.accel.x);if(d!=0.f){camera=clampf(camera+d,0,880);manualCameraUntil=now+1200;}}
  if(now>manualCameraUntil&&!battle.done){float front=145;for(const auto&u:battle.units)if(u.used&&!u.side&&u.animation.state!=AnimState::Death)front=maximum(front,u.x);float desired=clampf(front-170,0,880);camera+=(desired-camera)*.12f;}
 }
 // 順序: Dbuf は「描画（前の転送と重なる）→ 転送の完了待ち → 音声の SD 読み込み（LCD が止まっている間だけ）→ 転送を発行」。
 // それ以外は従来どおり「転送の完了待ち → 描画 → 転送 → 音声」（Dma は前のフレームの転送が終わるまで canvas に書けない）。
 if(presenter.overlaps()){
  {device::Timed t(device::PsDraw);draw();}
  {device::Timed t(device::PsPush);presenter.settle();}
  updateAudio();
  if(!presentSkip){device::Timed t(device::PsPush);presenter.push();}
 }else{
  {device::Timed t(device::PsPush);presenter.settle();}
  {device::Timed t(device::PsDraw);draw();}
  if(!presentSkip){device::Timed t(device::PsPush);presenter.push();} // 設定の画面は中身が同じなら送らない
  updateAudio();
 }
 if(screen==Screen::Battle&&!narrativeFrame)renderer.tickEffects();
 workUs=micros()-start;device::perf().frame(interval,workUs);if(narrativeFrame){storyPerf.wasActive=true;storyPerf.frame(interval,workUs,uint32_t(device::perf().secSum[device::PsPush]-storyPush),uint32_t(device::perf().secSum[device::PsAudio]-storyAudio));}else if(storyPerf.wasActive){storyPerf.wasActive=false;storyPerf.report(storyPlayer.loadMicros,audio.queueGaps,audio.readErrors,storyPlayer.memory());}
}
