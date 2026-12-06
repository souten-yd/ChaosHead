#pragma once
#include <string.h>
#include "Types.h"
namespace chaos {
enum class AssetKind:uint16_t { Body=1,Rig=2,Weapon=3,Fortress=4,Hull=5,Background=6,Stage=7,Bgm=8,Sfx=9,Cue=10,Derived=11 };
#pragma pack(push,1)
struct ManifestHeader{char magic[4];uint16_t version,count;uint32_t recordBytes,crc,catalogCrc;};
struct AssetRecord{uint16_t kind,id;uint32_t bytes,crc;char path[96];uint8_t sha256[32];};
struct RigHeader{char magic[4];uint16_t version,poseCount,partCount,flags;uint32_t bytes;};
struct RigPart{int16_t x,y;uint16_t w,h,frames,reserved;uint32_t offset;uint8_t map[35],padding;};
struct RigPort{int16_t x,y,angle;};
#pragma pack(pop)
static_assert(sizeof(AssetRecord)==140,"manifest schema");
static_assert(sizeof(RigHeader)==16&&sizeof(RigPart)==52,"rig schema");
inline bool safePath(const char*path){if(!memchr(path,0,96)||strncmp(path,"/ChaosHead/",11)!=0||strstr(path,"..")||strchr(path,'\\'))return false;return true;}
inline bool validRecord(const AssetRecord&r){return r.kind>=1&&r.kind<=10&&r.bytes>0&&r.bytes<=2*1024*1024&&safePath(r.path);}
inline bool validManifest(const ManifestHeader&h,const AssetRecord*records,size_t available,uint32_t catalogCrc){
 if(memcmp(h.magic,"CHMF",4)||h.version!=1||h.count==0||h.count>2048||h.recordBytes!=uint32_t(h.count)*sizeof(AssetRecord)||available!=h.recordBytes||h.catalogCrc!=catalogCrc||h.crc!=crc32(records,available))return false;
 for(size_t i=0;i<h.count;i++){if(!validRecord(records[i]))return false;for(size_t j=0;j<i;j++)if(records[i].kind==records[j].kind&&records[i].id==records[j].id)return false;}return true;
}
inline bool validRig(const void*data,size_t bytes){
 if(bytes<sizeof(RigHeader))return false;const auto*h=(const RigHeader*)data;
 if(memcmp(h->magic,"CHR1",4)||h->version!=1||h->poseCount!=35||!h->partCount||h->partCount>12||h->bytes!=bytes)return false;
 size_t header=sizeof(RigHeader)+h->partCount*sizeof(RigPart)+35*sizeof(RigPort);if(header>bytes)return false;
 const auto*parts=(const RigPart*)(h+1);
 for(size_t i=0;i<h->partCount;i++){
  const auto&p=parts[i];if(!p.w||!p.h||p.w>96||p.h>96||!p.frames||p.frames>35||p.x<-48||p.x>96||p.y<-48||p.y>96)return false;
  size_t end=i+1<h->partCount?parts[i+1].offset:bytes;
  if(p.offset<header||p.offset%2||p.offset>bytes||end>bytes||end<=p.offset)return false;
  for(uint8_t f:p.map)if(f>=p.frames)return false;
  if(h->flags==0){if(size_t(p.w)*p.h*p.frames*2!=end-p.offset)return false;}
  else if(h->flags==1){
   const auto*block=(const uint8_t*)data+p.offset;size_t n=end-p.offset,table=(p.frames+1)*4;
   if(table>n)return false;
   auto decode32=[](const uint8_t*q){return uint32_t(q[0])|(uint32_t(q[1])<<8)|(uint32_t(q[2])<<16)|(uint32_t(q[3])<<24);};
   if(decode32(block)!=table||decode32(block+p.frames*4)!=n)return false;
   for(size_t f=0;f<p.frames;f++){
    size_t start=decode32(block+f*4),finish=decode32(block+(f+1)*4);if(start<table||finish>n||finish<=start||(finish-start)%4)return false;
    size_t pixels=0;for(size_t q=start;q<finish;q+=4){uint16_t run=uint16_t(block[q])|(uint16_t(block[q+1])<<8);if(!run||run>size_t(p.w)*p.h-pixels)return false;pixels+=run;}if(pixels!=size_t(p.w)*p.h)return false;
   }
  }else return false;
 }

 const auto*ports=(const RigPort*)(parts+h->partCount);for(size_t i=0;i<35;i++)if(ports[i].x<-96||ports[i].x>144||ports[i].y<-96||ports[i].y>144||ports[i].angle<-360||ports[i].angle>360)return false;return true;
}
inline const uint16_t*rigPartPixels(const void*data,size_t partIndex,uint8_t pose,uint16_t*scratch,size_t capacity){
 const auto*h=(const RigHeader*)data;if(partIndex>=h->partCount||pose>=35)return nullptr;const auto&p=((const RigPart*)(h+1))[partIndex];size_t pixels=size_t(p.w)*p.h;if(pixels>capacity)return nullptr;uint8_t frame=p.map[pose];
 if(h->flags==0)return (const uint16_t*)((const uint8_t*)data+p.offset)+pixels*frame;
 const auto*block=(const uint8_t*)data+p.offset;auto decode32=[](const uint8_t*q){return uint32_t(q[0])|(uint32_t(q[1])<<8)|(uint32_t(q[2])<<16)|(uint32_t(q[3])<<24);};size_t begin=decode32(block+frame*4),end=decode32(block+(frame+1)*4),out=0;
 for(size_t i=begin;i<end;i+=4){uint16_t n=uint16_t(block[i])|(uint16_t(block[i+1])<<8),v=uint16_t(block[i+2])|(uint16_t(block[i+3])<<8);if(n>pixels-out)return nullptr;for(size_t k=0;k<n;k++)scratch[out++]=v;}return out==pixels?scratch:nullptr;
}

struct WavInfo{uint32_t offset=0,bytes=0,sampleRate=0;uint16_t channels=0,bits=0;};
inline uint16_t read16(const uint8_t*p){return uint16_t(p[0])|uint16_t(p[1])<<8;}
inline uint32_t read32(const uint8_t*p){return uint32_t(p[0])|uint32_t(p[1])<<8|uint32_t(p[2])<<16|uint32_t(p[3])<<24;}
inline bool parseWav(const uint8_t*data,size_t headerBytes,size_t fileBytes,WavInfo&out){
 if(headerBytes>fileBytes||headerBytes<12||fileBytes<12||memcmp(data,"RIFF",4)||memcmp(data+8,"WAVE",4)||uint64_t(read32(data+4))+8>fileBytes)return false;
 bool fmt=false;size_t pos=12;while(pos+8<=headerBytes){uint32_t n=read32(data+pos+4);if(n>fileBytes-pos-8)return false;
 if(!memcmp(data+pos,"fmt ",4)){if(n<16||pos+24>headerBytes||read16(data+pos+8)!=1)return false;out.channels=read16(data+pos+10);out.sampleRate=read32(data+pos+12);out.bits=read16(data+pos+22);fmt=out.channels==1&&out.sampleRate==16000&&out.bits==16;if(!fmt)return false;}
 if(!memcmp(data+pos,"data",4)){if(!fmt||!n||n%2)return false;out.offset=pos+8;out.bytes=n;return true;}
 if(uint64_t(pos)+8+n+(n&1)>headerBytes)return false;pos+=8+n+(n&1);
 }return false;
}
}
