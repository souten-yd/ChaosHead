#pragma once
// 声の取り寄せ（HTTP）: StopWatch（SD なし）。同じ WAV を LAN のサーバーから少しずつ取り、輪（32KB）に溜めて流す。
// 取り込みは専用のタスクで行い（会話の描画を待たせない）、HTTPClient は Net の物と別に持つ（Net の通信と取り合わない）。
// 取り寄せ先・鍵は Net が決めたものをそのまま使う（新しい道を作らない）。目録（index.bin）は既存の AssetSource の道（net().assets）で 1 回取る。
// 取れない・サイズが合わない・時間切れは失敗として声を飛ばす（会話は止まらない）。
// 取り込みタスクの stack（10KB）は PSRAM に置く（0.4.1）。StopWatch の内部 RAM は戦闘・会話の間に最大の塊が 10KB を切ることがあり（12/07 の実測で
// 空き 14KB・最大 7.6KB）、0.4.0 の「最初の声のときに内部 RAM へ stack を取る」作り方では
// タスクを作れず、声を 1 本も取りに行かなかったと見ている（サーバーに WAV の GET が 0 件。実機の voice の http.task_fail で確かめる）。タスクは読み込み画面
// （目録を取るとき）に 1 回だけ作り、以後は使い回す。PSRAM に取れないときだけ内部 RAM を試す。理由は why()（シリアルの voice の why）に残す。
#include "Storage.h"
#include "../runtime/Voice.h"
#include <freertos/idf_additions.h>
namespace device {
class VoiceHttpSource:public chaos::voice::Source{
 static constexpr uint32_t kRing=32768,kStack=10240;
 chaos::voice::Ring ring_;uint8_t*ringBuf_=nullptr;TaskHandle_t task_=nullptr;
 std::atomic<uint32_t> gen_{0},dataGen_{0};std::atomic<int> state_{0}; // state: 0 なし・1 取得中・2 取り切った・-1 失敗
 std::atomic<const char*> why_{""};
 char path_[100]{};uint32_t expect_=0;
 static void entry(void*a){((VoiceHttpSource*)a)->run();}
 bool ensureTask(){
  if(task_)return true;
#if CONFIG_FREERTOS_TASK_CREATE_ALLOW_EXT_MEM
  if(xTaskCreatePinnedToCoreWithCaps(entry,"voicehttp",kStack,this,1,&task_,0,MALLOC_CAP_SPIRAM|MALLOC_CAP_8BIT)==pdPASS){stackPsram=true;return true;}
  task_=nullptr;
#endif
  if(xTaskCreatePinnedToCore(entry,"voicehttp",kStack,this,1,&task_,0)==pdPASS){stackPsram=false;return true;}
  task_=nullptr;taskFailures++;return false;
 }
 void run(){
  HTTPClient http;WiFiClient plain;WiFiClientSecure secure;
  for(;;){
   ulTaskNotifyTake(pdTRUE,portMAX_DELAY);
   const uint32_t g=gen_.load();char path[100];uint32_t expect;memcpy(path,path_,sizeof path);expect=expect_;
   ring_.reset();dataGen_.store(g);
   bool ok=false;const char*why="http_offline";
   auto&n=net();
   if(n.wifiUp()&&!n.assets.offline()&&n.openOn(http,plain,secure,path)){
    // 声は 1 行に 1 本で、間は数秒あく。keep-alive の使い回しはやめる（Connection: close）。使い回すと、打ち切った前の WAV の残りを
    // 次の GET の connect が yield せずに読み捨て続け、CPU 0 を握って IDLE0 の task watchdog が切れた（0.4.0 の CoreS3）。
    // StopWatch の why=http_connect も、読み捨ての後に前の本文を応答の頭として読んだものと見ている。LAN の接続は数 ms で、声の長さに比べて無視できる
    http.setReuse(false);   // openOn の useHTTP10(false) が reuse を true に戻すので、その後で切る
    int code=http.GET();why=code==200?"http_size":code==404?"http_404":code>0?"http_status":"http_connect";
    if(code==200&&http.getSize()>=0&&uint32_t(http.getSize())==expect){
     WiFiClient*s=http.getStreamPtr();uint8_t tmp[1024];uint32_t got=0,last=millis();
     while(s&&got<expect&&gen_.load()==g){
      int av=s->available();uint32_t sp=ring_.space();
      if(av>0&&sp>=256){size_t w=size_t(av);if(w>sp)w=sp;if(w>sizeof tmp)w=sizeof tmp;if(w>expect-got)w=expect-got;int r=s->read(tmp,w);if(r>0){ring_.write(tmp,uint32_t(r));got+=uint32_t(r);last=millis();}}
      else{if(av<=0&&!s->connected())break;if(millis()-last>5000)break;vTaskDelay(2);}
     }
     ok=got==expect;why=ok?"ok":"http_stalled";
    }
    // 本文を読み切っていない（打ち切った・時間切れ・サイズ違い・404 の本文）ときは、end の前に socket を閉じる（end が残りを読み捨てないように）
    if(!ok){bool open=false;if(secure.connected()){secure.stop();open=true;}if(plain.connected()){plain.stop();open=true;}if(open)dropped++;}
    http.end();
   }
   if(gen_.load()==g){why_.store(why);state_.store(ok?2:-1);}
   if(ok)fetched++;
  }
 }
public:
 bool stackPsram=false;uint32_t taskFailures=0,fetched=0,dropped=0;   // 診断（シリアルの voice の http）。dropped: 本文を読み切らずに閉じた接続の数
 const char*why()const override{return why_.load();}
 bool hasTask()const{return task_!=nullptr;}
 uint32_t stackFreeMin()const{return task_?uint32_t(uxTaskGetStackHighWaterMark(task_)):0;}   // 取り込みタスクの stack の残りの最小（バイト）
 bool open(const char*path,uint32_t bytes)override{
  auto&n=net();
  if(!n.wifiUp()){why_.store("no_wifi");return false;}if(!n.configured()){why_.store("no_asset_url");return false;}
  if(n.assets.offline()){why_.store("offline");return false;}if(strlen(path)>=sizeof path_){why_.store("path");return false;}
  if(!ringBuf_){ringBuf_=(uint8_t*)psramAllocate(kRing);if(!ringBuf_){why_.store("ring_memory");return false;}ring_.init(ringBuf_,kRing);}
  if(!ensureTask()){why_.store("task");return false;}
  strcpy(path_,path);expect_=bytes;why_.store("fetching");state_.store(1);gen_.fetch_add(1);xTaskNotifyGive(task_);return true;
 }
 int read(uint8_t*dst,size_t n)override{
  if(dataGen_.load()!=gen_.load())return state_.load()<0?-1:0;   // 取り込みタスクがまだこの要求に着手していない
  uint32_t got=ring_.read(dst,uint32_t(n));if(got)return int(got);
  return state_.load()==1?0:-1;                                    // 取り切ったのに足りない・失敗は -1
 }
 void close()override{gen_.fetch_add(1);state_.store(0);}
 // 目録は読み込み画面で取る。そのついでに取り込みタスクも作っておく（会話の途中で作らない）
 chaos::voice::Fetch whole(const char*path,uint8_t*&buf,size_t&n)override{
  if(!ensureTask())why_.store("task");
  return chaos::voice::fetchWhole(net().assets,path,psramAllocate,free,buf,n);
 }
};
}
