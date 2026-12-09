// タッチの補正（ControlDeck ランチャーが測って NVS へ残した値を、アプリが読んで当てる）。
// 正本は M5BootLoader の shim/launcher_touch.h。ここは同じ API の仮置きで、後で正本と入れ替える（中身を足さない）。
// NVS の名前空間 cdtouch: v（u8・1 以上 = 測定済み。型が違うと NVS は読めない）・ax・bx・ay・by。直し方は x' = ax*x + bx、y' = ay*y + by（画面の座標）。
// 値が無い・おかしいときは何もしない（そのままの座標を返す）。読むのは最初の 1 回だけ。
#pragma once
#include <Arduino.h>
#include <Preferences.h>

namespace launcher {

struct TouchCal { float ax = 1, bx = 0, ay = 1, by = 0; bool set = false; };

inline TouchCal touchCal() {
  static TouchCal cal; static bool loaded = false;
  if (loaded) return cal;
  loaded = true;
  Preferences p;
  if (!p.begin("cdtouch", true)) return cal;
  if (p.getUChar("v", 0) >= 1) {
    TouchCal c; c.ax = p.getFloat("ax", 1); c.bx = p.getFloat("bx", 0); c.ay = p.getFloat("ay", 1); c.by = p.getFloat("by", 0);
    // 壊れた値で画面が押せなくならないように、ありえない倍率・ずれは捨てる
    if (c.ax > 0.5f && c.ax < 2.f && c.ay > 0.5f && c.ay < 2.f && c.bx > -160.f && c.bx < 160.f && c.by > -160.f && c.by < 160.f) { c.set = true; cal = c; }
  }
  p.end();
  return cal;
}

inline void touchFix(int &x, int &y) {
  const TouchCal c = touchCal();
  if (!c.set) return;
  x = int(lroundf(c.ax * float(x) + c.bx));
  y = int(lroundf(c.ay * float(y) + c.by));
}

}  // namespace launcher
