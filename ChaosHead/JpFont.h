#pragma once
// 日本語の字。本編は M5GFX の lgfxJapanGothic_12。20 分デモ（CHAOS_DEMO）は、デモの文字で足りない字（灰梟・灰燼・兵器廠など）を
// efontJA_12 から足した表（runtime/demo/DemoFont.h、story/demo/build_font.py が生成）を使う
#include <M5GFX.h>
#ifdef CHAOS_DEMO
#include "../runtime/demo/DemoFont.h"
inline const lgfx::IFont*jpFont(){static const lgfx::U8g2font font(chaos::demo::kJpFont);return &font;}
#else
inline const lgfx::IFont*jpFont(){return &fonts::lgfxJapanGothic_12;}
#endif
