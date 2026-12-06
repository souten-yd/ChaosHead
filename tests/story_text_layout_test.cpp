#include <cassert>
#include <cstdio>
#include "../runtime/StoryData.h"
#include "../runtime/StoryTextLayout.h"

using namespace chaos::story;

int main(){
 // The Japanese 12px font's full-width cell is used for every codepoint,
 // providing a conservative bound for the proportional Latin glyphs.
 const auto measure=[](const char*,size_t){return 12;};
 auto row=layoutRow("あい。",0,24,measure);
 assert(row.end==3);
 row=layoutRow("あ「い」",0,24,measure);
 assert(row.end==3);
 row=layoutRow("あ\nい",0,24,measure);
 assert(row.end==3&&row.next==4);
 size_t checked=0;
 int longest=0;
 for(const auto& scene:scenes){
  for(size_t index=0;index<scene.count;index++){
   const char* text=scene.lines[index].text;
   size_t first=0;
   int rows=0;
   while(text[first]){
    auto line=layoutRow(text,first,kDialogueWidth,measure);
    assert(line.next>first);
    if(first&&text[first-1]!='\n')assert(!noLineStart(codepoint(text,first)));
    first=line.next;
    ++rows;
   }
   assert(rows<=kDialogueRows);
   if(rows>longest)longest=rows;
   ++checked;
  }
 }
 std::printf("%zu dialogue lines fit at most %d rows at 12 pixels per glyph.\n",checked,longest);
}
