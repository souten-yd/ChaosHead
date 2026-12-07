// PC の試験用の Arduino.h の代わり（時計と乱数だけ）。時計は進めた分だけ進む（試験が決める）。
#pragma once
#include <cstdint>
#include <cstdlib>
#include <cstring>
namespace host { inline uint64_t& clockUs() { static uint64_t t = 1000000; return t; } }
inline uint32_t micros() { return uint32_t(host::clockUs()); }
inline uint32_t millis() { return uint32_t(host::clockUs() / 1000); }
inline long random(long lo, long hi) { return hi > lo ? lo + rand() % (hi - lo) : lo; }
inline void delay(uint32_t ms) { host::clockUs() += uint64_t(ms) * 1000; }
#include <string>
// Arduino の String の代わり（ChaosHead/Net.h・LauncherEnv.h が使う分だけ）
class String {
 std::string s_;
public:
 String() = default; String(const char* s) : s_(s ? s : "") {} String(const std::string& s) : s_(s) {}
 const char* c_str() const { return s_.c_str(); } unsigned length() const { return unsigned(s_.size()); } bool isEmpty() const { return s_.empty(); }
 bool endsWith(const char* t) const { size_t n = strlen(t); return s_.size() >= n && s_.compare(s_.size() - n, n, t) == 0; }
 void remove(unsigned i) { if (i < s_.size()) s_.erase(i); }
 String operator+(const String& o) const { return String(s_ + o.s_); } friend String operator+(const char* a, const String& b) { return String(std::string(a) + b.s_); }
 bool operator==(const String& o) const { return s_ == o.s_; }
};
