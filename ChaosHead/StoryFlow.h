#pragma once
// CoreS3 の物語の流れ: 章の扉・章の終わり・拠点間の航行（表示と保存だけ）。
// どの作戦で物語・扉・終わりを出すかは runtime/Campaign.h（ブラウザの WebAssembly と同じコード）が決める。
// 航行の段取り（どの段を何ミリ秒）と到着の保存の形は runtime/Travel.h（ブラウザと同じ）。ここに章の数・中身は書かない。
#include <math.h>
#include <Preferences.h>
#include "Storage.h"
#include "Renderer.h"
#include "Ui.h"
#include "../runtime/Campaign.h"
#include "../runtime/Travel.h"
#include "../runtime/Landing.h"
#include "../runtime/NavArt.h"
namespace device {
// 日本語の文字 jpText は Ui.h（タイトル・設定の画面も使う）。
// 「第一章」（ブラウザの chapterName と同じ書き方）
inline void chapterName(char*out,size_t n,int number){static const char*k[]={"〇","一","二","三","四","五","六","七","八","九","十"};if(number>=0&&number<=10)snprintf(out,n,"第%s章",k[number]);else snprintf(out,n,"第%d章",number);}

// 章の扉（公開中の章の最初の作戦へ出撃する前）と章の終わり（最後の作戦に勝った後）。タップか時間で閉じる（ブラウザと同じ 3.5 秒 / 6 秒）。
class ChapterCard {
 uint32_t age_=0;bool drawn_=false;
public:
 bool active=false,ending=false;uint16_t stage=0;
 void open(uint16_t s,bool end){active=true;ending=end;stage=s;age_=0;drawn_=false;}
 void redraw(){drawn_=false;}   // 上に重ねた画面（設定）を閉じたとき描き直す
 // 閉じたら true（その後の進め方は呼ぶ側が決める）
 bool update(uint32_t dt){if(!active)return false;age_+=dt;if(age_>=(ending?6000u:3500u)){active=false;return true;}return false;}
 bool tap(){if(!active)return false;active=false;return true;}
 void draw(M5Canvas&c){if(drawn_)return;drawn_=true;const auto*chapter=chaos::story::chapterOf(stage);c.fillScreen(ui::kBg);if(!chapter)return;char name[24],b[96];chapterName(name,sizeof name,chapter->number);
  c.drawFastHLine(40,62,240,ui::kLine);c.drawFastHLine(40,178,240,ui::kLine);c.fillRect(40,61,24,3,ending?ui::kSand:ui::kSteel);
  if(ending)snprintf(b,sizeof b,"CHAPTER COMPLETE");else snprintf(b,sizeof b,"CHAPTER %u",unsigned(chapter->number));ui::Kit{c}.label(160,78,b,ui::kDim);
  if(ending){char title[32];snprintf(title,sizeof title,"%s　完",name);jpText(c,160,104,title,ui::kSand,middle_center,2);snprintf(b,sizeof b,"「%s」",chapter->name);jpText(c,160,134,b,ui::kInk);}
  else{jpText(c,160,104,name,ui::kSand,middle_center,2);jpText(c,160,134,chapter->name,ui::kInk);}
  if(ending){const auto*next=chaos::story::chapterOf(chapter->last+1);char nextName[24];chapterName(nextName,sizeof nextName,chapter->number+1);
   if(!next)jpText(c,160,158,"全作戦の物語が完結しました。",ui::kDim);
   else if(chaos::story::nextChapterReleased(chapter->last)){snprintf(b,sizeof b,"次は%s「%s」",nextName,next->name);jpText(c,160,158,b,ui::kDim);}
   else{snprintf(b,sizeof b,"%sは制作中です。",nextName);jpText(c,160,152,b,ui::kAmber);snprintf(b,sizeof b,"作戦 %02u 以降は戦闘のみで遊べます。",unsigned(chapter->last+1));jpText(c,160,167,b,ui::kDim);}}
  else{snprintf(b,sizeof b,"%s　作戦 %02u〜%02u",chapter->planet?chapter->planet:"",unsigned(chapter->first),unsigned(chapter->last));jpText(c,160,158,b,ui::kDim);}
  jpText(c,160,214,"タップで続ける",ui::kLine);}
};

// 拠点間の航行（ブラウザの story/navigation/ui.js と同じ絵の組み立て。320x240 はそのまま）。
// 保存は NVS の chaosnav/data（nav::Save、CRC 付き）。壊れていれば data を raw<crc> へ写してから初期値で始める（捨てない）。
// 着地（runtime/Landing.h）: 旅の終わりの地上の走りは、時間ではなく戦闘の読み込みの進み具合で進める。
//   時間で進むのは着地の始まりまで（landingReady）。そこから startBattle が beginLoading → land(‰) → finishLoading を呼ぶ。
//   読み込みの間は乗り物の絵（art_）を持たない（地上の場面は使わない）。要塞の絵は戦闘でも使う物を Storage の置き場に残して描く。
class Voyage {
 Preferences prefs_;chaos::nav::Save save_=chaos::nav::initial();chaos::nav::Journey journey_,shown_;chaos::nav::Landing landing_;uint16_t*art_[2]{};bool open_=false,protected_=false,ready_=false,loading_=false;uint16_t arrivedAt_=0,loadPermille_=0;bool hold_=false;
 void persist(){if(protected_||hold_)return;chaos::nav::seal(save_);prefs_.putBytes("data",&save_,sizeof save_);}
 void sprite(M5Canvas&c,int which,float x,float y,int frame,float scale){const auto&a=chaos::nav::art[which];if(!art_[which])return;c.pushImageRotateZoom(x,y,a.width/2.f,a.height/2.f,0,scale,scale,a.width,a.height,art_[which]+size_t(frame%8)*a.width*a.height,(uint16_t)0xf81f);}
public:
 uint32_t loadMicros=0,loadFailures=0;
 // 起動時。保存が無ければ解放済みの作戦と今の要塞から始める（ブラウザの navInitialize と同じ）
 void begin(uint16_t unlocked,uint8_t fortress){prefs_.begin("chaosnav",false);size_t n=prefs_.getBytesLength("data");if(n==sizeof save_&&prefs_.getBytes("data",&save_,sizeof save_)==sizeof save_&&chaos::nav::valid(save_))return;
  if(n){if(n>4096)protected_=true;else{void*p=malloc(n);if(!p)protected_=true;else{if(prefs_.getBytes("data",p,n)!=n)protected_=true;else{char key[16];snprintf(key,sizeof key,"raw%08lx",(unsigned long)chaos::crc32(p,n));if(!prefs_.isKey(key)&&prefs_.putBytes(key,p,n)!=n)protected_=true;}free(p);}}}
  save_=chaos::nav::initial(unlocked);int p=chaos::nav::planetOf(save_.currentStage);if(chaos::nav::baseAllowed(p,fortress)){save_.bases[p]=fortress;chaos::nav::seal(save_);}}
 // 試験（シリアルの rehearse）の間は到着を NVS へ書かない。戻すときに NVS から読み直す
 void hold(bool on,uint16_t unlocked,uint8_t fortress){if(hold_&&!on){hold_=false;begin(unlocked,fortress);}else hold_=on;}
 bool active()const{return open_;}const chaos::nav::Journey&journey()const{return journey_;}uint16_t current()const{return save_.currentStage;}
 uint8_t baseAt(uint8_t planet)const{return planet<8?save_.bases[planet]:0;}
 // 出発の拠点に今の要塞を記録してから旅程を組む（ブラウザの navChooseBase → navBegin と同じ）
 bool start(uint16_t target,uint16_t unlocked,uint8_t fortress){if(open_)return false;uint8_t origin=chaos::nav::planetOf(save_.currentStage);if(chaos::nav::baseAllowed(origin,fortress)){save_.bases[origin]=fortress;chaos::nav::seal(save_);}if(!journey_.begin(save_,target,unlocked))return false;landing_=chaos::nav::landingOf(journey_);ready_=loading_=false;loadPermille_=0;open_=true;return true;}
 // 乗り物の絵（2 枚・計 52KB）を PSRAM へ。航行の間だけ持つ。無くても航行は進む（絵を省いて描く）
 void loadArt(){uint32_t t=micros();for(int i=0;i<2;i++){const auto&a=chaos::nav::art[i];if(art_[i]||!a.path)continue;auto*p=(uint16_t*)psramAllocate(a.bytes);if(!p){loadFailures++;continue;}bool ok=fileRead(a.path,p,a.bytes);if(!ok||chaos::crc32(p,a.bytes)!=a.crc){free(p);loadFailures++;continue;}art_[i]=p;}loadMicros=micros()-t;}
 void freeArt(){for(auto&p:art_){free(p);p=nullptr;}}
 // 時間で進めるのは着地の始まりまで。SKIP も着地の始まりまで（読み込みは飛ばせないので、着地は読み込みと一緒に見せる）
 void update(uint32_t dt){if(open_&&!loading_&&chaos::nav::advanceToLanding(journey_,landing_,dt))ready_=true;}
 void skip(){if(!open_||loading_)return;chaos::nav::skipToLanding(journey_,landing_);ready_=true;}
 // 画面のタップ（StopWatch は A ボタンも）= 残りの演出を着地の始まりまで飛ばす。読み込み中は飛ばせない（読み込みが終わるまで待つ）ので無視する
 enum class Tap:uint8_t{None,Skipped,Loading};
 Tap tap(){switch(chaos::nav::tapAction(open_,loading_,ready_)){case chaos::nav::TapAction::Skip:skip();return Tap::Skipped;case chaos::nav::TapAction::Wait:return Tap::Loading;default:return Tap::None;}}
 void cancel(){journey_.cancel();open_=ready_=loading_=false;freeArt();}
 // 着地の始まりに着いた（呼ぶ側は戦闘の読み込みを始める）
 bool landingReady()const{return open_&&ready_&&!loading_;}uint16_t target()const{return journey_.target();}
 // 読み込みの始まり: 乗り物の絵を解放し、以後は land() の進み具合で描く
 void beginLoading(){if(!open_)return;loading_=true;loadPermille_=0;shown_=chaos::nav::landed(journey_,landing_,0);freeArt();}
 bool loading()const{return loading_;}uint16_t loadPermille()const{return loadPermille_;}
 // 画面に見せる旅程（読み込みの間は進み具合に見合う時刻の写し）。丸い画面の上下の文字（RuntimeApp の swTravelDraw）もこれを読む
 const chaos::nav::Journey&shown()const{return loading_?shown_:journey_;}
 // 読み込みの進み具合（‰）。戻らない
 void land(uint16_t permille){if(!loading_||permille<=loadPermille_)return;loadPermille_=permille>1000?1000:permille;shown_=chaos::nav::landed(journey_,landing_,loadPermille_);}
 // 読み込みの終わり = 到着。到着の作戦を保存する（arrived と同じ後始末）
 bool finishLoading(){if(!open_)return false;journey_.skip();loading_=ready_=false;return arrived();}
 // 到着したら true。到着の作戦は保存済み。乗る現地基地は baseAt(planetOf(target))
 bool arrived(){if(!open_||!journey_.arrived())return false;open_=false;arrivedAt_=journey_.target();persist();freeArt();journey_.cancel();return true;}
 uint16_t arrivedAt()const{return arrivedAt_;}
 void draw(M5Canvas&c,Renderer&r,const chaos::SaveData&game){
  using chaos::nav::Phase;const chaos::nav::Journey&journey_=loading_?shown_:this->journey_;/* 読み込みの間は進み具合に見合う時刻の旅程を描く */const Phase phase=journey_.phase();
  // 位置は Travel.h の Pose（ブラウザと同じ値）。出発からの時間だけで決まるので段の切り替わりで戻らない
  const chaos::nav::Pose pose=journey_.pose();const float along=pose.route/1000.f,craft=pose.craft/1000.f,drive=pose.drive/1000.f,overall=pose.overall/1000.f;const int frame=int(pose.clock/130)%8;
  auto wrap=[](float v,float m){float r=fmodf(v,m);return r<0?r+m:r;};
  static const char*names[]={"待機","移動基地で地上移動","小型艇で上昇","恒星間船へ乗船","軌道離脱","恒星間航行","跳躍","目的地へ接近","小型艇で離船","大気圏降下","現地基地に搭乗","到着"};
  c.fillScreen(ui::rgb(8,15,29));
  for(int i=0;i<62;i++)c.fillRect(int(wrap(i*73-pose.stars/10.f,320)),(i*41)%181,phase==Phase::Jump?9:1,1,i%3?ui::rgb(112,134,149):ui::rgb(216,233,238));
  const auto*stars=chaos::nav::stars;const int starCount=sizeof(chaos::nav::stars)/sizeof(chaos::nav::stars[0]);
  for(int i=1;i<starCount;i++)c.drawLine(stars[i-1].x,stars[i-1].y,stars[i].x,stars[i].y,ui::rgb(32,55,69));
  for(int i=0;i<starCount;i++){c.fillRect(stars[i].x-2,stars[i].y-2,4,4,ui::rgb(184,220,224));jpText(c,stars[i].x<265?stars[i].x:265,stars[i].y+11,stars[i].name,ui::rgb(184,220,224),middle_left);}
  const uint8_t fromPlanet=chaos::nav::planetOf(journey_.from()),toPlanet=chaos::nav::planetOf(journey_.target());
  const auto&from=stars[chaos::nav::planets[fromPlanet].star],&to=stars[chaos::nav::planets[toPlanet].star];
  // 乗船・離船は船が待つ星の上で済ませる（船は飛ばない）。泡のコマは跳躍の光が強い間だけ
  if(phase>=Phase::Dock&&phase<=Phase::Undock){const float x=from.x+(to.x-from.x)*along,y=from.y+(to.y-from.y)*along;if(phase==Phase::Dock||phase==Phase::Undock)sprite(c,1,x,y+36*(phase==Phase::Dock?1-craft:craft),frame,1);sprite(c,0,x,y,pose.glow>=500?3:pose.ship,1.4f);}
  else if(phase==Phase::Launch||phase==Phase::Descent){c.fillCircle(160,340,210,ui::rgb(41,79,97));sprite(c,1,160,phase==Phase::Launch?155-105*craft:50+105*craft,frame,2);}
  else{c.fillRect(0,148,320,34,ui::rgb(53,66,74));for(int i=0;i<12;i++){int x=int(wrap(i*37-pose.road/10.f,360));c.drawFastHLine(x,155,16,ui::rgb(132,145,138));}
   uint8_t type=journey_.legIndex()==0?baseAt(fromPlanet):baseAt(toPlanet);c.setClipRect(0,0,320,182);r.fortress(type,game.fortressLevels[type<10?type:0],0,int(15+70*drive),150);c.clearClipRect();
   if(phase==Phase::Board)sprite(c,1,160,85+45*craft,frame,2);char b[32];snprintf(b,sizeof b,"FORTRESS %02u",unsigned(baseAt(toPlanet)+1));ui::Kit{c}.label(160,170,b,ui::rgb(182,192,188));}
  {char head[80];snprintf(head,sizeof head,"作戦 %02u「%s」へ",unsigned(journey_.target()),chaos::story::stageTitle(journey_.target()));jpText(c,8,10,head,ui::kSand,middle_left);}
  c.fillRect(0,183,320,57,ui::rgb(12,23,36));jpText(c,10,198,loading_?"作戦地点へ移動中":names[uint8_t(phase)<12?uint8_t(phase):0],ui::rgb(230,216,188),middle_left);
  char route[64];snprintf(route,sizeof route,"%s → %s",chaos::nav::planets[fromPlanet].name,chaos::nav::planets[toPlanet].name);jpText(c,10,220,route,ui::rgb(169,204,212),middle_left);
  c.fillRect(10,231,300,3,ui::rgb(83,116,134));c.fillRect(10,231,int(300*overall),3,ui::rgb(185,233,229));
  ui::Kit k{c};
  // 読み込みの間は止める・飛ばすが効かないのでボタンを出さず、進み具合を控えめに添える
  if(loading_){char b[20];snprintf(b,sizeof b,"LOADING %u%%",unsigned(loadPermille_/10));k.right(310,198,b,ui::rgb(112,134,149));}
  else{k.button(256,187,58,22,"STOP");k.right(248,198,"TAP: SKIP",ui::rgb(112,134,149));}}
};
}
