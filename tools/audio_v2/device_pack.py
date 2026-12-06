#!/usr/bin/env python3
"""CoreS3 向けの v2 の音を作って大きさを測る（案。SD へは入れない）。

CoreS3 の決まり（runtime/AssetFormat.h・ChaosHead/AudioBank.h）:
- WAV は PCM・モノラル・16 kHz・16 bit だけ。
- BGM は SD から流す（勢力ごとに battle と boss の 2 曲だけ）。
- 効果音は PSRAM の 2 MB の置き場に先に読み込む。

小さなスピーカー（低域はほぼ出ない）向けに、次のように加工します。
- 120 Hz 未満を切る。
- 低域の重さは、倍音（低域を飽和させて 150〜600 Hz に出す）で感じさせる。

使い方: python device_pack.py <repo_root> <out_dir>
"""
import json
import sys
import wave
from pathlib import Path

import numpy as np
from scipy import signal

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import measure  # noqa: E402

SR = 16000
SFX_BUDGET = 2 * 1024 * 1024 - 64 * 1024  # 置き場 2 MB から見出しの余裕を引く
SFX_CAP_DEVICE = 1.6  # 秒。効果音は 1.6 秒で切る（大きな爆発も実機の小さなスピーカーでは尾が聞こえない）


def small_speaker(x):
    sos_lo = signal.butter(4, 140, "low", fs=SR, output="sos")
    sos_hp = signal.butter(2, 120, "high", fs=SR, output="sos")
    sos_bp = signal.butter(2, [150, 600], "band", fs=SR, output="sos")
    low = signal.sosfilt(sos_lo, x)
    harm = signal.sosfilt(sos_bp, np.tanh(4 * low / (np.abs(low).max() or 1)))
    y = signal.sosfilt(sos_hp, x) + 0.35 * harm * (np.abs(x).max() or 1)
    return y / (np.abs(y).max() or 1) * 0.89


def write16(path, y):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    return path.stat().st_size


def main():
    repo, out = Path(sys.argv[1]), Path(sys.argv[2])
    man = json.loads((repo / "assets/audio/v2/manifest.json").read_text())
    rep = {"bgm": {}, "sfx": {}, "totals": {}}
    for t in man["bgm"]:
        x, _ = measure.decode(repo / "assets/audio" / t["ogg"], SR)
        rep["bgm"][t["scene"]] = write16(out / "bgm" / f"{t['scene']}.wav", small_speaker(x.mean(0)))
    for s in man["sfx"]:
        x, _ = measure.decode(repo / "assets/audio" / s["ogg"], SR)
        y = x.mean(0)[: int(SFX_CAP_DEVICE * SR)]
        f = min(len(y), int(0.25 * SR)); y[-f:] *= np.linspace(1, 0, f) ** 2
        rep["sfx"][s["key"]] = write16(out / "sfx" / f"{s['key']}.wav", small_speaker(y))
    v1keys = {s["key"] for s in json.loads((repo / "assets/audio/manifest.json").read_text())["sfx"]}
    rep["totals"] = {"bgm_bytes": sum(rep["bgm"].values()), "sfx_bytes_all": sum(rep["sfx"].values()),
                     "sfx_bytes_v1keys": sum(v for k, v in rep["sfx"].items() if k in v1keys), "sfx_budget": SFX_BUDGET}
    (out / "device_report.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep["totals"]))


if __name__ == "__main__":
    main()
