#!/usr/bin/env python3
"""irodori_refs.py が作った見本の声の候補を測って、良い 1 本（chosen.wav）を選ぶ。pyopenjtalk と numpy・soundfile の入った Python で動かす。
測るもの: Haas-ja の書き起こしと ref_text のかな誤り率（reading.compare）・長さ・先頭と末尾の無音・途中の長い無音・音割れ（|x|>=0.999 の割合）・RMS。
性別の高さ: 説明文が男性・女性と言っている話者は、F0 の中央値が男性 230 Hz 未満・女性 160 Hz 以上でなければ違反（Irodori が説明文の性別を外す案を除く。中性・子どもは見ない）。
選び方: 長さ 4〜10 秒・音割れ 0.1% 未満・先頭の無音 0.8 秒未満・途中の無音 1.5 秒未満 を満たす中で、誤り率が最も低い（同率は 6.5 秒に近い方）。
満たすものが無ければ違反の少ない順。結果は <出力フォルダ>/index.json。
使い方: python irodori_refs_score.py <captions.json> <出力フォルダ> [話者 id ...]（環境変数 CHAOSHEAD_HAAS_* は reading.py を参照）"""
import json, pathlib, shutil, sys
import numpy as np, soundfile as sf

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reading as R  # noqa: E402
from voice_full import apply_dict, clean  # noqa: E402

caps = json.loads(pathlib.Path(sys.argv[1]).read_text())
out = pathlib.Path(sys.argv[2])
only = sys.argv[3:]
rw = HERE.parent.parent / "story/rewrite"
readings = sorted(((r["term"], r["reading"]) for r in json.loads((rw / "tts_readings.json").read_text())["readings"]), key=lambda x: -len(x[0]))
ip = out / "index.json"
index = json.loads(ip.read_text()) if ip.exists() else {}


def measure(p):
    x, sr = sf.read(str(p), always_2d=False)
    if x.ndim > 1:
        x = x.mean(1)
    a = np.abs(x)
    frame = int(sr * 0.02)
    n = len(x) // frame
    env = np.sqrt((x[: n * frame].reshape(n, frame) ** 2).mean(1)) if n else np.zeros(1)
    loud = np.where(env > 0.01)[0]
    lead = float(loud[0] * 0.02) if len(loud) else float(len(x) / sr)
    trail = float((n - 1 - loud[-1]) * 0.02) if len(loud) else float(len(x) / sr)
    gap = cur = 0
    for e in env[loud[0]: loud[-1] + 1] if len(loud) else []:
        cur = cur + 1 if e <= 0.01 else 0
        gap = max(gap, cur)
    return {"sec": round(len(x) / sr, 2), "lead_sec": round(lead, 2), "trail_sec": round(trail, 2), "max_gap_sec": round(gap * 0.02, 2),
            "peak": round(float(a.max()), 3), "clip_frac": round(float((a >= 0.999).mean()), 5),
            "rms_db": round(float(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)), 1)}


def timbre(p):
    """選んだ 1 本の声の高さ（F0 の中央値 Hz）と音色の明るさ（スペクトル重心 Hz）。話者どうしの描き分けの確認用"""
    import librosa
    x, sr = librosa.load(str(p), sr=16000)
    f0, voiced, _ = librosa.pyin(x, fmin=60, fmax=500, sr=sr, frame_length=1024)
    f = f0[voiced & ~np.isnan(f0)]
    return {"f0_median_hz": round(float(np.median(f)), 1) if len(f) else None,
            "centroid_hz": round(float(librosa.feature.spectral_centroid(y=x, sr=sr).mean()), 0)}


def expected_gender(caption):
    import re
    if re.search(r"女の子|少女|女性|女の", caption):
        return "F"
    if re.search(r"男の子|少年|男性|男の|青年", caption):
        return "M"
    return None


def gender_bad(g, f0, caption):
    if f0 is None or g is None:
        return False
    import re
    m = re.match(r"(\d+)歳", caption)
    if (m and int(m.group(1)) < 18) or "歳くらい" in caption or "子ども" in caption:
        return False  # 子どもの声は高さを見ない
    return (g == "M" and f0 >= 230) or (g == "F" and f0 < 160)


for sid, c in caps.items():
    if only and sid not in only:
        continue
    d = out / sid
    cands = sorted(d.glob("cand-*.wav"))
    if not cands:
        continue
    ref = apply_dict(clean(c["ref_text"])[0], readings)
    rows = []
    for p in cands:
        m = measure(p)
        heard = R.haas(p)
        cer, ratio, words = R.compare(ref, heard)
        tb = timbre(p)
        viol = [k for k, bad in [("性別の高さ", gender_bad(expected_gender(c["caption"]), tb["f0_median_hz"], c["caption"])), ("長さ", not 4 <= m["sec"] <= 10), ("音割れ", m["clip_frac"] >= 0.001), ("先頭無音", m["lead_sec"] >= 0.8), ("途中無音", m["max_gap_sec"] >= 1.5)] if bad]
        rows.append({"file": p.name, "cer": cer, "len_ratio": ratio, "heard": heard, "misread": [w["surface"] for w in words], **m, "violations": viol, "f0_median_hz": tb["f0_median_hz"], "centroid_hz": tb["centroid_hz"]})
    best = min(rows, key=lambda r: (len(r["violations"]), r["cer"], abs(r["sec"] - 6.5)))
    why = f"誤り率 {best['cer']}・{best['sec']} 秒" + ("・違反なし" if not best["violations"] else "・違反: " + "、".join(best["violations"])) + f"（候補 {len(rows)} 本中の最良）"
    shutil.copyfile(d / best["file"], d / "chosen.wav")
    index[sid] = {"name": c["name"], "caption": c["caption"], "ref_text": c["ref_text"], "ref_kana_basis": ref, "candidates": rows, "chosen": best["file"], "reason": why, "timbre": timbre(d / "chosen.wav")}
    print(sid, c["name"], why, flush=True)
    ip.write_text(json.dumps(index, ensure_ascii=False, indent=1))
