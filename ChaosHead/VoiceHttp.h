#pragma once
// 声の取り寄せ（HTTP）: StopWatch（SD なし）。同じ WAV を LAN のサーバーから少しずつ取り、輪（32KB）に溜めて流す。
// 取り込みは専用のタスクで行い（会話の描画を待たせない）、HTTPClient は Net の物と別に持つ（Net の通信と取り合わない）。
// 取り寄せ先・鍵は Net が決めたものをそのまま使う（新しい道を作らない）。目録（index.bin）は既存の AssetSource の道（net().assets）で 1 回取る。
// 取れない・サイズが合わない・時間切れは失敗として声を飛ばす（会話は止まらない）。
#include "Storage.h"
#include "../runtime/Voice.h"
namespace device {
class VoiceHttpSource:public chaos::voice::Source{
 static constexpr uint32_t kRing=32768;
 chaos::voice::Ring ring_;uint8_t*ringBuf_=nullptr;TaskHandle_t task_=nullptr;
 std::atomic<uint32_t> gen_{0},dataGen_{0};std::atomic<int> state_{0}; // state: 0 なし・1 取得中・2 取り切った・-1 失敗
 char path_[100]{};uint32_t expect_=0;
 static void entry(void*a){((VoiceHttpSource*)a)->run();}
 void run(){
  HTTPClient http;WiFiClient plain;WiFiClientSecure secure;
  for(;;){
   ulTaskNotifyTake(pdTRUE,portMAX_DELAY);
   const uint32_t g=gen_.load();char path[100];uint32_t expect;memcpy(path,path_,sizeof path);expect=expect_;
   ring_.reset();dataGen_.store(g);
   bool ok=false;
   auto&n=net();
   if(n.wifiUp()&&!n.assets.offline()&&n.openOn(http,plain,secure,path)){
    int code=http.GET();
    if(code==200&&http.getSize()>=0&&uint32_t(http.getSize())==expect){
     WiFiClient*s=http.getStreamPtr();uint8_t tmp[1024];uint32_t got=0,last=millis();
     while(s&&got<expect&&gen_.load()==g){
      int av=s->available();uint32_t sp=ring_.space();
      if(av>0&&sp>=256){size_t w=size_t(av);if(w>sp)w=sp;if(w>sizeof tmp)w=sizeof tmp;if(w>expect-got)w=expect-got;int r=s->read(tmp,w);if(r>0){ring_.write(tmp,uint32_t(r));got+=uint32_t(r);last=millis();}}
      else{if(av<=0&&!s->connected())break;if(millis()-last>5000)break;vTaskDelay(2);}
     }
     ok=got==expect;
    }
    http.end();
   }
   if(gen_.load()==g)state_.store(ok?2:-1);
  }
 }
public:
 bool open(const char*path,uint32_t bytes)override{
  auto&n=net();if(!n.wifiUp()||!n.configured()||n.assets.offline()||strlen(path)>=sizeof path_)return false;
  if(!ringBuf_){ringBuf_=(uint8_t*)psramAllocate(kRing);if(!ringBuf_)return false;ring_.init(ringBuf_,kRing);}
  if(!task_&&xTaskCreatePinnedToCore(entry,"voicehttp",10240,this,1,&task_,0)!=pdPASS){task_=nullptr;return false;}
  strcpy(path_,path);expect_=bytes;state_.store(1);gen_.fetch_add(1);xTaskNotifyGive(task_);return true;
 }
 int read(uint8_t*dst,size_t n)override{
  if(dataGen_.load()!=gen_.load())return state_.load()<0?-1:0;   // 取り込みタスクがまだこの要求に着手していない
  uint32_t got=ring_.read(dst,uint32_t(n));if(got)return int(got);
  return state_.load()==1?0:-1;                                    // 取り切ったのに足りない・失敗は -1
 }
 void close()override{gen_.fetch_add(1);state_.store(0);}
 bool whole(const char*path,uint8_t*&buf,size_t&n)override{
  auto&a=net().assets;size_t total=0;if(a.fileSize(path,total)!=chaos::FetchStatus::Ok||!total||total>256*1024)return false;
  buf=(uint8_t*)psramAllocate(total);if(!buf)return false;if(!a.readFile(path,buf,total)){free(buf);buf=nullptr;return false;}n=total;return true;
 }
};
}
