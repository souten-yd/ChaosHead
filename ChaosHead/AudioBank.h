#pragma once
#include <atomic>
#include "Storage.h"
#include "../runtime/Voice.h"
namespace device {
class AudioBank {
 Storage&storage;chaos::AssetCache sounds;struct Track{File file;int id=-1;chaos::WavInfo info{};bool valid=false;uint8_t*mem=nullptr;size_t memBytes=0;} tracks[6]; // mem: HTTP のとき曲を丸ごと PSRAM に持つ（SD の機種は file から少しずつ読む）
 const uint8_t*streamMem=nullptr;size_t memPos=0;uint32_t soundsGeneration=0;
 static constexpr size_t kTrackBudget=1800*1024; // HTTP: 曲の PSRAM 上限（戦闘曲＋ボス曲＋物語の曲 1 つ分）
 File stream;chaos::WavInfo streamInfo{};uint32_t remaining=0;int current=-1,pending=-1;uint8_t nextBuffer=0;bool running=false,hasQueued=false,starved=false;uint32_t duckUntil=0;
 static constexpr size_t kBufSamples=4096; // 256 ms/枚。キューは 2 枚までなので最大 512 ms 先まで積め、1 フレームが長くても途切れない（実測 12/06: 1024 サンプルでは戦闘 30 秒に 187 回）
 int16_t(*buffers)[kBufSamples]=nullptr; // PSRAM（内部 RAM を背景キャッシュへ回すため）。prepare で確保
 std::atomic<bool> busy[3]{};
 static void release(void*arg,const void*data,uint8_t channel){auto*self=(AudioBank*)arg;if(channel==4){if(self->voice)self->voice->released(data);return;}if(channel!=0)return;for(int i=0;i<3;i++)if(data==self->buffers[i])self->busy[i].store(false,std::memory_order_release);}
 // SD の機種の確かめ方（CoreS3）。読み取り用の 2.3KB の局所の配列を持つので別の関数に分け、inline させない。
 // 0.4.1 の実機（StopWatch）で、verifyTrack の frame（2,384 バイト・HTTP の道でも SD 用の配列を確保していた）の上に Wi-Fi の送信が乗り、
 // loopTask の stack（8KB）があふれて panic した。HTTP の道の frame から外すため（tests にはならない・ELF の frame で確かめる）
 __attribute__((noinline)) bool verifySdTrack(Track&t,int id){
  const auto*r=storage.images.record(chaos::AssetKind::Bgm,id);if(!r)return false;CardLease lease;File f=SD.open(r->path,FILE_READ);if(!f||f.size()!=r->bytes)return false;
  uint8_t header[256];size_t got=f.read(header,sizeof header);if(!chaos::parseWav(header,got,f.size(),t.info)){f.close();return false;}
  if(!f.seek(0)){f.close();return false;}uint8_t chunk[2048];uint32_t crc=~0u;while(f.available()){size_t n=f.read(chunk,sizeof chunk);if(!n){f.close();return false;}for(size_t i=0;i<n;i++){crc^=chunk[i];for(int j=0;j<8;j++)crc=(crc>>1)^(0xedb88320u&uint32_t(-int32_t(crc&1)));}}
  t.id=id;t.valid=(~crc)==r->crc;if(t.valid){f.seek(t.info.offset);t.file=f;}else f.close();return t.valid;
 }
 bool verifyTrack(Track&t,int id){
if(httpMode()){
  // 曲を 1 本ずつ取って PSRAM へ（予算を超える・取れない・CRC 違いは false＝その曲は鳴らない。ゲームは続く）。
  const auto*r=storage.images.record(chaos::AssetKind::Bgm,id);if(!r||!chaos::validRecord(*r)||trackBytes()+r->bytes>kTrackBudget)return false;
  auto*p=(uint8_t*)psramAllocate(r->bytes);if(!p)return false;chaos::WavInfo info;
  if(!fileRead(r->path,p,r->bytes)||chaos::crc32(p,r->bytes)!=r->crc||!chaos::parseWav(p,r->bytes<256?r->bytes:256,r->bytes,info)){free(p);return false;}
  t.info=info;t.id=id;t.valid=true;t.mem=p;t.memBytes=r->bytes;return true;
}else{
  return verifySdTrack(t,id);
}
 }
 size_t trackBytes()const{size_t n=0;for(const auto&t:tracks)n+=t.memBytes;return n;}
 void freeTrack(Track&t){if(t.mem)free(t.mem);t.file.close();t=Track{};}
 // HTTP: 曲が手元に無ければ空いた枠へ取る（予算が足りなければ、いま鳴らしていない物語用の枠から捨てる）
 bool ensureTrack(int id){
  for(const auto&t:tracks)if(t.valid&&t.id==id)return true;
if(httpMode()){
  const auto*r=storage.images.record(chaos::AssetKind::Bgm,id);if(!r)return false;
  for(size_t i=2;i<sizeof tracks/sizeof tracks[0]&&trackBytes()+r->bytes>kTrackBudget;i++)if(tracks[i].valid&&tracks[i].id!=current&&tracks[i].id!=pending)freeTrack(tracks[i]);
  for(auto&t:tracks)if(!t.valid)return verifyTrack(t,id);
}
  return false;
 }
 bool openTrack(int id){
  Track*meta=nullptr;for(auto&t:tracks)if(t.id==id&&t.valid)meta=&t;if(!meta||!buffers)return false;const auto*r=storage.images.record(chaos::AssetKind::Bgm,id);if(!r)return false;
if(httpMode()){
  if(!meta->mem)return false;streamMem=meta->mem+meta->info.offset;memPos=0;streamInfo=meta->info;remaining=streamInfo.bytes;current=id;running=true;hasQueued=starved=false;return true;
}
  CardLease lease;stream=meta->file;if(!stream||stream.size()!=r->bytes||!stream.seek(meta->info.offset)){stream=File();return false;}streamInfo=meta->info;remaining=streamInfo.bytes;current=id;running=true;hasQueued=starved=false;return true;
 }
public:
 chaos::voice::Controller*voice=nullptr; // 台詞の声（runtime/Voice.h）。チャンネル 4 を使う。声の間は BGM を下げ、stop で声も止める
 bool muted=false; // 出力の音量だけ 0 にする。再生処理・SD 読み込み・バッファ供給は通常どおり（計測の条件を変えない）
 void setMuted(bool m){muted=m;M5.Speaker.setVolume(m?0:128);}
 // 設定の音量（0..10。6 が従来の固定の音量: BGM 80・効果音 150）。チャンネルごとの音量だけを変える（再生処理・SD 読み込みは同じ）
 uint8_t bgmLevel=6,sfxLevel=6;
 uint8_t bgmVolume(int base)const{int v=base*bgmLevel/6;return uint8_t(v>255?255:v);}
 uint8_t sfxVolume()const{int v=150*sfxLevel/6;return uint8_t(v>255?255:v);}
 void setLevels(uint8_t bgm,uint8_t sfx){bgmLevel=bgm>10?10:bgm;sfxLevel=sfx>10?10:sfx;M5.Speaker.setChannelVolume(0,bgmVolume(80));for(int i=1;i<4;i++)M5.Speaker.setChannelVolume(i,sfxVolume());}
 uint32_t queueGaps=0,readErrors=0;size_t loadedSounds=0;
 AudioBank(Storage&s):storage(s),sounds(s,2*1024*1024,psramAllocate,free){}
 size_t memory()const{return sounds.used();}
 // 取り寄せ（HTTP）の計画: まだ手元に無い効果音と、戦闘曲・ボス曲の大きさ（読み込み画面の棒の分母）
 uint32_t plannedBytes(int faction){
  uint32_t n=0;sounds.records(storage.records(),storage.count());
  for(size_t i=0;i<sizeof(chaos::kSoundNames)/sizeof(chaos::kSoundNames[0]);i++){if(faction<0&&int(i)!=chaos::soundId("base_engine"))continue;if(sounds.get(chaos::AssetKind::Sfx,i))continue;if(auto*r=sounds.record(chaos::AssetKind::Sfx,i))n+=r->bytes;}
  if(faction>=0){for(int k:{faction*5+1,faction*5+3})if(auto*r=storage.images.record(chaos::AssetKind::Bgm,k))n+=r->bytes;}
  return n;
 }
 void stop(){
  if(voice)voice->stop();running=false;pending=-1;M5.Speaker.stop();M5.Speaker.end(); // joins playback task before immutable PCM cache is freed
  if(voice)voice->release();
  {CardLease lease;stream=File();for(auto&t:tracks)freeTrack(t);}streamMem=nullptr;
if(httpMode()){
  // 効果音は毎回取り直さない（44 本・約 1.9MB の通信を戦闘のたびに繰り返さないため）。台帳が入れ替わったときだけ捨てる
  if(soundsGeneration!=storage.generation){sounds.clear();soundsGeneration=storage.generation;}
}else{
  sounds.clear();
}
  for(auto&b:busy)b.store(false);current=-1;loadedSounds=0;
 }
 void prepare(int faction,const int16_t* extra=nullptr,size_t count=0){
  stop();if(!buffers)buffers=(int16_t(*)[kBufSamples])heap_caps_calloc(3,sizeof(int16_t)*kBufSamples,MALLOC_CAP_SPIRAM|MALLOC_CAP_8BIT);sounds.records(storage.records(),storage.count());queueGaps=readErrors=0;
  if(storage.manifestReady){
if(httpMode()){
   sounds.lock(false);
}
   for(size_t i=0;i<sizeof(chaos::kSoundNames)/sizeof(chaos::kSoundNames[0]);i++){
    if(faction<0&&int(i)!=chaos::soundId("base_engine"))continue;
    auto*a=sounds.load(chaos::AssetKind::Sfx,i);chaos::WavInfo info;if(a&&chaos::parseWav((const uint8_t*)a->data,a->bytes,a->bytes,info))loadedSounds++;
   }
   if(faction>=0){verifyTrack(tracks[0],faction*5+1);verifyTrack(tracks[1],faction*5+3);}
if(httpMode()){
   for(size_t i=0;i<count;i++)if(extra[i]>=0)ensureTrack(extra[i]);
}else{
   size_t slot=2;
   for(size_t i=0;i<count&&slot<sizeof(tracks)/sizeof(tracks[0]);i++){
    bool duplicate=false;
    for(const auto& track:tracks)duplicate|=track.valid&&track.id==extra[i];
    if(extra[i]>=0&&!duplicate&&verifyTrack(tracks[slot],extra[i]))slot++;
   }
}
  }
  M5.Speaker.setBufferReleaseCallback(this,release);M5.Speaker.begin();M5.Speaker.setVolume(muted?0:128);M5.Speaker.setChannelVolume(0,bgmVolume(80));for(int i=1;i<4;i++)M5.Speaker.setChannelVolume(i,sfxVolume());
  sounds.lock(true);if(tracks[0].valid)openTrack(tracks[0].id);
 }
 void select(int id){
  if(id<0)return;
  for(const auto& track:tracks)if(track.valid&&track.id==id){
   if(running)pending=id;
   else if(!openTrack(id))readErrors++;
   return;
  }
if(httpMode()){
  // 準備に入っていない曲（予算超えで落ちた・取り損ねた）はここで 1 回だけ取りにいく。取れなければ今の曲を続ける
  if(ensureTrack(id))select(id);
}
 }
 void boss(){select(tracks[1].id);}
 void play(const char*name,bool important=false){
  int id=chaos::soundId(name);auto*a=id<0?nullptr:sounds.get(chaos::AssetKind::Sfx,id);chaos::WavInfo info;
  if(!a||!chaos::parseWav((const uint8_t*)a->data,a->bytes,a->bytes,info)){if(important)M5.Speaker.tone(330,35,1);return;}
  int channel=important?1:!M5.Speaker.isPlaying(2)?2:!M5.Speaker.isPlaying(3)?3:-1;if(channel<0)return;
  if(important){duckUntil=millis()+info.bytes/32;M5.Speaker.setChannelVolume(0,bgmVolume(38));}
  const int16_t*pcm=(const int16_t*)((const uint8_t*)a->data+info.offset);M5.Speaker.playRaw(pcm,info.bytes/2,info.sampleRate,false,1,channel,important);
 }
 void update(){
  if(voice)voice->pump();
  M5.Speaker.setChannelVolume(0,bgmVolume(millis()<duckUntil||(voice&&voice->busy())?38:80));if(!running)return;if(pending==current)pending=-1;
  if(pending>=0&&pending!=current){bool held=false;for(auto&b:busy)held|=b.load(std::memory_order_acquire);if(!M5.Speaker.isPlaying(0)&&!held){int id=pending;pending=-1;if(!openTrack(id)){running=false;readErrors++;}}else return;}
 for(int fill=0;fill<3;fill++){
  if(M5.Speaker.isPlaying(0)>=2)return;
  if(hasQueued&&!M5.Speaker.isPlaying(0)&&!starved){queueGaps++;starved=true;}
  int slot=-1;for(int j=0;j<3;j++){int i=(nextBuffer+j)%3;if(!busy[i].load(std::memory_order_acquire)){slot=i;break;}}if(slot<0)return;
  size_t bytes=0;
if(httpMode()){
  while(bytes<sizeof buffers[slot]){ // PSRAM の曲から複写（通信なし）。末尾まで来たら頭へ戻して続ける（ループ）
   if(!remaining){memPos=0;remaining=streamInfo.bytes;}
   size_t amount=sizeof buffers[slot]-bytes;if(amount>remaining)amount=remaining;memcpy((uint8_t*)buffers[slot]+bytes,streamMem+memPos,amount);memPos+=amount;bytes+=amount;remaining-=amount;
  }
}else{
  {CardLease lease;Timed sdTime(PsSd);while(bytes<sizeof buffers[slot]){
   if(!remaining){if(!stream.seek(streamInfo.offset)){running=false;readErrors++;return;}remaining=streamInfo.bytes;}
   size_t amount=sizeof buffers[slot]-bytes;if(amount>remaining)amount=remaining;size_t got=stream.read((uint8_t*)buffers[slot]+bytes,amount);if(got!=amount||!got){running=false;readErrors++;return;}bytes+=got;remaining-=got;
  }}
}
  busy[slot].store(true,std::memory_order_release);if(!M5.Speaker.playRaw(buffers[slot],bytes/2,16000,false,1,0,false))busy[slot].store(false);else{nextBuffer=(slot+1)%3;hasQueued=true;starved=false;}
 }
 }
};
}
