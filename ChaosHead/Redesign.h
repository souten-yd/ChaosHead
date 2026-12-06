#pragma once
// 機体デザインの刷新トライ（design/redesign）。SD の /ChaosHead/redesign/<案>/NN.rgb（48x48・8 コマ・RGB565・透過 0xf81f）を
// 画面に入ったときだけ PSRAM へ読み、出るときに解放する。戦闘とは無関係（戦闘中の画像 SD 読み込みゼロに影響しない）。
#include <M5Unified.h>
#include <SD.h>
#include "Storage.h"
namespace device {
class RedesignTrial {
 static constexpr int kW=48,kH=48,kFrames=8,kMax=24;static constexpr size_t kBytes=size_t(kW)*kH*kFrames*2;
 uint16_t*sprites_[kMax]{};int count_=0;
public:
 static constexpr int kPlans=5;
 const char*plans[kPlans]={"c","a","b","x","now"};
 const char*labels[kPlans]={"PLAN C  PARTS KIT","PLAN A  REPAINT","PLAN B  REFIT","FINISH  EXPANSION","CURRENT"};
 int plan=0,page=0;bool loaded=false;char status[48]="";
 int count()const{return count_;}
 void release(){for(auto&p:sprites_)if(p){heap_caps_free(p);p=nullptr;}count_=0;loaded=false;}
 bool load(){release();CardLease lease;char path[64];
  for(int i=0;i<kMax;i++){snprintf(path,sizeof path,"/ChaosHead/redesign/%s/%02d.rgb",plans[plan],i);File f=SD.open(path,FILE_READ);if(!f)break;
   if(f.size()!=kBytes){f.close();break;}auto*p=(uint16_t*)heap_caps_malloc(kBytes,MALLOC_CAP_SPIRAM);if(!p){f.close();break;}
   bool ok=f.read((uint8_t*)p,kBytes)==kBytes;f.close();if(!ok){heap_caps_free(p);break;}sprites_[count_++]=p;}
  loaded=true;if(count_)snprintf(status,sizeof status,"%d UNITS FROM SD",count_);else snprintf(status,sizeof status,"NO FILES: redesign/%s",plans[plan]);page=0;return count_>0;}
 // 6 列 x 3 段。待機を回し、1 体ずつ時間をずらして攻撃のコマを見せる
 void draw(M5Canvas&c,uint32_t now){const int perPage=18,first=page*perPage;
  for(int i=0;i<perPage&&first+i<count_;i++){int n=first+i,x=8+(i%6)*51,y=30+(i/6)*50;c.fillRoundRect(x,y,48,48,3,0x10a2);c.drawFastHLine(x+4,y+44,40,0x2965);
   uint32_t t=now+n*397;uint32_t cycle=t%3200;int f=cycle<2400?int((t/160)%4):4+int((cycle-2400)/200)%4;
   c.pushImage(x,y,kW,kH,sprites_[n]+size_t(f)*kW*kH,(uint16_t)0xf81f);}
 }
 int pages()const{return count_?(count_+17)/18:1;}
};
}
