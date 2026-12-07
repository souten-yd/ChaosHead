#pragma once
// 物語の台本の本文を 1 行ずつ描く（CoreS3）。StoryUI.h から分けたのは、PC の試験（tests/glyph_gap_host.cpp）が同じ描き方を確かめるため。
// 12px のゴシック・top_left・文字色 0xffff を設定済みで呼ぶ。M5GFX のゴシックに字形が無い漢字は GlyphPatch.h の字形で補う。
#include "Ui.h"
#include "../runtime/StoryData.h"
#include "../runtime/StoryTextLayout.h"
namespace device {
inline void storyLineText(M5Canvas& canvas,const char* text,size_t visible){
 using namespace chaos::story;
 auto measure=[&](const char* character,size_t bytes){
  return jpGlyphWidth(canvas,character,bytes,1);
 };
 size_t start=0;
 for(int row=0;row<kDialogueRows&&start<visible;row++){
  const TextRow layout=layoutRow(text,start,kDialogueWidth,measure);
  int x=8;
  for(size_t offset=layout.first;offset<layout.end&&offset<visible;){
   const size_t end=utf8Next(text,offset),bytes=end-offset;
   if(bytes>4||end>visible)break;
   char glyph[5]{};
   memcpy(glyph,text+offset,bytes);
   if(const GlyphPatch12*patch=glyphPatch12(glyph,bytes))x+=jpPatchDraw(canvas,*patch,x,158+row*14,0xffff);   // 台本の字は白（draw が setTextColor(0xffff) 済み）。datum は top_left
   else{canvas.drawString(glyph,x,158+row*14);x+=canvas.textWidth(glyph);}
   offset=end;
  }
  if(layout.next<=start)break;
  start=layout.next;
 }
}
}
