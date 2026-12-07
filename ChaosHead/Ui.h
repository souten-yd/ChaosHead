#pragma once
// CoreS3 の画面の配色と部品。色はここだけで決める（RuntimeApp.cpp の draw 系に 0x.... を直接書かない）。
// 方針: 原色を使わない。地は青みの黒、文字は骨色、強調は砂色、警告は琥珀、体力はくすんだ緑と錆色。
// 2 インチ IPS で読めるよう、文字と地の明度差は大きく保つ（骨色/地 で約 12:1、灰緑/地 で約 6:1）。
#include <M5Unified.h>
#include <string.h>
#include "GlyphPatch.h"
namespace ui {
constexpr uint16_t rgb(uint8_t r,uint8_t g,uint8_t b){return uint16_t(((r>>3)<<11)|((g>>2)<<5)|(b>>3));}
constexpr uint16_t kBg=rgb(11,16,20),kPanel=rgb(21,28,34),kPanelHi=rgb(34,45,52),kLine=rgb(62,78,84),kOff=rgb(42,50,55);
constexpr uint16_t kInk=rgb(214,217,207),kDim=rgb(140,150,141),kSand=rgb(204,186,142),kAmber=rgb(214,154,58);
constexpr uint16_t kOlive=rgb(127,154,106),kRust=rgb(186,88,64),kSteel=rgb(111,143,154),kVoid=rgb(150,120,170);
enum class Tone:uint8_t{Normal,Primary,Off,On,Warn};
struct Kit {
 M5Canvas&c;
 void label(int x,int y,const char*s,uint16_t color=kInk,int size=1,textdatum_t datum=middle_center){c.setTextColor(color);c.setTextSize(size);c.setTextDatum(datum);c.drawString(s,x,y);}
 void left(int x,int y,const char*s,uint16_t color=kInk){label(x,y,s,color,1,middle_left);}
 void right(int x,int y,const char*s,uint16_t color=kInk){label(x,y,s,color,1,middle_right);}
 // 角を落とさない板。左上に短い目印の線を 1 本だけ入れる。
 void plate(int x,int y,int w,int h,uint16_t fill=kPanel,uint16_t edge=kLine){c.fillRect(x,y,w,h,fill);c.drawRect(x,y,w,h,edge);c.drawFastHLine(x,y,w<14?w:14,kSteel);}
 void button(int x,int y,int w,int h,const char*s,Tone tone=Tone::Normal){
  uint16_t fill=tone==Tone::Off?kPanel:tone==Tone::Primary?rgb(52,58,50):kPanelHi,edge=tone==Tone::Primary?kSand:tone==Tone::On?kOlive:tone==Tone::Warn?kAmber:tone==Tone::Off?kOff:kLine;
  c.fillRect(x,y,w,h,fill);c.drawRect(x,y,w,h,edge);label(x+w/2,y+h/2,s,tone==Tone::Off?kDim:tone==Tone::Primary?kSand:tone==Tone::On?kOlive:tone==Tone::Warn?kAmber:kInk);}
 void pips(int x,int y,int value,int max,uint16_t on=kSand){for(int i=0;i<max;i++){if(i<value)c.fillRect(x+i*7,y,5,5,on);else c.drawRect(x+i*7,y,5,5,kLine);}}
 void gauge(int x,int y,int w,int h,float ratio,uint16_t color){ratio=ratio<0?0:ratio>1?1:ratio;c.fillRect(x,y,w,h,kOff);int n=int(w*ratio);if(n>0){c.fillRect(x,y,n,h,color);}}
 void header(const char*title,const char*rightText=nullptr){c.fillRect(0,0,320,24,kPanel);c.drawFastHLine(0,24,320,kLine);c.fillRect(0,0,3,24,kSand);left(84,12,title,kSand);if(rightText)right(314,12,rightText,kSand);}
 // 絵を暗く見せる 1 行おきの網。半透明の代わり（塗りより軽い）。
 void hatch(int x,int y,int w,int h){for(int r=0;r<h;r+=2)c.drawFastHLine(x,y+r,w,kBg);}
};
// 戦闘の前の読み込みの板（航行を経ずに戦闘へ入るとき。航行から着くときは航行の画面のまま進み具合を見せる: StoryFlow.h の Voyage）。
// 下の細い帯が進み具合。板は 1 回だけ描いて送り、帯は伸びた分だけ画面へ直接塗る（RuntimeApp.cpp の paintLoad）。
constexpr int kLoadBarX=60,kLoadBarY=134,kLoadBarW=200,kLoadBarH=3;
inline int loadBarWidth(uint16_t permille){return kLoadBarW*(permille>1000?1000:permille)/1000;}
inline void loadingPlate(M5Canvas&c,bool http=false){Kit k{c};c.fillScreen(kBg);k.plate(40,92,240,50);k.label(160,106,"LOADING OPERATION",kSand);k.label(160,122,http?"FETCHING ASSETS":"NO IMAGE SD READS IN BATTLE",kDim);c.fillRect(kLoadBarX,kLoadBarY,kLoadBarW,kLoadBarH,kOff);}
}
namespace device {
// 日本語の文字（物語の会話と同じ 12px のゴシック）。描いたら既定の字形へ戻す（他の画面の英字の幅を変えない）。
// M5GFX のゴシックに字形が無い漢字（燼・剥・廠・梟・筐・錨。GlyphPatch.h）は、その字だけ 12x12 の字形を 1 画素ずつ描いて補う。
// 補う字が混じらない文字列は従来どおり drawString 1 回（FPS を変えない）。
inline size_t jpCharBytes(const char*s){const uint8_t b=uint8_t(*s);return b<0x80?1:b<0xe0?2:b<0xf0?3:4;}
inline bool jpNeedsPatch(const char*s){for(size_t o=0;s[o];){const size_t n=jpCharBytes(s+o);if(glyphPatch12(s+o,n))return true;o+=n;}return false;}
// 補う字を (x,y) の左上から size 倍で描く。幅は kGlyphPatch12Size*size
inline int jpPatchDraw(M5Canvas&c,const GlyphPatch12&g,int x,int y,uint16_t color,float size=1){
 for(int r=0;r<kGlyphPatch12Size;r++){uint16_t bits=g.rows[r];if(!bits)continue;const int y0=y+int(r*size),h=y+int((r+1)*size)-y0;
  for(int col=0;col<kGlyphPatch12Size;col++)if(bits&(1u<<(kGlyphPatch12Size-1-col))){const int x0=x+int(col*size);c.fillRect(x0,y0,x+int((col+1)*size)-x0,h,color);}}
 return int(kGlyphPatch12Size*size);}
// 12px のゴシック（setFont・setTextSize 済み）での 1 文字の幅
inline int jpGlyphWidth(M5Canvas&c,const char*p,size_t bytes,float size){if(glyphPatch12(p,bytes))return int(kGlyphPatch12Size*size);char g[5]{};if(bytes>4)return 0;memcpy(g,p,bytes);return int(c.textWidth(g));}
inline int jpWidth(M5Canvas&c,const char*s,float size=1){c.setFont(&lgfx::fonts::lgfxJapanGothic_12);c.setTextSize(size);int w=0;
 if(!jpNeedsPatch(s))w=int(c.textWidth(s));else for(size_t o=0;s[o];){const size_t n=jpCharBytes(s+o);w+=jpGlyphWidth(c,s+o,n,size);o+=n;}
 c.setFont(nullptr);c.setTextSize(1);return w;}
inline void jpText(M5Canvas&c,int x,int y,const char*s,uint16_t color,textdatum_t datum=middle_center,float size=1){
 c.setFont(&lgfx::fonts::lgfxJapanGothic_12);c.setTextSize(size);c.setTextColor(color);
 if(!jpNeedsPatch(s)){c.setTextDatum(datum);c.drawString(s,x,y);}
 else{ // 1 文字ずつ。位置は lgfx の datum（下位 2 bit が左・中・右、残りが上・中・下）と同じに決める
  int w=0;for(size_t o=0;s[o];){const size_t n=jpCharBytes(s+o);w+=jpGlyphWidth(c,s+o,n,size);o+=n;}
  const int h=int(datum)&3,v=int(datum)&~3,fh=int(c.fontHeight());
  int px=h==0?x:h==1?x-w/2:x-w,py=v==0?y:v==4?y-fh/2:y-fh;
  c.setTextDatum(top_left);
  for(size_t o=0;s[o];){const size_t n=jpCharBytes(s+o);
   if(const GlyphPatch12*g=glyphPatch12(s+o,n))px+=jpPatchDraw(c,*g,px,py,color,size);
   else{char b[5]{};if(n<=4){memcpy(b,s+o,n);c.drawString(b,px,py);px+=int(c.textWidth(b));}}
   o+=n;}}
 c.setFont(nullptr);c.setTextSize(1);}
}
