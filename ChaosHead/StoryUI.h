#pragma once
#include "Storage.h"
#include "../runtime/StoryData.h"
#include "../runtime/Campaign.h"
#include "../runtime/StoryPortraits.h"
#include "../runtime/StoryCG.h"
#include "../runtime/StoryAssets.h"
#include "../runtime/StoryTextLayout.h"
#include "../runtime/StoryEmission.h"
#include "../runtime/StoryBoss.h"
#include <Preferences.h>
namespace device {
class StoryUI {
 struct Entry{uint16_t id=65535;uint16_t*data=nullptr;};Entry cache[chaos::story::kPortraitSlots];size_t used_=0;struct CGEntry{uint8_t id=255;uint16_t*data=nullptr;};CGEntry cgCache_[chaos::story::kSceneCGSlots];size_t cgCount_=0;uint16_t*charon_=nullptr;uint8_t queue_[8]{},queueCount_=0;
 chaos::story::Save save_=chaos::story::initialSave();chaos::story::Player player_;Preferences prefs;bool protected_=false,replaying_=false,hold_=false;int lastIndex_=-1;int actors_[2]={-1,-1};uint8_t actorExpressions_[2]{};const chaos::story::Line*history_[64]{};uint8_t historyCount_=0,logCursor_=0;uint16_t renderedScene_=65535,renderedIndex_=65535;size_t renderedBytes_=SIZE_MAX;bool renderedAuto_=false,renderedLog_=false;uint8_t renderedCursor_=255,renderedMouth_=0;
 void persist(){if(protected_||hold_)return;chaos::story::seal(save_);chaos::story::Save previous{};if(prefs.getBytesLength("data")==sizeof previous&&prefs.getBytes("data",&previous,sizeof previous)==sizeof previous&&chaos::story::valid(previous))if(prefs.putBytes("backup",&previous,sizeof previous)!=sizeof previous)return;prefs.putBytes("data",&save_,sizeof save_);}
 void loadPortrait(uint8_t character,uint8_t expression=0){uint16_t id=chaos::story::portraitKey(character,expression);if(character>=sizeof(chaos::story::portraits)/sizeof(chaos::story::portraits[0])||used_>=sizeof(cache)/sizeof(cache[0]))return;for(size_t i=0;i<used_;i++)if(cache[i].id==id)return;const auto&r=chaos::story::portraitAsset(id);if(!r.path||r.bytes!=chaos::story::kPortraitBytes)return;uint32_t t=micros();auto*p=(uint16_t*)psramAllocate(r.bytes);if(!p){loadFailures++;return;}{bool ok=fileRead(r.path,p,r.bytes);if(!ok||chaos::crc32(p,r.bytes)!=r.crc){free(p);loadFailures++;return;}}cache[used_++]={id,p};loadMicros+=micros()-t;}
 void loadCG(uint8_t id){if(id>=sizeof(chaos::story::cgAssets)/sizeof(chaos::story::cgAssets[0]))return;for(size_t i=0;i<cgCount_;i++)if(cgCache_[i].id==id)return;if(cgCount_>=chaos::story::kSceneCGSlots)return;/* 枠が埋まったら残りは表示のときに読む（showCG） */const auto&r=chaos::story::cgAssets[id];if(!r.path||r.bytes!=chaos::story::kSceneCGBytes)return;uint32_t start=micros();auto*p=(uint16_t*)psramAllocate(r.bytes);if(!p){loadFailures++;return;}{bool ok=fileRead(r.path,p,r.bytes);if(!ok||chaos::crc32(p,r.bytes)!=r.crc){free(p);loadFailures++;return;}}cgCache_[cgCount_++]={id,p};loadMicros+=micros()-start;}
 // 表示する CG が枠に無ければ、今は表示していない CG を 1 枚外して読む。rewrite の台本はプロローグだけで 6 枚の CG を使い、
 // 作戦の会話と合わせると 3 枠を超える。全部を先に読むと PSRAM の予約（kStoryCacheLimit）を超えるため、超えた分は会話の行が
 // その CG に来たときに SD から読む（1 枚 150KB、会話の間だけで戦闘は止まっている）。
 void showCG(uint8_t id){if(id==255||id>=sizeof(chaos::story::cgAssets)/sizeof(chaos::story::cgAssets[0]))return;for(size_t i=0;i<cgCount_;i++)if(cgCache_[i].id==id)return;
  if(cgCount_>=chaos::story::kSceneCGSlots){size_t victim=0;free(cgCache_[victim].data);for(size_t i=victim+1;i<cgCount_;i++)cgCache_[i-1]=cgCache_[i];cgCache_[--cgCount_]=CGEntry{};}
  loadCG(id);}
 void loadCharon(){uint32_t start=micros();auto*p=(uint16_t*)psramAllocate(chaos::story::kCharonBytes);if(!p){loadFailures++;return;}{bool ok=fileRead("/ChaosHead/story/boss/charon.rgb",p,chaos::story::kCharonBytes);if(!ok||chaos::crc32(p,chaos::story::kCharonBytes)!=chaos::story::kCharonCrc){free(p);loadFailures++;return;}}charon_=p;loadMicros+=micros()-start;}
 const uint16_t* portraitPixels(uint8_t speaker,uint8_t expression) const {
  const auto key=chaos::story::portraitKey(speaker,expression);
  for(size_t i=0;i<used_;i++)if(cache[i].id==key)return cache[i].data;
  return nullptr;
 }
 void paintSpeechLight(M5Canvas& canvas,const chaos::story::Line& line,uint8_t mouth,bool restore) const {
  const auto* anchor=chaos::story::speechEmission(line.speaker);
  const auto* pixels=portraitPixels(line.speaker,line.expression);
  if(!anchor||!pixels)return;
  const int left=line.position?160:0;
  const int x=left+anchor->x,y=anchor->y,r=anchor->radius;
  if(restore){
   // Restore the original CG and alpha-keyed portrait just inside the lamp area.
   canvas.setClipRect(x-r,y-r,2*r+1,2*r+1);
   canvas.fillRect(x-r,y-r,2*r+1,2*r+1,0x0843);
   for(size_t i=0;i<cgCount_;i++)
    if(cgCache_[i].id==player_.cg())canvas.pushImage(0,0,320,240,cgCache_[i].data);
   canvas.pushImage(left,0,160,160,pixels,uint16_t(0xf81f));
   canvas.clearClipRect();
  }
  if(mouth)canvas.fillEllipse(x,y,1+(r-1)*mouth/7,1,anchor->color);
 }
 void lineText(M5Canvas& canvas,const char* text,size_t visible){
  using namespace chaos::story;
  auto measure=[&](const char* character,size_t bytes){
   char glyph[5]{};
   if(bytes>4)return 0;
   memcpy(glyph,character,bytes);
   return int(canvas.textWidth(glyph));
  };
  size_t start=0;
  for(int row=0;row<kDialogueRows&&start<visible;row++){
   const TextRow layout=layoutRow(text,start,kDialogueWidth,measure);
   int x=8;
   for(size_t offset=layout.first;offset<layout.end&&offset<visible;){
    const size_t end=utf8Next(text,offset),bytes=end-offset;
    if(bytes>4||end>visible)break;
    char glyph[5]{};
    memcpy(glyph,text+offset,bytes);
    canvas.drawString(glyph,x,158+row*14);
    x+=canvas.textWidth(glyph);
    offset=end;
   }
   if(layout.next<=start)break;
   start=layout.next;
  }
 }
public:
 bool enabled=true;uint32_t loadFailures=0,loadMicros=0;uint16_t stage=1;uint8_t completedTrigger=255;
 void begin(){prefs.begin("chaosstory",false);size_t n=prefs.getBytesLength("data");if(n==sizeof save_&&prefs.getBytes("data",&save_,sizeof save_)==sizeof save_&&chaos::story::valid(save_))return;if(n){if(n>4096)protected_=true;else{void*p=malloc(n);if(!p)protected_=true;else{if(prefs.getBytes("data",p,n)!=n)protected_=true;else{char key[16];snprintf(key,sizeof key,"raw%08lx",(unsigned long)chaos::crc32(p,n));if(!prefs.isKey(key)&&prefs.putBytes(key,p,n)!=n)protected_=true;}free(p);}}}if(prefs.getBytesLength("backup")!=sizeof save_||prefs.getBytes("backup",&save_,sizeof save_)!=sizeof save_||!chaos::story::valid(save_))save_=chaos::story::initialSave();}
void drawBoss(M5Canvas&c,const chaos::Fighter&u,int camera){int x=int(u.x)-camera;if(x<-96||x>416)return;uint8_t frame=u.animation.state==chaos::AnimState::Retreat?7:u.animation.state==chaos::AnimState::Death?6:u.animation.state==chaos::AnimState::Hit?5:u.animation.state==chaos::AnimState::Attack?(u.animation.elapsed<200?3:4):u.hp<u.maxHp*.5?6:u.animation.state==chaos::AnimState::Move?1+(u.animation.elapsed/150)%2:0;if(charon_)c.pushImage(x-48,64,96,96,charon_+frame*96*96,(uint16_t)0xf81f);else{c.fillRoundRect(x-30,103,60,45,4,0x4208);c.drawCircle(x+22,100,15,0xfd20);}if(u.animation.state==chaos::AnimState::Attack&&u.animation.elapsed>=200&&u.animation.elapsed<430){c.drawLine(x-28,108,int(u.targetX)-camera,133,0x07ff);c.drawLine(x-28,109,int(u.targetX)-camera,134,0xffff);}c.fillRect(x-35,60,70,3,0x7800);c.fillRect(x-35,60,int(70*u.hp/u.maxHp),2,0xffe0);}
 // 設定の画面から: 文字送りの速さ（1 文字あたりの ms・10..100）と自動送り。物語の保存（chaosstory）が正で、変わったときだけ書く
 uint8_t textSpeedMs()const{return save_.textSpeed;}bool autoMode()const{return save_.autoMode;}
 void setPrefs(int ms,bool autoOn){ms=ms<10?10:ms>100?100:ms;if(save_.textSpeed==ms&&bool(save_.autoMode)==autoOn)return;save_.textSpeed=uint8_t(ms);save_.autoMode=autoOn?1:0;renderedScene_=65535;persist();}
 // 試験（シリアルの rehearse）の間は既読の印を NVS へ書かない。戻すときに NVS から読み直す
 void hold(bool on){if(hold_&&!on){hold_=false;begin();}else hold_=on;}
 const char*lineText()const{const auto*l=player_.line();return player_.active()&&l?l->text:nullptr;} // 声の追従（runtime/Voice.h）用: 今出している行の文字
 bool pending()const{return queueCount_>0;}int sceneId()const{const auto*s=player_.scene();return player_.active()&&s?int(s->id):-1;}int lineIndex()const{return player_.active()?int(player_.index()):-1;}
 bool active()const{return player_.active();}bool openingSeen()const{return chaos::story::seen(save_,800);}size_t memory()const{return used_*chaos::story::kPortraitBytes+cgCount_*chaos::story::kSceneCGBytes+(charon_?chaos::story::kCharonBytes:0);}
 void clear(){player_.cancel();queueCount_=0;completedTrigger=255;for(auto&e:cache){free(e.data);e=Entry{};}used_=0;for(auto&e:cgCache_){free(e.data);e=CGEntry{};}cgCount_=0;free(charon_);charon_=nullptr;}
 void prepare(uint16_t id,bool opening=false){clear();stage=id;loadMicros=loadFailures=0;chaos::story::visitBattleStoryAssets(id,opening,[this](const chaos::story::Line& line){loadPortrait(line.speaker,line.expression);loadCG(line.cg);});if(chaos::charonEncounter(id))loadCharon();}
 uint16_t activeSceneId()const{return active()?player_.scene()->id:65535;}
 bool endingSeen()const{return chaos::story::seen(save_,798);}
 bool play(uint8_t trigger,bool replay=false){
  // 公開範囲の外の作戦の会話は出さない（判定は runtime/Campaign.h。ブラウザと同じ）
  if(!enabled||(trigger!=8&&!chaos::story::released(stage)))return false;
  const uint16_t id=trigger==8?800:(stage-1)*8+trigger;
  const auto* scene=chaos::story::find(id);
  if(!scene)return false;
  if(player_.active()){
   if(replay||queueCount_>=8)return false;
   queue_[queueCount_++]=trigger;
   return true;
  }
  if(!player_.start(scene,save_,replay))return false;
  replaying_=replay;
  renderedScene_=65535;logVisible=false;lastIndex_=-1;
  actors_[0]=actors_[1]=-1;completedTrigger=255;
  return true;
 }
 bool beginEndingReplay(){
  if(!endingSeen()||active())return false;
  clear();
  stage=100;
  enabled=true;
  loadMicros=loadFailures=0;
  for(const auto id:{796,798}){
   const auto* scene=chaos::story::find(id);
   if(!scene)continue;
   for(size_t i=0;i<scene->count;i++){
    loadPortrait(scene->lines[i].speaker,scene->lines[i].expression);
    loadCG(scene->lines[i].cg);
   }
  }
  return play(4,true);
 }
 bool playTransit(uint16_t id){
  const auto* scene=chaos::story::transitForStage(id);
  // 航行中の船内の会話（transit）。到着する作戦が公開範囲のときだけ
  if(!enabled||!scene||!chaos::story::released(id)||chaos::story::seen(save_,scene->id))return false;
  clear();
  loadMicros=loadFailures=0;
  for(size_t i=0;i<scene->count;i++){loadPortrait(scene->lines[i].speaker,scene->lines[i].expression);loadCG(scene->lines[i].cg);}
  if(!player_.start(scene,save_))return false;
  replaying_=false;
  renderedScene_=65535;
  logVisible=false;
  lastIndex_=-1;
  actors_[0]=actors_[1]=-1;
  completedTrigger=255;
  return true;
 }
 void cancel(){player_.cancel();queueCount_=0;}
 bool nextQueued(){if(active()||!queueCount_)return false;uint8_t trigger=queue_[0];for(int i=1;i<queueCount_;i++)queue_[i-1]=queue_[i];queueCount_--;return play(trigger);}
 void voicePlaying(bool playing){player_.voicePlaying(playing);} // 声が鳴っている間はオートで進まない（runtime/Dialogue.h）
 void update(uint32_t dt){if(logVisible)return;bool was=active();player_.update(dt);if(was&&!active())finish();}
 void finish(){const auto*s=player_.scene();completedTrigger=s?uint8_t(s->trigger):255;if(!replaying_)persist();}
 void input(int x,int y){if(!active())return;if(y<216)return;if(logVisible){if(x<80&&logCursor_)logCursor_--;else if(x<160&&logCursor_+1<historyCount_)logCursor_++;else if(x>=160)logVisible=false;return;}if(x<80){player_.next();}else if(x<160){save_.autoMode=!save_.autoMode;persist();}else if(x<240){player_.skip();}else{logVisible=true;logCursor_=historyCount_?historyCount_-1:0;}if(!active())finish();}
 bool logVisible=false;
 // 丸い画面（StopWatch・RoundUi.h）の物語の画面用: 今見せる行（ログを開いていれば昔の行）・見せる長さ・声の強さ・発光の位置。
 // artSerial は draw() が場面の絵を描き直すたびに増える（丸い画面はそのときだけ絵を写し直す）
 uint32_t artSerial=0;
 void redraw(){renderedScene_=65535;}
 const chaos::story::Line*shownLine(){if(logVisible&&historyCount_)return history_[logCursor_];return player_.line();}
 size_t shownBytes(){return logVisible&&historyCount_?chaos::story::textBytes(history_[logCursor_]->text):player_.visibleBytes();}
 int mouthLevel(){const auto*l=player_.line();return l&&!logVisible?int(player_.mouth()):0;}
 bool lamp(int&x,int&y,int&r){const auto*l=player_.line();if(!l)return false;const auto*a=chaos::story::speechEmission(l->speaker);if(!a||!portraitPixels(l->speaker,l->expression))return false;x=(l->position?160:0)+a->x;y=a->y;r=a->radius;return true;}
 void draw(M5Canvas&c){const auto*l=player_.line();const auto*scene=player_.scene();if(!l||!scene)return;bool full=renderedScene_!=scene->id||renderedIndex_!=player_.index()||renderedLog_!=logVisible||renderedCursor_!=logCursor_;bool textChanged=renderedBytes_!=player_.visibleBytes(),controlsChanged=renderedAuto_!=bool(save_.autoMode);const uint8_t mouth=!logVisible&&chaos::story::speechEmission(l->speaker)?player_.mouth():0;const bool lightChanged=renderedMouth_!=mouth;if(!full&&!textChanged&&!controlsChanged&&!lightChanged)return;if(full){showCG(player_.cg());artSerial++;}renderedMouth_=mouth;renderedScene_=scene->id;renderedIndex_=player_.index();renderedBytes_=player_.visibleBytes();renderedLog_=logVisible;renderedCursor_=logCursor_;renderedAuto_=save_.autoMode;c.setFont(&fonts::lgfxJapanGothic_12);c.setTextSize(1);c.setTextDatum(top_left);c.setTextColor(0xffff);if(!full){if(lightChanged)paintSpeechLight(c,*l,mouth,true);if(textChanged&&!logVisible){c.fillRect(0,154,320,60,0x1082);lineText(c,l->text,player_.visibleBytes());}if(controlsChanged){c.fillRect(80,216,80,24,0x0843);c.setTextColor(0x9cf3);c.drawString(save_.autoMode?"AUTO ON":"AUTO OFF",85,222);}c.setFont(nullptr);return;}c.fillScreen(0x0843);for(size_t i=0;i<cgCount_;i++)if(cgCache_[i].id==player_.cg())c.pushImage(0,0,320,240,cgCache_[i].data);if(lastIndex_!=player_.index()){lastIndex_=player_.index();if(actors_[l->position?0:1]==l->speaker)actors_[l->position?0:1]=-1;actors_[l->position?1:0]=l->speaker;actorExpressions_[l->position?1:0]=l->expression;if(historyCount_==64){for(int h=1;h<64;h++)history_[h-1]=history_[h];historyCount_=63;}history_[historyCount_++]=l;}
  c.setClipRect(0,0,320,132);for(int side=0;side<2;side++){int actor=actors_[side];if(actor<0)continue;const uint16_t*image=portraitPixels(actor,actorExpressions_[side]);if(image)c.pushImage(side*160,0,160,160,image,(uint16_t)0xf81f);else c.drawString("立ち絵未ロード",side*160+12,65);if(actor!=l->speaker){for(int y=0;y<132;y+=2)c.drawFastHLine(side*160,y,160,0x0843);}}
  paintSpeechLight(c,*l,mouth,false);c.clearClipRect();c.fillRect(0,134,320,80,0x1082);c.setTextColor(0xffd2);c.drawString(chaos::story::names[l->speaker],8,139);c.setTextColor(0xffff);if(logVisible&&historyCount_){const auto*old=history_[logCursor_];c.fillRect(0,134,320,80,0x1082);c.drawString(chaos::story::names[old->speaker],8,139);lineText(c,old->text,chaos::story::textBytes(old->text));}else lineText(c,l->text,player_.visibleBytes());c.setTextColor(0x9cf3);c.drawString(logVisible?"PREV":"次へ",8,222);c.drawString(logVisible?"NEXT":save_.autoMode?"AUTO ON":"AUTO OFF",85,222);c.drawString(logVisible?"BACK":"SKIP",168,222);c.drawString("LOG",250,222);c.setFont(nullptr);
 }
};
}
