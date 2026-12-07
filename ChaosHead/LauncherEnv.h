#pragma once
// ランチャーが起動の直前に NVS の名前空間 cdenv へ書く「この機器の環境」を読む（素材の取り寄せ先の自動選択に使う）。
// 読む所はこの 1 関数だけ。のちに M5BootLoader の共通部品（shim/launcher_env.h）へ差し替える。
//   cdenv: v=1・board("stopwatch"/"cores3")・sd(0/1)・net(0/1: Wi-Fi・url・key がそろっている)・id・abase(素材の取り寄せ先)
// cdenv が無い（古いランチャー・単体のビルド）ときは、機種から SD の有無を決め、cdwifi/cdctl があれば net とする（従来どおり）。
#include <M5Unified.h>
#include <Preferences.h>
namespace device {
struct LauncherEnv{bool fromLauncher=false,sd=false,net=false;char board[16]="",id[24]="",abase[200]="";};
inline LauncherEnv readLauncherEnv(){
 LauncherEnv e;
 const auto b=M5.getBoard();const bool hasSdSlot=b==m5::board_t::board_M5StackCoreS3||b==m5::board_t::board_M5StackCoreS3SE;
 Preferences p;
 if(p.begin("cdenv",true)){
  if(p.getUChar("v",0)==1){
   e.fromLauncher=true;e.sd=p.getUChar("sd",0)!=0;e.net=p.getUChar("net",0)!=0;
   String s=p.getString("board","");strncpy(e.board,s.c_str(),sizeof e.board-1);s=p.getString("id","");strncpy(e.id,s.c_str(),sizeof e.id-1);s=p.getString("abase","");strncpy(e.abase,s.c_str(),sizeof e.abase-1);
  }
  p.end();
 }
 String ssid,url,ovr;
 if(p.begin("cdwifi",true)){ssid=p.getString("ssid","");p.end();}
 if(p.begin("cdctl",true)){url=p.getString("url","");p.end();}
 if(p.begin("chaoshead",true)){ovr=p.getString("asset_url","");p.end();} // 開発用の上書き（試しの LAN のサーバー）。利用者は設定しない
 if(!e.fromLauncher){e.sd=hasSdSlot;e.net=ssid.length()&&(url.length()||ovr.length());} // 従来: SD は CoreS3 だけ。ネットは Wi-Fi と住所があれば
 else if(ovr.length()&&ssid.length())e.net=true;
 if(!hasSdSlot)e.sd=false; // SD の信号線（GPIO 35〜37）は StopWatch では PSRAM。SD の無い機種では絶対に触らない
 return e;
}
}
