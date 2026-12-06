#pragma once
#include "Dialogue.h"

namespace chaos { namespace story {
struct TextRow {size_t first,end,next;};
inline constexpr int kDialogueWidth=304;
inline constexpr int kDialogueRows=4;

inline bool noLineStart(uint32_t c){
 return contains("、。，．！？!?：；・…‥」』）〕］｝〉》】〗〙〛ーっッぁぃぅぇぉゃゅょゎァィゥェォャュョヮ",c);
}
inline bool noLineEnd(uint32_t c){
 return contains("「『（〔［｛〈《【〖〘〚",c);
}

// Select the last legal boundary before the measured width is exhausted.
template<class Measure>
TextRow layoutRow(const char* text,size_t first,int limit,Measure measure){
 size_t cursor=first,legal=first;
 int width=0;
 while(text[cursor]){
  const auto cp=codepoint(text,cursor);
  const size_t next=utf8Next(text,cursor);
  if(cp=='\n')return {first,cursor,next};
  const int glyphWidth=measure(text+cursor,next-cursor);
  if(width+glyphWidth>limit&&cursor>first){
   const size_t end=legal>first?legal:cursor;
   return {first,end,end};
  }
  width+=glyphWidth;
  cursor=next;
  if(!text[cursor]||(!noLineEnd(cp)&&!noLineStart(codepoint(text,cursor))))legal=cursor;
 }
 return {first,cursor,cursor};
}
}}
