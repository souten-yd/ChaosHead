#pragma once
// 傾き操作の設定（キャリブレーション・感度・無効化）。NVS の専用の名前空間 "chaostilt" に保存する。
// 既存のセーブ（名前空間 "chaoshead" の save2 / save2bak / stage / credits / up）には触れない。
#include <Preferences.h>
namespace device {
struct Tilt {
 bool on = true; uint8_t sens = 2; float offset = 0.f;
 static constexpr uint8_t kLevels = 5;
 static constexpr float kGain[kLevels] = {6.f, 12.f, 18.f, 28.f, 40.f};  // 18（段 2）が従来の固定値
 static constexpr float kDead = 0.18f;
 void load() { Preferences p; if (!p.begin("chaostilt", true)) return; on = p.getBool("on", true); sens = p.getUChar("sens", 2); offset = p.getFloat("off", 0.f); p.end(); if (sens >= kLevels) sens = 2; if (!(offset > -2.f && offset < 2.f)) offset = 0.f; }
 void save() const { Preferences p; if (!p.begin("chaostilt", false)) return; p.putBool("on", on); p.putUChar("sens", sens); p.putFloat("off", offset); p.end(); }
 // 横の加速度から、このフレームのカメラの移動量（0 なら動かさない）
 float delta(float ax) const { if (!on) return 0.f; float d = ax - offset; return (d > kDead || d < -kDead) ? d * kGain[sens] : 0.f; }
};
// 試験用の無音の設定（NVS の名前空間 "chaosaud"。既存のセーブには触れない）
inline bool loadMute(){Preferences p;if(!p.begin("chaosaud",true))return false;bool m=p.getBool("mute",false);p.end();return m;}
inline void saveMute(bool m){Preferences p;if(!p.begin("chaosaud",false))return;p.putBool("mute",m);p.end();}
}
