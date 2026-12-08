#pragma once
// 声の取り寄せ（SD）: CoreS3。BGM と同じく SD から少しずつ読む（CardLease の間だけ）。
#include "Storage.h"
#include "../runtime/Voice.h"
namespace device {
class VoiceSdSource:public chaos::voice::Source{
 File f_;const char*why_="";
public:
 const char*why()const override{return why_;}
 bool open(const char*path,uint32_t bytes)override{CardLease lease;f_=SD.open(path,FILE_READ);if(!f_||f_.size()!=bytes){why_=f_?"sd_size":"sd_open";f_.close();f_=File();return false;}why_="ok";return true;}
 int read(uint8_t*dst,size_t n)override{if(!f_)return -1;CardLease lease;size_t got=f_.read(dst,n);if(!got)why_="sd_read";return got?int(got):-1;} // SD は待たない: 読めなければ失敗
 void close()override{if(f_){CardLease lease;f_.close();}f_=File();}
 chaos::voice::Fetch whole(const char*path,uint8_t*&buf,size_t&n)override{
  using F=chaos::voice::Fetch;buf=nullptr;n=0;
  CardLease lease;File f=SD.open(path,FILE_READ);if(!f)return F::Size;size_t size=f.size();if(!size||size>chaos::voice::kWholeMax){f.close();return F::TooBig;}
  buf=(uint8_t*)psramAllocate(size);if(!buf){f.close();return F::Memory;}
  bool ok=f.read(buf,size)==size;f.close();if(!ok){free(buf);buf=nullptr;return F::Read;}n=size;return F::Ok;
 }
};
}
