#pragma once
#include "Storage.h"
#include "JpFont.h"
#ifdef CHAOS_DEMO
#include "../runtime/demo/StoryData.h"  // 20 分デモの版（立ち絵は expansion の人物も含む）
#else
#include "../runtime/StoryData.h"
#endif
#include "../runtime/Campaign.h"
#ifdef CHAOS_DEMO
#include "../runtime/demo/StoryPortraits.h"
#else
#include "../runtime/StoryPortraits.h"
#endif
#include "../runtime/StoryCG.h"
#include "../runtime/StoryBoss.h"
#include "../runtime/StoryBossArt.h"
#include <Preferences.h>
namespace device {
class StoryUI {
 struct Entry{uint16_t id=65535;uint16_t*data=nullptr;};Entry cache[16];size_t used_=0;struct CGEntry{uint8_t id=255;uint16_t*data=nullptr;};CGEntry cgCache_[3];size_t cgCount_=0;uint16_t*charon_=nullptr;uint8_t queue_[8]{},queueCount_=0;
 chaos::story::Save save_=chaos::story::initialSave();chaos::story::Player player_;Preferences prefs;bool protected_=false;int lastIndex_=-1;int actors_[2]={-1,-1};uint8_t actorExpressions_[2]{};const chaos::story::Line*history_[64]{};uint8_t historyCount_=0,logCursor_=0;uint16_t renderedScene_=65535,renderedIndex_=65535;size_t renderedBytes_=SIZE_MAX;bool renderedAuto_=false,renderedLog_=false;uint8_t renderedCursor_=255;
 bool hold_=false;int voicedScene_=-1,voicedLine_=-1;
 void persist(){if(protected_||hold_)return;chaos::story::seal(save_);chaos::story::Save previous{};if(prefs.getBytesLength("data")==sizeof previous&&prefs.getBytes("data",&previous,sizeof previous)==sizeof previous&&chaos::story::valid(previous))if(prefs.putBytes("backup",&previous,sizeof previous)!=sizeof previous)return;prefs.putBytes("data",&save_,sizeof save_);}
 void loadPortrait(uint8_t character,uint8_t expression=0){uint16_t id=chaos::story::portraitKey(character,expression);if(character>=sizeof(chaos::story::names)/sizeof(chaos::story::names[0])||used_>=sizeof(cache)/sizeof(cache[0]))return;for(size_t i=0;i<used_;i++)if(cache[i].id==id)return;const auto&r=chaos::story::portraitAsset(id);if(!r.path||r.bytes!=51200)return;uint32_t t=micros();auto*p=(uint16_t*)psramAllocate(r.bytes);if(!p){loadFailures++;return;}{CardLease lease;File f=SD.open(r.path);bool ok=f&&f.size()==r.bytes&&f.read((uint8_t*)p,r.bytes)==r.bytes;f.close();if(!ok||chaos::crc32(p,r.bytes)!=r.crc){free(p);loadFailures++;return;}}cache[used_++]={id,p};loadMicros+=micros()-t;}
 void loadCG(uint8_t id){if(id>=sizeof(chaos::story::cgAssets)/sizeof(chaos::story::cgAssets[0]))return;for(size_t i=0;i<cgCount_;i++)if(cgCache_[i].id==id)return;if(cgCount_>=3){loadFailures++;return;}const auto&r=chaos::story::cgAssets[id];if(!r.path||r.bytes!=153600)return;uint32_t start=micros();auto*p=(uint16_t*)psramAllocate(r.bytes);if(!p){loadFailures++;return;}{CardLease lease;File file=SD.open(r.path);bool ok=file&&file.size()==r.bytes&&file.read((uint8_t*)p,r.bytes)==r.bytes;file.close();if(!ok||chaos::crc32(p,r.bytes)!=r.crc){free(p);loadFailures++;return;}}cgCache_[cgCount_++]={id,p};loadMicros+=micros()-start;}
 void loadCharon(){uint32_t start=micros();auto*p=(uint16_t*)psramAllocate(chaos::story::kCharonBytes);if(!p){loadFailures++;return;}{CardLease lease;File file=SD.open("/ChaosHead/story/boss/charon.rgb");bool ok=file&&file.size()==chaos::story::kCharonBytes&&file.read((uint8_t*)p,chaos::story::kCharonBytes)==chaos::story::kCharonBytes;file.close();if(!ok||chaos::crc32(p,chaos::story::kCharonBytes)!=chaos::story::kCharonCrc){free(p);loadFailures++;return;}}charon_=p;loadMicros+=micros()-start;}
 void lineText(M5Canvas&c,const char*text,size_t bytes){int x=8,y=160;char glyph[5]{};for(size_t i=0;i<bytes;){size_t next=chaos::story::utf8Next(text,i),n=next-i;if(n>4)break;memcpy(glyph,text+i,n);glyph[n]=0;int w=c.textWidth(glyph);if(x+w>312||glyph[0]=='\n'){x=8;y+=14;}if(y>205)break;if(glyph[0]!='\n'){c.drawString(glyph,x,y);x+=w;}i=next;}}
public:
 bool enabled=true;uint32_t loadFailures=0,loadMicros=0;uint16_t stage=1;uint8_t completedTrigger=255;
 void begin(){prefs.begin("chaosstory",false);size_t n=prefs.getBytesLength("data");if(n==sizeof save_&&prefs.getBytes("data",&save_,sizeof save_)==sizeof save_&&chaos::story::valid(save_))return;if(n){if(n>4096)protected_=true;else{void*p=malloc(n);if(!p)protected_=true;else{if(prefs.getBytes("data",p,n)!=n)protected_=true;else{char key[16];snprintf(key,sizeof key,"raw%08lx",(unsigned long)chaos::crc32(p,n));if(!prefs.isKey(key)&&prefs.putBytes(key,p,n)!=n)protected_=true;}free(p);}}}if(prefs.getBytesLength("backup")!=sizeof save_||prefs.getBytes("backup",&save_,sizeof save_)!=sizeof save_||!chaos::story::valid(save_))save_=chaos::story::initialSave();}
void drawBoss(M5Canvas&c,const chaos::Fighter&u,int camera){int x=int(u.x)-camera;if(x<-96||x>416)return;uint8_t frame=u.animation.state==chaos::AnimState::Retreat?7:u.animation.state==chaos::AnimState::Death?6:u.animation.state==chaos::AnimState::Hit?5:u.animation.state==chaos::AnimState::Attack?(u.animation.elapsed<200?3:4):u.hp<u.maxHp*.5?6:u.animation.state==chaos::AnimState::Move?1+(u.animation.elapsed/150)%2:0;if(charon_)c.pushImage(x-48,64,96,96,charon_+frame*96*96,(uint16_t)0xf81f);else{c.fillRoundRect(x-30,103,60,45,4,0x4208);c.drawCircle(x+22,100,15,0xfd20);}if(u.animation.state==chaos::AnimState::Attack&&u.animation.elapsed>=200&&u.animation.elapsed<430){c.drawLine(x-28,108,int(u.targetX)-camera,133,0x07ff);c.drawLine(x-28,109,int(u.targetX)-camera,134,0xffff);}c.fillRect(x-35,60,70,3,0x7800);c.fillRect(x-35,60,int(70*u.hp/u.maxHp),2,0xffe0);}
 // 試験（シリアルの rehearse）の間は既読の印を NVS へ書かない。戻すときに NVS から読み直す
 void hold(bool on){if(hold_&&!on){hold_=false;begin();}else hold_=on;}
 bool pending()const{return queueCount_>0;}int sceneId()const{const auto*s=player_.scene();return player_.active()&&s?int(s->id):-1;}int lineIndex()const{return player_.active()?int(player_.index()):-1;}
 bool active()const{return player_.active();}bool openingSeen()const{return chaos::story::seen(save_,800);}size_t memory()const{return used_*51200+cgCount_*153600+(charon_?chaos::story::kCharonBytes:0);}
 void clear(){player_.cancel();queueCount_=0;for(auto&e:cache){free(e.data);e=Entry{};}used_=0;for(auto&e:cgCache_){free(e.data);e=CGEntry{};}cgCount_=0;free(charon_);charon_=nullptr;}
 void prepare(uint16_t id,bool opening=false){clear();stage=id;loadMicros=loadFailures=0;for(const auto&s:chaos::story::scenes)if(s.stage==id||(opening&&s.id==800))for(size_t i=0;i<s.count;i++){loadPortrait(s.lines[i].speaker,s.lines[i].expression);loadCG(s.lines[i].cg);}if(chaos::charonEncounter(id))loadCharon();}
 // 公開範囲の外の作戦の会話は出さない（判定は runtime/Campaign.h。ブラウザと同じ）
 bool play(uint8_t trigger){if(!enabled||(trigger!=8&&!chaos::story::released(stage)))return false;if(player_.active()){if(queueCount_>=8)return false;queue_[queueCount_++]=trigger;return true;}uint16_t id=trigger==8?800:(stage-1)*8+trigger;bool ok=player_.start(chaos::story::find(id),save_);if(ok){renderedScene_=65535;logVisible=false;lastIndex_=-1;actors_[0]=actors_[1]=-1;completedTrigger=255;}return ok;}
 void cancel(){player_.cancel();queueCount_=0;}
 bool nextQueued(){if(active()||!queueCount_)return false;uint8_t trigger=queue_[0];for(int i=1;i<queueCount_;i++)queue_[i-1]=queue_[i];queueCount_--;return play(trigger);}
 // 声（デモ）: 行が変わるたびに onLine(場面の id, 行)（終わったら -1,-1）。オートの間は voiceBusy() が true のあいだ次の行へ送らない
 void(*onLine)(int scene,int line)=nullptr;bool(*voiceBusy)()=nullptr;
 void announce(){int s=sceneId(),i=lineIndex();if(s!=voicedScene_||i!=voicedLine_){voicedScene_=s;voicedLine_=i;if(onLine)onLine(s,i);}}
 void setAuto(bool on){save_.autoMode=on;chaos::story::seal(save_);}void markSeen(uint16_t id){chaos::story::mark(save_,id);}bool autoMode()const{return save_.autoMode;}
 void update(uint32_t dt){if(logVisible)return;bool was=active();bool waitVoice=voiceBusy&&save_.autoMode&&player_.completeText()&&voiceBusy();if(!waitVoice)player_.update(dt);if(was&&!active())finish();announce();}
 void finish(){const auto*s=player_.scene();completedTrigger=s?uint8_t(s->trigger):255;persist();}
 void input(int x,int y){if(!active())return;if(y<216)return;if(logVisible){if(x<80&&logCursor_)logCursor_--;else if(x<160&&logCursor_+1<historyCount_)logCursor_++;else if(x>=160)logVisible=false;return;}if(x<80){player_.next();}else if(x<160){save_.autoMode=!save_.autoMode;chaos::story::seal(save_);persist();}else if(x<240){player_.skip();}else{logVisible=true;logCursor_=historyCount_?historyCount_-1:0;}if(!active())finish();announce();}
 bool logVisible=false;
 void draw(M5Canvas&c){const auto*l=player_.line();const auto*scene=player_.scene();if(!l||!scene)return;bool full=renderedScene_!=scene->id||renderedIndex_!=player_.index()||renderedLog_!=logVisible||renderedCursor_!=logCursor_;bool textChanged=renderedBytes_!=player_.visibleBytes(),controlsChanged=renderedAuto_!=bool(save_.autoMode);if(!full&&!textChanged&&!controlsChanged)return;renderedScene_=scene->id;renderedIndex_=player_.index();renderedBytes_=player_.visibleBytes();renderedLog_=logVisible;renderedCursor_=logCursor_;renderedAuto_=save_.autoMode;c.setFont(jpFont());c.setTextSize(1);c.setTextDatum(top_left);c.setTextColor(0xffff);if(!full){if(textChanged&&!logVisible){c.fillRect(0,154,320,60,0x1082);lineText(c,l->text,player_.visibleBytes());}if(controlsChanged){c.fillRect(80,216,80,24,0x0843);c.setTextColor(0x9cf3);c.drawString(save_.autoMode?"AUTO ON":"AUTO OFF",85,222);}c.setFont(nullptr);return;}c.fillScreen(0x0843);for(size_t i=0;i<cgCount_;i++)if(cgCache_[i].id==player_.cg())c.pushImage(0,0,320,240,cgCache_[i].data);if(lastIndex_!=player_.index()){lastIndex_=player_.index();if(actors_[l->position?0:1]==l->speaker)actors_[l->position?0:1]=-1;actors_[l->position?1:0]=l->speaker;actorExpressions_[l->position?1:0]=l->expression;if(historyCount_==64){for(int h=1;h<64;h++)history_[h-1]=history_[h];historyCount_=63;}history_[historyCount_++]=l;}
  c.setClipRect(0,0,320,132);for(int side=0;side<2;side++){int actor=actors_[side];if(actor<0)continue;const uint16_t*image=nullptr;for(size_t j=0;j<used_;j++)if(cache[j].id==chaos::story::portraitKey(actor,actorExpressions_[side]))image=cache[j].data;if(image)c.pushImage(side*160,0,160,160,image,(uint16_t)0xf81f);else c.drawString("立ち絵未ロード",side*160+12,65);if(actor!=l->speaker){for(int y=0;y<132;y+=2)c.drawFastHLine(side*160,y,160,0x0843);}}
  c.clearClipRect();c.fillRect(0,134,320,80,0x1082);c.setTextColor(0xffd2);c.drawString(chaos::story::names[l->speaker],8,139);c.setTextColor(0xffff);if(logVisible&&historyCount_){const auto*old=history_[logCursor_];c.fillRect(0,134,320,80,0x1082);c.drawString(chaos::story::names[old->speaker],8,139);lineText(c,old->text,chaos::story::textBytes(old->text));}else lineText(c,l->text,player_.visibleBytes());c.setTextColor(0x9cf3);c.drawString(logVisible?"PREV":"次へ",8,222);c.drawString(logVisible?"NEXT":save_.autoMode?"AUTO ON":"AUTO OFF",85,222);c.drawString(logVisible?"BACK":"SKIP",168,222);c.drawString("LOG",250,222);c.setFont(nullptr);
 }
};
}
