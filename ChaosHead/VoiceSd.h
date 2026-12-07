#pragma once
// 声の取り寄せ（SD）: CoreS3。BGM と同じく SD から少しずつ読む（CardLease の間だけ）。
#include "Storage.h"
#include "../runtime/Voice.h"
namespace device {
class VoiceSdSource:public chaos::voice::Source{
 File f_;
public:
 bool open(const char*path,uint32_t bytes)override{CardLease lease;f_=SD.open(path,FILE_READ);if(!f_||f_.size()!=bytes){f_.close();f_=File();return false;}return true;}
 int read(uint8_t*dst,size_t n)override{if(!f_)return -1;CardLease lease;size_t got=f_.read(dst,n);return got?int(got):-1;} // SD は待たない: 読めなければ失敗
 void close()override{if(f_){CardLease lease;f_.close();}f_=File();}
 bool whole(const char*path,uint8_t*&buf,size_t&n)override{
  CardLease lease;File f=SD.open(path,FILE_READ);if(!f)return false;size_t size=f.size();if(!size||size>256*1024){f.close();return false;}
  buf=(uint8_t*)psramAllocate(size);if(!buf){f.close();return false;}
  bool ok=f.read(buf,size)==size;f.close();if(!ok){free(buf);buf=nullptr;return false;}n=size;return true;
 }
};
}
