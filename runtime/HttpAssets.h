#pragma once
// LAN の HTTP から素材を取り寄せる口（SD の無い機種用。StopWatch）。Arduino に依存しない（ホストで試験できる）。
// 通信そのもの（Wi-Fi・HTTPClient）は HttpTransport の実装（ChaosHead/Net.h）が受け持つ。ここは「失敗してもゲームを止めない」ための決まり:
//   - サイズは台帳（manifest）と必ず一致させる（Content-Length が違えば失敗）。CRC32 は AssetCache が確かめる。
//   - 失敗（つながらない・時間切れ）が続いたら一定時間は試さず即 false（読み込み画面で 1 件ごとに待たされないため）。
//   - 見つからない（404）・サイズ違いは「その素材だけ」の失敗。つなぎ直さない。
//   - false を返せば呼び側（AssetCache など）が基本の絵へ落ちる。
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include "AssetFormat.h"
#include "AssetCache.h"
namespace chaos {
enum class FetchStatus:uint8_t{Ok,Offline,Timeout,NotFound,BadSize,Error};
struct HttpTransport{
 virtual FetchStatus size(const char*path,size_t&total)=0;               // HEAD: 本文の長さ
 virtual FetchStatus get(const char*path,void*out,size_t expected)=0;    // GET: 本文がちょうど expected バイトのときだけ Ok
 virtual ~HttpTransport()=default;
};
// "http(s)://host:port/prefix" を分ける。prefix は末尾の / を除く。tls は https のとき true（ポート省略は 443）。
inline bool parseBaseUrl(const char*url,char*host,size_t hostCap,uint16_t&port,char*prefix,size_t prefixCap,bool*tls=nullptr){
 if(!url)return false;bool secure=strncmp(url,"https://",8)==0;if(!secure&&strncmp(url,"http://",7)!=0)return false;if(tls)*tls=secure;const char*p=url+(secure?8:7);const char*end=p;while(*end&&*end!='/'&&*end!=':')end++;
 size_t hl=size_t(end-p);if(!hl||hl>=hostCap)return false;memcpy(host,p,hl);host[hl]=0;port=secure?443:80;
 if(*end==':'){end++;uint32_t v=0;const char*d=end;while(*end>='0'&&*end<='9'){v=v*10+uint32_t(*end-'0');if(v>65535)return false;end++;}if(end==d||!v)return false;port=uint16_t(v);}
 if(*end&&*end!='/')return false;size_t pl=strlen(end);while(pl&&end[pl-1]=='/')pl--;if(pl>=prefixCap)return false;
 for(size_t i=0;i<pl;i++)if(end[i]==' '||end[i]=='?'||end[i]=='#'||end[i]=='\\')return false;memcpy(prefix,end,pl);prefix[pl]=0;return true;
}
class HttpAssetSource:public AssetSource{
 HttpTransport&net_;char prefix_[64]{};uint32_t(*clock_)()=nullptr;uint32_t downUntil_=0;bool down_=false;
 static bool before(uint32_t now,uint32_t until){return int32_t(now-until)<0;}
 bool pathOk(const char*p)const{return p&&strncmp(p,"/ChaosHead/",11)==0&&!strstr(p,"..")&&!strchr(p,'\\')&&!strchr(p,'?')&&!strchr(p,'#')&&!strchr(p,' ')&&strlen(p)<100;}
 bool full(const char*path,char*out,size_t cap)const{if(!pathOk(path)||strlen(prefix_)+strlen(path)>=cap)return false;strcpy(out,prefix_);strcat(out,path);return true;}
 bool isDown(){if(!down_)return false;if(clock_&&!before(clock_(),downUntil_)){down_=false;return false;}return true;}
 void fail(FetchStatus s){failures++;last=s;if(s==FetchStatus::Offline||s==FetchStatus::Timeout||s==FetchStatus::Error){consecutive++;if(consecutive>=2&&clock_){down_=true;downUntil_=clock_()+offlineMs;}}}
public:
 uint32_t reads=0,bytes=0,failures=0,skipped=0,retries=0,consecutive=0,offlineMs=4000;FetchStatus last=FetchStatus::Ok;
 HttpAssetSource(HttpTransport&n,const char*prefix="",uint32_t(*clock)()=nullptr):net_(n),clock_(clock){setPrefix(prefix);}
 void setPrefix(const char*p){size_t n=p?strlen(p):0;if(n>=sizeof prefix_)n=0;if(n)memcpy(prefix_,p,n);prefix_[n]=0;}
 void resetOffline(){down_=false;consecutive=0;}
 bool offline(){return isDown();}
 // path は "/ChaosHead/..."。ちょうど n バイトのときだけ true
 bool readFile(const char*path,void*out,size_t n){
  char url[200];if(!out||!n||!full(path,url,sizeof url)){failures++;last=FetchStatus::Error;return false;}
  if(isDown()){skipped++;last=FetchStatus::Offline;return false;}
  FetchStatus s=FetchStatus::Error;for(int attempt=0;attempt<2;attempt++){s=net_.get(url,out,n);if(s==FetchStatus::Ok)break;if(s==FetchStatus::NotFound||s==FetchStatus::BadSize)break;retries++;}
  if(s!=FetchStatus::Ok){fail(s);return false;}consecutive=0;reads++;bytes+=uint32_t(n);last=FetchStatus::Ok;return true;
 }
 FetchStatus fileSize(const char*path,size_t&total){
  char url[200];if(!full(path,url,sizeof url))return FetchStatus::Error;if(isDown()){skipped++;return FetchStatus::Offline;}
  FetchStatus s=FetchStatus::Error;for(int attempt=0;attempt<2;attempt++){s=net_.size(url,total);if(s==FetchStatus::Ok||s==FetchStatus::NotFound)break;retries++;}
  if(s==FetchStatus::Ok){consecutive=0;last=s;}else if(s!=FetchStatus::NotFound)fail(s);return s;
 }
 bool read(const AssetRecord&r,void*out,size_t n)override{if(n!=r.bytes||!validRecord(r))return false;return readFile(r.path,out,n);}
};
// manifest.bin を取って検証する。成功なら alloc で確保した台帳を返す（呼び側が release で解放）。失敗なら nullptr と why（短い文）
inline AssetRecord*fetchManifest(HttpAssetSource&src,void*(*alloc)(size_t),void(*release)(void*),uint32_t catalogCrc,ManifestHeader&h,const char*&why){
 why="NO SERVER / BASIC ART";size_t total=0;auto s=src.fileSize("/ChaosHead/manifest.bin",total);
 if(s!=FetchStatus::Ok){if(s==FetchStatus::NotFound)why="NO MANIFEST ON SERVER";return nullptr;}
 if(total<sizeof(ManifestHeader)||total>sizeof(ManifestHeader)+2048*sizeof(AssetRecord)){why="INVALID MANIFEST";return nullptr;}
 uint8_t*buf=(uint8_t*)alloc(total);if(!buf){why="MANIFEST MEMORY FAIL";return nullptr;}
 if(!src.readFile("/ChaosHead/manifest.bin",buf,total)){release(buf);why="MANIFEST FETCH FAIL";return nullptr;}
 memcpy(&h,buf,sizeof h);
 if(memcmp(h.magic,"CHMF",4)||h.version!=1||!h.count||h.count>2048||h.recordBytes!=uint32_t(h.count)*sizeof(AssetRecord)||total!=sizeof h+h.recordBytes){release(buf);why="INVALID MANIFEST";return nullptr;}
 // 台帳だけを先頭へ詰める（確保した塊をそのまま台帳として使う）
 memmove(buf,buf+sizeof h,h.recordBytes);auto*records=(AssetRecord*)buf;
 if(!validManifest(h,records,h.recordBytes,catalogCrc)){release(buf);why="MANIFEST / VERSION FAIL";return nullptr;}
 why="HTTP ASSETS READY";return records;
}
}
