// RingLogic.h（StopWatch の輪の操作盤の決まり）のホスト試験。
// 目的: 角度の向き・弾倉の回し方・計器の刻み・針・ダイヤル・振動の型の境界を固定する（実機が無くても操作の決まりが崩れないように）。
// 根拠: docs/STOPWATCH.md「丸い画面の操作盤」。特技の写し（費用・解放・ため時間）は Combat::activate と一致すること。
#include <cassert>
#include <cstdio>
#include <cmath>
#include "../runtime/Combat.h"
#include "../runtime/RingLogic.h"
#include "../ChaosHead/Board.h"
using namespace chaos;using namespace chaos::ring;
static bool near(float a,float b,float e=.01f){return std::fabs(a-b)<e;}
int main(){
 // 時計の角度: 12 時 0・3 時 90・6 時 180・9 時 270
 assert(near(polar(0,-10).a,0));assert(near(polar(10,0).a,90));assert(near(polar(0,10).a,180));assert(near(polar(-10,0).a,270));assert(near(polar(3,4).r,5));
 float x,y;point(90,100,x,y);assert(near(x,100)&&near(y,0,.01f));point(180,50,x,y);assert(near(x,0,.01f)&&near(y,50));
 assert(near(angDiff(10,350),20));assert(near(angDiff(350,10),-20));assert(near(angDiff(181,179),2));
 // 刻み: 0 は 0、少しでも残れば 1 刻み、満ちたら全部
 assert(quant(0,40)==0&&quant(-1,40)==0&&quant(.001f,40)==1&&quant(.5f,40)==20&&quant(1,40)==40&&quant(2,40)==40);
 // 弾倉: 選んだ枠は 6 時。次の枠は右（角度が小さい側）
 Wheel w;assert(near(w.angleOf(0),180)&&near(w.angleOf(1),160)&&near(w.angleOf(9),200)&&near(w.angleOf(5),80));
 // 下の弧を右から左へ（時計回り）なぞると次の枠が 6 時へ来る。半枠（10 度）で切り替わる
 assert(w.drag(9)==0&&w.sel==0);assert(w.drag(2)==1&&w.sel==1&&near(w.offset,-9));assert(w.drag(-2)==-1&&w.sel==0);
 w=Wheel{};assert(w.drag(45)==2&&w.sel==2);w=Wheel{};assert(w.drag(-10.5f)==-1&&w.sel==9);
 // 送る: 枠が変わり、見た目は元の位置から始まって 0 へ収まる
 w=Wheel{};float before=w.angleOf(1);w.step(1);assert(w.sel==1&&near(w.angleOf(1),before));int guard=0;while(w.settle(33)&&guard++<50){}assert(w.offset==0&&guard<50&&near(w.angleOf(1),180));
 w=Wheel{};for(int i=0;i<10;i++)w.step(1);assert(w.sel==0&&w.offset>=-60);w.offset=0;w.step(-1);assert(w.sel==9);
 // 枠の置き方: 6 時が最大、外側の縁は kOuter、見えるのは左右 3 枠まで、どの枠も重ならない
 w=Wheel{};Chamber c0=chamber(w,0);assert(c0.visible&&c0.r==28&&c0.thumb==48&&c0.x==0&&c0.y==kOuter-28);
 int visible=0;for(int i=0;i<kSlots;i++){Chamber c=chamber(w,i);if(!c.visible)continue;visible++;assert(std::lround(std::sqrt(float(c.x*c.x+c.y*c.y)))+c.r<=kOuter+1);assert(c.y-c.r>=72); /* 戦場の帯（下端は中心 +70）に掛からない */
  for(int j=0;j<i;j++){Chamber o=chamber(w,j);if(!o.visible)continue;float dx=float(c.x-o.x),dy=float(c.y-o.y);assert(std::sqrt(dx*dx+dy*dy)>c.r+o.r+2);}}
 assert(visible==7);
 // 回している途中でも重ならない
 for(float off=-10;off<10;off+=1.5f){Wheel m;m.offset=off;for(int i=0;i<kSlots;i++)for(int j=0;j<i;j++){Chamber a=chamber(m,i),b=chamber(m,j);if(!a.visible||!b.visible)continue;float dx=float(a.x-b.x),dy=float(a.y-b.y);assert(std::sqrt(dx*dx+dy*dy)>a.r+b.r);}}
 // 当たり判定: 6 時の枠・隣の枠・何も無い所
 assert(hitChamber(w,0,float(kOuter-28))==0);Chamber c1=chamber(w,1);assert(hitChamber(w,float(c1.x),float(c1.y))==1&&c1.x>0);assert(hitChamber(w,0,100)==-1);
 assert(inMagazineZone(0,180)&&inMagazineZone(-120,130)&&!inMagazineZone(0,-180)&&!inMagazineZone(0,60));
 // エネルギーの満量・体力の段
 assert(energyFull(0)==300&&energyFull(120)==300&&energyFull(260)==400&&energyFull(600)==900);
 assert(hpTier(1)==0&&hpTier(.5f)==1&&hpTier(.26f)==1&&hpTier(.25f)==2&&hpTier(0)==2);
 // 針: 撃った直後は 12 時（0）、進むほど時計回り、満ちたら 60
 assert(handTick(8000,8000)==0&&handTick(4000,8000)==30&&handTick(1,8000)==59&&handTick(0,8000)==60&&handTick(9000,8000)==0);
 // 特技の写しが Combat と一致（費用ちょうどで撃てる・1 足りないと撃てない・ため時間・解放の段）
 for(uint8_t a=0;a<5;a++)for(uint8_t level=0;level<=4;level++){SaveData s=defaultSave();s.baseLevel=level;s.fortressLevels[s.fortress]=level;sealSave(s);Combat c;assert(c.start(s,kStages[0],1));
  c.energy=abilityCost(a)-1;assert(!c.activate(BaseAbility(a)));c.energy=abilityCost(a);bool ok=c.activate(BaseAbility(a));assert(ok==(c.settings.baseLevel>=abilityLevel(a)));if(ok){assert(c.energy==0);assert(c.abilityCooldown==abilityTotal(a));}}
 // ダイヤル: 12 度で 1 つ。行き過ぎの端数は残る
 Dial d;assert(d.feed(11,12)==0&&d.feed(2,12)==1&&near(d.acc,1));assert(d.feed(-26,12)==-2);d.reset();assert(d.acc==0);
 // 振動: 型どおりに on/off、弱い順位は割り込めない、要塞の被弾は 450ms に 1 回、切れば鳴らない
 Haptics h;assert(h.update(0)==-1);assert(h.play(Buzz::Tick,1000));assert(h.update(1000)==120);assert(h.update(1005)==-1);assert(h.update(1014)==0&&!h.busy());
 assert(h.play(Buzz::Boss,2000));assert(h.update(2000)==200);assert(!h.play(Buzz::Tick,2010));assert(h.update(2090)==0);assert(h.update(2160)==200);assert(h.update(2250)==0);assert(h.update(2320)==200);assert(h.update(2480)==0&&!h.busy());
 assert(h.play(Buzz::BaseHit,3000));assert(!h.play(Buzz::BaseHit,3200));assert(h.play(Buzz::BaseHit,3450));assert(h.play(Buzz::Win,3460));assert(h.update(3460)==180);
 h.enabled=false;assert(h.update(3461)==0);assert(!h.play(Buzz::Lose,5000));h.stop();assert(h.update(5001)==-1);
 // 長い間が空いても止まる（フレームが飛んでも鳴りっぱなしにならない）
 h.enabled=true;assert(h.play(Buzz::Boss,10000));assert(h.update(10000)==200);assert(h.update(20000)==0&&!h.busy());
 // IMU の向き（Board.h）: 0 = そのまま（CoreS3）。+1 = 画面の x は IMU の +y、-1（= 3）は逆。4 回で元に戻り、重力の大きさは変わらない
 {float x,y,z;device::imuToScreen(.1f,.9f,.3f,x,y,z,0);assert(near(x,.1f)&&near(y,.9f)&&near(z,.3f));
  device::imuToScreen(.1f,.9f,.3f,x,y,z,1);assert(near(x,.9f)&&near(y,-.1f)&&near(z,.3f));
  device::imuToScreen(.1f,.9f,.3f,x,y,z,-1);assert(near(x,-.9f)&&near(y,.1f));
  device::imuToScreen(.1f,.9f,.3f,x,y,z,2);assert(near(x,-.1f)&&near(y,-.9f));
  float ax=.1f,ay=.9f,az=.3f;for(int i=0;i<4;i++){device::imuToScreen(ax,ay,az,x,y,z,1);ax=x;ay=y;az=z;}assert(near(ax,.1f)&&near(ay,.9f));
  assert(device::kImuQuarterTurns==0);}   // この試験は CHAOS_STOPWATCH なし = CoreS3 と同じ
 std::puts("ring logic tests passed");
}
