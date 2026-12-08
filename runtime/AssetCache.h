#pragma once
#include <stdlib.h>
#include "AssetFormat.h"
namespace chaos {
enum class AssetError:uint8_t{None,NoManifest,Missing,Size,Checksum,Budget,Allocation,Full,Locked,Format};
struct AssetSource {virtual bool read(const AssetRecord&,void*,size_t)=0;virtual ~AssetSource()=default;};
struct CachedAsset{uint16_t kind=0,id=0;uint32_t bytes=0;void*data=nullptr;};
class AssetCache {
 static constexpr size_t capacity=128;CachedAsset items[capacity]{};size_t count_=0,used_=0,budget_;const AssetRecord*records_=nullptr;size_t recordCount_=0;
 void*(*allocate_)(size_t);void(*release_)(void*);AssetSource&source_;bool locked_=false;
public:
 AssetError error=AssetError::None;uint32_t readCount=0,rejectedBattleReads=0,failures=0;
 AssetCache(AssetSource&s,size_t budget,void*(*a)(size_t)=malloc,void(*f)(void*)=free):budget_(budget),allocate_(a),release_(f),source_(s){}
 ~AssetCache(){clear();}AssetCache(const AssetCache&)=delete;AssetCache&operator=(const AssetCache&)=delete;
 void records(const AssetRecord*p,size_t n){records_=p;recordCount_=n;}
 void clear(){locked_=false;for(size_t i=0;i<count_;i++)release_(items[i].data);count_=used_=0;error=AssetError::None;}
 // 指定の種類・番号の範囲だけ残して、ほかを解放する（残した物の中身の場所は動かない）。clear と同じく鍵も外す。
 // CoreS3 の着地の読み込みが使う: 画面に出ている自軍の要塞の絵を、戦闘の読み込みの間も描けるように残す（戦闘でもそのまま使う絵）。
 void retain(AssetKind kind,uint16_t first,uint16_t last){locked_=false;size_t kept=0;for(size_t i=0;i<count_;i++){const CachedAsset item=items[i];if(item.kind==(uint16_t)kind&&item.id>=first&&item.id<=last)items[kept++]=item;else{release_(item.data);used_-=item.bytes;}}count_=kept;error=AssetError::None;}
 void lock(bool value){locked_=value;}size_t used()const{return used_;}size_t budget()const{return budget_;}size_t count()const{return count_;}
 const AssetRecord*record(AssetKind kind,uint16_t id)const{for(size_t i=0;i<recordCount_;i++)if(records_[i].kind==(uint16_t)kind&&records_[i].id==id)return records_+i;return nullptr;}
 const CachedAsset*get(AssetKind kind,uint16_t id)const{for(size_t i=0;i<count_;i++)if(items[i].kind==(uint16_t)kind&&items[i].id==id)return items+i;return nullptr;}
 const CachedAsset*load(AssetKind kind,uint16_t id){
  if(auto*p=get(kind,id))return p;
  if(locked_){error=AssetError::Locked;rejectedBattleReads++;failures++;return nullptr;}
  const auto*r=record(kind,id);if(!r){error=AssetError::Missing;failures++;return nullptr;}
  if(!validRecord(*r)){error=AssetError::Format;failures++;return nullptr;}
  if(count_>=capacity){error=AssetError::Full;failures++;return nullptr;}
  if(r->bytes>budget_-used_){error=AssetError::Budget;failures++;return nullptr;}
  void*data=allocate_(r->bytes);if(!data){error=AssetError::Allocation;failures++;return nullptr;}
  readCount++;if(!source_.read(*r,data,r->bytes)){release_(data);error=AssetError::Size;failures++;return nullptr;}
  if(crc32(data,r->bytes)!=r->crc){release_(data);error=AssetError::Checksum;failures++;return nullptr;}
  if(kind==AssetKind::Rig&&!validRig(data,r->bytes)){release_(data);error=AssetError::Format;failures++;return nullptr;}
  auto&item=items[count_++];item={uint16_t(kind),id,r->bytes,data};used_+=r->bytes;error=AssetError::None;return &item;
 }
};
}
