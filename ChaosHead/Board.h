#pragma once
// 機種ごとの部品の向き。IMU の軸を「画面の向き」（x = 画面の右・y = 画面の下・z = 画面の奥）へ直すのはここだけ。
// CoreS3: IMU は画面と同じ向き（そのまま）。
// StopWatch: IMU（BMI270）は画面に対して 90 度ずれて付いている。画面をまっすぐ（12 時を上）に持つと、IMU にとっての上は 3 時の方向。
//   どちら向きの 90 度かは kImuQuarterTurns で決める（+1 = 画面の x は IMU の +y。-1 = 画面の x は IMU の -y）。値は実機の測定で確定させる。
namespace device {
#ifdef CHAOS_STOPWATCH
constexpr int kImuQuarterTurns = 1;
#else
constexpr int kImuQuarterTurns = 0;
#endif
inline void imuToScreen(float ax, float ay, float az, float& sx, float& sy, float& sz, int quarterTurns = kImuQuarterTurns) {
 sz = az;
 switch (((quarterTurns % 4) + 4) % 4) {
  case 1: sx = ay; sy = -ax; break;
  case 2: sx = -ax; sy = -ay; break;
  case 3: sx = -ay; sy = ax; break;
  default: sx = ax; sy = ay; break;
 }
}
// 傾き操作が使う値（画面の左右の傾き）
inline float imuScreenX(float ax, float ay, float az) { float x, y, z; imuToScreen(ax, ay, az, x, y, z); return x; }
}
