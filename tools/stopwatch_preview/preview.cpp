// StopWatch の輪（ChaosHead/RingHud.h）を host で描く道具。実機と同じ描画コード・同じ M5GFX を LGFX_Sprite（468x468）へ向けて動かす。
//   preview <作業フォルダ> : 見本の画面を <作業フォルダ>/out-*.rgb（468x468 の RGB888）へ書き、描画の計測を JSON で標準出力へ出す。
// 中央の 320x240（戦場・ハンガー・物語）は CoreS3 実機の写し（story/evidence/cores3・evidence/device/ui）を置く。機体の絵は assets の待機の 1 コマ。
// 戦闘の数値は本物の Combat（runtime/Combat.h）を AUTO で進めたもの。使い方は tools/stopwatch_preview.py。
#include <M5Unified.h>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>
#include "../../ChaosHead/RingHud.h"
using namespace chaos;
static std::string dir;
static std::vector<uint16_t> load565(const char*name,size_t pixels){std::vector<uint16_t> v(pixels);std::string p=dir+"/"+name;FILE*f=fopen(p.c_str(),"rb");if(!f||fread(v.data(),2,pixels,f)!=pixels){fprintf(stderr,"missing %s\n",p.c_str());exit(2);}fclose(f);return v;}
static void dump(lgfx::LGFX_Sprite&s,const char*name){std::string p=dir+"/"+name;FILE*f=fopen(p.c_str(),"wb");std::vector<uint8_t> rowBuf(468*3);for(int y=0;y<468;y++){s.readRectRGB(0,y,468,1,rowBuf.data());fwrite(rowBuf.data(),1,rowBuf.size(),f);}fclose(f);}
// 実機の Presenter と同じ置き方: 320x240 を (ox,oy) へ。帯だけのときは行 25〜165 に切る
static void center(lgfx::LGFX_Sprite&d,const std::vector<uint16_t>&img,int ox,int oy,bool band){if(band)d.setClipRect(ox,oy+25,320,140);d.pushImage(ox,oy,320,240,(const lgfx::rgb565_t*)img.data());d.clearClipRect();}
static const char*kAttack[]={"Beam","MG","Sword","Ram","Missile","Rail","Finisher"};
static const char*kBase[]={"ART","SHLD","SALVO","PART","B-H"};
struct Sim{
 Combat b;SaveData save=defaultSave();device::RingHud ring;device::RingHud::BattleExtras x;
 void start(uint16_t stage,uint8_t baseLevel,uint32_t seed){save.baseLevel=baseLevel;save.fortressLevels[save.fortress]=baseLevel;sealSave(save);if(!b.start(save,kStages[stage-1],seed)){fprintf(stderr,"battle did not start\n");exit(2);}b.autoMode=true;
  auto&dk=ring.deck;dk=device::RingHud::Deck{};for(size_t i=0;i<kDeckSize;i++){int n=unitIndex(b.settings.deck[i]);if(n<0)continue;dk.valid[i]=true;dk.cost[i]=kUnits[n].cost;dk.coolTotal[i]=uint16_t(1100+kUnits[n].family*90);uint8_t a=b.settings.weapon[i]==255?kUnits[n].attack:b.settings.weapon[i];dk.name[i]=kAttack[a<7?a:0];if(int(dk.cost[i])>dk.maxCost)dk.maxCost=dk.cost[i];}}
 void step(uint32_t dt){b.update(dt);Event e;while(b.popEvent(e)){}}
};
int main(int argc,char**argv){
 if(argc<2){fprintf(stderr,"usage: preview <workdir>\n");return 2;}dir=argv[1];
 auto battleImg=load565("battle.565",320*240),hangarImg=load565("hangar.565",320*240),storyImg=load565("story.565",320*240),diagImg=load565("diag.565",320*240),thumbs=load565("thumbs.565",10*48*48),portrait=load565("portrait.565",160*160);
 lgfx::LGFX_Sprite d;d.setColorDepth(16);if(!d.createSprite(468,468))return 2;
 const int cx=234,cy=234,ox=(468-320)/2,oyFull=(468-240)/2,oyBand=cy-95;
 using Mode=device::RingHud::Mode;using Hint=device::RingHud::Hint;
 // --- 戦闘（作戦 51・要塞の改造 4。AUTO で 40 秒進めた所）---
 {Sim s;s.ring.begin(&d,cx,cy);s.ring.setThumbs(thumbs.data());s.start(51,4,7);s.x.abilityName=kBase[0];s.x.ability=0;
  uint32_t now=0;for(int i=0;i<300;i++){s.step(33);now+=33;}
  s.b.autoMode=false;s.b.energy=212;s.b.ownHp=s.b.ownMaxHp*.78f;s.b.enemyHp=s.b.stage.baseHp*.64f;s.b.abilityCooldown=4900;s.b.deckCooldown[1]=900;s.b.deckCooldown[3]=400;s.b.deckCooldown[2]=0;s.ring.wheel.sel=2;s.ring.setMode(Mode::Battle);for(int i=0;i<12;i++){s.step(33);now+=33;s.ring.battle(s.b,s.x,now);}
  center(d,battleImg,ox,oyBand,true);dump(d,"out-battle.rgb");
  // 特技が満ちた所（針が 12 時で光る）・要塞が削られた所・枠 6 を選んだ所
  s.b.abilityCooldown=0;s.b.abilityActive=false;s.b.energy=640;s.b.ownHp=s.b.ownMaxHp*.31f;s.b.enemyHp=s.b.stage.baseHp*.22f;s.b.autoMode=true;s.ring.wheel.sel=5;s.x.abilityName=kBase[4];s.x.ability=4;now=now/700*700+10;
  for(int i=0;i<12;i++)s.ring.battle(s.b,s.x,now);center(d,battleImg,ox,oyBand,true);dump(d,"out-battle-ready.rgb");
  // 弾倉を回している途中（指が 8 度ぶん動いた所）と、特技のため時間の途中
  s.b.abilityCooldown=11000;s.b.energy=95;s.ring.wheel.drag(8);for(int i=0;i<12;i++)s.ring.battle(s.b,s.x,now);center(d,battleImg,ox,oyBand,true);dump(d,"out-battle-turning.rgb");}
 // --- ハンガー（作戦 12 を選択・34 まで解放）---
 {device::RingHud ring;ring.begin(&d,cx,cy);ring.setMode(Mode::Hangar);static const Hint h[]={{'A',"SORTIE"},{'B',"NEXT"},{'a',"EXIT"},{'b',"PREV"}};
  for(int i=0;i<8;i++){ring.hangar(12,34);ring.setHints(h,4);}center(d,hangarImg,ox,oyFull,false);dump(d,"out-hangar.rgb");}
 // --- 物語（話者の通信窓・声の強さ）---
 {device::RingHud ring;ring.begin(&d,cx,cy);ring.setMode(Mode::Story);static const Hint h[]={{'A',"NEXT"},{'B',"SKIP"},{'a',"AUTO"}};
  for(int i=0;i<8;i++){ring.story(portrait.data(),3,4);ring.setHints(h,3);}center(d,storyImg,ox,oyFull,false);dump(d,"out-story.rgb");}
 // --- 設定（振動の切り替え）---
 {device::RingHud ring;ring.begin(&d,cx,cy);ring.setMode(Mode::Plain);static const Hint h[]={{'B',"BACK"}};
  for(int i=0;i<8;i++){ring.plain(true,true);ring.setHints(h,1);}center(d,diagImg,ox,oyFull,false);dump(d,"out-setup.rgb");}
 // --- 計測: 作戦 40 を AUTO で 60 秒（33ms 刻み = 1818 フレーム）。2 秒ごとに枠を送り、5 秒ごとに輪をなぞる ---
 {Sim s;s.ring.begin(&d,cx,cy);s.ring.setThumbs(thumbs.data());s.start(40,4,1);s.x.abilityName=kBase[0];s.ring.setMode(Mode::Battle);s.ring.stats.reset();
  using clk=std::chrono::steady_clock;uint32_t now=0;uint64_t worstUs=0,sumUs=0,worstPx=0;int frames=0,busy=0;
  for(;now<60000;now+=33,frames++){if(s.b.done)s.start(40,4,now|1);s.step(33);if(frames%60==30)s.ring.wheel.step(1);if(frames%150>=100&&frames%150<112)s.ring.wheel.drag(3.5f);else s.ring.wheel.settle(33);
   if(!s.b.abilityCooldown&&!s.b.abilityActive)s.b.activate(BaseAbility::Artillery);
   uint64_t before=s.ring.stats.px;auto t0=clk::now();s.ring.battle(s.b,s.x,now);uint64_t us=uint64_t(std::chrono::duration_cast<std::chrono::microseconds>(clk::now()-t0).count());
   uint64_t px=s.ring.stats.px-before;sumUs+=us;if(frames>=30){if(us>worstUs)worstUs=us;if(px>worstPx)worstPx=px;}if(px)busy++;}   /* 最大は、輪を作り直す最初の 1 秒を除く */
  const auto&st=s.ring.stats;double f=frames?double(frames):1;
  printf("{\"frames\":%d,\"sim_ms\":%u,\"ring_host_us_avg\":%.1f,\"ring_host_us_max\":%llu,\"ring_flushes_per_frame\":%.2f,\"ring_kib_per_frame\":%.2f,\"ring_kib_max_frame\":%.1f,\"frames_with_ring_draw\":%d,"
   "\"center_kib_per_frame_before\":%.1f,\"center_kib_per_frame_after\":%.1f,\"total_kib_per_frame_after\":%.2f}\n",
   frames,now,sumUs/f,(unsigned long long)worstUs,st.flushes/f,st.px*2/1024.0/f,worstPx*2/1024.0,busy,320*240*2/1024.0,320*140*2/1024.0,320*140*2/1024.0+st.px*2/1024.0/f);}
 return 0;
}
