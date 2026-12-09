// StopWatch の丸い画面（ChaosHead/RingHud.h = 輪・ChaosHead/RoundUi.h = 輪の内側）を host で描く道具。
// 実機と同じ描画コード・同じ M5GFX を LGFX_Sprite（468x468）へ向けて動かす。
//   preview <作業フォルダ> : 見本の画面を <作業フォルダ>/out-*.rgb（468x468 の RGB888）へ書き、描画の計測を JSON で標準出力へ出す。
// canvas（320x240）の絵（戦場・要塞・機体・会話の場面・航行）は CoreS3 実機の写し（story/evidence/cores3・evidence/device/ui）を使い、実機と同じ blit54 で 1.25 倍に写す。
// 戦闘の数値は本物の Combat（runtime/Combat.h）を AUTO で進めたもの。使い方は tools/stopwatch_preview.py。
#include <M5Unified.h>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>
#include "../../ChaosHead/RingHud.h"
#include "../../ChaosHead/RoundUi.h"
#include "../../runtime/StoryData.h"
using namespace chaos;
static std::string dir;
static std::vector<uint16_t> load565(const char*name,size_t pixels){std::vector<uint16_t> v(pixels);std::string p=dir+"/"+name;FILE*f=fopen(p.c_str(),"rb");if(!f||fread(v.data(),2,pixels,f)!=pixels){fprintf(stderr,"missing %s\n",p.c_str());exit(2);}fclose(f);return v;}
// 実機の canvas と同じバイト順（表示器の順）にする
static std::vector<uint16_t> canvasOf(const char*name){auto v=load565(name,320*240);for(auto&p:v)p=uint16_t((p<<8)|(p>>8));return v;}
static void dump(lgfx::LGFX_Sprite&s,const char*name){std::string p=dir+"/"+name;FILE*f=fopen(p.c_str(),"wb");std::vector<uint8_t> rowBuf(468*3);for(int y=0;y<468;y++){s.readRectRGB(0,y,468,1,rowBuf.data());fwrite(rowBuf.data(),1,rowBuf.size(),f);}fclose(f);}
static const char*kAttack[]={"Beam","MG","Sword","Ram","Missile","Rail","Finisher"};
static const char*kBase[]={"ART","SHLD","SALVO","PART","B-H"};
static const int cx=234,cy=234,R=device::RoundUi::kR;
// 実機の Presenter::blit と同じ: 戦場の帯（行 25〜165）を 1.25 倍して、中心を 8 上へ
static size_t band(lgfx::LGFX_Sprite&d,const std::vector<uint16_t>&img){d.startWrite();size_t px=device::blit54(&d,img.data(),0,25,320,140,cx-200,cy-8-87,cx,cy,R);d.endWrite();return px;}
struct Sim{
 Combat b;SaveData save=defaultSave();device::RingHud ring;device::RingHud::BattleExtras x;
 void start(uint16_t stage,uint8_t baseLevel,uint32_t seed){save.baseLevel=baseLevel;save.fortressLevels[save.fortress]=baseLevel;sealSave(save);if(!b.start(save,kStages[stage-1],seed)){fprintf(stderr,"battle did not start\n");exit(2);}b.autoMode=true;
  auto&dk=ring.deck;dk=device::RingHud::Deck{};for(size_t i=0;i<kDeckSize;i++){int n=unitIndex(b.settings.deck[i]);if(n<0)continue;dk.valid[i]=true;dk.cost[i]=kUnits[n].cost;dk.coolTotal[i]=uint16_t(1100+kUnits[n].family*90);uint8_t a=b.settings.weapon[i]==255?kUnits[n].attack:b.settings.weapon[i];dk.name[i]=kAttack[a<7?a:0];if(int(kUnits[n].cost)>dk.maxCost)dk.maxCost=kUnits[n].cost;}}
 void step(uint32_t dt){b.update(dt);Event e;while(b.popEvent(e)){}}
};
int main(int argc,char**argv){
 if(argc<2){fprintf(stderr,"usage: preview <workdir>\n");return 2;}dir=argv[1];
 auto battleImg=canvasOf("battle.565"),hangarImg=canvasOf("hangar.565"),storyImg=canvasOf("story.565"),deckImg=canvasOf("deck.565"),travelImg=canvasOf("travel.565"),land0=canvasOf("land000.565"),land43=canvasOf("land043.565"),land80=canvasOf("land080.565"),diagImg=canvasOf("diag.565"),thumbs=load565("thumbs.565",10*48*48);
 lgfx::LGFX_Sprite d;d.setColorDepth(16);if(!d.createSprite(468,468))return 2;
 using Mode=device::RingHud::Mode;using RU=device::RoundUi;
 auto fresh=[&](device::RingHud&ring,RU&ui,Mode m){ring.begin(&d,cx,cy);ui.begin(&d,cx,cy);ring.reset(m);};
 // --- タイトルと「はじめから」の確認 ---
 {device::RingHud ring;RU ui;fresh(ring,ui,Mode::Plain);RU::TitleView v;v.cursor=1;v.version="0.0.0-preview";for(int i=0;i<8;i++){ring.plain();ui.title(v);}dump(d,"out-title.rgb");
  v.cursor=0;v.confirming=true;ring.reset(Mode::Plain);ui.reset();for(int i=0;i<8;i++){ring.plain();ui.title(v);}dump(d,"out-confirm.rgb");}
 // --- 設定（段の項目・あり／なしの項目）---
 {device::RingHud ring;RU ui;fresh(ring,ui,Mode::Plain);RU::MenuView v;v.cursor=2;v.count=15;v.label="明るさ";v.prev="効果音の音量";v.next="振動";v.level=3;v.levels=5;v.text="3";v.twoWay=true;for(int i=0;i<8;i++){ring.plain();ui.menu(v);}dump(d,"out-settings.rgb");
  RU::MenuView w;w.cursor=3;w.count=15;w.label="振動";w.prev="明るさ";w.next="物語";w.toggle=1;ring.reset(Mode::Plain);ui.reset();for(int i=0;i<8;i++){ring.plain();ui.menu(w);}dump(d,"out-settings-vibration.rgb");
  RU::MenuView z;z.cursor=5;z.count=15;z.label="文字送りの速さ";z.prev="物語";z.next="自動送り";z.level=3;z.levels=5;z.text="ふつう";z.twoWay=true;ring.reset(Mode::Plain);ui.reset();for(int i=0;i<8;i++){ring.plain();ui.menu(z);}dump(d,"out-settings-textspeed.rgb");}
 // --- 格納庫（作戦 12 を選択・34 まで解放）---
 {device::RingHud ring;RU ui;fresh(ring,ui,Mode::Hangar);RU::HangarView v;v.stage=12;v.unlocked=34;v.credits=18450;v.reward=1320;v.fortress=2;v.baseLevel=2;v.refitPrice=2400;v.canRefit=true;v.continueStage=34;v.title="「錆びた回廊」";v.sub="DESERT/KRON";v.art=hangarImg.data();v.artKey=1;
  for(int i=0;i<8;i++){ring.hangar(12,34);ui.hangar(v);}dump(d,"out-hangar.rgb");}
 // --- 戦闘（作戦 51・要塞の改造 4。AUTO で 10 秒進めた所）---
 {Sim s;RU ui;fresh(s.ring,ui,Mode::Battle);s.ring.setThumbs(thumbs.data());s.start(51,4,7);s.x.abilityName=kBase[0];s.x.ability=0;
  uint32_t now=0;for(int i=0;i<300;i++){s.step(33);now+=33;}
  s.b.autoMode=false;s.b.energy=212;s.b.ownHp=s.b.ownMaxHp*.78f;s.b.enemyHp=s.b.stage.baseHp*.64f;s.b.abilityCooldown=4900;s.b.deckCooldown[1]=900;s.b.deckCooldown[3]=400;s.b.deckCooldown[2]=0;s.ring.sel=2;s.ring.reserve.tap(3,device::RingHud::slotState(s.b,s.ring.deck,3));for(int i=0;i<12;i++)s.ring.battle(s.b,s.x,now);   /* 枠 4 は待ち時間の間に叩いて予約した形 */
  band(d,battleImg);dump(d,"out-battle.rgb");
  // 特技が満ちた所（針が 12 時で光る）・要塞が削られた所・枠 6 を選んだ所・知らせ
  s.b.abilityCooldown=0;s.b.abilityActive=false;s.b.energy=640;s.b.ownHp=s.b.ownMaxHp*.31f;s.b.enemyHp=s.b.stage.baseHp*.22f;s.b.autoMode=true;s.ring.reserve.clear();s.ring.sel=5;s.x.abilityName=kBase[4];s.x.ability=4;now=now/700*700+10;
  for(int i=0;i<12;i++)s.ring.battle(s.b,s.x,now);band(d,battleImg);dump(d,"out-battle-ready.rgb");
  s.b.abilityCooldown=11000;s.b.energy=95;s.x.notice="WEAPON NOT READY / LOW ENERGY";s.ring.sel=8;s.ring.reserve.tap(8,device::RingHud::slotState(s.b,s.ring.deck,8));for(int i=0;i<12;i++)s.ring.battle(s.b,s.x,now);band(d,battleImg);dump(d,"out-battle-notice.rgb");
  // 結果
  RU::ResultView r;r.won=true;r.line1="KILL 42 LOST 9 SENT 31";r.line2="CR 19770 1ST x2 RANK A";ui.result(r);dump(d,"out-result.rgb");}
 // --- 物語（場面の絵は CoreS3 の写し・文字は本物の台本の行）---
 {device::RingHud ring;RU ui;fresh(ring,ui,Mode::Story);const auto*scene=story::find(0);const story::Line*l=scene?&scene->lines[0]:nullptr;const story::Line*longest=l;
  int over=0,lines=0,maxRows=0;for(int id=0;id<1000;id++){const auto*sc=story::find(uint16_t(id));if(!sc)continue;for(size_t i=0;i<sc->count;i++){bool uni=false;int n=ui.measureRows(sc->lines[i].text,&uni);lines++;if(uni)over++;if(n>maxRows&&!uni)maxRows=n;if(strlen(sc->lines[i].text)>strlen(longest->text))longest=&sc->lines[i];}}
  fprintf(stderr,"story lines %d, over 6 rows %d, max rows %d\n",lines,over,maxRows);
  RU::StoryView v;v.name=story::names[l->speaker];v.text=l->text;v.visible=strlen(l->text);v.art=storyImg.data();v.artSerial=1;v.mouth=4;for(int i=0;i<8;i++){ring.story(2);ui.story(v);}dump(d,"out-story.rgb");
  RU::StoryView w=v;w.name=story::names[longest->speaker];w.text=longest->text;w.visible=strlen(longest->text);w.autoOn=true;w.artSerial=2;for(int i=0;i<8;i++){ring.story(2);ui.story(w);}dump(d,"out-story-long.rgb");
  RU::StoryView g=v;g.log=true;g.artSerial=3;for(int i=0;i<8;i++){ring.story(0);ui.story(g);}dump(d,"out-story-log.rgb");
  FILE*f=fopen((dir+"/story-fit.json").c_str(),"w");fprintf(f,"{\"lines\":%d,\"over_six_rows\":%d,\"max_rows\":%d}\n",lines,over,maxRows);fclose(f);}
 // --- デッキ・装備 ---
 {device::RingHud ring;RU ui;fresh(ring,ui,Mode::Plain);RU::DeckView v;v.slot=2;v.page=0;v.pages=6;v.count=23;v.credits=18450;snprintf(v.set,sizeof v.set,"SET 00:20  23 UNITS");v.art=deckImg.data();
  static const char*atk[]={"Beam","MG","Sword","Missile"};for(int i=0;i<4;i++){v.card[i].valid=true;v.card[i].cost=80+i*45;v.card[i].attack=atk[i];v.card[i].chosen=i==2;}for(int i=0;i<8;i++){ring.plain();ui.deck(v);}dump(d,"out-deck.rgb");
  RU::EquipView e;e.slot=2;e.credits=18450;e.weapon="Missile";e.activeName="PRISM";static const char*n1[]={"WEAPON","ARMOR","FRAME"},*n2[]={"PRISM","ORBIT","VERDANT"};
  for(int i=0;i<3;i++){e.up[i].name=n1[i];e.up[i].level=i;e.up[i].price=i==2?0:900+i*600;e.up[i].off=i==2;e.tech[i].name=n2[i];e.tech[i].level=2-i;e.tech[i].price=4000+i*2000;e.tech[i].off=i==2;e.tech[i].active=i==0;}
  ring.reset(Mode::Plain);ui.reset();for(int i=0;i<8;i++){ring.plain();ui.equip(e);}dump(d,"out-equip.rgb");}
 // --- 航行・章の扉・読み込み ---
 {device::RingHud ring;RU ui;fresh(ring,ui,Mode::Plain);RU::TravelView v;v.head="作戦 51 へ";v.title="錆びた回廊";v.phase="恒星間航行";v.progress=520;
  for(int i=0;i<8;i++){ring.plain();ui.travel(v);}d.startWrite();device::blit54(&d,travelImg.data(),0,22,320,160,cx-200,cy-36-100,cx,cy,R);d.endWrite();dump(d,"out-travel.rgb");
  // 航行のあとの戦闘の読み込み: ボタンの代わりに進み具合。実機の swLoadLanding と同じ順（内側の文字 → 絵）
  {const std::vector<uint16_t>*imgs[]={&land0,&land43,&land80};const int pct[]={0,43,80};const char*names[]={"out-travel-loading-000.rgb","out-travel-loading-043.rgb","out-travel-loading-080.rgb"};
   RU::TravelView l=v;l.title="灰の降る星";l.head="作戦 02 へ";l.loading=true;l.phase="作戦地点へ移動中";l.note="214 FILES  9.0 MB";
   for(int k=0;k<3;k++){l.percent=pct[k];l.progress=880+pct[k];ring.plain();ui.travel(l);d.startWrite();device::blit54(&d,imgs[k]->data(),0,22,320,160,cx-200,cy-36-100,cx,cy,R);d.endWrite();dump(d,names[k]);}}
  RU::CardView c;c.head="CHAPTER 1";c.big="第一章";c.name="灰の降る星";c.line1="惑星ケイオス";c.line2="作戦 01〜10";
  ring.reset(Mode::Plain);ui.reset();for(int i=0;i<8;i++){ring.plain();ui.card(c);}dump(d,"out-card.rgb");
  RU::LoadView lv;lv.phase="UNITS";lv.files=214;lv.bytes=9u<<20;lv.permille=430;lv.http=true;ui.loading(lv);dump(d,"out-loading.rgb");
  // 開発用の画面（診断）は 320x240 を 1.25 倍のまま
  ring.reset(Mode::Plain);for(int i=0;i<8;i++)ring.plain();d.startWrite();device::blit54(&d,diagImg.data(),0,0,320,240,cx-200,cy-150,cx,cy,R);d.endWrite();dump(d,"out-diag.rgb");}
 // --- 計測: 作戦 40 を AUTO で 60 秒（33ms 刻み = 1818 フレーム）。2 秒ごとに選ぶ枠を送り、5 秒ごとに枠を 1 つ叩く（予約）。中央は毎フレーム送る ---
 {Sim s;s.ring.begin(&d,cx,cy);s.ring.setThumbs(thumbs.data());s.start(40,4,1);s.x.abilityName=kBase[0];s.ring.setMode(Mode::Battle);s.ring.stats.reset();
  using clk=std::chrono::steady_clock;auto us=[](clk::time_point a){return uint64_t(std::chrono::duration_cast<std::chrono::microseconds>(clk::now()-a).count());};
  uint32_t now=0;uint64_t worstUs=0,sumUs=0,worstPx=0,bandUs=0,bandPx=0,oldUs=0;int frames=0,busy=0;
  // 前（段 1）の中央: 320x140 を等倍で送る
  std::vector<uint16_t> plain(320*240);for(size_t i=0;i<plain.size();i++)plain[i]=uint16_t((battleImg[i]<<8)|(battleImg[i]>>8));
  for(;now<60000;now+=33,frames++){if(s.b.done)s.start(40,4,now|1);s.step(33);if(frames%60==30)s.ring.sel=ring::nextSlot(s.ring.sel,s.ring.deck.valid);if(frames%150==100){int i=frames/150%ring::kSlots;s.ring.reserve.tap(i,device::RingHud::slotState(s.b,s.ring.deck,i));}
   if(!s.b.abilityCooldown&&!s.b.abilityActive)s.b.activate(BaseAbility::Artillery);
   {auto t0=clk::now();d.startWrite();d.setClipRect(74,cy-70,320,140);d.pushImage(74,cy-95,320,240,(const lgfx::rgb565_t*)plain.data());d.clearClipRect();d.endWrite();oldUs+=us(t0);}
   {auto t0=clk::now();bandPx+=band(d,battleImg);bandUs+=us(t0);}
   uint64_t before=s.ring.stats.px;auto t0=clk::now();s.ring.battle(s.b,s.x,now);uint64_t t=us(t0);
   uint64_t px=s.ring.stats.px-before;sumUs+=t;if(frames>=30){if(t>worstUs)worstUs=t;if(px>worstPx)worstPx=px;}if(px)busy++;}   /* 最大は、輪を作り直す最初の 1 秒を除く */
  const auto&st=s.ring.stats;double f=frames?double(frames):1;const double flush=400*175*2/1024.0;
  printf("{\"frames\":%d,\"sim_ms\":%u,\"ring_host_us_avg\":%.1f,\"ring_host_us_max\":%llu,\"ring_flushes_per_frame\":%.2f,\"ring_kib_per_frame\":%.2f,\"ring_kib_max_frame\":%.1f,\"frames_with_ring_draw\":%d,"
   "\"center_kib_per_frame_cores3_layout\":%.1f,\"center_kib_per_frame_phase1\":%.1f,\"center_kib_per_frame_now\":%.1f,\"center_kib_inside_circle_now\":%.1f,\"total_kib_per_frame_now\":%.2f,"
   "\"center_host_us_phase1\":%.1f,\"center_host_us_now\":%.1f}\n",
   frames,now,sumUs/f,(unsigned long long)worstUs,st.flushes/f,st.px*2/1024.0/f,worstPx*2/1024.0,busy,320*240*2/1024.0,320*140*2/1024.0,flush,bandPx*2/1024.0/f,flush+st.px*2/1024.0/f,oldUs/f,bandUs/f);}
 return 0;
}
