#pragma once
// 高速化の手法の入/切（シリアルの `opt <名前> on|off`）。効果を測って採用したものだけ既定を入にする（docs/PERF_OPTIONS.md）。
#include <stdint.h>
namespace device {
struct Opts {
 bool cull = false;      // A: 外接矩形が画面外の機体を早く捨てる
 bool bgcache = false;   // B: 背景（カメラが動かない間は同じ）を内部 RAM の描画済み帯から memcpy
 bool hud2 = true;       // B': 戦闘の HUD（上下の帯）を 1 フレームおきにしか描かない（HUD の更新が半分の頻度。通常戦闘 29→33.5fps。利用者が採用 2026-12-06）
 bool hot = false;       // E: 画面に出ている機体の RLE 部品を内部 RAM へ複写
 bool lod = false;       // H: 負荷が高いときだけ粒子・閃光を間引く（品質: 負荷時に演出が減る）
 bool substep = false;   // G: 長いフレームの戦闘更新を 33ms 刻みに分ける（Combat は dt を 100ms で打ち切るため、遅い描画でゲームが遅くならない）
};
inline Opts opt;
inline int probe=0; // 実験用（`probe N`）: RLE 描画の中身を差し替えて PSRAM 読みの割合を測る。画は正しく出ない。0 = 通常

}
