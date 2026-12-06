#pragma once
// タイトル画面（ゲームの入口）の描画と当たり判定。どの項目が選べるか・選んだ結果は runtime/Title.h（ブラウザと共通）。
// ここは見た目と座標だけ。色は Ui.h のものだけを使う。フレームごとの確保・SD 読み込みはしない（粒は固定長の配列）。
#include "Ui.h"
#include "StoryFlow.h"
#include "../runtime/Title.h"
namespace device {
class TitleScreen {
 static constexpr int kDots=28,kBtnX=60,kBtnW=200,kBtnH=28,kBtnY=114,kBtnStep=36,kYesY=176;
 struct Dot{float x,y,v;uint8_t b;} dots_[kDots];uint32_t ms_=0,seed_=0x2545F491u;
 uint32_t rnd(){seed_=seed_*1664525u+1013904223u;return seed_>>8;}
 static uint16_t mix(uint16_t a,uint16_t b,int t){ // t: 0..255。a から b へ。RGB565 の各成分を線形に混ぜる
  int ar=a>>11,ag=(a>>5)&63,ab=a&31,br=b>>11,bg=(b>>5)&63,bb=b&31;
  return uint16_t(((ar+(br-ar)*t/255)<<11)|((ag+(bg-ag)*t/255)<<5)|(ab+(bb-ab)*t/255));}
 void respawn(Dot&d,bool anywhere){d.x=float(rnd()%320);d.y=anywhere?float(rnd()%104):0.f;d.v=.006f+float(rnd()%10)*.0016f;d.b=uint8_t(70+rnd()%150);}
public:
 chaos::title::Menu menu;
 void open(const chaos::SaveData&s){menu.open(s);ms_=0;for(auto&d:dots_)respawn(d,true);}
 void update(uint32_t dt){ms_+=dt;for(auto&d:dots_){d.y+=d.v*float(dt);d.x+=d.v*float(dt)*.35f;if(d.y>=104.f||d.x>=320.f)respawn(d,false);}}
 // タップした座標が指す項目。-1＝なし。確認中は 0＝はい・1＝いいえ。
 int hit(int x,int y)const{
  if(menu.confirming){if(y<kYesY||y>=kYesY+30)return -1;if(x>=kBtnX&&x<kBtnX+96)return 0;if(x>=kBtnX+104&&x<kBtnX+200)return 1;return -1;}
  for(int i=0;i<chaos::title::kItems;i++)if(x>=kBtnX&&x<kBtnX+kBtnW&&y>=kBtnY+i*kBtnStep&&y<kBtnY+i*kBtnStep+kBtnH)return i;
  return -1;}
 void draw(M5Canvas&c,ui::Kit&kit,const chaos::SaveData&save)const{
  using ui::Tone;c.fillScreen(ui::kBg);
  // 地平線の細い光（上を少し明るく見せる 1 本線と、その下の薄い帯）
  c.fillRect(0,100,320,140,ui::rgb(14,20,25));c.drawFastHLine(0,104,320,ui::kLine);c.drawFastHLine(0,103,320,ui::rgb(36,46,52));c.drawFastHLine(60,104,200,ui::kSteel);
  for(const auto&d:dots_)c.drawPixel(int(d.x),int(d.y),mix(ui::kBg,ui::kSteel,d.b));
  int a=ms_>=700?255:int(ms_*255/700);
  kit.label(160,38,"ASHEN HORIZON",mix(ui::kBg,ui::kSand,a),3);
  jpText(c,160,68,"灰燼の地平線",mix(ui::kBg,ui::kInk,a),middle_center,2);
  kit.label(160,90,"CHAOS HEAD",mix(ui::kBg,ui::kDim,a),1);
  if(menu.confirming){
   kit.plate(30,124,260,46);jpText(c,160,140,"前の進行は保管されます。",ui::kInk);jpText(c,160,156,"はじめから始めますか？",ui::kInk);
   button(kit,c,kBtnX,kYesY,96,30,"はい",Tone::Primary);button(kit,c,kBtnX+104,kYesY,96,30,"いいえ",Tone::Normal);return;}
  static const char*names[]={"はじめから","続きから","設定"};
  for(int i=0;i<chaos::title::kItems;i++){bool on=menu.enabled(chaos::title::Item(i),save);
   button(kit,c,kBtnX,kBtnY+i*kBtnStep,kBtnW,kBtnH,names[i],!on?Tone::Off:menu.cursor==i?Tone::Primary:Tone::Normal);}
 }
private:
 static void button(ui::Kit&kit,M5Canvas&c,int x,int y,int w,int h,const char*s,ui::Tone tone){
  kit.button(x,y,w,h,"",tone);jpText(c,x+w/2,y+h/2,s,tone==ui::Tone::Off?ui::kDim:tone==ui::Tone::Primary?ui::kSand:ui::kInk);}
};
}
