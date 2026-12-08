#include <cassert>
#include <cstring>
#include "../runtime/StoryData.h"
int main(){using namespace chaos::story;Save s=initialSave();assert(valid(s));Player p;assert(!p.start(nullptr,s));auto*scene=find(800);assert(scene&&p.start(scene,s));p.update(35);assert(p.visibleBytes()==3);p.next();assert(p.completeText()&&p.mouth()==0);p.next();assert(p.index()==1&&!p.completeText());p.cancel();assert(!seen(s,800));assert(p.start(scene,s,true));assert(p.skip()&&!seen(s,800));assert(p.start(scene,s));assert(p.skip()&&seen(s,800));Save damaged=s;damaged.seen[0]^=1;assert(!valid(damaged));assert(vowel(0x30ac,0)==3);assert(vowel(0x3077,0)==5);assert(vowel(0x3002,1)==0);assert(vowel(0x4e16,0)==2);for(const auto&sc:scenes){assert(p.start(&sc,s,true));size_t safety=0;while(p.active()&&safety++<1000){p.next();p.next();}assert(!p.active());}const auto* ending=find(796);
 const auto* epilogue=find(798);
 assert(ending&&ending->stage==100&&ending->trigger==Trigger::Victory);
 assert(epilogue&&epilogue->stage==100&&epilogue->trigger==Trigger::After);
 assert(!seen(s,798)&&p.start(ending,s)&&p.skip()&&seen(s,796));
 assert(p.start(epilogue,s)&&p.skip()&&seen(s,798));
 const Save completed=s;
 assert(p.start(ending,s,true)&&p.skip());
 assert(p.start(epilogue,s,true)&&p.skip());
 assert(std::memcmp(&s,&completed,sizeof s)==0);
 Line fixed{0,0,0,0,0,"あいう","",0,false};Scene locked{815,0,Trigger::Opening,&fixed,1};assert(p.start(&locked,s));assert(!p.skip());s.autoMode=1;seal(s);for(int i=0;i<40;i++)p.update(100);assert(!p.active()&&p.mouth()==0);
 // 声が鳴っている間はオートで進まない。鳴り終わってから 700 ms で次へ（runtime/Dialogue.h voicePlaying）
 {Line two[2]={{0,0,0,0,0,"あ","",500,true},{0,0,0,0,0,"い","",500,true}};Scene voiced{814,0,Trigger::Opening,two,2};Save v=initialSave();v.autoMode=1;seal(v);
  assert(p.start(&voiced,v));p.voicePlaying(true);for(int i=0;i<100;i++)p.update(100);assert(p.active()&&p.index()==0);
  p.voicePlaying(false);p.update(600);assert(p.index()==0);p.update(200);assert(p.index()==1);}
}
