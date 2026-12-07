// PC の試験用の SPI.h の代わり（何もしない）。
#pragma once
struct HostSPI { void begin(int, int, int, int) {} };
inline HostSPI SPI;
