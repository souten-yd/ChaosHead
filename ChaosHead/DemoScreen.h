#pragma once
// 20 分デモの画面（CHAOS_DEMO のビルドだけ）: デモの扉・タイトルコール・終わり。流れの決まりは runtime/Demo.h（ブラウザと共通）。
// ここは見た目と当たり判定だけ。会話・章の扉・航行・戦闘は本編と同じ部品（StoryUI・StoryFlow・Renderer）が描く。
#include "Ui.h"
#include "StoryFlow.h"
#include "../runtime/Demo.h"
namespace device {
class DemoScreen {
 uint32_t ms_=0;
 static uint16_t fade(uint16_t to,uint32_t ms,uint32_t start,uint32_t len){if(ms<=start)return ui::kBg;uint32_t t=ms-start>=len?255:(ms-start)*255/len;int ar=ui::kBg>>11,ag=(ui::kBg>>5)&63,ab=ui::kBg&31,br=to>>11,bg=(to>>5)&63,bb=to&31;return uint16_t(((ar+(br-ar)*int(t)/255)<<11)|((ag+(bg-ag)*int(t)/255)<<5)|(ab+(bb-ab)*int(t)/255));}
public:
 uint8_t pick=0;  // 「章を選んで始める」の作戦（steps の番号）
 static constexpr uint32_t kTitleCallMs=9000;
 void reset(){ms_=0;}
 void update(uint32_t dt){ms_+=dt;}
 uint32_t elapsed()const{return ms_;}
 // 0=はじめから 1=前の章 2=その章から 3=次の章 4=オート 5=ランチャーへ、-1=なし
 int hitMenu(int x,int y)const{
  if(y>=112&&y<146&&x>=40&&x<280)return 0;
  if(y>=154&&y<184){if(x>=40&&x<84)return 1;if(x>=88&&x<232)return 2;if(x>=236&&x<280)return 3;}
  if(y>=200&&y<230){if(x>=168&&x<312)return 4;if(x>=8&&x<120)return 5;}
  return -1;}
 // 0=もう一度 1=ランチャーへ
 int hitEnd(int x,int y)const{if(y>=160&&y<194){if(x>=40&&x<156)return 0;if(x>=164&&x<280)return 1;}return -1;}
 void drawMenu(M5Canvas&c,ui::Kit&kit,bool autoOn)const{
  c.fillScreen(ui::kBg);c.fillRect(0,96,320,144,ui::rgb(14,20,25));c.drawFastHLine(0,96,320,ui::kLine);c.drawFastHLine(60,96,200,ui::kSteel);
  kit.label(160,26,"ASHEN HORIZON",ui::kSand,2);jpText(c,160,52,"灰燼の地平線",ui::kInk,middle_center,2);
  jpText(c,160,80,"デモ（約 20 分）  種族・BGM・立ち絵・声をひと通り",ui::kDim);
  kit.button(40,112,240,34,"",ui::Tone::Primary);jpText(c,160,129,"はじめから（約 20 分）",ui::kSand);
  const auto&s=chaos::demo::steps[pick<chaos::demo::kStepCount?pick:0];char b[64];chapterName(b,sizeof b,(s.stage-1)/10+1);char line[96];snprintf(line,sizeof line,"%sから　作戦 %02u",b,unsigned(s.stage));
  kit.button(40,154,44,30,"<");kit.button(88,154,144,30,"");jpText(c,160,169,line,ui::kInk);kit.button(236,154,44,30,">");
  kit.button(168,200,144,30,"",autoOn?ui::Tone::On:ui::Tone::Off);jpText(c,240,215,autoOn?"オート送り ON":"オート送り OFF",autoOn?ui::kOlive:ui::kDim);
  kit.button(8,200,112,30,"LAUNCHER");
 }
 // タイトルコール（新しい版の prologue.json の titleCall）。重い一打のあと、文字を順に出す
 void drawTitleCall(M5Canvas&c,ui::Kit&kit)const{
  c.fillScreen(ui::kBg);uint32_t t=ms_;
  jpText(c,160,44,chaos::demo::kTitleKicker,fade(ui::kDim,t,600,900));
  kit.label(160,96,chaos::demo::kTitleMain,fade(ui::kInk,t,1800,700),3);
  if(t>2600)c.drawFastHLine(60,120,int(200*(t-2600>800?1.f:(t-2600)/800.f)),ui::kSteel);
  kit.label(160,138,chaos::demo::kTitleSub,fade(ui::kSand,t,3000,800),2);
  jpText(c,160,166,chaos::demo::kTitleJapanese,fade(ui::kInk,t,3600,800),middle_center,2);
  jpText(c,160,204,chaos::demo::kTitleTagline,fade(ui::kDim,t,5200,1000));
  jpText(c,160,230,"タップで続ける",fade(ui::kLine,t,6500,500));
 }
 void drawEnd(M5Canvas&c,ui::Kit&kit,uint32_t minutes)const{
  c.fillScreen(ui::kBg);kit.label(160,40,"ASHEN HORIZON",ui::kSand,2);jpText(c,160,74,"デモはここまでです",ui::kInk,middle_center,2);
  char b[64];snprintf(b,sizeof b,"通しの時間 約 %lu 分",(unsigned long)minutes);jpText(c,160,108,b,ui::kDim);
  jpText(c,160,130,"本編はランチャーの ChaosHead から",ui::kDim);
  kit.button(40,160,116,34,"",ui::Tone::Primary);jpText(c,98,177,"もう一度",ui::kSand);kit.button(164,160,116,34,"LAUNCHER");
 }
};
}
