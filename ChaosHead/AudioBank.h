#pragma once
#include <atomic>
#include "Storage.h"
#include "Adpcm.h"
#ifdef CHAOS_DEMO
#include "../runtime/demo/DemoData.h"
#endif
namespace device {
class AudioBank {
 Storage&storage;chaos::AssetCache sounds;struct Track{File file;int id=-1;chaos::WavInfo info{};bool valid=false;} tracks[2];
 File stream;chaos::WavInfo streamInfo{};uint32_t remaining=0;int current=-1,pending=-1;uint8_t nextBuffer=0;bool running=false,hasQueued=false,starved=false;uint32_t duckUntil=0;
 static constexpr size_t kBufSamples=4096; // 256 ms/枚。キューは 2 枚までなので最大 512 ms 先まで積め、1 フレームが長くても途切れない（実測 12/06: 1024 サンプルでは戦闘 30 秒に 187 回）
 int16_t(*buffers)[kBufSamples]=nullptr; // PSRAM（内部 RAM を背景キャッシュへ回すため）。prepare で確保
 std::atomic<bool> busy[3]{};
 // デモ（CHAOS_DEMO）: 曲は SD のパスから流し読み（manifest の外・一括で読まない）、効果音は v2 を PSRAM へ、声は行ごとに読む
 uint32_t pendingSince_=0;char pendingPath_[96]{},currentPath_[96]{},bossPath_[96]{};bool begun_=false;adpcm::Info adpcm_{};bool streamAdpcm_=false;uint8_t*scratch_=nullptr;
 struct Clip{int16_t*pcm=nullptr;uint32_t samples=0;};Clip demoSfx_[sizeof(chaos::kSoundNames)/sizeof(chaos::kSoundNames[0])];bool demoSfxLoaded_=false;
 Clip voice_[2];uint8_t voiceSlot_=0;
 bool openPath(const char*path){
  CardLease lease;File f=SD.open(path,FILE_READ);if(!f)return false;uint8_t header[256];size_t got=f.read(header,sizeof header);adpcm::Info info;
  if(!adpcm::parse(header,got,f.size(),info)||!f.seek(info.offset)){f.close();return false;}
  if(info.format==0x11&&!scratch_)scratch_=(uint8_t*)heap_caps_malloc(2048,MALLOC_CAP_SPIRAM|MALLOC_CAP_8BIT);if(info.format==0x11&&!scratch_){f.close();return false;}
  for(auto&t:tracks){t.file.close();t=Track{};}stream=f;adpcm_=info;streamAdpcm_=info.format==0x11;streamInfo.offset=info.offset;streamInfo.bytes=info.bytes;streamInfo.sampleRate=16000;remaining=info.bytes;current=-2;running=true;hasQueued=starved=false;snprintf(currentPath_,sizeof currentPath_,"%s",path);return true;
 }
 static bool readClip(const char*path,Clip&out,size_t maxBytes){
  CardLease lease;File f=SD.open(path,FILE_READ);if(!f)return false;size_t n=f.size();if(n<44||n>maxBytes){f.close();return false;}
  auto*p=(uint8_t*)heap_caps_malloc(n,MALLOC_CAP_SPIRAM|MALLOC_CAP_8BIT);if(!p){f.close();return false;}bool ok=f.read(p,n)==n;f.close();adpcm::Info info;
  if(!ok||!adpcm::parse(p,n,n,info)){free(p);return false;}
  if(info.format==1){memmove(p,p+info.offset,info.bytes);out.pcm=(int16_t*)p;out.samples=info.bytes/2;return true;}
  size_t blocks=info.bytes/info.blockAlign,samples=blocks*info.samplesPerBlock();if(samples*2>maxBytes*4){free(p);return false;}auto*pcm=(int16_t*)heap_caps_malloc(samples*2,MALLOC_CAP_SPIRAM|MALLOC_CAP_8BIT);if(!pcm){free(p);return false;}
  size_t k=0;for(size_t b=0;b<blocks;b++)k+=adpcm::decodeBlock(p+info.offset+b*info.blockAlign,info.blockAlign,pcm+k);free(p);out.pcm=pcm;out.samples=k;return true;
 }
 void ensureBegun(){
  if(!buffers)buffers=(int16_t(*)[kBufSamples])heap_caps_calloc(3,sizeof(int16_t)*kBufSamples,MALLOC_CAP_SPIRAM|MALLOC_CAP_8BIT);if(begun_)return;
  M5.Speaker.setBufferReleaseCallback(this,release);M5.Speaker.begin();M5.Speaker.setVolume(muted?0:128);M5.Speaker.setChannelVolume(0,80);for(int i=1;i<4;i++)M5.Speaker.setChannelVolume(i,150);M5.Speaker.setChannelVolume(4,230);begun_=true;
 }
 static void release(void*arg,const void*data,uint8_t channel){if(channel!=0)return;auto*self=(AudioBank*)arg;for(int i=0;i<3;i++)if(data==self->buffers[i])self->busy[i].store(false,std::memory_order_release);}
 bool verifyTrack(Track&t,int id){
  const auto*r=storage.images.record(chaos::AssetKind::Bgm,id);if(!r)return false;CardLease lease;File f=SD.open(r->path,FILE_READ);if(!f||f.size()!=r->bytes)return false;
  uint8_t header[256];size_t got=f.read(header,sizeof header);if(!chaos::parseWav(header,got,f.size(),t.info)){f.close();return false;}
  if(!f.seek(0)){f.close();return false;}uint8_t chunk[2048];uint32_t crc=~0u;while(f.available()){size_t n=f.read(chunk,sizeof chunk);if(!n){f.close();return false;}for(size_t i=0;i<n;i++){crc^=chunk[i];for(int j=0;j<8;j++)crc=(crc>>1)^(0xedb88320u&uint32_t(-int32_t(crc&1)));}}
  t.id=id;t.valid=(~crc)==r->crc;if(t.valid){f.seek(t.info.offset);t.file=f;}else f.close();return t.valid;
 }
 bool openTrack(int id){
  Track*meta=nullptr;for(auto&t:tracks)if(t.id==id&&t.valid)meta=&t;if(!meta)return false;const auto*r=storage.images.record(chaos::AssetKind::Bgm,id);if(!r)return false;
  CardLease lease;stream=meta->file;if(!stream||stream.size()!=r->bytes||!stream.seek(meta->info.offset)){stream=File();return false;}streamInfo=meta->info;streamAdpcm_=false;remaining=streamInfo.bytes;current=id;running=true;hasQueued=starved=false;return true;
 }
public:
 bool muted=false; // 出力の音量だけ 0 にする。再生処理・SD 読み込み・バッファ供給は通常どおり（計測の条件を変えない）
 void setMuted(bool m){muted=m;M5.Speaker.setVolume(m?0:128);}
 uint32_t queueGaps=0,readErrors=0,gapsTotal=0;/* gapsTotal: 起動からの通算（デモの測定用） */size_t loadedSounds=0;
 AudioBank(Storage&s):storage(s),sounds(s,2*1024*1024,psramAllocate,free){}
 size_t memory()const{return sounds.used();}
 void stop(){
  running=false;pending=-1;M5.Speaker.stop();M5.Speaker.end(); // joins playback task before immutable PCM cache is freed
  {CardLease lease;stream=File();for(auto&t:tracks){t.file.close();t=Track{};}}sounds.clear();for(auto&b:busy)b.store(false);current=-1;loadedSounds=0;begun_=false;pendingPath_[0]=currentPath_[0]=0;
 }
 void prepare(uint8_t faction){
  stop();if(!buffers)buffers=(int16_t(*)[kBufSamples])heap_caps_calloc(3,sizeof(int16_t)*kBufSamples,MALLOC_CAP_SPIRAM|MALLOC_CAP_8BIT);sounds.records(storage.records(),storage.count());queueGaps=readErrors=0;
#ifdef CHAOS_DEMO
  // デモ: 効果音は v2（/ChaosHead/demo/sfx）を 1 度だけ読む（以後の作戦でも持つ）。曲は呼ぶ側が track() で指定する
  if(!demoSfxLoaded_){demoSfxLoaded_=true;size_t total=0;for(size_t i=0;i<sizeof(chaos::kSoundNames)/sizeof(chaos::kSoundNames[0]);i++){char path[96];snprintf(path,sizeof path,"%s%s.wav",chaos::demo::kSfxDir,chaos::kSoundNames[i]);if(total<kDemoSfxBudget&&readClip(path,demoSfx_[i],kDemoSfxBudget-total))total+=demoSfx_[i].samples*2;}demoSfxBytes=total;}
  for(auto&c:demoSfx_)if(c.pcm)loadedSounds++;
  if(false){
#else
  if(storage.manifestReady){
#endif
   for(size_t i=0;i<sizeof(chaos::kSoundNames)/sizeof(chaos::kSoundNames[0]);i++){
    auto*a=sounds.load(chaos::AssetKind::Sfx,i);chaos::WavInfo info;if(a&&chaos::parseWav((const uint8_t*)a->data,a->bytes,a->bytes,info))loadedSounds++;
   }
   verifyTrack(tracks[0],faction*5+1);verifyTrack(tracks[1],faction*5+3);
  }
  ensureBegun();
  sounds.lock(true);if(tracks[0].valid)openTrack(tracks[0].id);
 }
 void boss(){if(bossPath_[0]){track(bossPath_);return;}if(tracks[1].valid)pending=tracks[1].id;}
 static constexpr size_t kDemoSfxBudget=1900*1024;size_t demoSfxBytes=0;
 bool streaming()const{return running||pendingPath_[0];}
 // 曲をパスで流す（デモ）。同じ曲なら続ける。空なら曲を止める。切り替えは今の曲を切ってから（update が開く）
 void track(const char*path){ensureBegun();if(!path||!*path){running=false;pendingPath_[0]=0;M5.Speaker.stop(0);return;}if(running&&!strcmp(path,currentPath_))return;snprintf(pendingPath_,sizeof pendingPath_,"%s",path);pendingSince_=0;running=true;M5.Speaker.stop(0);}
 void bossTrack(const char*path){snprintf(bossPath_,sizeof bossPath_,"%s",path?path:"");}
 // 台詞の声: 行ごとに SD から読む（1 行分だけ・前の前の行の分を捨てる）。鳴っている声は切る
 bool voice(const char*path){ensureBegun();M5.Speaker.stop(4);if(!path)return false;{CardLease lease;if(!SD.exists(path)){voiceMissing++;return false;}}voiceSlot_^=1;auto&c=voice_[voiceSlot_];free(c.pcm);c=Clip{};uint32_t t=millis();bool ok=readClip(path,c,1024*1024);voiceLoadMs=millis()-t;if(!ok){voiceErrors++;return false;}voices++;return M5.Speaker.playRaw(c.pcm,c.samples,16000,false,1,4,true);}
 void silenceVoice(){M5.Speaker.stop(4);}
 bool voicePlaying(){return begun_&&M5.Speaker.isPlaying(4);}
 uint32_t voices=0,voiceErrors=0,voiceMissing=0,voiceLoadMs=0;
 void play(const char*name,bool important=false){
  int id=chaos::soundId(name);
#ifdef CHAOS_DEMO
  {if(id<0||!demoSfx_[id].pcm){if(important)M5.Speaker.tone(330,35,1);return;}const auto&c=demoSfx_[id];int channel=important?1:!M5.Speaker.isPlaying(2)?2:!M5.Speaker.isPlaying(3)?3:-1;if(channel<0)return;
   if(important){duckUntil=millis()+c.samples/16;M5.Speaker.setChannelVolume(0,38);}M5.Speaker.playRaw(c.pcm,c.samples,16000,false,1,channel,important);return;}
#endif
  auto*a=id<0?nullptr:sounds.get(chaos::AssetKind::Sfx,id);chaos::WavInfo info;
  if(!a||!chaos::parseWav((const uint8_t*)a->data,a->bytes,a->bytes,info)){if(important)M5.Speaker.tone(330,35,1);return;}
  int channel=important?1:!M5.Speaker.isPlaying(2)?2:!M5.Speaker.isPlaying(3)?3:-1;if(channel<0)return;
  if(important){duckUntil=millis()+info.bytes/32;M5.Speaker.setChannelVolume(0,38);}
  const int16_t*pcm=(const int16_t*)((const uint8_t*)a->data+info.offset);M5.Speaker.playRaw(pcm,info.bytes/2,info.sampleRate,false,1,channel,important);
 }
 void update(){
  M5.Speaker.setChannelVolume(0,millis()<duckUntil||(begun_&&M5.Speaker.isPlaying(4))?38:80);if(!running)return;if(pending==current)pending=-1;
  if(pendingPath_[0]){bool held=false;for(auto&b:busy)held|=b.load(std::memory_order_acquire);if(!pendingSince_)pendingSince_=millis();
   // 切った曲の板が返ってこないとき（stop で解放の知らせが来ない場合）は 400ms で板を空きに戻す
   if(held&&!M5.Speaker.isPlaying(0)&&millis()-pendingSince_>400){for(auto&b:busy)b.store(false);held=false;}
   if(M5.Speaker.isPlaying(0)||held)return;pendingSince_=0;char path[96];snprintf(path,sizeof path,"%s",pendingPath_);pendingPath_[0]=0;if(!openPath(path)){running=false;readErrors++;return;}}
  if(pending>=0&&pending!=current){bool held=false;for(auto&b:busy)held|=b.load(std::memory_order_acquire);if(!M5.Speaker.isPlaying(0)&&!held){int id=pending;pending=-1;if(!openTrack(id)){running=false;readErrors++;}}else return;}
 for(int fill=0;fill<3;fill++){
  if(M5.Speaker.isPlaying(0)>=2)return;
  if(hasQueued&&!M5.Speaker.isPlaying(0)&&!starved){queueGaps++;gapsTotal++;starved=true;}
  int slot=-1;for(int j=0;j<3;j++){int i=(nextBuffer+j)%3;if(!busy[i].load(std::memory_order_acquire)){slot=i;break;}}if(slot<0)return;
  size_t bytes=0;{CardLease lease;Timed sdTime(PsSd);
  if(streamAdpcm_){const size_t spb=adpcm_.samplesPerBlock();size_t samples=0;while(samples+spb<=kBufSamples){  // ADPCM: ブロックごとに読んで戻す
    if(!remaining){if(!stream.seek(streamInfo.offset)){running=false;readErrors++;return;}remaining=streamInfo.bytes;}
    if(stream.read(scratch_,adpcm_.blockAlign)!=adpcm_.blockAlign){running=false;readErrors++;return;}remaining-=adpcm_.blockAlign;samples+=adpcm::decodeBlock(scratch_,adpcm_.blockAlign,buffers[slot]+samples);}
   bytes=samples*2;}
  else while(bytes<sizeof buffers[slot]){
   if(!remaining){if(!stream.seek(streamInfo.offset)){running=false;readErrors++;return;}remaining=streamInfo.bytes;}
   size_t amount=sizeof buffers[slot]-bytes;if(amount>remaining)amount=remaining;size_t got=stream.read((uint8_t*)buffers[slot]+bytes,amount);if(got!=amount||!got){running=false;readErrors++;return;}bytes+=got;remaining-=got;
  }}
  busy[slot].store(true,std::memory_order_release);if(!M5.Speaker.playRaw(buffers[slot],bytes/2,16000,false,1,0,false))busy[slot].store(false);else{nextBuffer=(slot+1)%3;hasQueued=true;starved=false;}
 }
 }
};
}
