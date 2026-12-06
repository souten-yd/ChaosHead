#!/usr/bin/env python3
"""ChaosHead v2 の効果音を手元で合成する（録音・外部の音源・学習済みモデルを使わない）。

v1（tools/compose_audio.py）は単層の加算・FM 合成で、軽く細い音だった。v2 は 1 つの音を
「アタック（芯の破裂）・ボディ（低域の重さ）・テール（残響と破片）」の 3 層で組み、
サブベースの沈み込み・飽和・合成の残響で重さを出す。決まった seed で毎回同じ音になる。

使い方: python sfx_synth.py <出力ディレクトリ>   （48 kHz ステレオ float の WAV を書く）
"""
import json
import sys
import wave
from pathlib import Path

import numpy as np
from scipy import signal

SR = 48000


def t_axis(dur):
    return np.arange(int(dur * SR)) / SR


def env_exp(dur, decay, attack=0.002):
    t = t_axis(dur)
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    return a * np.exp(-t / decay)


def sweep(f0, f1, dur, curve=4.0, shape="sine"):
    t = t_axis(dur)
    f = f1 + (f0 - f1) * np.exp(-curve * t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    if shape == "saw":
        return 2 * ((ph / (2 * np.pi)) % 1) - 1
    if shape == "square":
        return np.sign(np.sin(ph))
    return np.sin(ph)


def noise(dur, rng):
    return rng.standard_normal(int(dur * SR))


def band(x, lo, hi, order=4):
    lo = max(lo, 10)
    hi = min(hi, SR / 2 - 100)
    sos = signal.butter(order, [lo, hi], btype="band", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def lowpass(x, fc, order=4):
    sos = signal.butter(order, min(fc, SR / 2 - 100), btype="low", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def highpass(x, fc, order=4):
    sos = signal.butter(order, fc, btype="high", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def sweep_filter(x, f0, f1, q=4.0, steps=64):
    """帯域を時間で動かす（レーザーの「ヒュン」・チャージの上昇に使う）。"""
    out = np.zeros_like(x)
    n = len(x)
    edges = np.linspace(0, n, steps + 1).astype(int)
    win = np.hanning(2 * (edges[1] - edges[0]) + 1)
    for i in range(steps):
        fc = f0 * (f1 / f0) ** (i / max(1, steps - 1))
        bw = fc / q
        seg = band(x, fc - bw, fc + bw, 2)
        a, b = max(0, edges[i] - (edges[1] - edges[0])), min(n, edges[i + 1] + (edges[1] - edges[0]))
        w = np.interp(np.arange(a, b), [a, (a + b) / 2, b], [0, 1, 0])
        out[a:b] += seg[a:b] * w
    return out


def fm(carrier, ratio, index, dur, decay):
    t = t_axis(dur)
    mod = index * np.exp(-t / decay) * np.sin(2 * np.pi * carrier * ratio * t)
    return np.sin(2 * np.pi * carrier * t + mod)


def sat(x, drive=2.0):
    return np.tanh(drive * x) / np.tanh(drive)


def pad(x, dur):
    n = int(dur * SR)
    if len(x) >= n:
        return x[:n]
    return np.concatenate([x, np.zeros(n - len(x))])


def mix(*xs):
    n = max(len(x) for x in xs)
    return sum(np.pad(x, (0, n - len(x))) for x in xs)


def at(x, start, total):
    out = np.zeros(int(total * SR))
    s = int(start * SR)
    e = min(len(out), s + len(x))
    out[s:e] += x[: e - s]
    return out


def reverb_ir(length, decay, rng, bright=6000):
    n = int(length * SR)
    t = np.arange(n) / SR
    ir_l = lowpass(rng.standard_normal(n), bright) * np.exp(-t / decay)
    ir_r = lowpass(rng.standard_normal(n), bright) * np.exp(-t / decay)
    ir_l[:int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))
    ir_r[:int(0.017 * SR)] *= np.linspace(0, 1, int(0.017 * SR))
    return ir_l / np.sqrt(np.sum(ir_l ** 2)), ir_r / np.sqrt(np.sum(ir_r ** 2))


def stereo(mono, width=0.0, rng=None, verb=0.0, vdecay=0.6, vlen=2.0, bright=6000, pan=0.0):
    """mono を広げて残響を足す。width はハース効果の遅れ（ms 換算で 0〜1）。"""
    d = int(width * 0.012 * SR)
    left = mono.copy()
    right = np.concatenate([np.zeros(d), mono[: len(mono) - d]]) if d else mono.copy()
    gl, gr = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    out = np.stack([left * gl * 1.414, right * gr * 1.414])
    if verb > 0:
        il, ir = reverb_ir(vlen, vdecay, rng, bright)
        n = len(mono) + len(il)
        wet_l = np.pad(signal.fftconvolve(mono, il), (0, n))[:n]
        wet_r = np.pad(signal.fftconvolve(mono, ir), (0, n))[:n]
        out = np.pad(out, ((0, 0), (0, n - out.shape[1])))
        out[0] += verb * wet_l
        out[1] += verb * wet_r
    return out


def trim_tail(st, thresh_db=-48):
    """後ろの無音を落とし、最後 30 ms を滑らかに閉じる。"""
    mag = np.max(np.abs(st), axis=0)
    peak = mag.max() or 1
    idx = np.where(mag > peak * 10 ** (thresh_db / 20))[0]
    end = min(st.shape[1], (idx[-1] if len(idx) else st.shape[1]) + int(0.03 * SR))
    st = st[:, :end].copy()
    f = min(int(0.03 * SR), end)
    st[:, -f:] *= np.linspace(1, 0, f)
    return st


# ---- 部品（重さの 3 層） -------------------------------------------------

def boom(rng, dur=1.6, f0=120, f1=32, decay=0.45, crack=0.8, debris=0.5, size=1.0):
    """爆発の芯。沈むサブ・破裂のノイズ・破片の散らばり。"""
    body = sweep(f0, f1, dur, 5) * env_exp(dur, decay * size, 0.003)
    hit = band(noise(dur, rng), 200, 5000) * env_exp(dur, 0.05 * size, 0.0005)
    rumble = lowpass(noise(dur, rng), 260) * env_exp(dur, 0.7 * size, 0.02) * 2.5
    t = t_axis(dur)
    deb = band(noise(dur, rng), 1500, 9000) * (rng.random(len(t)) > 0.997) * np.exp(-t / (0.5 * size)) * 6
    return sat(1.2 * body + crack * hit + 0.7 * rumble + debris * lowpass(deb, 7000), 1.8)


def thump(rng, dur=0.5, f0=90, f1=40, decay=0.12):
    return sweep(f0, f1, dur, 6) * env_exp(dur, decay, 0.001)


def metal(rng, dur, base=420, decay=0.35, n=5, gain=1.0):
    t = t_axis(dur)
    x = np.zeros(len(t))
    for i in range(n):
        f = base * (1 + i * 1.37 + rng.random() * 0.3)
        x += np.sin(2 * np.pi * f * t + rng.random() * 6) * np.exp(-t / (decay / (1 + i * 0.4)))
    return gain * x / n


def zap(rng, dur, f0, f1, bright=0.5):
    core = sweep(f0, f1, dur, 3.0, "saw")
    core = lowpass(core, 7000)
    sub = sweep(f0 / 4, f1 / 4, dur, 3.0)
    return sat(0.6 * core + 0.6 * sub + bright * band(noise(dur, rng), 3000, 12000) * env_exp(dur, 0.03), 1.5)


def rise(rng, dur, f0=80, f1=1200, grit=0.4):
    t = t_axis(dur)
    tone = sweep(f0, f1, dur, -2.2) * (t / dur) ** 1.5
    nz = sweep_filter(noise(dur, rng), 200, 6000, 3) * (t / dur) ** 2 * grit
    trem = 0.75 + 0.25 * np.sin(2 * np.pi * (4 + 18 * (t / dur) ** 2) * t)
    sub = np.sin(2 * np.pi * 36 * t) * (t / dur) * 0.6
    return sat((tone + nz) * trem + sub, 1.4)


def growl(rng, dur, f=70, decay=0.8):
    t = t_axis(dur)
    am = 0.55 + 0.45 * np.sin(2 * np.pi * (28 + 6 * np.sin(2 * np.pi * 1.3 * t)) * t)
    src = sweep(f * 1.3, f * 0.8, dur, 1.5, "saw") * am
    form = band(src, 180, 900) * 2 + band(src, 1200, 2600) * 0.8 + lowpass(src, 160)
    nz = band(noise(dur, rng), 300, 3000) * 0.3 * am
    return sat((form + nz) * env_exp(dur, decay, 0.06), 2.2)


def ui_tone(freqs, dur=0.12, decay=0.05, gap=0.0):
    out = np.zeros(int((dur + gap * len(freqs)) * SR) + 10)
    for i, f in enumerate(freqs):
        t = t_axis(dur)
        x = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.01 * t)) * env_exp(dur, decay, 0.002)
        s = int(i * gap * SR)
        out[s:s + len(x)] += x
    return out


# ---- 効果音の一覧（キーは v1 と同じ） --------------------------------------

def build(rng_seed=2186):
    R = lambda k: np.random.default_rng(abs(hash_key(k)) % (2 ** 32))
    S = {}

    def put(key, st, note):
        S[key] = (trim_tail(st), note)

    # 武器（味方の機械）
    r = R("beam_fire"); x = zap(r, 0.6, 2400, 300, 0.6) * env_exp(0.6, 0.22, 0.002) + 0.5 * thump(r, 0.6, 140, 60, 0.08)
    put("beam_fire", stereo(x, 0.4, r, 0.25, 0.25, 0.9), "鋸波の下降とサブの重ね、短い残響")
    r = R("machinegun_burst"); x = np.zeros(int(0.55 * SR))
    for i in range(5):
        shot = band(noise(0.09, r), 300, 7000) * env_exp(0.09, 0.018) * 1.3 + thump(r, 0.09, 160, 70, 0.025) + metal(r, 0.09, 2200, 0.02, 3, 0.4)
        x += at(sat(shot, 2.5), i * 0.085, 0.55)
    put("machinegun_burst", stereo(x, 0.3, r, 0.22, 0.2, 0.7), "5 連射。各弾に機関部の金属音")
    r = R("sword_swing"); x = sweep_filter(noise(0.45, r), 400, 5000, 2.5) * np.hanning(int(0.45 * SR)) * 1.6 + 0.3 * metal(r, 0.45, 1800, 0.3, 4)
    put("sword_swing", stereo(x, 0.6, r, 0.2, 0.25, 0.6), "風切りの帯域の掃引と刃の鳴り")
    r = R("ram_impact"); x = boom(r, 0.9, 150, 45, 0.18, 1.0, 0.2, 0.5) + metal(r, 0.9, 260, 0.5, 6, 0.8)
    put("ram_impact", stereo(x, 0.3, r, 0.3, 0.35, 1.0), "体当たり: 低い打撃と装甲のきしみ")
    r = R("missile_launch"); d = 0.9; x = band(noise(d, r), 200, 3500) * env_exp(d, 0.35, 0.03) * 1.2 + thump(r, d, 110, 45, 0.15) + 0.4 * sweep_filter(noise(d, r), 3000, 600, 3) * env_exp(d, 0.4)
    put("missile_launch", stereo(x, 0.7, r, 0.3, 0.4, 1.2), "噴射の噴き出しとドップラーで下がるシュー音")
    r = R("missile_impact"); put("missile_impact", stereo(boom(r, 1.2, 130, 34, 0.35, 0.9, 0.5, 0.7), 0.5, r, 0.4, 0.6, 1.6), "爆発（中）")
    r = R("rail_fire"); d = 1.4; x = rise(r, 0.35, 300, 3000, 0.3); x = np.concatenate([x * 0.5, sat(zap(r, d - 0.35, 5000, 120, 0.9) * env_exp(d - 0.35, 0.3) + 1.2 * thump(r, d - 0.35, 80, 30, 0.3), 2)])
    put("rail_fire", stereo(x, 0.5, r, 0.35, 0.7, 1.6), "電磁加速の溜め 0.35 秒→重い射出音")
    r = R("shield_on"); d = 0.8; t = t_axis(d); x = sum(np.sin(2 * np.pi * f * t) for f in (220, 330.5, 441, 662)) * (1 - np.exp(-t / 0.08)) * np.exp(-t / 0.5) * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * t)) / 3 + 0.4 * sweep_filter(noise(d, r), 300, 4000, 5) * env_exp(d, 0.3, 0.05)
    put("shield_on", stereo(x, 0.8, r, 0.35, 0.5, 1.2, 9000), "電子の和音が膨らむ・うなり")
    r = R("shield_hit"); d = 0.5; x = metal(r, d, 900, 0.18, 6, 1.2) + 0.6 * thump(r, d, 200, 90, 0.05) + 0.5 * band(noise(d, r), 2000, 9000) * env_exp(d, 0.03)
    put("shield_hit", stereo(x, 0.6, r, 0.35, 0.35, 0.9, 10000), "障壁の弾き: 高いガラスの鳴り")
    r = R("unit_hit"); d = 0.3; x = sat(band(noise(d, r), 400, 6000) * env_exp(d, 0.025) * 1.5 + thump(r, d, 180, 70, 0.04) + 0.4 * metal(r, d, 700, 0.08, 4), 2.5)
    put("unit_hit", stereo(x, 0.2, r, 0.15, 0.2, 0.5), "被弾（小）")
    r = R("unit_destroy"); put("unit_destroy", stereo(boom(r, 1.0, 160, 45, 0.25, 1.1, 0.6, 0.55) + 0.4 * metal(r, 1.0, 330, 0.4, 5), 0.5, r, 0.35, 0.45, 1.2), "撃破（小〜中）: 破裂と破片")
    # 要塞
    r = R("base_hit"); put("base_hit", stereo(boom(r, 1.0, 100, 30, 0.3, 0.6, 0.2, 0.6) + 0.7 * metal(r, 1.0, 180, 0.6, 7), 0.4, r, 0.45, 0.8, 1.6, 4000), "要塞の被弾: 巨大な船体が鳴る")
    r = R("base_destroy"); d = 3.4; x = at(boom(r, 1.6, 140, 30, 0.5, 1.0, 0.6, 1.1), 0, d) + 0.8 * at(boom(r, 1.6, 100, 26, 0.6, 0.6, 0.8, 1.3), 0.45, d) + at(boom(r, 2.4, 80, 22, 0.9, 0.4, 0.9, 1.6), 1.0, d) * 1.1
    put("base_destroy", stereo(sat(x, 1.3), 0.6, r, 0.5, 1.2, 2.6, 3500), "要塞の撃沈: 3 段の連鎖爆発")
    r = R("base_engine"); d = 1.8; t = t_axis(d); x = (sweep(28, 46, d, -2, "saw") * 0.5 + lowpass(noise(d, r), 120) * 2 + 0.3 * np.sin(2 * np.pi * 55 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t))) * np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.4)
    put("base_engine", stereo(lowpass(sat(x, 1.5), 900), 0.7, r, 0.3, 0.6, 1.2, 2500), "主機関の始動: 低いうなりが上がる")
    r = R("base_deploy"); d = 1.2; x = 0.8 * metal(r, d, 140, 0.5, 6) + at(thump(r, 0.6, 90, 40, 0.15), 0.0, d) + at(thump(r, 0.6, 70, 35, 0.2), 0.42, d) + 0.4 * band(noise(d, r), 600, 3000) * env_exp(d, 0.08)
    put("base_deploy", stereo(x, 0.5, r, 0.4, 0.6, 1.4, 4000), "展開: 重い留め具の 2 回の着地")
    r = R("base_artillery"); d = 1.4; x = boom(r, d, 90, 28, 0.35, 1.3, 0.2, 0.8) + 0.4 * metal(r, d, 220, 0.3, 4)
    put("base_artillery", stereo(x, 0.7, r, 0.55, 0.9, 2.2, 3500), "主砲: 腹に来る発砲と遠くへ抜ける反響")
    # 生物
    r = R("organic_beam"); d = 0.8; x = sweep(900, 200, d, 2.5) * (0.6 + 0.4 * np.sin(2 * np.pi * 40 * t_axis(d))) * env_exp(d, 0.3) + 0.5 * band(noise(d, r), 500, 3000) * env_exp(d, 0.2) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * t_axis(d)))
    put("organic_beam", stereo(sat(x, 1.8), 0.6, r, 0.3, 0.4, 1.0), "生体光線: 震える湿った下降音")
    r = R("organic_spore"); d = 0.8; x = np.zeros(int(d * SR))
    for i in range(7):
        x += at(band(noise(0.15, r), 800 + 300 * i, 4000 + 400 * i) * env_exp(0.15, 0.04, 0.01), i * 0.07 + r.random() * 0.03, d)
    x += 0.5 * thump(r, d, 120, 60, 0.1)
    put("organic_spore", stereo(x, 0.9, r, 0.35, 0.4, 1.0), "胞子: 弾ける粒の連なり")
    r = R("organic_claw"); d = 0.45; x = sweep_filter(noise(d, r), 3000, 500, 2) * np.hanning(int(d * SR)) * 1.5 + 0.7 * thump(r, d, 130, 50, 0.07) + 0.3 * growl(r, d, 110, 0.15)
    put("organic_claw", stereo(x, 0.5, r, 0.2, 0.25, 0.6), "爪: 裂く音と鈍い打撃")
    r = R("organic_ram"); d = 0.9; x = boom(r, d, 120, 40, 0.2, 0.6, 0.1, 0.5) + 0.6 * growl(r, d, 80, 0.3)
    put("organic_ram", stereo(x, 0.4, r, 0.3, 0.4, 1.0), "生体の突進: 打撃とうなり")
    r = R("organic_acid"); d = 1.0; t = t_axis(d); x = np.zeros(len(t))
    for i in range(40):
        s = r.random() * 0.8; f = 600 + r.random() * 2500
        x += at(np.sin(2 * np.pi * np.linspace(f, f * 1.8, int(0.03 * SR)) * np.arange(int(0.03 * SR)) / SR) * np.hanning(int(0.03 * SR)), s, d) * 0.5
    x += band(noise(d, r), 2000, 8000) * env_exp(d, 0.5, 0.05) * 0.6
    put("organic_acid", stereo(x, 0.8, r, 0.25, 0.4, 1.0), "酸: 泡立ちと焼ける音")
    r = R("organic_roar"); put("organic_roar", stereo(growl(r, 1.8, 62, 0.9), 0.6, r, 0.45, 0.9, 1.8, 5000), "咆哮: 低いうなりと喉の鳴り")
    r = R("organic_ultimate_fire"); d = 2.2; x = 0.7 * growl(r, d, 55, 1.2) + at(boom(r, 1.6, 110, 30, 0.5, 0.8, 0.3, 1.0), 0.5, d) + 0.5 * sweep(1200, 150, d, 2) * env_exp(d, 0.8, 0.4)
    put("organic_ultimate_fire", stereo(sat(x, 1.5), 0.7, r, 0.5, 1.0, 2.2), "生体の必殺: 咆哮から放出")
    r = R("organic_hit"); d = 0.5; x = 0.8 * thump(r, d, 150, 60, 0.06) + band(noise(d, r), 300, 2500) * env_exp(d, 0.05) + 0.3 * growl(r, d, 140, 0.1)
    put("organic_hit", stereo(x, 0.3, r, 0.2, 0.25, 0.6), "生体の被弾: 湿った打撃")
    r = R("organic_destroy"); d = 1.4; x = boom(r, d, 120, 35, 0.35, 0.6, 0.3, 0.8) + 0.6 * growl(r, d, 90, 0.4) + band(noise(d, r), 400, 3000) * env_exp(d, 0.4, 0.05) * 0.5
    put("organic_destroy", stereo(x, 0.5, r, 0.4, 0.6, 1.4), "生体の撃破: 断末魔と崩れ")
    # 大型機・ボス
    r = R("boss_enter"); d = 3.4; t = t_axis(d); horn = (sweep(55, 52, d, 1, "saw") + 0.7 * sweep(82.5, 78, d, 1, "saw") + 0.5 * sweep(110, 104, d, 1, "saw")) * np.minimum(1, t / 0.6) * np.exp(-np.maximum(0, t - 2.2) / 0.5)
    x = lowpass(horn, 1400) * 0.8 + at(boom(r, 2.0, 80, 24, 0.8, 0.5, 0.4, 1.4), 0.0, d) + 0.4 * metal(r, d, 110, 1.5, 6)
    put("boss_enter", stereo(sat(x, 1.6), 0.7, r, 0.5, 1.4, 2.8, 3000), "大型機接近: 警笛のような低い金管と地鳴り")
    r = R("boss_phase"); d = 2.6; x = rise(r, 1.4, 50, 900, 0.6); x = np.concatenate([x, np.zeros(int((d - 1.4) * SR))]) + at(boom(r, 1.2, 140, 30, 0.4, 1.2, 0.5, 1.0), 1.4, d)
    put("boss_phase", stereo(x, 0.6, r, 0.5, 1.0, 2.2), "第二形態: 上昇から破裂")
    r = R("boss_hit"); d = 0.7; x = boom(r, d, 120, 50, 0.15, 1.0, 0.2, 0.4) + 0.8 * metal(r, d, 160, 0.4, 7)
    put("boss_hit", stereo(x, 0.4, r, 0.35, 0.5, 1.0, 4000), "大型機の被弾: 重装甲の鈍い鳴り")
    r = R("boss_destroy"); d = 4.2; x = sum(at(boom(r, 1.8, 140 - 20 * i, 28, 0.5 + 0.2 * i, 0.9, 0.7, 1.0 + 0.3 * i), s, d) * g for i, (s, g) in enumerate([(0, 0.9), (0.35, 0.7), (0.8, 0.8), (1.5, 1.2)]))
    put("boss_destroy", stereo(sat(x, 1.3), 0.7, r, 0.55, 1.6, 3.2, 3000), "大型機の撃破: 4 段の連鎖と長い余韻")
    # 必殺技（チャージ 3.2 秒・発射・着弾。v1 の時刻に合わせる）
    for kind, f1, col in (("ultimate", 1500, 0.4), ("particle", 2600, 0.7), ("blackhole", 400, 0.2)):
        r = R(kind + "_charge"); x = rise(r, 3.2, 60, f1, col)
        if kind == "blackhole":
            x = 0.6 * x + 0.8 * sweep(200, 25, 3.2, -1.5) * np.linspace(0.1, 1, int(3.2 * SR))
        put(kind + "_charge", stereo(x, 0.8, r, 0.35, 0.8, 1.6), "チャージ 3.2 秒: 上昇とうなりの加速")
        r = R(kind + "_fire"); d = 1.8
        if kind == "blackhole":
            x = sweep(30, 18, d, 1) * env_exp(d, 1.2, 0.05) * 1.5 + 0.6 * sweep_filter(noise(d, r), 4000, 80, 3) * env_exp(d, 0.9, 0.02)
        else:
            x = zap(r, d, f1 * 2, 90, 1.0) * env_exp(d, 0.6, 0.002) + 1.3 * thump(r, d, 100, 28, 0.4)
        put(kind + "_fire", stereo(sat(x, 1.8), 0.8, r, 0.45, 1.0, 2.0), "発射")
        r = R(kind + "_impact"); d = 3.0 if kind == "blackhole" else 2.2
        x = boom(r, d, 150, 22, 0.8, 1.2, 0.8, 1.5)
        if kind == "blackhole":
            x = x * 0.7 + sweep(60, 15, d, -1) * np.linspace(0, 1, int(d * SR)) ** 2 * np.exp(-np.maximum(0, t_axis(d) - 2.2) / 0.2) * 1.2
        put(kind + "_impact", stereo(sat(x, 1.4), 0.8, r, 0.6, 1.6, 3.2, 3000), "着弾: 最大の爆発と長い余韻")
    # UI
    put("ui_click", stereo(mix(ui_tone([1320], 0.08, 0.02), 0.3 * thump(R("ui"), 0.08, 300, 150, 0.01)), 0, None), "UI: 短い澄んだクリック")
    put("unit_select", stereo(ui_tone([880, 1320], 0.1, 0.04, 0.05), 0.2, None), "選択: 2 音の上行")
    r = R("upgrade"); put("upgrade", stereo(mix(ui_tone([587, 740, 880, 1175], 0.35, 0.15, 0.08), 0.2 * metal(r, 0.6, 2000, 0.3, 3)), 0.4, r, 0.3, 0.5, 1.0, 9000), "強化: D 長調の上行アルペジオ（主題の調）")
    r = R("exchange"); x = mix(ui_tone([1175, 880], 0.3, 0.1, 0.1), at(metal(r, 0.6, 1400, 0.25, 4, 0.8), 0.2, 0.9))
    put("exchange", stereo(x, 0.4, r, 0.3, 0.5, 1.0, 9000), "交換: 硬貨のような金属音")
    r = R("victory"); t = t_axis(1.8); x = sum(np.sin(2 * np.pi * f * t) * np.minimum(1, t / 0.02) * np.exp(-t / 0.9) for f in (293.7, 370, 440, 587.3)) / 3 + at(ui_tone([587.3, 880], 0.4, 0.2, 0.15), 0, 1.8)[:int(1.8 * SR)]
    put("victory", stereo(sat(x, 1.2), 0.6, r, 0.4, 0.8, 1.6), "勝利の短い和音（D 長調）")
    r = R("defeat"); t = t_axis(1.8); x = sum(np.sin(2 * np.pi * f * t) * np.minimum(1, t / 0.05) * np.exp(-t / 0.8) for f in (146.8, 174.6, 207.7)) / 2 + 0.6 * thump(r, 1.8, 80, 30, 0.4)
    put("defeat", stereo(x, 0.6, r, 0.45, 1.0, 1.8, 3000), "敗北: 減和音の沈み")
    # ---- 物語専用（STORY_MOOD.md の効果音の候補） ----
    r = R("lever_manual"); d = 1.3; x = at(metal(r, 0.5, 190, 0.25, 6, 1.2) + 0.8 * thump(r, 0.5, 110, 50, 0.08), 0, d) + at(metal(r, 0.7, 150, 0.4, 7, 1.4) + thump(r, 0.7, 90, 38, 0.15) + 0.4 * band(noise(0.7, r), 500, 3000) * env_exp(0.7, 0.04), 0.55, d)
    put("story_lever", stereo(x, 0.4, r, 0.4, 0.6, 1.2, 4000), "手動開閉器: 重い金属のレバーを二段で倒す")
    r = R("fortress_tracks"); d = 4.0; t = t_axis(d); clank = np.zeros(len(t))
    for i in range(int(d / 0.21)):
        clank += at(metal(r, 0.15, 240 + r.random() * 60, 0.06, 4, 0.8) + 0.6 * thump(r, 0.15, 90, 50, 0.04), i * 0.21, d)
    x = (clank + 1.6 * lowpass(noise(d, r), 140) + 0.3 * sweep(30, 38, d, -1, "saw")) * np.minimum(1, t / 0.8) * np.minimum(1, (d - t) / 0.6)
    put("story_tracks", stereo(sat(x, 1.4), 0.6, r, 0.3, 0.6, 1.2, 3000), "灰梟の履帯: 巨大な履帯の連なり")
    r = R("reactor_ignite"); d = 3.6; x = mix(0.6 * rise(r, 1.6, 30, 220, 0.5), at(boom(r, 2.0, 70, 26, 0.9, 0.3, 0.1, 1.4), 1.6, d) + at(lowpass(sweep(36, 52, 2.0, -1, "saw"), 400) * env_exp(2.0, 1.5, 0.3), 1.6, d))
    put("story_reactor", stereo(sat(x, 1.5), 0.6, r, 0.45, 1.0, 2.2, 2500), "炉の点火: 溜め→低い着火→うなりの定常")
    r = R("mess_pot"); d = 1.6; x = sum(at(metal(r, 0.6, 520 + 200 * r.random(), 0.25, 5, 0.9), s, d) for s in (0, 0.33, 0.52, 0.95)) + band(noise(d, r), 1500, 6000) * 0.08
    put("story_mess", stereo(x, 0.6, r, 0.35, 0.5, 1.0, 9000), "食堂の鍋と配膳: 金属の器の軽い当たり")
    r = R("radio_tune"); d = 1.8; t = t_axis(d); x = band(noise(d, r), 300, 3400) * (0.5 + 0.5 * (r.random(len(t)) > 0.92)) * 0.6 + 0.4 * np.sin(2 * np.pi * np.cumsum(900 + 700 * np.sin(2 * np.pi * 0.7 * t)) / SR) * (t < 1.2) + 0.3 * np.sin(2 * np.pi * 1000 * t) * (t > 1.3)
    put("story_radio", stereo(x * np.minimum(1, (d - t) / 0.2), 0.1, r, 0.1, 0.2, 0.4), "ミラの放送: 雑音と周波数合わせ（同調して澄む）")
    # 亡霊命令（銅の二重の輪）: 毎回同じ。下降 2 音＋二重の輪の金属のうなり。乱数を使わない
    d = 0.9; t = t_axis(d); x = (np.sin(2 * np.pi * 1244.5 * t) * (t < 0.14) + np.sin(2 * np.pi * 932.3 * t) * ((t > 0.16) & (t < 0.34))) * 0.6 + (np.sin(2 * np.pi * 622.3 * t) + np.sin(2 * np.pi * 627.5 * t)) * np.exp(-np.maximum(0, t - 0.16) / 0.25) * (t > 0.16) * 0.5
    put("story_ghost_command", stereo(x * np.minimum(1, t / 0.003), 0.3, np.random.default_rng(1), 0.2, 0.3, 0.6, 8000), "亡霊命令（銅色の二重の輪）: 毎回同じ電子音。覚えさせるための固定の合図")
    r = R("time_dilation"); d = 3.5; t = t_axis(d); f = 440 * (0.25 ** (t / d)); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.6 + 0.4 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR) * 0.6
    x = lowpass(x, 3000) * np.minimum(1, t / 0.05) * np.exp(-t / 2.5) + 0.5 * lowpass(noise(d, r), 90) * (t / d)
    put("story_time_dilation", stereo(x, 0.8, r, 0.5, 1.4, 2.5, 3000), "重力の井戸・時間の遅れ: 音程が下がりながら伸びる")
    r = R("charon_wheel"); d = 3.0; t = t_axis(d); x = sat((sweep(40, 70, d, -1, "saw") * (0.6 + 0.4 * np.sin(2 * np.pi * 6 * t)) + 0.5 * lowpass(noise(d, r), 200)) * np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.5), 2.0)
    put("story_charon_wheel", stereo(lowpass(x, 1200), 0.7, r, 0.4, 0.8, 1.6, 2500, pan=-0.3), "カロンの片側の重力輪の唸り（左に寄せる）")
    r = R("charon_anchor"); d = 1.5; x = mix(zap(r, 0.4, 900, 120, 0.3) * env_exp(0.4, 0.15), at(metal(r, 0.8, 300, 0.4, 6, 1.2) + boom(r, 0.8, 120, 40, 0.15, 0.8, 0.2, 0.5), 0.55, d))
    put("story_charon_anchor", stereo(x, 0.5, r, 0.4, 0.6, 1.4, 4000), "カロンの錨の射出と食い込み")
    r = R("hatch_open"); d = 2.0; t = t_axis(d); x = 0.6 * sweep_filter(noise(d, r), 300, 1500, 4) * np.minimum(1, t / 0.2) * np.exp(-t / 1.2) + at(metal(r, 0.8, 130, 0.5, 6), 1.2, d) + at(thump(r, 0.8, 80, 36, 0.2), 1.2, d)
    put("story_hatch_open", stereo(x, 0.5, r, 0.45, 0.8, 1.6, 3000), "帰還口が開く: 空気の抜けと重い戸の着地")
    r = R("hatch_fail"); d = 1.6; x = sum(at(metal(r, 0.3, 160, 0.15, 5, 1.0) + 0.6 * thump(r, 0.3, 100, 60, 0.05), s, d) for s in (0, 0.35, 0.7)) + at(ui_tone([220, 207.7], 0.3, 0.2, 0.25), 1.0, d)[:int(d * SR)] * 0.5
    put("story_hatch_fail", stereo(x, 0.4, r, 0.3, 0.5, 1.0, 4000), "帰還口が開かない: 3 回の空振りと低い拒否音")
    # はい／いいえ の答え（ガラスの和音。はい＝上行して長三和音に開く、いいえ＝下行して空虚五度で閉じる）
    def glass(fs, dur=2.4):
        tt = t_axis(dur); y = np.zeros(len(tt))
        for i, ff in enumerate(fs):
            st0 = i * 0.12; y += at(sum(np.sin(2 * np.pi * ff * h * t_axis(dur - st0)) * np.exp(-t_axis(dur - st0) / (1.2 / h)) / h for h in (1, 2.76, 5.4)), st0, dur)[:len(tt)]
        return y / len(fs)
    put("story_answer_yes", stereo(glass([587.3, 740, 880, 1174.7]), 0.6, R("yes"), 0.5, 1.2, 2.4, 10000), "「はい」: ガラスの和音が上行して開く")
    put("story_answer_no", stereo(glass([880, 587.3, 440, 293.7]), 0.6, R("no"), 0.5, 1.2, 2.4, 10000), "「いいえ」: ガラスの和音が下行し空虚五度で閉じる")
    r = R("text_advance"); put("text_advance", stereo(mix(ui_tone([1760], 0.05, 0.012), 0.15 * band(noise(0.05, r), 2000, 8000) * env_exp(0.05, 0.005)), 0, None), "会話の送り: ごく小さな澄んだ刻み")
    return S


def hash_key(k):
    h = 2166136261
    for ch in k.encode():
        h = ((h ^ ch) * 16777619) & 0xFFFFFFFF
    return h


def write_wav(path, st):
    st = np.clip(st, -1, 1)
    pcm = (st.T * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


# 鳴らす頻度の高い音は短く切る（エンジンは効果音の長さだけ BGM を下げ、同時 8 声で古い音を止めるため、尾が長いと戦闘が濁る）
CAPS = {"beam_fire": 0.8, "machinegun_burst": 0.75, "sword_swing": 0.6, "ram_impact": 0.9, "missile_launch": 1.0, "missile_impact": 1.4,
        "rail_fire": 1.5, "shield_on": 1.0, "shield_hit": 0.6, "unit_hit": 0.4, "unit_destroy": 1.3, "base_hit": 1.4,
        "organic_beam": 0.9, "organic_spore": 0.9, "organic_claw": 0.6, "organic_ram": 1.0, "organic_acid": 1.1, "organic_hit": 0.5,
        "organic_destroy": 1.6, "boss_hit": 0.9, "ui_click": 0.1, "unit_select": 0.2, "upgrade": 1.0, "exchange": 1.2, "text_advance": 0.06}


def cap(st, sec):
    n = int(sec * SR)
    if st.shape[1] <= n:
        return st
    st = st[:, :n].copy()
    f = int(n * 0.3)
    st[:, -f:] *= np.linspace(1, 0, f) ** 2
    return st


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    notes = {}
    for key, (st, note) in build().items():
        if key in CAPS:
            st = cap(st, CAPS[key])
        st = st / (np.max(np.abs(st)) or 1) * 0.89  # 仮の正規化（音量は後で LUFS でそろえる）
        write_wav(out / f"{key}.wav", st)
        notes[key] = {"note": note, "duration": round(st.shape[1] / SR, 3)}
    (out / "notes.json").write_text(json.dumps(notes, ensure_ascii=False, indent=1))
    print(len(notes), "sfx")


if __name__ == "__main__":
    main()
