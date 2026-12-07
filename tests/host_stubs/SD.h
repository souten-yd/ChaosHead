// PC の試験用の SD.h の代わり。SD の中身は PC のフォルダ（host::sdRoot()。tools/build_runtime_pack.py が作る .runtime/sd）を読む。
// 読んだ回数とバイトを数える（どの読み込みが起きたかの試験用）。書き込みは無い。
#pragma once
#include <cstdint>
#include <cstdio>
#include <string>
#include "SPI.h"
#define FILE_READ "r"
namespace host {
inline std::string& sdRoot() { static std::string root; return root; }
inline uint32_t& sdOpens() { static uint32_t n = 0; return n; }
inline uint64_t& sdBytes() { static uint64_t n = 0; return n; }
}
class File {
 FILE* f_ = nullptr; size_t size_ = 0;
public:
 File() = default;
 explicit File(const std::string& path) { f_ = fopen(path.c_str(), "rb"); if (f_) { fseek(f_, 0, SEEK_END); size_ = size_t(ftell(f_)); fseek(f_, 0, SEEK_SET); host::sdOpens()++; } }
 File(File&& o) noexcept : f_(o.f_), size_(o.size_) { o.f_ = nullptr; }
 File& operator=(File&& o) noexcept { close(); f_ = o.f_; size_ = o.size_; o.f_ = nullptr; return *this; }
 File(const File&) = delete; File& operator=(const File&) = delete;
 ~File() { close(); }
 explicit operator bool() const { return f_ != nullptr; }
 size_t size() const { return size_; }
 size_t read(uint8_t* out, size_t n) { if (!f_) return 0; size_t got = fread(out, 1, n, f_); host::sdBytes() += got; return got; }
 void close() { if (f_) { fclose(f_); f_ = nullptr; } }
};
struct HostSD {
 bool begin(int, HostSPI&, uint32_t) { return !host::sdRoot().empty(); }
 void end() {}
 File open(const char* path, const char* = FILE_READ) { return File(host::sdRoot() + path); }
};
inline HostSD SD;
