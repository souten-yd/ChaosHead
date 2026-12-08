#pragma once
#include "Types.h"
namespace chaos { namespace story {
enum class Trigger:uint8_t {Before,Start,Important,Boss,Victory,Defeat,After,Retreat,Opening,Ending,Transit};
struct Line {uint8_t speaker,direction,expression,pose,position;const char*text;const char*reading;uint16_t durationMs;bool skippable;uint8_t cg=255;};
struct Scene {uint16_t id,stage;Trigger trigger;const Line*lines;uint16_t count;};
constexpr size_t kStoryBits=816;
#pragma pack(push,1)
struct Save {char magic[4];uint16_t version;uint8_t seen[kStoryBits/8];uint8_t autoMode,skipSeen,textSpeed;uint32_t crc;};
#pragma pack(pop)
inline void seal(Save&s){s.magic[0]='C';s.magic[1]='H';s.magic[2]='D';s.magic[3]='1';s.version=1;s.crc=crc32(&s,offsetof(Save,crc));}
inline Save initialSave(){Save s{};s.textSpeed=35;seal(s);return s;}
inline bool valid(const Save&s){return s.magic[0]=='C'&&s.magic[1]=='H'&&s.magic[2]=='D'&&s.magic[3]=='1'&&s.version==1&&s.autoMode<2&&s.skipSeen<2&&s.textSpeed>=10&&s.textSpeed<=100&&s.crc==crc32(&s,offsetof(Save,crc));}
inline bool seen(const Save&s,uint16_t id){return id<kStoryBits&&(s.seen[id/8]&(1u<<(id%8)));}
inline void mark(Save&s,uint16_t id){if(id<kStoryBits){s.seen[id/8]|=1u<<(id%8);seal(s);}}
inline size_t utf8Next(const char*s,size_t p){if(!s||!s[p])return p;size_t n=p+1;while(s[n]&&(uint8_t(s[n])&0xc0)==0x80)n++;return n;}
inline size_t textBytes(const char*s){size_t n=0;if(s)while(s[n])n++;return n;}
inline uint32_t codepoint(const char*s,size_t p){uint8_t c=s?uint8_t(s[p]):0;if(c<128)return c;uint32_t v=c&((c&0xe0)==0xc0?31:(c&0xf0)==0xe0?15:7);for(size_t i=p+1;s[i]&&(uint8_t(s[i])&0xc0)==0x80;i++)v=v<<6|(uint8_t(s[i])&63);return v;}
inline bool contains(const char*s,uint32_t c){for(size_t i=0;s[i];i=utf8Next(s,i))if(codepoint(s,i)==c)return true;return false;}
// 0 closed, 1 half, 2 open, 3 A, 4 I, 5 U, 6 E, 7 O.
inline uint8_t vowel(uint32_t c,uint32_t fallback){if(!c||contains(" 、。！？!?.,…—「」『』\n\r\tんンっッ",c))return 0;if(c>=0x30a1&&c<=0x30f6)c-=0x60;
 if(contains("あかさたなはまやらわがざだばぱぁゃゎ",c))return 3;if(contains("いきしちにひみりぎじぢびぴぃ",c))return 4;if(contains("うくすつぬふむゆるぐずづぶぷぅゅゔ",c))return 5;if(contains("えけせてねへめれげぜでべぺぇ",c))return 6;if(contains("おこそとのほもよろをごぞどぼぽぉょ",c))return 7;return fallback%2?1:2;}
class Player {
 const Scene*scene_=nullptr;Save*save_=nullptr;uint32_t age_=0,carry_=0,hold_=0;size_t bytes_=0,letters_=0;uint16_t index_=0;bool active_=false,replay_=false,voice_=false;
 void lineStart(){age_=carry_=hold_=0;bytes_=letters_=0;}
public:
 bool start(const Scene*scene,Save&save,bool replay=false){if(!scene||!scene->lines||!scene->count||scene->id>=kStoryBits||!valid(save))return false;scene_=scene;save_=&save;index_=0;active_=true;replay_=replay;lineStart();return true;}
 bool active()const{return active_;}const Scene*scene()const{return scene_;}uint16_t index()const{return index_;}size_t visibleBytes()const{return bytes_;}
 const Line*line()const{return scene_&&index_<scene_->count?scene_->lines+index_:nullptr;}
 bool completeText()const{const auto*l=line();return l&&bytes_==textBytes(l->text);}
 void finish(){if(active_&&!replay_)mark(*save_,scene_->id);active_=false;}
 void cancel(){active_=false;}
 void next(){if(!active_)return;if(!completeText()){bytes_=textBytes(line()->text);return;}if(++index_>=scene_->count){finish();return;}lineStart();}
 bool skip(){if(!active_)return false;for(size_t i=index_;i<scene_->count;i++)if(!scene_->lines[i].skippable)return false;finish();return true;}
 // 台詞の声が鳴っている間はオートで次へ進まない（声が鳴り終わってから durationMs+700 の残りの 700 ms だけ待つ）。呼ぶ側が毎フレーム渡す
 void voicePlaying(bool playing){voice_=playing;}
 void update(uint32_t ms){if(!active_)return;if(ms>1000)ms=1000;age_+=ms;carry_+=ms;const auto*l=line();while(l->text[bytes_]&&carry_>=save_->textSpeed){carry_-=save_->textSpeed;bytes_=utf8Next(l->text,bytes_);letters_++;}if(!l->text[bytes_]){carry_=0;hold_+=ms;if(voice_&&hold_>uint32_t(l->durationMs))hold_=l->durationMs;if(save_->autoMode&&hold_>=uint32_t(l->durationMs)+700)next();}}
 uint8_t mouth()const{if(!active_||completeText()||!bytes_)return 0;const auto*l=line();const char*s=l->reading&&l->reading[0]?l->reading:l->text;size_t p=0,target=letters_?letters_-1:0;while(target--&&s[p])p=utf8Next(s,p);return vowel(codepoint(s,p),age_/90);}
 uint8_t cg()const{if(!scene_)return 255;int p=index_<scene_->count?index_:scene_->count-1;for(;p>=0;p--)if(scene_->lines[p].cg!=255)return scene_->lines[p].cg;return 255;}
 uint8_t eye()const{uint32_t p=age_%3700;return p<90?1:p<180?2:p<240?1:0;}
};
}}
