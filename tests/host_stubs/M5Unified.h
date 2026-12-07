// PC で CoreS3 の画面の部品（ChaosHead/Ui.h・SettingsScreen.h）を組むための代わりの M5Unified.h。
// 描画は実機と同じ M5GFX（.pio/libdeps の物を PC 向けに組む）なので、字形・色・座標は実機の canvas と同じになる。
#pragma once
#include <M5GFX.h>
// 画面そのもの（M5.Display）は PC には無い。SD に触る前の「転送の終わりを待つ」だけ受ける（Storage.h の CardLease）。
struct HostDisplay { void waitDMA() {} void endWrite() {} };
namespace m5 { using board_t = lgfx::boards::board_t; }
struct HostM5 { HostDisplay Display; m5::board_t getBoard() const { return m5::board_t::board_M5StackCoreS3; } };
inline HostM5 M5;
