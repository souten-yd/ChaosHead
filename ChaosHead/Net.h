#pragma once
// SD の無い機種（StopWatch）が素材を HTTP(S) で取り寄せるための Wi-Fi と通信（HttpTransport の実装）。
// Wi-Fi の名前・パスワードはランチャーが NVS（cdwifi）に持つ。アプリは読むだけ。値はログにも画面にも出さない。
// 取り寄せ元は利用者が設定しない（ランチャーの cdenv.abase に従う）。開発用の上書きだけ NVS chaoshead/asset_url。
#include <Arduino.h>
#include <WiFi.h>
#include <HTTPClient.h>
#include <Preferences.h>
#include <WiFiClientSecure.h>
#include "LauncherEnv.h"
#include "../runtime/HttpAssets.h"
namespace device {
class Net:public chaos::HttpTransport {
 HTTPClient http_;WiFiClient client_;WiFiClientSecure secure_;bool tls_=false,bearer_=false;String key_;char host_[64]{};uint16_t port_=0;char prefix_[64]{};bool configured_=false,wifiSet_=false;String ssid_,pass_;uint32_t lastTry_=0;
 static uint32_t nowMs(){return millis();}
 // 本文を読み切らずにやめるときは、先に socket を閉じてから end する。end（disconnect）は残りの本文を NetworkClient::clear で
 // 読み捨て、keep-alive の次の begin（connect）も while(available()) read() で読み捨てる。どちらも yield しないので、流れ続ける本文を
 // 待つ間 CPU を握る（0.4.0 の CoreS3 で声のタスクが IDLE0 を止めて task watchdog の再起動。HTTPClient.cpp の connect・disconnect）
 void dropConnection(){(tls_?(WiFiClient&)secure_:client_).stop();http_.end();}
 bool beginRequest(const char*path){
  if(!ensureWifi(3000))return false;http_.setReuse(true);http_.setConnectTimeout(2500);http_.setTimeout(5000);http_.useHTTP10(false);
  if(tls_){secure_.setInsecure();if(!http_.begin(secure_,host_,port_,path,true))return false;} // LAN 内の自己署名を想定（ランチャー・コンパニオンと同じ。固定は未対応）
  else if(!http_.begin(client_,host_,port_,path))return false;
  if(bearer_)http_.addHeader("Authorization","Bearer "+key_);
  return true;
 }
public:
 char status[48]="NO NETWORK";chaos::HttpAssetSource assets;uint32_t wifiMs=0;
 Net():assets(*this,"",nowMs){}
 // 取り寄せ先を決める。順: 開発用の上書き（NVS chaoshead/asset_url・鍵を送らない）→ ランチャーの cdenv.abase → ControlDeck の URL から組む。
 // 機器の鍵は cdctl/key（ControlDeck 宛てのときだけ Bearer で送る）。値はログにも画面にも出さない。
 bool configure(){
  Preferences p;ssid_="";pass_="";key_="";String url,asset;bool override=false;
  if(p.begin("cdwifi",true)){ssid_=p.getString("ssid","");pass_=p.getString("pass","");p.end();}
  if(p.begin("cdctl",true)){url=p.getString("url","");key_=p.getString("key","");p.end();}
  if(ssid_.isEmpty()&&p.begin("cdcomp",true)){ssid_=p.getString("ssid","");pass_=p.getString("wpass","");if(url.isEmpty())url=p.getString("url","");if(key_.isEmpty())key_=p.getString("key","");p.end();}
  if(p.begin("chaoshead",true)){asset=p.getString("asset_url","");p.end();}
  override=asset.length()>0;
  if(!override){auto e=readLauncherEnv();asset=e.abase;if(asset.isEmpty()&&url.length()){String u=url;while(u.endsWith("/"))u.remove(u.length()-1);asset=u+"/api/v1/companion/device/apps/"+String(e.id[0]?e.id:"chaoshead")+"/data";}}
  wifiSet_=ssid_.length()>0;bearer_=!override&&key_.length()>0;
  configured_=asset.length()&&chaos::parseBaseUrl(asset.c_str(),host_,sizeof host_,port_,prefix_,sizeof prefix_,&tls_);
  assets.setPrefix(prefix_);
  if(!wifiSet_)strcpy(status,"NO WIFI / BASIC ART");else if(!configured_)strcpy(status,"NO ASSET URL / BASIC ART");
  return wifiSet_&&configured_;
 }
 bool wifiUp()const{return WiFi.status()==WL_CONNECTED;}
 // 声の取り込みタスク用: 別の HTTPClient/Client で同じ取り寄せ先（鍵つき）へ GET を始める。待たない（つながっていなければ false）
 bool openOn(HTTPClient&h,WiFiClient&c,WiFiClientSecure&s,const char*path){
  if(!wifiUp()||!configured_)return false;char full[200];if(strlen(prefix_)+strlen(path)>=sizeof full)return false;strcpy(full,prefix_);strcat(full,path);
  h.setConnectTimeout(2500);h.setTimeout(5000);h.useHTTP10(false);
  if(tls_){s.setInsecure();if(!h.begin(s,host_,port_,full,true))return false;}else if(!h.begin(c,host_,port_,full))return false;
  if(bearer_)h.addHeader("Authorization","Bearer "+key_);return true;
 }

 // つなぐ（最大 timeoutMs 待つ）。つながっていれば即 true
 bool ensureWifi(uint32_t timeoutMs){
  if(wifiUp())return true;if(!wifiSet_||!configured_)return false;
  uint32_t t=millis();if(lastTry_&&t-lastTry_<1500)return false;lastTry_=t;
  if(WiFi.getMode()!=WIFI_STA){WiFi.mode(WIFI_STA);WiFi.setAutoReconnect(true);WiFi.persistent(false);}
  if(WiFi.status()==WL_DISCONNECTED||WiFi.status()==WL_IDLE_STATUS||WiFi.status()==WL_NO_SHIELD)WiFi.begin(ssid_.c_str(),pass_.c_str());else WiFi.reconnect();
  while(!wifiUp()&&millis()-t<timeoutMs)delay(50);
  if(wifiUp()){WiFi.setSleep(false);wifiMs=millis()-t;return true;}
  strcpy(status,"WIFI FAIL / BASIC ART");return false;
 }
 bool configured()const{return wifiSet_&&configured_;}
 const char*host()const{return host_;}uint16_t port()const{return port_;}
 chaos::FetchStatus size(const char*path,size_t&total)override{
  if(!beginRequest(path))return chaos::FetchStatus::Offline;
  int code=http_.sendRequest("HEAD");chaos::FetchStatus s;
  if(code==200){int n=http_.getSize();if(n>0){total=size_t(n);s=chaos::FetchStatus::Ok;}else s=chaos::FetchStatus::BadSize;}
  else if(code==404)s=chaos::FetchStatus::NotFound;else if(code>0)s=chaos::FetchStatus::Error;else s=code==HTTPC_ERROR_READ_TIMEOUT?chaos::FetchStatus::Timeout:chaos::FetchStatus::Offline;
  http_.end();return s;
 }
 chaos::FetchStatus get(const char*path,void*out,size_t expected)override{
  if(!beginRequest(path))return chaos::FetchStatus::Offline;
  int code=http_.GET();
  if(code==404){http_.end();return chaos::FetchStatus::NotFound;}
  if(code!=200){http_.end();return code>0?chaos::FetchStatus::Error:code==HTTPC_ERROR_READ_TIMEOUT?chaos::FetchStatus::Timeout:chaos::FetchStatus::Offline;}
  int len=http_.getSize();if(len<0||size_t(len)!=expected){dropConnection();return chaos::FetchStatus::BadSize;} // 長さが違う（または chunked）。本文を読まず接続を捨てる
  WiFiClient*s=http_.getStreamPtr();if(!s){http_.end();return chaos::FetchStatus::Error;}uint8_t*dst=(uint8_t*)out;size_t got=0;uint32_t last=millis();
  while(got<expected){
   int avail=s->available();
   if(avail>0){size_t want=expected-got;if(size_t(avail)<want)want=size_t(avail);int r=s->read(dst+got,want);if(r>0){got+=size_t(r);last=millis();}}
   else{if(!s->connected()&&!s->available())break;if(millis()-last>5000){dropConnection();return chaos::FetchStatus::Timeout;}delay(1);}
  }
  if(got!=expected){dropConnection();return chaos::FetchStatus::Error;}
  http_.end();return chaos::FetchStatus::Ok;
 }
};
inline Net&net(){static Net n;return n;}
}

