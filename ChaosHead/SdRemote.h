#pragma once
// USB シリアルから SD のファイルを書く・消す・一覧・sha256・読み出す（素材の転送と、SD 未挿入・破損の再現用）。戦闘中は呼び側が拒否する。
// 書き込みは「<path>.tmp へ書く → CRC32 を確かめる → 元のファイルを消して rename」。途中で切れても元のファイルは残る。
#include <SD.h>
#include <mbedtls/sha256.h>
#include "Storage.h"
namespace device { namespace sdremote {
constexpr size_t kBlock = 4096;
inline bool okPath(const char* p) { size_t n = strlen(p); return n > 11 && n < 90 && (!strncmp(p, "/ChaosHead/", 11) || !strncmp(p, "/apps/chaoshead/", 16)) && !strstr(p, "..") && !strchr(p, '\\') && p[n - 1] != '/'; }
// 全部書く。3 秒進まなければ（ホストが読んでいない・抜けた）諦める
inline bool writeAll(const uint8_t* b, size_t n) { size_t o = 0; uint32_t last = millis(); while (o < n) { size_t w = Serial.write(b + o, n - o); if (w) { o += w; last = millis(); } else if (millis() - last > 3000) return false; else delay(1); } return true; }
inline uint32_t crcUpdate(uint32_t c, const uint8_t* d, size_t n) { for (size_t i = 0; i < n; i++) { c ^= d[i]; for (int j = 0; j < 8; j++) c = (c >> 1) ^ (0xedb88320u & uint32_t(-int32_t(c & 1))); } return c; }
inline void mkdirs(const char* path) { char b[100]; strncpy(b, path, sizeof b - 1); b[sizeof b - 1] = 0; for (char* p = b + 1; *p; p++) if (*p == '/') { *p = 0; if (!SD.exists(b)) SD.mkdir(b); *p = '/'; } }
inline void list(const char* dir, bool recursive, int depth = 0) {
 File d = SD.open(dir); if (!d || !d.isDirectory()) { if (!depth) Serial.println("ERR notdir"); return; }
 for (File f = d.openNextFile(); f; f = d.openNextFile()) {
  String name = f.path(); if (f.isDirectory()) { f.close(); if (recursive && depth < 6) list(name.c_str(), true, depth + 1); else Serial.printf("D %s\n", name.c_str()); }
  else { Serial.printf("F %s %u\n", name.c_str(), unsigned(f.size())); f.close(); }
 }
 d.close(); if (!depth) Serial.println("END");
}
inline void put(const char* path, uint32_t size, uint32_t crc) {
 if (!okPath(path)) { Serial.println("ERR path"); return; }
 if (!size || size > 16u * 1024 * 1024) { Serial.println("ERR size"); return; }
 CardLease lease; String tmp = String(path) + ".tmp"; mkdirs(path); SD.remove(tmp.c_str());
 File f = SD.open(tmp.c_str(), FILE_WRITE); if (!f) { Serial.println("ERR open"); return; }
 uint8_t* buf = (uint8_t*)heap_caps_malloc(kBlock, MALLOC_CAP_8BIT); if (!buf) { f.close(); SD.remove(tmp.c_str()); Serial.println("ERR memory"); return; }
 Serial.printf("READY %u\n", unsigned(kBlock)); Serial.flush();
 uint32_t c = ~0u, left = size; bool ok = true; const char* why = "";
 while (left && ok) {
  size_t want = left < kBlock ? left : kBlock, got = 0; uint32_t last = millis();
  while (got < want && millis() - last < 4000) { int n = Serial.read(buf + got, want - got); if (n > 0) { got += n; last = millis(); } else delay(1); }
  if (got != want) { ok = false; why = "timeout"; break; }
  if (f.write(buf, want) != want) { ok = false; why = "write"; break; }
  c = crcUpdate(c, buf, want); left -= want; Serial.write('.');
 }
 free(buf); f.close();
 if (ok && ~c != crc) { ok = false; why = "crc"; }
 if (ok) { SD.remove(path); ok = SD.rename(tmp.c_str(), path); why = "rename"; }
 if (!ok) { SD.remove(tmp.c_str()); Serial.printf("ERR %s\n", why); return; }
 Serial.printf("OK %u %08x\n", unsigned(size), unsigned(~c));
}
inline void get(const char* path) {
 CardLease lease; File f = SD.open(path, FILE_READ); if (!f || f.isDirectory()) { Serial.println("ERR open"); return; }
 uint32_t size = f.size(), c = ~0u; uint8_t b[512]; Serial.printf("DATA %u\n", unsigned(size)); Serial.flush();
 for (uint32_t left = size; left;) { size_t n = f.read(b, left < sizeof b ? left : sizeof b); if (!n) break; c = crcUpdate(c, b, n); if (!writeAll(b, n)) break; left -= n; }
 f.close(); Serial.printf("\nOK %08x\n", unsigned(~c));
}
inline void sha(const char* path) {
 CardLease lease; File f = SD.open(path, FILE_READ); if (!f || f.isDirectory()) { Serial.println("ERR open"); return; }
 mbedtls_sha256_context ctx; mbedtls_sha256_init(&ctx); mbedtls_sha256_starts(&ctx, 0); uint8_t b[1024]; uint32_t size = f.size();
 while (true) { int n = f.read(b, sizeof b); if (n <= 0) break; mbedtls_sha256_update(&ctx, b, n); }
 f.close(); uint8_t h[32]; mbedtls_sha256_finish(&ctx, h); mbedtls_sha256_free(&ctx);
 Serial.printf("OK %u ", unsigned(size)); for (int i = 0; i < 32; i++) Serial.printf("%02x", h[i]); Serial.println();
}
inline void remove(const char* path) {
 if (!okPath(path)) { Serial.println("ERR path"); return; }
 CardLease lease; if (!SD.exists(path)) { Serial.println("ERR missing"); return; }
 File f = SD.open(path); bool dir = f && f.isDirectory(); f.close();
 Serial.println((dir ? SD.rmdir(path) : SD.remove(path)) ? "OK" : "ERR remove");
}
} }
