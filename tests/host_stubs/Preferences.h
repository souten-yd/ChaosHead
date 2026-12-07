// PC の試験用の NVS（Preferences）の代わり。名前空間ごとの鍵と値をメモリに持ち、書き込みの回数を数える。
// 実機と同じく、読み取り専用で開くとき、まだ無い名前空間は開けない。
#pragma once
#include <cstdint>
#include <cstring>
#include <map>
#include <string>
#include <vector>
#include "Arduino.h"
class Preferences {
 std::string space_; bool open_ = false, readOnly_ = false;
public:
 static std::map<std::string, std::map<std::string, std::vector<uint8_t>>>& store() { static std::map<std::string, std::map<std::string, std::vector<uint8_t>>> s; return s; }
 static int& writes() { static int n = 0; return n; }
 bool begin(const char* name, bool readOnly = false) { if (readOnly && !store().count(name)) return false; space_ = name; readOnly_ = readOnly; if (!readOnly) store()[space_]; open_ = true; return true; }
 void end() { open_ = false; }
 size_t getBytesLength(const char* key) { if (!open_) return 0; auto& s = store()[space_]; auto it = s.find(key); return it == s.end() ? 0 : it->second.size(); }
 size_t getBytes(const char* key, void* out, size_t max) { if (!open_) return 0; auto& s = store()[space_]; auto it = s.find(key); if (it == s.end() || it->second.size() > max) return 0; memcpy(out, it->second.data(), it->second.size()); return it->second.size(); }
 bool isKey(const char* key) { if (!open_) return false; auto& s = store()[space_]; return s.count(key) != 0; }
// 文字・数・真偽（cdenv・cdwifi などの読み取り用）。試験では書かないので既定値を返す
 String getString(const char*, const char* def = "") { return String(def); }
 uint8_t getUChar(const char*, uint8_t def = 0) { return def; }
 bool getBool(const char*, bool def = false) { return def; }
 size_t putBytes(const char* key, const void* data, size_t n) { if (!open_ || readOnly_) return 0; store()[space_][key].assign((const uint8_t*)data, (const uint8_t*)data + n); writes()++; return n; }
};
