#pragma once
// 声の出口（chaos::voice::Out）。Source（SD か HTTP）から WAV を読み、スピーカーの 1 チャンネル（4）へ流す。機種の違いは Source の側だけ。
// BGM（チャンネル 0）・効果音（1〜3）と同じスピーカーを使うが、バッファは別（PSRAM に 3 枚 × 8KB。最初の声のときに確保し、audio.stop で返す）。
#include <M5Unified.h>
#include <atomic>
#include <esp_heap_caps.h>
#include "../runtime/Voice.h"
#include "../runtime/AssetFormat.h"
namespace device {
class VoiceSpeaker:public chaos::voice::Out{
 using Pick=chaos::voice::Source&(*)();
 static constexpr uint8_t kCh=4;static constexpr size_t kSamples=4096,kBytes=kSamples*2,kCount=3;
 Pick pick_;chaos::voice::Source*src_=nullptr;int16_t(*buf_)[kSamples]=nullptr;std::atomic<bool> busy_[kCount]{};
 enum class St:uint8_t{Idle,Header,Data,Drain};St st_=St::Idle;
 uint8_t pre_[256]{};size_t preLen_=0,preOff_=0,preWant_=0;uint32_t fileBytes_=0,remaining_=0,progressMs_=0,holdUntil_=0,errors_=0;const char*why_="";
 size_t stage_=0;int stageSlot_=-1;bool carry_=false;uint8_t carryByte_=0;
 void closeSrc(){if(src_)src_->close();src_=nullptr;}
 // 途中で止まった理由: 取り寄せ側が理由を持っていればそれ（http_404 など）、無ければ出口の側の理由
 void fail(const char*why){const char*s=src_?src_->why():"";why_=*s&&strcmp(s,"ok")&&strcmp(s,"fetching")?s:why;errors_++;stop();}
 int freeSlot()const{for(size_t i=0;i<kCount;i++)if(!busy_[i].load(std::memory_order_acquire))return int(i);return -1;}
public:
 explicit VoiceSpeaker(Pick pick):pick_(pick){}
 uint32_t errors()const override{return errors_;}
 const char*why()const override{return why_;}
 bool busy()const override{return st_!=St::Idle;}
 void setLevel(uint8_t level)override{int v=190*level/6;M5.Speaker.setChannelVolume(kCh,uint8_t(v>255?255:v));}
 chaos::voice::Fetch whole(const char*path,uint8_t*&buf,size_t&n)override{return pick_().whole(path,buf,n);}
 bool begin(const char*path,const chaos::voice::Entry&e,uint8_t level)override{
  if(!M5.Speaker.isRunning()){why_="speaker_off";return false;}if(st_!=St::Idle)stop();
  if(!buf_){buf_=(int16_t(*)[kSamples])heap_caps_calloc(kCount,kBytes,MALLOC_CAP_SPIRAM|MALLOC_CAP_8BIT);if(!buf_){why_="memory";return false;}}
  src_=&pick_();if(!src_->open(path,e.bytes)){why_=src_->why();src_=nullptr;return false;}why_="ok";
  fileBytes_=e.bytes;preWant_=e.bytes<sizeof pre_?e.bytes:sizeof pre_;preLen_=preOff_=0;stage_=0;stageSlot_=-1;carry_=false;remaining_=0;progressMs_=millis();st_=St::Header;setLevel(level);return true;
 }
 void pump()override{
  if(st_==St::Idle)return;uint32_t now=millis();
  if(!M5.Speaker.isRunning()){why_="speaker_off";stop();return;}
  if(now-progressMs_>5000){fail("stalled");return;}
  if(int32_t(now-holdUntil_)<0)return; // stop の直後はスピーカーがバッファを手放すまで少し待つ
  if(st_==St::Header){
   int r=src_->read(pre_+preLen_,preWant_-preLen_);if(r<0){fail("read");return;}if(r>0){preLen_+=size_t(r);progressMs_=now;}
   if(preLen_<preWant_)return;
   chaos::WavInfo info;if(!chaos::parseWav(pre_,preLen_,fileBytes_,info)||info.offset>preLen_||uint64_t(info.offset)+info.bytes>fileBytes_){fail("wav");return;}
   preOff_=info.offset;remaining_=info.bytes;st_=St::Data;
  }
  if(st_==St::Data){
   for(int fill=0;fill<3;fill++){
    if(M5.Speaker.isPlaying(kCh)>=2)break;
    if(stageSlot_<0){stageSlot_=freeSlot();if(stageSlot_<0)break;stage_=0;if(carry_){((uint8_t*)buf_[stageSlot_])[stage_++]=carryByte_;carry_=false;}}
    uint8_t*dst=(uint8_t*)buf_[stageSlot_];
    while(stage_<kBytes&&remaining_>0){
     size_t want=kBytes-stage_;if(want>remaining_)want=remaining_;int r;
     if(preOff_<preLen_){size_t k=preLen_-preOff_;if(k>want)k=want;memcpy(dst+stage_,pre_+preOff_,k);preOff_+=k;r=int(k);}else r=src_->read(dst+stage_,want);
     if(r<0){fail("read");return;}if(r==0)break;stage_+=size_t(r);remaining_-=uint32_t(r);progressMs_=now;
    }
    const bool last=remaining_==0,starving=M5.Speaker.isPlaying(kCh)==0&&stage_>=2;
    if(!(stage_>=kBytes||last||starving))break;       // まだ半端: 次の pump で続きを読む
    if(!last&&(stage_&1)){carryByte_=dst[--stage_];carry_=true;}
    if(stage_>=2){busy_[stageSlot_].store(true,std::memory_order_release);
     if(!M5.Speaker.playRaw(buf_[stageSlot_],stage_/2,16000,false,1,kCh,false)){busy_[stageSlot_].store(false);fail("play");return;}}
    stage_=0;stageSlot_=-1;
    if(last)break;
   }
   if(remaining_==0&&stageSlot_<0&&!carry_){closeSrc();st_=St::Drain;progressMs_=now;}
  }
  if(st_==St::Drain&&!M5.Speaker.isPlaying(kCh)){bool held=false;for(auto&b:busy_)held|=b.load(std::memory_order_acquire);if(!held)st_=St::Idle;}
 }
 void stop()override{
  if(st_==St::Idle)return;closeSrc();M5.Speaker.stop(kCh);
  for(auto&b:busy_)b.store(false); // 捨てた分は通知が来ない。残る 1 枚の通知は遅れて来ても無害
  st_=St::Idle;stage_=0;stageSlot_=-1;carry_=false;holdUntil_=millis()+60;
 }
 void release()override{stop();for(auto&b:busy_)b.store(false);if(buf_){free(buf_);buf_=nullptr;}}
 void released(const void*data)override{if(!buf_)return;for(size_t i=0;i<kCount;i++)if(data==buf_[i])busy_[i].store(false,std::memory_order_release);}
};
}
