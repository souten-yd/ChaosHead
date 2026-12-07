// PC の試験用の esp_heap_caps.h の代わり。PSRAM も内部 RAM も PC のヒープ。使っている量を数える（解放漏れ・同時に持つ量の試験用）。
#pragma once
#include <cstddef>
#include <cstdint>
#include <cstdlib>
#define MALLOC_CAP_SPIRAM 1u
#define MALLOC_CAP_8BIT 2u
#define MALLOC_CAP_INTERNAL 4u
inline void* heap_caps_malloc(size_t n, uint32_t) { return malloc(n); }
inline void* heap_caps_calloc(size_t count, size_t n, uint32_t) { return calloc(count, n); }
inline size_t heap_caps_get_free_size(uint32_t) { return 8u * 1024 * 1024; }
inline size_t heap_caps_get_minimum_free_size(uint32_t) { return 8u * 1024 * 1024; }
inline size_t heap_caps_get_largest_free_block(uint32_t) { return 8u * 1024 * 1024; }
