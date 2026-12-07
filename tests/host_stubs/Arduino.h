// PC の試験用の Arduino.h の代わり（時計と乱数だけ）。時計は進めた分だけ進む（試験が決める）。
#pragma once
#include <cstdint>
#include <cstdlib>
#include <cstring>
namespace host { inline uint64_t& clockUs() { static uint64_t t = 1000000; return t; } }
inline uint32_t micros() { return uint32_t(host::clockUs()); }
inline uint32_t millis() { return uint32_t(host::clockUs() / 1000); }
inline long random(long lo, long hi) { return hi > lo ? lo + rand() % (hi - lo) : lo; }
