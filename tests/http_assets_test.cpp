// HttpAssetSource（runtime/HttpAssets.h）の試験。目的: StopWatch が LAN の HTTP から素材を取るとき、
// 失敗（サーバー停止・404・サイズ違い・壊れた中身）がゲームを止めず、AssetCache が「読めなかった」を返す（＝基本の絵へ落ちる）こと。
// 根拠: 実機は通信が不安定で、1 件ごとに時間切れを待つと読み込み画面が数十秒止まる（だから連続失敗で一時停止する）。
// ビルド: g++ -std=c++17 -O1 -fsanitize=address,undefined tests/http_assets_test.cpp -o /tmp/http-assets-test && /tmp/http-assets-test
#include <cassert>
#include <cstdio>
#include <map>
#include <string>
#include <vector>
#include "../runtime/HttpAssets.h"
#include "../runtime/generated/Catalog.h"
using namespace chaos;
struct FakeNet:HttpTransport{
 std::map<std::string,std::vector<uint8_t>> files;FetchStatus mode=FetchStatus::Ok;int gets=0,heads=0;std::string lastPath;
 FetchStatus size(const char*p,size_t&t)override{heads++;lastPath=p;if(mode!=FetchStatus::Ok)return mode;auto i=files.find(p);if(i==files.end())return FetchStatus::NotFound;t=i->second.size();return FetchStatus::Ok;}
 FetchStatus get(const char*p,void*out,size_t n)override{gets++;lastPath=p;if(mode!=FetchStatus::Ok)return mode;auto i=files.find(p);if(i==files.end())return FetchStatus::NotFound;if(i->second.size()!=n)return FetchStatus::BadSize;memcpy(out,i->second.data(),n);return FetchStatus::Ok;}
};
static uint32_t nowMs=0;static uint32_t clk(){return nowMs;}
static AssetRecord record(uint16_t kind,uint16_t id,const std::vector<uint8_t>&b,const char*path){AssetRecord r{};r.kind=kind;r.id=id;r.bytes=uint32_t(b.size());r.crc=crc32(b.data(),b.size());strcpy(r.path,path);return r;}
int main(){
 // URL の分解
 {char h[64],p[64];uint16_t port;
  assert(parseBaseUrl("http://192.168.1.5:8791/",h,sizeof h,port,p,sizeof p)&&!strcmp(h,"192.168.1.5")&&port==8791&&!strcmp(p,""));
  assert(parseBaseUrl("http://pc.local/assets/v1/",h,sizeof h,port,p,sizeof p)&&!strcmp(h,"pc.local")&&port==80&&!strcmp(p,"/assets/v1"));
  {bool tls=false;assert(parseBaseUrl("https://pc.lan/api/v1/x/data/",h,sizeof h,port,p,sizeof p,&tls)&&tls&&port==443&&!strcmp(h,"pc.lan")&&!strcmp(p,"/api/v1/x/data"));assert(parseBaseUrl("http://pc",h,sizeof h,port,p,sizeof p,&tls)&&!tls);}assert(!parseBaseUrl("ftp://pc/",h,sizeof h,port,p,sizeof p));assert(!parseBaseUrl("http://:80/",h,sizeof h,port,p,sizeof p));
  assert(!parseBaseUrl("http://pc:99999/",h,sizeof h,port,p,sizeof p));assert(!parseBaseUrl("http://pc:/",h,sizeof h,port,p,sizeof p));assert(!parseBaseUrl(nullptr,h,sizeof h,port,p,sizeof p));}
 std::vector<uint8_t> body={1,2,3,4,5,6,7,8};
 // 成功: prefix が付く・exact size
 {FakeNet net;net.files["/pre/ChaosHead/a.rgb"]=body;HttpAssetSource src(net,"/pre",clk);uint8_t out[8]{};
  assert(src.readFile("/ChaosHead/a.rgb",out,8)&&!memcmp(out,body.data(),8)&&net.lastPath=="/pre/ChaosHead/a.rgb"&&src.reads==1&&src.bytes==8);}
 // 危険な path・長さ 0 は通信せず失敗
 {FakeNet net;HttpAssetSource src(net,"",clk);uint8_t out[8];
  assert(!src.readFile("/etc/passwd",out,8)&&!src.readFile("/ChaosHead/../x",out,8)&&!src.readFile("/ChaosHead/a?b",out,8)&&!src.readFile("/ChaosHead/a.rgb",out,0)&&!src.readFile(nullptr,out,8)&&net.gets==0);}
 // 404・サイズ違いは「その素材だけ」の失敗: 再試行せず、つぎは読める（停止しない）
 {FakeNet net;net.files["/ChaosHead/a.rgb"]=body;net.files["/ChaosHead/short.rgb"]={1,2};HttpAssetSource src(net,"",clk);uint8_t out[8];
  assert(!src.readFile("/ChaosHead/none.rgb",out,8)&&src.last==FetchStatus::NotFound&&net.gets==1);
  assert(!src.readFile("/ChaosHead/short.rgb",out,8)&&src.last==FetchStatus::BadSize&&net.gets==2);
  assert(!src.readFile("/ChaosHead/none.rgb",out,8));assert(!src.offline());assert(src.readFile("/ChaosHead/a.rgb",out,8));}
 // サーバー停止: 1 回再試行 → 2 件続けて失敗すると以後は通信せず即 false → 時間が過ぎれば再開
 {FakeNet net;net.files["/ChaosHead/a.rgb"]=body;net.mode=FetchStatus::Timeout;HttpAssetSource src(net,"",clk);uint8_t out[8];nowMs=1000;
  assert(!src.readFile("/ChaosHead/a.rgb",out,8));assert(net.gets==2&&src.retries==2&&!src.offline()); // 1 件目: 2 回試して失敗（まだ休止しない）
  assert(!src.readFile("/ChaosHead/a.rgb",out,8)&&src.offline());int g=net.gets;
  for(int i=0;i<50;i++)assert(!src.readFile("/ChaosHead/a.rgb",out,8));assert(net.gets==g&&src.skipped==50); // 休止中は通信ゼロ
  net.mode=FetchStatus::Ok;nowMs+=3000;assert(!src.readFile("/ChaosHead/a.rgb",out,8));assert(net.gets==g); // まだ休止（4 秒未満）
  nowMs+=1500;assert(src.readFile("/ChaosHead/a.rgb",out,8)&&!src.offline()&&src.consecutive==0);}
 // 一過性の 1 回失敗は再試行で救う
 {struct Flaky:HttpTransport{int n=0;FetchStatus size(const char*,size_t&)override{return FetchStatus::Error;}FetchStatus get(const char*,void*o,size_t k)override{if(n++==0)return FetchStatus::Timeout;memset(o,7,k);return FetchStatus::Ok;}} net;
  HttpAssetSource src(net,"",clk);uint8_t out[4];assert(src.readFile("/ChaosHead/a.rgb",out,4)&&out[0]==7&&src.retries==1);}
 // AssetCache との結合: 取得失敗は nullptr（基本の絵）・CRC が合わなければ nullptr・成功すれば載る・再度は通信しない
 {FakeNet net;net.files["/ChaosHead/body/1.rgb"]=body;HttpAssetSource src(net,"",clk);
  AssetRecord r=record(uint16_t(AssetKind::Body),1,body,"/ChaosHead/body/1.rgb");AssetCache cache(src,64);cache.records(&r,1);
  const auto*a=cache.load(AssetKind::Body,1);assert(a&&a->bytes==8&&!memcmp(a->data,body.data(),8));int g=net.gets;assert(cache.load(AssetKind::Body,1)&&net.gets==g);
  AssetCache c2(src,64);c2.records(&r,1);net.files["/ChaosHead/body/1.rgb"][0]^=0xff;assert(!c2.load(AssetKind::Body,1)&&c2.error==AssetError::Checksum&&c2.used()==0);
  net.files["/ChaosHead/body/1.rgb"][0]^=0xff;net.mode=FetchStatus::Offline;AssetCache c3(src,64);c3.records(&r,1);assert(!c3.load(AssetKind::Body,1)&&c3.error==AssetError::Size&&c3.used()==0&&c3.failures==1);
  AssetRecord big=r;big.bytes=3*1024*1024;assert(!src.read(big,nullptr,big.bytes)); // 上限（2MB）超えの記録は通信しない
  assert(!src.read(r,nullptr,7)); // 記録とサイズが違う要求は拒否
 }
 // manifest: 正常・版違い・壊れ・欠落・停止
 {auto rec=record(uint16_t(AssetKind::Body),1,body,"/ChaosHead/body/1.rgb");ManifestHeader h{};memcpy(h.magic,"CHMF",4);h.version=1;h.count=1;h.recordBytes=sizeof rec;h.catalogCrc=kCatalogCrc;h.crc=crc32(&rec,sizeof rec);
  std::vector<uint8_t> m(sizeof h+sizeof rec);memcpy(m.data(),&h,sizeof h);memcpy(m.data()+sizeof h,&rec,sizeof rec);
  FakeNet net;net.files["/ChaosHead/manifest.bin"]=m;HttpAssetSource src(net,"",clk);ManifestHeader got{};const char*why="";
  auto*r=fetchManifest(src,malloc,free,kCatalogCrc,got,why);assert(r&&got.count==1&&r[0].id==1&&!strcmp(r[0].path,"/ChaosHead/body/1.rgb")&&!strcmp(why,"HTTP ASSETS READY"));free(r);
  assert(!fetchManifest(src,malloc,free,kCatalogCrc^1,got,why)&&!strcmp(why,"MANIFEST / VERSION FAIL"));
  auto bad=m;bad[sizeof h+3]^=1;net.files["/ChaosHead/manifest.bin"]=bad;assert(!fetchManifest(src,malloc,free,kCatalogCrc,got,why)&&!strcmp(why,"MANIFEST / VERSION FAIL"));
  net.files["/ChaosHead/manifest.bin"]={1,2,3};assert(!fetchManifest(src,malloc,free,kCatalogCrc,got,why)&&!strcmp(why,"INVALID MANIFEST"));
  net.files.erase("/ChaosHead/manifest.bin");assert(!fetchManifest(src,malloc,free,kCatalogCrc,got,why)&&!strcmp(why,"NO MANIFEST ON SERVER"));
  net.files["/ChaosHead/manifest.bin"]=m;auto neverAlloc=[](size_t)->void*{return nullptr;};assert(!fetchManifest(src,neverAlloc,free,kCatalogCrc,got,why)&&!strcmp(why,"MANIFEST MEMORY FAIL"));
  FakeNet dead;dead.mode=FetchStatus::Offline;HttpAssetSource s2(dead,"",clk);assert(!fetchManifest(s2,malloc,free,kCatalogCrc,got,why)&&!strcmp(why,"NO SERVER / BASIC ART"));}
 puts("http assets: OK");return 0;
}
