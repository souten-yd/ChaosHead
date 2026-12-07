#pragma once
// host の見本用の代わり（tools/stopwatch_preview.py）。実機の M5Unified ではなく、M5GFX の描画部分（LGFX_Sprite）だけを使う。
#include <lgfx/v1/LGFXBase.hpp>
#include <lgfx/v1/LGFX_Sprite.hpp>
#include <lgfx/v1/lgfx_fonts.hpp>
using M5Canvas = lgfx::LGFX_Sprite;
using namespace lgfx;
