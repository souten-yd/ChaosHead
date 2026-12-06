#pragma once
#include <Preferences.h>
#include "../runtime/generated/Catalog.h"
namespace device {
class SaveStore {
 Preferences prefs;
public:
 bool recovered=false,migrated=false,writeFailed=false,protectedSave=false;
 chaos::SaveData load(){
  prefs.begin("chaoshead",false);chaos::SaveData s{};
  if(prefs.getBytesLength("save2")==sizeof s&&prefs.getBytes("save2",&s,sizeof s)==sizeof s&&chaos::validDeck(s))return s;
  // Back up unknown-size/version or damaged data before any recovery write.
  size_t unknown=prefs.getBytesLength("save2");
  if(unknown){
   if(unknown>65536)protectedSave=true;
   else {void*raw=malloc(unknown);if(!raw)protectedSave=true;else{
    if(prefs.getBytes("save2",raw,unknown)!=unknown)protectedSave=true;
    else {char key[16];snprintf(key,sizeof key,"raw%08lx",(unsigned long)chaos::crc32(raw,unknown));if(!prefs.isKey(key)&&prefs.putBytes(key,raw,unknown)!=unknown)protectedSave=true;}
    free(raw);
   }}
  }
  if(prefs.getBytesLength("save2bak")==sizeof s&&prefs.getBytes("save2bak",&s,sizeof s)==sizeof s&&chaos::validDeck(s)){recovered=true;return s;}
  int32_t old[4]{};if(prefs.getBytesLength("up")==sizeof old)prefs.getBytes("up",old,sizeof old);
  migrated=prefs.isKey("stage")||prefs.isKey("credits")||prefs.isKey("up");return chaos::migrateLegacy(prefs.getInt("stage",1),prefs.getInt("credits",0),old);
 }
 // 「はじめから」の前に、いまの進行を別の鍵 save2prev へ写す（store は save2bak を上書きするので、写さないと前の進行が 1 回で消える）。
 // 戻り値: 写せた、または写すべき有効な進行が無い。false なら呼び側は新しいセーブを書かない。
 bool archivePrevious(){
  if(protectedSave)return false;chaos::SaveData cur{};
  if(prefs.getBytesLength("save2")!=sizeof cur||prefs.getBytes("save2",&cur,sizeof cur)!=sizeof cur||!chaos::validDeck(cur))return true;
  return prefs.putBytes("save2prev",&cur,sizeof cur)==sizeof cur;
 }
 bool store(chaos::SaveData&s){
  if(protectedSave){writeFailed=true;return false;}chaos::sealSave(s);if(!chaos::validDeck(s)){writeFailed=true;return false;}chaos::SaveData old{};
  if(prefs.getBytesLength("save2")==sizeof old&&prefs.getBytes("save2",&old,sizeof old)==sizeof old&&chaos::validDeck(old))if(prefs.putBytes("save2bak",&old,sizeof old)!=sizeof old){writeFailed=true;return false;}
  bool ok=prefs.putBytes("save2",&s,sizeof s)==sizeof s;writeFailed=!ok;return ok;
 }
};
}
