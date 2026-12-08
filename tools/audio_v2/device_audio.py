#!/usr/bin/env python3
"""機器（CoreS3 の SD・StopWatch の HTTP）の音を、音 v2（assets/audio/v2）から作る。

機器の決まり（runtime/AssetFormat.h・ChaosHead/AudioBank.h）は v1 のまま変えない:
- WAV は PCM・モノラル・16 kHz・16 bit だけ。
- BGM の枠は「勢力 12 × 役 5（frontier・battle・assault・boss・awakening）＝ 60」。id は 勢力の番号×5＋役。
- 効果音は v1 と同じ 44 の key を v1 と同じ並び（= soundId）で置く。物語専用の 14（story_*・text_advance）は
  ファームが鳴らさないので入れない（入れると PSRAM の 2 MB の置き場と StopWatch の取り寄せが増えるだけ）。
- cue（必殺技・大型機の 12 秒の演出）は v1 と同じ 5 本・同じ並び。

大きさの決まり（RAM を増やさない）:
- StopWatch は曲を丸ごと PSRAM に持つ（kTrackBudget 1800 KB に 戦闘曲＋ボス曲＋物語の曲 1 つ）。
  だから 1 曲は 614,400 バイト（19.2 秒）以下。v2 の曲（45〜72 秒）から、拍に合わせた 19 秒以下のループを切り出す。
- 効果音の合計は v1 の合計（1,876,392 バイト）以下。置き場 2 MB と StopWatch の取り寄せの量を増やさない。
  key ごとの長さの上限は max(v1 の長さ, C)（溜め・発射の長さはファームの演出の時間に合わせてあるので v1 より短くしない）。
  C は合計が v1 以下になる最大の値（0.05 秒刻み）。
- 1 曲を勢力・役の複数の枠が使うとき（manifest の maps）、SD のファイルは 1 つで、枠ごとの記録が同じ path を指す。

勢力 × 役 と v2 の曲の対応は manifest.json の bgm[].maps（ブラウザ版の tools/audio_v2/catalog.py と同じ）に従う。
効果音の音源は sfx_pick.json（stable_audio＝sfx_sa/・synth＝sfx/）に従う（catalog.py と同じ規則。clipped は synth へ戻す）。

小さなスピーカー（低域はほぼ出ない）向けの加工（device_pack.py の案のまま）:
- 120 Hz 未満を切る。低域を飽和させた倍音（150〜600 Hz）を足して重さを感じさせる。
- 音量は v1 にそろえる（BGM は RMS を v1 の BGM の中央値へ。効果音・cue は全体に同じ利得をかけて v1 のピークの中央値へ。
  v2 の key ごとの音量の差は保つ）。ピークは -1 dBFS を超えない。

2 段に分ける:
- plan（numpy が要る・決めた結果を残す）: ループの切り出し位置・効果音の長さ・利得を決めて assets/audio/v2/device.json に書く（コミットする）。
    python3 tools/audio_v2/device_audio.py plan
- render（build_runtime_pack.py が呼ぶ。numpy と ffmpeg）: device.json どおりに WAV を作る。同じ中身は .runtime/audio-device/ に置いて使い回す。
    python3 tools/audio_v2/device_audio.py render <out_dir>
加工を変えたら RECIPE を上げて plan を作り直す。v2 の ogg を作り直したときも plan を作り直す（render が sha256 の違いで止める）。
"""
import hashlib
import io
import json
import subprocess
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / '.runtime/audio-device'

RECIPE = 'device-v2.1'
SR = 16000
ROLES = ['frontier', 'battle', 'assault', 'boss', 'awakening']
TRACK_MAX_BYTES = 614400          # AudioBank の kTrackBudget（1800 KB）の 1/3: 戦闘曲＋ボス曲＋物語の曲 1 つ
LOOP_MAX_SEC = 19.0
LOOP_MIN_SEC = 12.0
CEILING = 10 ** (-1 / 20)         # -1 dBFS
WAV_HEADER = 44


# ---------- 共通（render でも使う。numpy は関数の中で読む） ----------

def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def decode(ogg):
    import numpy as np
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(ogg), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, '<f4').astype(np.float64)


def ffilter(x, af):
    """ffmpeg の線形フィルタ（scipy を使わない）。モノラル 16 kHz の f32 を通す。"""
    import numpy as np
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', af,
                          '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], input=x.astype('<f4').tobytes(), capture_output=True, check=True).stdout
    y = np.frombuffer(raw, '<f4').astype(np.float64)
    assert len(y) == len(x), (len(y), len(x))
    return y


def small_speaker(x):
    """120 Hz 未満を切り、低域を飽和させた倍音（150〜600 Hz）を足す。"""
    import numpy as np
    peak = np.abs(x).max() or 1.0
    low = ffilter(x, 'lowpass=f=140:p=2,lowpass=f=140:p=2')
    harm = ffilter(np.tanh(4 * low / (np.abs(low).max() or 1.0)), 'highpass=f=150:p=2,lowpass=f=600:p=2')
    return ffilter(x, 'highpass=f=120:p=2') + 0.35 * harm * peak


def cyclic(x):
    """ループする曲を 3 周つないで加工し、真ん中の 1 周を返す（フィルタの立ち上がりを継ぎ目に残さない）。"""
    import numpy as np
    n = len(x)
    return small_speaker(np.concatenate([x, x, x]))[n:2 * n]


def soft_ceiling(y, knee=0.8):
    """knee を超えた所だけ tanh で丸めて -1 dBFS で止める（大半の標本は触らない）。"""
    import numpy as np
    a = np.abs(y)
    over = a > knee
    room = CEILING - knee
    y = y.copy()
    y[over] = np.sign(y[over]) * (knee + room * np.tanh((a[over] - knee) / room))
    return y


def loop_excerpt(p, start, length, xf):
    """ループの曲 p（1 周）から start に始まる length 標本のループを切る。尻の後ろ xf 標本を頭へ等電力で重ねる。"""
    import numpy as np
    idx = (start + np.arange(length + xf)) % len(p)
    seg = p[idx]
    t = np.linspace(0, np.pi / 2, xf)
    out = seg[:length].copy()
    out[:xf] = seg[:xf] * np.sin(t) + seg[length:length + xf] * np.cos(t)
    return out


def sfx_shape(x, samples, fade):
    import numpy as np
    y = x[:samples].copy()
    if len(y) < samples:  # ffmpeg の版で復号の長さが 1 標本ずれても、device.json の長さにそろえる
        y = np.concatenate([y, np.zeros(samples - len(y))])
    if fade:
        y[-fade:] *= np.linspace(1, 0, fade) ** 2
    f = min(len(y), 32)  # 頭の 2 ms（直流の段差でぷつっと鳴らさない）
    y[:f] *= np.linspace(0, 1, f)
    return y


def wav_bytes(y):
    import numpy as np
    b = io.BytesIO()
    with wave.open(b, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).round().astype('<i2').tobytes())
    return b.getvalue()


# ---------- 対応（numpy 不要。試験からも使う） ----------

def sources(root=ROOT):
    """v2 の manifest・sfx_pick と v1 の manifest（key と並び・長さ）から、機器の枠と音源の対応を作る。"""
    audio = root / 'assets/audio'
    v2 = json.loads((audio / 'v2/manifest.json').read_text())
    v1 = json.loads((audio / 'manifest.json').read_text())
    pick = json.loads((audio / 'v2/sfx_pick.json').read_text())['pick']
    factions = json.loads((root / 'runtime/catalog.json').read_text())['factions']
    slots = {}
    for t in v2['bgm']:
        for m in t.get('maps', []):
            faction, _, role = m.partition('/')
            sid = factions.index(faction) * 5 + ROLES.index(role)
            assert sid not in slots, ('2 曲が同じ枠を指す', m)
            slots[sid] = dict(id=sid, faction=faction, role=role, scene=t['scene'])
    tracks = {t['scene']: t for t in v2['bgm']}
    alt = {s['key']: s for s in v2.get('sfxAlt', [])}
    syn = {s['key']: s for s in v2['sfx']}
    sfx = []
    for i, s in enumerate(v1['sfx']):
        k = s['key']
        use_alt = pick.get(k) == 'stable_audio' and k in alt and not alt[k].get('clipped')
        src = alt[k] if use_alt else syn[k]
        sfx.append(dict(id=i, key=k, source='stable_audio' if use_alt else 'synth', ogg=src['ogg'], v1Duration=s['duration']))
    v2cues = {c['key']: c for c in v2['cues']}
    cues = [dict(id=i, key=c['key'], ogg=v2cues[c['key']]['ogg']) for i, c in enumerate(v1['cues'])]
    return dict(slots=[slots[k] for k in sorted(slots)], tracks=tracks, sfx=sfx, cues=cues, v1=v1, factions=factions)


# ---------- plan ----------

def _spec(x, i, n):
    import numpy as np
    m = np.abs(np.fft.rfft(x[i:i + n] * np.hanning(n)))
    edges = np.unique(np.geomspace(2, len(m) - 1, 40).astype(int))
    v = np.log1p(np.add.reduceat(m, edges))
    return v / (np.linalg.norm(v) or 1)


def seam_ratio(y):
    """継ぎ目をまたいだ 1 秒の最小 50 ms RMS と、曲の中 40 か所の同じ量の中央値の比（1 に近いほど穴が無い）。master.py の seam_ok と同じ考え。"""
    import numpy as np
    n = len(y); w = SR // 2; blk = SR // 20
    rms = np.sqrt(np.mean(y ** 2)) or 1e-9

    def metric(p):
        seg = np.roll(y, -p + w)[:2 * w]
        return min(np.sqrt(np.mean(seg[i:i + blk] ** 2)) for i in range(0, 2 * w - blk, blk)) / rms
    body = float(np.median([metric(p) for p in np.linspace(w, n - w, 40).astype(int)]))
    return float(metric(0)) / (body or 1e-9)


def plan_loop(p, bpm):
    """拍に合わせた 19 秒以下のループを、曲（1 周）の中から選ぶ。

    長さ: 小節（4 拍）の整数倍で 19 秒以下の最大。12 秒に満たなければ 2 拍刻み。
    始まり: 1 拍ごとの候補のうち、始まりと終わりの 1 拍の音色（対数帯域のスペクトル）と音量が近く、
    その区間がしっかり鳴っている（曲全体の RMS 以上）ものを上位 8 つ選び、±20 ms で波形を合わせて実際に重ね、継ぎ目の RMS で決める。
    """
    import numpy as np
    n = len(p)
    beat = 60.0 / bpm
    unit = 4
    k = int(LOOP_MAX_SEC / (unit * beat))
    if k * unit * beat < LOOP_MIN_SEC:
        unit = 2; k = int(LOOP_MAX_SEC / (unit * beat))
    length = int(round(k * unit * beat * SR))
    xf = int(min(beat, 0.5) * SR)
    max_samples = (TRACK_MAX_BYTES - WAV_HEADER) // 2
    r = int(0.02 * SR)
    assert length + r <= max_samples
    wrap = np.concatenate([p, p[:length + 2 * xf + SR]])
    total_rms = np.sqrt(np.mean(p ** 2)) or 1e-9
    c = np.cumsum(np.concatenate([[0], wrap ** 2]))
    seg_rms = lambda i, m: float(np.sqrt(max(c[i + m] - c[i], 0) / m) + 1e-9)
    bs = int(beat * SR)
    cands = []
    for a in range(0, n, bs):
        sa, sb = _spec(wrap, a, xf), _spec(wrap, a + length, xf)
        score = float(sa @ sb) - 0.3 * abs(np.log(seg_rms(a, xf) / seg_rms(a + length, xf))) + 0.3 * min(seg_rms(a, length) / total_rms, 1.0)
        cands.append((score, a))
    cands.sort(reverse=True)
    best = None
    for score, a in cands[:8]:
        ref = wrap[a:a + int(0.04 * SR)]
        d = max((float(np.dot(ref, wrap[a + length + d:a + length + d + len(ref)])), d) for d in range(-r, r + 1, 2))[1]
        ln = length + d
        ratio = seam_ratio(loop_excerpt(p, a, ln, xf))
        quality = min(ratio, 1.0) + 0.05 * score
        if best is None or quality > best[0]:
            best = (quality, dict(start=int(a), length=int(ln), crossfade=xf, beats=k * unit, similarity=round(score, 3), seamRatio=round(ratio, 3)))
    return best[1]


def plan(root=ROOT):
    import numpy as np
    audio = root / 'assets/audio'
    src = sources(root)
    v1 = src['v1']
    db = lambda v: 20 * np.log10(max(v, 1e-12))
    v1_bgm_rms = float(np.median([t['rmsDbfs'] for t in v1['bgm']]))
    v1_sfx_peak = float(np.median([s['peakDbfs'] for s in v1['sfx']]))
    v1_cue_peak = float(np.median([s['peakDbfs'] for s in v1['cues']]))
    out = dict(recipe=RECIPE, format='PCM S16LE 16000 Hz mono WAV',
               rule='tools/audio_v2/device_audio.py の説明を見る。勢力×役は v2 manifest の maps、効果音は sfx_pick.json、key と並びは v1。',
               target=dict(bgmRmsDbfs=round(v1_bgm_rms, 2), sfxMedianPeakDbfs=round(v1_sfx_peak, 2), cueMedianPeakDbfs=round(v1_cue_peak, 2), trackMaxBytes=TRACK_MAX_BYTES),
               bgm=dict(slots=src['slots'], tracks={}), sfx=[], cues=[])
    for scene in sorted({s['scene'] for s in src['slots']}):
        t = src['tracks'][scene]
        x = decode(audio / t['ogg'])
        p = cyclic(x)
        lp = plan_loop(p, t['bpm'])
        y = loop_excerpt(p, lp['start'], lp['length'], lp['crossfade'])
        gain = v1_bgm_rms - db(np.sqrt(np.mean(y ** 2)))
        y2 = soft_ceiling(y * 10 ** (gain / 20))
        out['bgm']['tracks'][scene] = dict(ogg=t['ogg'], oggSha256=sha256(audio / t['ogg']), bpm=t['bpm'], sourceSeconds=round(len(x) / SR, 2),
                                           seconds=round(lp['length'] / SR, 3), **lp, gainDb=round(gain, 2),
                                           peakDbfs=round(db(np.abs(y2).max()), 2), bytes=WAV_HEADER + 2 * lp['length'])
        print(f"bgm {scene:22s} {len(x)/SR:6.1f}s -> {lp['length']/SR:5.2f}s ({lp['beats']} 拍) seam {lp['seamRatio']:.2f} gain {gain:+.1f} dB", flush=True)
    # 効果音: 小さなスピーカーの加工 → 尻の無音（ピークの -45 dB 未満）を詰める → 長さの上限 → 全体の利得
    proc, eff = {}, {}
    for s in src['sfx']:
        y = small_speaker(decode(audio / s['ogg']))
        a = np.abs(y)
        eff[s['key']] = int(np.where(a > a.max() * 10 ** (-45 / 20))[0][-1]) + 1
        proc[s['key']] = y
    budget = sum(WAV_HEADER + int(round(s['duration'] * SR)) * 2 for s in v1['sfx'])
    caps = lambda C: {s['key']: min(eff[s['key']], int(max(s['v1Duration'], C) * SR)) for s in src['sfx']}
    C = 3.0
    while C > 0.3 and sum(WAV_HEADER + 2 * n for n in caps(C).values()) > budget:
        C = round(C - 0.05, 2)
    cap = caps(C)
    shaped = {}
    for s in src['sfx']:
        n = cap[s['key']]
        fade = min(n // 4, SR // 4) if n < eff[s['key']] else min(n // 10, int(0.01 * SR))
        shaped[s['key']] = (sfx_shape(proc[s['key']], n, fade), n, fade)
    g = v1_sfx_peak - float(np.median([db(np.abs(y).max()) for y, _, _ in shaped.values()]))
    for s in src['sfx']:
        y, n, fade = shaped[s['key']]
        gain = min(g, db(CEILING) - db(np.abs(y).max()))
        out['sfx'].append(dict(id=s['id'], key=s['key'], source=s['source'], ogg=s['ogg'], oggSha256=sha256(audio / s['ogg']),
                               samples=int(n), fade=int(fade), seconds=round(n / SR, 3), sourceSeconds=round(eff[s['key']] / SR, 3),
                               v1Seconds=s['v1Duration'], gainDb=round(gain, 2), bytes=WAV_HEADER + 2 * int(n)))
    out['target']['sfxLengthFloorSeconds'] = C
    out['target']['sfxBudgetBytes'] = budget
    cue_y = {c['key']: small_speaker(decode(audio / c['ogg'])) for c in src['cues']}
    g = v1_cue_peak - float(np.median([db(np.abs(y).max()) for y in cue_y.values()]))
    for c in src['cues']:
        y = cue_y[c['key']]
        n = len(y)
        gain = min(g, db(CEILING) - db(np.abs(y).max()))
        out['cues'].append(dict(id=c['id'], key=c['key'], ogg=c['ogg'], oggSha256=sha256(audio / c['ogg']), samples=n, fade=int(0.05 * SR),
                                seconds=round(n / SR, 3), gainDb=round(gain, 2), bytes=WAV_HEADER + 2 * n))
    t = out['totals'] = dict(bgmFiles=len(out['bgm']['tracks']), bgmSlots=len(out['bgm']['slots']),
                             bgmBytes=sum(v['bytes'] for v in out['bgm']['tracks'].values()),
                             sfx=len(out['sfx']), sfxBytes=sum(s['bytes'] for s in out['sfx']),
                             cues=len(out['cues']), cueBytes=sum(c['bytes'] for c in out['cues']))
    t['allBytes'] = t['bgmBytes'] + t['sfxBytes'] + t['cueBytes']
    (audio / 'v2/device.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
    print(json.dumps(dict(t, sfxLengthFloorSeconds=C), ensure_ascii=False))
    return out


# ---------- render ----------

def _render_one(root, kind, entry):
    import numpy as np
    x = decode(root / 'assets/audio' / entry['ogg'])
    if kind == 'bgm':
        y = loop_excerpt(cyclic(x), entry['start'], entry['length'], entry['crossfade'])
        return wav_bytes(soft_ceiling(y * 10 ** (entry['gainDb'] / 20)))
    y = sfx_shape(small_speaker(x), entry['samples'], entry['fade'])
    return wav_bytes(np.clip(y * 10 ** (entry['gainDb'] / 20), -CEILING, CEILING))


def render(root=ROOT, cache=CACHE):
    """device.json どおりに機器の WAV を作り、[(kind, id, SD の path, WAV の中身)] を返す（kind は 'Bgm'・'Sfx'・'Cue'）。

    device.json の音源の sha256 が今の ogg と違えば止める（plan を作り直す）。中身は cache に置いて使い回す。
    """
    p = json.loads((root / 'assets/audio/v2/device.json').read_text())
    assert p['recipe'] == RECIPE, f"device.json は {p['recipe']}。plan を作り直す（{RECIPE}）"
    cache.mkdir(parents=True, exist_ok=True)

    def get(kind, entry):
        assert sha256(root / 'assets/audio' / entry['ogg']) == entry['oggSha256'], f"{entry['ogg']} が device.json の後に変わった。plan を作り直す"
        key = hashlib.sha256(json.dumps([RECIPE, kind, entry], sort_keys=True).encode()).hexdigest()[:24]
        f = cache / f'{key}.wav'
        if f.exists() and f.stat().st_size == entry['bytes']:
            return f.read_bytes()
        raw = _render_one(root, kind, entry)
        assert len(raw) == entry['bytes'], (entry, len(raw))
        tmp = f.with_suffix('.part'); tmp.write_bytes(raw); tmp.replace(f)
        return raw
    out = []
    for scene, t in p['bgm']['tracks'].items():
        raw = get('bgm', t)
        out += [('Bgm', s['id'], f'/ChaosHead/audio/bgm/{scene}.wav', raw) for s in p['bgm']['slots'] if s['scene'] == scene]
    out += [('Sfx', s['id'], f"/ChaosHead/audio/sfx/{s['key']}.wav", get('sfx', s)) for s in p['sfx']]
    out += [('Cue', c['id'], f"/ChaosHead/audio/cues/{c['key']}.wav", get('cue', c)) for c in p['cues']]
    return out


def main():
    if len(sys.argv) >= 2 and sys.argv[1] == 'plan':
        plan()
    elif len(sys.argv) >= 3 and sys.argv[1] == 'render':
        dest = Path(sys.argv[2])
        for _, _, path, raw in render():
            f = dest / path.lstrip('/'); f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(raw)
        print('rendered to', dest)
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main()
