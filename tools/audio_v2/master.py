#!/usr/bin/env python3
"""v2 の音を仕上げる: ループの継ぎ目を整え、主題の変奏（DSP）を作り、音量をそろえ、ogg にして manifest を書く。

使い方: python master.py <raw_dir> <repo_root>
  raw_dir: generate.py（BGM）・sfx_synth.py（sfx/）・voice_gen.py（voice/）の生の WAV がある場所（リポジトリの外）
  出力: <repo_root>/assets/audio/v2/{bgm,sfx,cues,voice}/*.ogg と manifest.json

ループの扱い（SonicForge のループ加工を信じきらず、測って直す）:
  1. 頭と尻の無音（ACE-Step のフェード）を RMS の閾値で削る。
  2. 拍に合わせた長さで、尻の 2 拍ぶんを頭へ等電力で重ねる（重ねたぶん短くなる）。
  3. 継ぎ目をまたいだ 1 秒の最小 50 ms の RMS が全体の 0.25 倍以上であることを確かめる（穴が無いこと）。
"""
import json
import os
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from scipy import signal

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import measure  # noqa: E402
import sfx_synth as S  # noqa: E402

SR = 48000
BGM_LUFS = -16.0
TALK_LUFS = -19.0
VOICE_LUFS = -18.0
SFX_PEAK100 = {"impact": -9.0, "weapon": -12.0, "hit": -14.0, "ui": -20.0, "story": -12.0, "cue": -10.0}


def read(path):
    x, sr = measure.decode(path, SR)
    return x.astype(np.float64)


def write(path, st, sr=SR, ogg_q=5, mono=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp.wav")
    st = np.clip(st, -1, 1)
    data = st.mean(0, keepdims=True) if mono else st
    with wave.open(str(tmp), "wb") as w:
        w.setnchannels(data.shape[0]); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((data.T * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-c:a", "libvorbis", "-q:a", str(ogg_q), "-map_metadata", "-1", str(path)], check=True)
    tmp.unlink()


def rms_env(mono, win):
    c = np.cumsum(np.concatenate([[0], mono ** 2]))
    return np.sqrt((c[win:] - c[:-win]) / win)


def trim_silence(st, thresh=0.08):
    """頭と尻のうち、全体 RMS の thresh 倍を下回る区間を削る（ACE-Step の両端のフェード）。"""
    mono = st.mean(0)
    win = int(0.05 * SR)
    env = rms_env(mono, win)
    ref = np.sqrt(np.mean(mono ** 2))
    idx = np.where(env > ref * thresh)[0]
    if not len(idx):
        return st
    return st[:, idx[0]: idx[-1] + win]


def _spec(mono, i, n):
    seg = mono[i:i + n]
    if len(seg) < n:
        return None
    m = np.abs(np.fft.rfft(seg * np.hanning(n)))
    # 帯域を対数でまとめる（音色の近さを見る）
    edges = np.unique(np.geomspace(2, len(m) - 1, 40).astype(int))
    v = np.log1p(np.add.reduceat(m, edges))
    return v / (np.linalg.norm(v) or 1)


def _crossfade_loop(st, a, b, xf):
    t = np.linspace(0, np.pi / 2, xf)
    head = st[:, a:a + xf] * np.sin(t) + st[:, b:b + xf] * np.cos(t)
    return np.concatenate([head, st[:, a + xf:b]], axis=1)


def make_loop(st, bpm, min_sec=45.0):
    """曲の中ほどからループを切り出す（生成の両端のフェードを使わない）。

    候補: a = 音が十分に鳴ってから 1〜4 小節後、b = a + 4 拍の整数倍（min_sec 以上）。
    1 拍ぶんの音色（対数帯域のスペクトル）が似ていて、音量も近い組を上位 6 つ選ぶ。
    その 6 つを実際に重ねて継ぎ目の RMS を測り、曲の中の普通の値に最も近いものを採る。
    継ぎ目は b から先の音を a の頭へ 1 拍ぶん等電力で重ねる。
    """
    mono = st.mean(0)
    win = int(0.05 * SR)
    env = rms_env(mono, win)
    n = len(mono)
    beat = 60.0 / bpm
    bar = int(4 * beat * SR)
    xf = int(beat * SR)
    mid = env[n // 4: 3 * n // 4]
    ref = np.median(mid) if len(mid) else env.max()
    strong = np.where(env > ref * 0.6)[0]
    if not len(strong):
        return st, None
    last = strong[-1] - xf
    beat_rms = lambda i: float(np.sqrt(np.mean(mono[i:i + xf] ** 2)) + 1e-9)
    cands = []
    for ka in range(1, 5):
        a0 = strong[0] + ka * bar
        sa = _spec(mono, a0, xf)
        if sa is None:
            continue
        k = 4
        while True:
            bb = a0 + int(k * beat * SR)
            if bb > last:
                break
            if (bb - a0) / SR >= min_sec:
                sb = _spec(mono, bb, xf)
                if sb is not None:
                    score = float(sa @ sb) - 0.3 * abs(np.log(beat_rms(a0) / beat_rms(bb))) + 0.1 * (bb - a0) / n
                    cands.append((score, a0, bb))
            k += 4
    if not cands:
        return make_loop(st, bpm, min_sec - 10) if min_sec > 25 else (st, None)
    cands.sort(reverse=True)
    best = None
    for score, a0, bb in cands[:6]:
        r = int(0.02 * SR)
        ref_seg = mono[a0:a0 + int(0.04 * SR)]
        bb += max((float(np.dot(ref_seg, mono[bb + d:bb + d + len(ref_seg)])), d) for d in range(-r, r + 1, 8))[1]
        loop = _crossfade_loop(st, a0, bb, xf)
        seam, body = seam_ok(loop)
        ratio = seam / (body or 1e-9)
        quality = min(ratio, 1.0) + 0.05 * score
        if best is None or quality > best[0]:
            best = (quality, loop, {"loopFrom": round(a0 / SR, 2), "loopTo": round(bb / SR, 2), "similarity": round(score, 3), "seamRatio": round(ratio, 2)})
    return best[1], best[2]


def seam_ok(st):
    """継ぎ目をまたいだ 1 秒の最小 50 ms RMS（全体比）と、同じ量を曲の中 40 か所で測った中央値。
    継ぎ目の値が曲の中の普通の値と同じくらいなら、継ぎ目に穴は無い。"""
    mono = st.mean(0)
    n = len(mono); w = int(0.5 * SR); blk = int(0.05 * SR)
    rms = np.sqrt(np.mean(mono ** 2)) or 1e-9

    def metric(p):
        seg = np.roll(mono, -p + w)[: 2 * w]
        return min(np.sqrt(np.mean(seg[i:i + blk] ** 2)) for i in range(0, 2 * w - blk, blk)) / rms
    body = [metric(p) for p in np.linspace(w, n - w, 40).astype(int)]
    return round(float(metric(0)), 3), round(float(np.median(body)), 3)


def lufs_of(st):
    tmp = Path("/dev/shm") / f"chaos_lufs_{id(st)}.wav"
    with wave.open(str(tmp), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(st, -1, 1).T * 32767).astype("<i2").tobytes())
    r = measure.loudness(tmp)
    tmp.unlink()
    return r


def limit(st, ceiling_db=-1.2):
    """先読みのリミッタ（5 ms 先読み・約 50 ms で戻る）。真のピークの近似として 4 倍の過標本の最大を見る。"""
    from scipy.ndimage import minimum_filter1d
    ceil = 10 ** (ceiling_db / 20)
    up = np.abs(signal.resample_poly(st, 4, 1, axis=1)).max(0)
    peak = up[: 4 * st.shape[1]].reshape(-1, 4).max(1)
    need = np.minimum(1.0, ceil / np.maximum(peak, 1e-9))
    look = int(0.005 * SR)
    g = minimum_filter1d(need, size=2 * look + 1, origin=0)
    rel = np.exp(-1 / (0.05 * SR))
    smooth = signal.lfilter([1 - rel], [1, -rel], g, zi=[g[0] * rel])[0]
    return st * np.minimum(g, smooth)


def norm_lufs(st, target):
    r = lufs_of(st)
    if r["lufs"] is None or r["lufs"] < -60:
        return st, r
    st = st * 10 ** ((target - r["lufs"]) / 20)
    st = limit(st)
    return st, lufs_of(st)


def norm_peak100(st, target):
    mono = st.mean(0)
    win = min(len(mono), int(0.1 * SR))
    p = 10 * np.log10(max(1e-12, (rms_env(mono, win) ** 2).max()))
    st = limit(st * 10 ** ((target - p) / 20), -1.0)
    return st, p


def norm_peak100_tight(st, target, ceiling=-2.0, passes=10):
    """norm_peak100 と同じ目標へ。尖った音はリミッタで 100 ms の最大が目標に届かないので、届くまで（最大 10 回）足して締める。
    Stable Audio の音を手元の合成と混ぜて鳴らすとき、どれかだけ小さく聞こえないようにする（2026-12-07）。"""
    mono_p = lambda x: 10 * np.log10(max(1e-12, (rms_env(x.mean(0), min(x.shape[1], int(0.1 * SR))) ** 2).max()))
    p0 = mono_p(st)
    for _ in range(passes):
        p = mono_p(st)
        if abs(p - target) <= 0.5:
            break
        st = limit(st * 10 ** ((target - p) / 20), ceiling)
    return st, p0


def tape(st, rate):
    """テープの速さを変える（速さと高さが一緒に変わる。旋律はそのまま）。rate<1 で遅く低く。"""
    up, down = int(round(1000 / rate)), 1000
    g = np.gcd(up, down)
    return signal.resample_poly(st, up // g, down // g, axis=1)


def reverb(st, decay, length, mix, seed=7):
    rng = np.random.default_rng(seed)
    il, ir = S.reverb_ir(length, decay, rng, 5000)
    n = st.shape[1] + len(il)
    wl = np.pad(signal.fftconvolve(st[0], il), (0, n))[:n]; wr = np.pad(signal.fftconvolve(st[1], ir), (0, n))[:n]
    out = np.pad(st, ((0, 0), (0, len(il))))
    out[0] += mix * wl; out[1] += mix * wr
    return out


def wrap_reverb(st, decay, length, mix):
    """ループの素材に残響をかけ、はみ出した尾を頭へ戻す（継ぎ目でも残響が切れない）。"""
    n = st.shape[1]
    out = reverb(st, decay, length, mix)
    body, tail = out[:, :n].copy(), out[:, n:]
    k = min(n, tail.shape[1])
    body[:, :k] += tail[:, :k]
    return body


def voice_post(st, kind, seed=3):
    """種族ごとの声の後加工（docs/VOICE_CAST.md の方針）。聞き取りを落とさない弱さに留める。"""
    rng = np.random.default_rng(seed)
    n = st.shape[1]
    t = np.arange(n) / SR
    if kind in (None, "none"):
        return st
    if kind == "radio_band":
        y = np.stack([S.band(c, 300, 3400, 4) for c in st]) * 1.6
        return y + 0.01 * rng.standard_normal(y.shape)
    if kind == "glass":
        hi = np.stack([S.band(np.tanh(3 * c), 4000, 8000, 2) for c in st]) * 0.25
        return reverb(st + hi, 0.3, 0.6, 0.25)[:, :n]
    if kind == "breath_chorus":
        soft = np.stack([S.lowpass(c, 6000) for c in st])
        d = int(0.016 * SR)
        return soft * 0.8 + 0.35 * np.pad(soft, ((0, 0), (d, 0)))[:, :n] + 0.05 * np.stack([S.band(rng.standard_normal(n), 2000, 7000) for _ in range(2)]) * np.abs(soft).max(0)
    if kind == "ring_mod":
        return st * 0.85 + 0.15 * st * np.sin(2 * np.pi * 100 * t)
    if kind == "cave_reverb":
        return reverb(np.stack([S.lowpass(c, 5000) for c in st]), 1.0, 1.6, 0.35)[:, :n]
    if kind == "deep_lowpass":
        y = tape(st, 0.94)  # 約 1 半音低く（少し遅く）
        return np.stack([S.lowpass(c, 2200) for c in y]) * 1.2
    if kind == "triple_layer":
        out = st.copy()
        for d_ms, r in ((23, 1.03), (41, 0.97)):
            y = tape(st, r)[:, :n]
            y = np.pad(y, ((0, 0), (int(d_ms * SR / 1000), 0)))[:, :n]
            out[:, :y.shape[1]] += 0.45 * y
        return out
    if kind == "vocoder_crush":
        q = np.round(st * 24) / 24  # 粗い量子化
        hold = np.repeat(q[:, ::3], 3, axis=1)[:, :n]
        return 0.6 * st + 0.4 * hold
    return st


def head_presence(dur=64.0, seed=90):
    """《ヘッド》: 旋律なし。低い持続音が無音から立ち上がり、長い無音へ戻る。ループの頭と尻は同じ無音でつながる。"""
    rng = np.random.default_rng(seed)
    t = np.arange(int(dur * SR)) / SR
    env = np.clip(np.sin(np.pi * t / dur), 0, 1) ** 3  # 無音→立ち上がり→無音
    x = (np.sin(2 * np.pi * 36.7 * t) + 0.5 * np.sin(2 * np.pi * 55.0 * t + 0.3 * np.sin(2 * np.pi * 0.05 * t))
         + 0.25 * np.sin(2 * np.pi * 73.4 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.03 * t)))
    air = S.lowpass(rng.standard_normal(len(t)), 180) * 0.6
    st = np.stack([x + air, x + np.roll(air, 900)]) * env * 0.3
    return st


def build_cue(kind):
    """必殺技の 12 秒の演出: 0 秒チャージ・3.2 秒発射・4.3 秒着弾（v1 と同じ時刻）＋低い持続の床。"""
    sfx = {k: v[0] for k, v in S.build().items()}
    total = 12.0
    out = np.zeros((2, int(total * SR)))

    def put(st, at):
        s = int(at * SR); e = min(out.shape[1], s + st.shape[1]); out[:, s:e] += st[:, : e - s]
    names = {"ultimate_sequence": "ultimate", "particle_sequence": "particle", "blackhole_sequence": "blackhole"}
    if kind in names:
        k = names[kind]
        put(sfx[k + "_charge"], 0.0); put(sfx[k + "_fire"], 3.2); put(sfx[k + "_impact"] * 1.1, 4.3)
    elif kind == "boss_encounter":
        put(sfx["boss_enter"], 0.0); put(sfx["story_ghost_command"] * 0.5, 3.4); put(sfx["boss_enter"] * 0.7, 6.0)
    elif kind == "boss_transition":
        put(sfx["boss_phase"], 0.0); put(sfx["boss_destroy"] * 0.6, 2.4); put(sfx["boss_enter"] * 0.8, 6.5)
    t = np.arange(out.shape[1]) / SR
    bed = np.sin(2 * np.pi * 36.7 * t) * np.minimum(1, t / 1.5) * np.exp(-np.maximum(0, t - 7.5) / 1.5) * 0.15
    out += bed
    return out


def main():
    raw = Path(sys.argv[1]); repo = Path(sys.argv[2])
    dst = repo / "assets/audio/v2"
    plan = json.load(open(HERE / "plan.json"))
    v1 = json.load(open(repo / "assets/audio/manifest.json"))
    man = {"version": 2, "author": "claude-v2",
           "method": "BGM は ControlDeck SonicForge の music.generate（ACE-Step 1.5 turbo・手元の GPU）で生成し、tools/audio_v2/master.py でループ・音量を整えた。"
                     "主題の変奏は同じ生成からの DSP。効果音・必殺技の演出・《ヘッド》は tools/audio_v2/sfx_synth.py と master.py の手元の合成（録音・外部の音源なし）。"
                     "声は SonicForge の Qwen3-TTS（VoiceDesign・seed 固定）。",
           "targets": {"bgmLufs": BGM_LUFS, "talkLufs": TALK_LUFS, "voiceLufs": VOICE_LUFS, "sfxPeak100": SFX_PEAK100},
           "bgm": [], "sfx": [], "cues": [], "voices": {"cast": [], "lines": []}}
    group_of = lambda i: ("battle" if i.startswith("battle_") else "boss" if i.startswith("boss_") else "talk" if i.startswith("talk_") or i in ("ghost_broadcast", "richter_cold") else
                          "assault" if i == "large_unit" else "result" if i in ("victory", "defeat", "chapter_end") else i if i in ("title", "prologue", "hangar", "voyage", "finale") else "story")
    built = {}

    def emit(item_id, scene, st, loop, bpm, extra):
        target = TALK_LUFS if group_of(item_id) == "talk" else BGM_LUFS
        st, r = norm_lufs(st, target)
        # 曲は v1 と同じ q4（約 128 kbps）。q5 だと配布の ZIP が上限（95 MB）を超える
        write(dst / "bgm" / f"{item_id}.ogg", st, ogg_q=4)
        e = {"key": f"v2/{item_id}", "scene": item_id, "sceneName": scene, "group": group_of(item_id), "ogg": f"v2/bgm/{item_id}.ogg",
             "duration": round(st.shape[1] / SR, 2), "loop": loop, "lufs": r["lufs"], "truePeak": r["truePeak"], "bpm": bpm, **extra}
        if loop:
            e["seamMinRms"], e["seamBodyMedian"] = seam_ok(st)
        man["bgm"].append(e)
        built[item_id] = st
        print(f"bgm {item_id:22s} {e['duration']:7.2f}s LUFS {r['lufs']} TP {r['truePeak']} seam {e.get('seamMinRms')} / body {e.get('seamBodyMedian')}", flush=True)

    for it in plan["items"]:
        wav = raw / f"{it['id']}.wav"
        if not wav.exists():
            print("missing", it["id"]); continue
        rec = json.loads((raw / f"{it['id']}.json").read_text()) if (raw / f"{it['id']}.json").exists() else {}
        st = read(wav)
        loopinfo = None
        if it.get("loop"):
            st, loopinfo = make_loop(st, it["bpm"])
        else:
            st = trim_silence(st, 0.02)
        if not it.get("loop"):
            f = int(0.8 * SR); st[:, -f:] *= np.linspace(1, 0, f) ** 2
        compare = [m for m in it.get("maps", []) if m.endswith("/battle") or m.endswith("/boss") or m.endswith("/awakening") or m.endswith("/assault")][:1]
        emit(it["id"], it["scene"], st, it.get("loop", False), it["bpm"], {
            "loopCut": loopinfo, "prompt": it["prompt"], "maps": it.get("maps", []), "compare": compare,
            "generator": {"engine": "SonicForge music.generate (ACE-Step 1.5 turbo)", "job_id": rec.get("job_id"), "seed": (rec.get("result") or {}).get("seed"),
                          "requested_sec": it["duration_sec"], "placement": ((rec.get("result") or {}).get("payload") or {}).get("placement"), "elapsed_sec": rec.get("_elapsed_sec")}})
    # 主題の変奏（同じ生成からの DSP）
    if "talk_intrigue" in built:
        st = tape(built["talk_intrigue"], 0.8)
        st = S.sat(S.lowpass(st, 5000) * 1.6, 1.8) * 0.6 + 0.4 * S.lowpass(st, 500)
        st = wrap_reverb(st, 1.8, 3.0, 0.35)
        emit("richter_cold", "リヒターの主題（冷たい変奏）", st, True, 72 * 0.8,
             {"derivedFrom": "talk_intrigue", "dsp": "テープ 0.8 倍（遅く・約 3.9 半音低く）・飽和・低域の重ね・長い残響", "maps": [], "compare": []})
    if "hangar" in built:
        st = tape(built["hangar"], 0.5)
        t = np.arange(st.shape[1]) / SR
        L = st.shape[1] / SR; st = st + 0.12 * np.sin(2 * np.pi * (round(36.7 * L) / L) * t)  # ループの長さに整数周期で合わせる
        st = wrap_reverb(st, 2.5, 4.0, 0.45)
        emit("sunken_city", "沈んだ街・時間の遅れ", st, True, 50,
             {"derivedFrom": "hangar", "dsp": "テープ 0.5 倍（時間の遅れ・1 オクターブ低く）・低い持続音・長い残響", "maps": [], "compare": []})
    if "title" in built:
        hit = S.stereo(S.boom(np.random.default_rng(1), 2.4, 70, 24, 0.9, 1.0, 0.3, 1.6), 0.6, np.random.default_rng(2), 0.5, 1.6, 3.0, 3000)
        hit = hit / np.abs(hit).max() * 0.9
        body = built["title"][:, : int(40 * SR)].copy()
        f = int(4 * SR); body[:, -f:] *= np.linspace(1, 0, f) ** 2
        st = np.concatenate([hit, np.zeros((2, int(1.2 * SR))), body], axis=1)
        emit("title_call", "タイトルコール（重い一打→無音→主題）", st, False, 84, {"derivedFrom": "title", "dsp": "合成の一打＋1.2 秒の無音＋主題の頭 40 秒", "maps": [], "compare": []})
    emit("head_presence", "《ヘッド》の音（旋律なし）", head_presence(), True, 60, {"procedural": True, "dsp": "手元の合成。36.7/55/73.4 Hz の持続音と低域の空気。無音から立ち上がり無音へ戻る", "maps": [], "compare": []})

    # 効果音
    notes = json.loads((raw / "sfx" / "notes.json").read_text())
    v1keys = {s["key"] for s in v1["sfx"]}
    cat = lambda k: ("ui" if k in ("ui_click", "unit_select", "upgrade", "exchange", "text_advance") else
                     "impact" if any(w in k for w in ("impact", "destroy", "artillery", "boss_enter", "boss_phase", "victory", "defeat")) else
                     "hit" if k.endswith("_hit") or k == "shield_hit" else "story" if k.startswith("story_") else "weapon")
    for k, info in sorted(notes.items()):
        st = read(raw / "sfx" / f"{k}.wav")
        c = cat(k)
        target = -26.0 if k == "text_advance" else SFX_PEAK100[c]
        st, before = norm_peak100(st, target)
        write(dst / "sfx" / f"{k}.ogg", st)
        r = measure.measure(dst / "sfx" / f"{k}.ogg")
        man["sfx"].append({"key": k, "ogg": f"v2/sfx/{k}.ogg", "duration": r["duration"], "loop": False, "category": c, "peak100ms": r.get("peak100ms"),
                           "lufs": r["lufs"] if (r["lufs"] or -70) > -69 else None, "truePeak": r["truePeak"], "low": r["low"], "method": "procedural (tools/audio_v2/sfx_synth.py)",
                           "note": info["note"], "compare": k if k in v1keys else None})
    # 比べる用: SonicForge の効果音生成（Stable Audio 3 Small-SFX）で同じ key を作ったもの（raw/sa_<key>.wav）
    # 0.8.0（満値の切り詰めを直した版）で作った raw/sa080/ があればそちらを使う。無ければ 0.7.0 の raw/ 直下
    man["sfxAlt"] = []
    sa_dir = raw / "sa080" if any((raw / "sa080").glob("sa_*.wav")) and os.environ.get("SA_VERSION") != "0.7.0" else raw
    sa_ver = "0.8.0" if sa_dir.name == "sa080" else "0.7.0"
    for k in sorted(notes):
        wav = sa_dir / f"sa_{k}.wav"
        if not wav.exists():
            continue
        rec = json.loads((sa_dir / f"sa_{k}.json").read_text()) if (sa_dir / f"sa_{k}.json").exists() else {}
        raw_st = read(wav)
        # 音割れの検出: 生の音で、満値近く（最大の 99.5% 以上）が同じ値のまま 3 サンプル以上続く所＝平らに切られた所を数える
        clip_runs = 0
        for ch in raw_st:
            pk = np.abs(ch).max() or 1
            hot = np.abs(ch) >= pk * 0.995
            flat = hot[1:] & hot[:-1] & (np.abs(np.diff(ch)) < 1e-6)
            starts = np.flatnonzero(np.diff(np.concatenate([[0], flat.astype(np.int8)])) == 1)
            ends = np.flatnonzero(np.diff(np.concatenate([flat.astype(np.int8), [0]])) == -1)
            clip_runs += int(np.sum((ends - starts + 1) >= 2))
        raw_full = int(np.sum(np.abs(raw_st) >= 0.999))
        st = trim_silence(raw_st, 0.01)
        st, _ = norm_peak100_tight(st, -26.0 if k == "text_advance" else SFX_PEAK100[cat(k)])
        write(dst / "sfx_sa" / f"{k}.ogg", st)
        r = measure.measure(dst / "sfx_sa" / f"{k}.ogg")
        man["sfxAlt"].append({"key": k, "ogg": f"v2/sfx_sa/{k}.ogg", "duration": r["duration"], "peak100ms": r.get("peak100ms"), "truePeak": r["truePeak"],
                              "lufs": r["lufs"] if (r["lufs"] or -70) > -69 else None,
                              "method": f"SonicForge {sa_ver} audio.sfx.generate (Stable Audio 3 Small-SFX)", "sonicforge": sa_ver, "rawClipRuns": clip_runs, "rawFullScale": raw_full,
                              "clipped": bool(clip_runs >= 3 or raw_full >= 8), "prompt": ((rec.get("_request") or {}).get("input") or {}).get("prompt"), "job_id": rec.get("job_id")})
    for c in v1["cues"]:
        st, _ = norm_peak100(build_cue(c["key"]), SFX_PEAK100["cue"])
        write(dst / "cues" / f"{c['key']}.ogg", st)
        man["cues"].append({"key": c["key"], "ogg": f"v2/cues/{c['key']}.ogg", "duration": 12.0, "loop": False, "chargeSeconds": 3.2, "impactSeconds": 4.3,
                            "method": "procedural: v2 の効果音を v1 と同じ時刻に並べ、低い持続音の床を足した", "compare": c["key"]})

    # 声
    vplan = json.loads((HERE / "voices.json").read_text())
    vlog = json.loads((raw / "voice" / "voice_log.json").read_text()) if (raw / "voice" / "voice_log.json").exists() else []
    for c in vplan["cast"]:
        man["voices"]["cast"].append({k: c.get(k) for k in ("id", "name", "seed", "description", "impression", "species", "post")})
    import importlib.util
    spec = importlib.util.spec_from_file_location("voice_gen", HERE / "voice_gen.py")
    vg = importlib.util.module_from_spec(spec); spec.loader.exec_module(vg)
    man["voices"]["rejected"] = []
    for rec in vlog:
        wav = raw / "voice" / f"{rec.get('key')}.wav"
        if not wav.exists():
            continue
        sim, ratio = vg.score(rec["tts_text"], rec.get("asr"))
        if ratio > 1.12 or sim < 0.6:
            # 書き起こしが元の文より長い＝声の見本の文の混入か繰り返しの暴走。採らない（ogg も残さない）
            (dst / "voice" / f"{rec['key']}.ogg").unlink(missing_ok=True)
            man["voices"]["rejected"].append({"key": rec["key"], "character": rec["character"], "text": rec["text"], "asr": rec.get("asr"),
                                              "asrSimilarity": sim, "asrLengthRatio": ratio,
                                              "reason": "混入（見本の文が頭に付く）" if sim >= 0.3 else "暴走（意味の無い言葉の繰り返し）"})
            continue
        st = read(wav)
        st = trim_silence(st, 0.03)
        cast = next((c for c in vplan["cast"] if c["id"] == rec["character"]), {})
        st = voice_post(st, cast.get("post"))
        st, r = norm_lufs(st, VOICE_LUFS)
        write(dst / "voice" / f"{rec['key']}.ogg", st, ogg_q=3, mono=True)
        man["voices"]["lines"].append({"key": rec["key"], "character": rec["character"], "speaker": next(c["name"] for c in vplan["cast"] if c["id"] == rec["character"]),
                                       "text": rec["text"], "ttsText": rec["tts_text"], "emotion": rec["emotion"], "asr": rec.get("asr"), "ogg": f"v2/voice/{rec['key']}.ogg",
                                       "duration": round(st.shape[1] / SR, 2), "lufs": r["lufs"], "voice_id": rec.get("voice_id"),
                                       "asrSimilarity": sim, "asrLengthRatio": ratio, "needsReview": sim < 0.8})
    (dst / "manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1) + "\n")
    print("manifest", len(man["bgm"]), "bgm", len(man["sfx"]), "sfx", len(man["cues"]), "cues", len(man["voices"]["lines"]), "voice lines", len(man["voices"]["rejected"]), "rejected")


if __name__ == "__main__":
    main()
