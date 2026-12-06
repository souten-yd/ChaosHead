#pragma once
#include "Storage.h"
#include "../runtime/StoryData.h"
#include "../runtime/StoryPortraits.h"
#include <Preferences.h>
namespace device {
class StoryUI {
 struct Entry{uint8_t id=255;uint16_t*data=nullptr;};Entry cache[10];size_t used_=0;
 chaos::story::Save save_=chaos::story::initialSave();chaos::story::Player player_;Preferences prefs;bool protected_=false;int lastIndex_=-1;int actors_[2]={-1,-1};const chaos::story::Line*history_[64]{};uint8_t historyCount_=0,logCursor_=0;
 void persist(){if(protected_)return;chaos::story::seal(save_);chaos::story::Save previous{};if(prefs.getBytesLength("data")==sizeof previous&&prefs.getBytes("data",&previous,sizeof previous)==sizeof previous&&chaos::story::valid(previous))if(prefs.putBytes("backup",&previous,sizeof previous)!=sizeof previous)return;prefs.putBytes("data",&save_,sizeof save_);}
 void loadPortrait(uint8_t id){if(id>=65||used_>=sizeof(cache)/sizeof(cache[0]))return;for(size_t i=0;i<used_;i++)if(cache[i].id==id)return;const auto&r=chaos::story::portraits[id];if(!r.path||r.bytes!=51200)return;uint32_t t=micros();auto*p=(uint16_t*)psramAllocate(r.bytes);if(!p){loadFailures++;return;}{CardLease lease;File f=SD.open(r.path);bool ok=f&&f.size()==r.bytes&&f.read((uint8_t*)p,r.bytes)==r.bytes;f.close();if(!ok||chaos::crc32(p,r.bytes)!=r.crc){free(p);loadFailures++;return;}}cache[used_++]={id,p};loadMicros+=micros()-t;}
 void lineText(M5Canvas&c,const char*text,size_t bytes){int x=8,y=160;char glyph[5]{};for(size_t i=0;i<bytes;){size_t next=chaos::story::utf8Next(text,i),n=next-i;if(n>4)break;memcpy(glyph,text+i,n);glyph[n]=0;int w=c.textWidth(glyph);if(x+w>312||glyph[0]=='\n'){x=8;y+=14;}if(y>205)break;if(glyph[0]!='\n'){c.drawString(glyph,x,y);x+=w;}i=next;}}
public:
 bool enabled=true;uint32_t loadFailures=0,loadMicros=0;uint16_t stage=1;uint8_t completedTrigger=255;
 void begin(){prefs.begin("chaosstory",false);size_t n=prefs.getBytesLength("data");if(n==sizeof save_&&prefs.getBytes("data",&save_,sizeof save_)==sizeof save_&&chaos::story::valid(save_))return;if(n){if(n>4096)protected_=true;else{void*p=malloc(n);if(!p)protected_=true;else{if(prefs.getBytes("data",p,n)!=n)protected_=true;else{char key[16];snprintf(key,sizeof key,"raw%08lx",(unsigned long)chaos::crc32(p,n));if(!prefs.isKey(key)&&prefs.putBytes(key,p,n)!=n)protected_=true;}free(p);}}}if(prefs.getBytesLength("backup")!=sizeof save_||prefs.getBytes("backup",&save_,sizeof save_)!=sizeof save_||!chaos::story::valid(save_))save_=chaos::story::initialSave();}
 bool active()const{return player_.active();}bool openingSeen()const{return chaos::story::seen(save_,800);}size_t memory()const{return used_*51200;}
 void clear(){player_.cancel();for(auto&e:cache){free(e.data);e=Entry{};}used_=0;}
 void prepare(uint16_t id,bool opening=false){clear();stage=id;loadMicros=loadFailures=0;for(const auto&s:chaos::story::scenes)if(s.stage==id||(opening&&s.id==800))for(size_t i=0;i<s.count;i++)loadPortrait(s.lines[i].speaker);}
 bool play(uint8_t trigger){if(!enabled)return false;uint16_t id=trigger==7?800:(stage-1)*8+trigger;bool ok=player_.start(chaos::story::find(id),save_);if(ok){logVisible=false;lastIndex_=-1;actors_[0]=actors_[1]=-1;completedTrigger=255;}return ok;}
 void cancel(){player_.cancel();}
 void update(uint32_t dt){if(logVisible)return;bool was=active();player_.update(dt);if(was&&!active())finish();}
 void finish(){const auto*s=player_.scene();completedTrigger=s?uint8_t(s->trigger):255;persist();}
 void input(int x,int y){if(!active())return;if(y<216)return;if(logVisible){if(x<80&&logCursor_)logCursor_--;else if(x<160&&logCursor_+1<historyCount_)logCursor_++;else if(x>=160)logVisible=false;return;}if(x<80){player_.next();}else if(x<160){save_.autoMode=!save_.autoMode;persist();}else if(x<240){player_.skip();}else{logVisible=true;logCursor_=historyCount_?historyCount_-1:0;}if(!active())finish();}
 bool logVisible=false;
 void draw(M5Canvas&c){c.fillScreen(0x0843);c.setFont(&fonts::lgfxJapanGothic_12);c.setTextSize(1);c.setTextDatum(top_left);c.setTextColor(0xffff);const auto*l=player_.line();if(!l){c.setFont(nullptr);return;}if(lastIndex_!=player_.index()){lastIndex_=player_.index();actors_[l->position?1:0]=l->speaker;if(historyCount_==64){for(int h=1;h<64;h++)history_[h-1]=history_[h];historyCount_=63;}history_[historyCount_++]=l;}
  c.setClipRect(0,0,320,132);for(int side=0;side<2;side++){int actor=actors_[side];if(actor<0)continue;const uint16_t*image=nullptr;for(size_t j=0;j<used_;j++)if(cache[j].id==actor)image=cache[j].data;if(image)c.pushImage(side*160,0,160,160,image,(uint16_t)0xf81f);else c.drawString("立ち絵未ロード",side*160+12,65);if(actor!=l->speaker){for(int y=0;y<132;y+=2)c.drawFastHLine(side*160,y,160,0x0843);}}
  c.clearClipRect();c.fillRect(0,134,320,80,0x1082);c.setTextColor(0xffd2);c.drawString(chaos::story::names[l->speaker],8,139);c.setTextColor(0xffff);if(logVisible&&historyCount_){const auto*old=history_[logCursor_];c.fillRect(0,134,320,80,0x1082);c.drawString(chaos::story::names[old->speaker],8,139);lineText(c,old->text,chaos::story::textBytes(old->text));}else lineText(c,l->text,player_.visibleBytes());c.setTextColor(0x9cf3);c.drawString(logVisible?"PREV":"次へ",8,222);c.drawString(logVisible?"NEXT":save_.autoMode?"AUTO ON":"AUTO OFF",85,222);c.drawString(logVisible?"BACK":"SKIP",168,222);c.drawString("LOG",250,222);c.setFont(nullptr);
 }
};
}
