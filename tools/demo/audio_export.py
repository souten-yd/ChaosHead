#!/usr/bin/env python3
"""CoreS3 20 分デモ用の音を書き出す（BGM・効果音・台詞の声）。

実行は numpy・scipy のある python で。音の班の作業場（ブランチ audio-v2 の checkout）は環境変数 CHAOS_AUDIO_V2 で渡す（既定 ../audio）。
  python audio_export.py bgm      # v2 の BGM → bgm/<scene>.wav（何度でもやり直せる）
  python audio_export.py sfx      # v2 の効果音 58 → sfx/<key>.wav
  python audio_export.py voice    # 台詞 120 行の声（SonicForge・続きから再開・.runtime/demo-audio/STOP で止まる）
  python audio_export.py report   # report.json を作り直す
  python audio_export.py all      # bgm sfx report の後に voice
音の班の作業場（audio）は読むだけ。出力は .runtime/demo-audio/（git の外）。外部へは出ない（SonicForge は 127.0.0.1）。
"""
import json
import threading
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import wave
from pathlib import Path

sys.dont_write_bytecode = True
import numpy as np  # noqa: E402
from scipy import signal  # noqa: E402

DEMO = Path(__file__).resolve().parents[2]
AUDIO = Path(os.environ.get("CHAOS_AUDIO_V2", str(Path(__file__).resolve().parents[2].parent / "audio")))
OUT = DEMO / ".runtime" / "demo-audio"
A2 = AUDIO / "tools" / "audio_v2"
# 音の班の生成したての曲（仕上げ前）。仕上げ済み（manifest）に無いデモの曲だけここから取る
RAW = Path(os.environ.get("CHAOS_AUDIO_V2_RAW", str(AUDIO.parent.parent / "ChaosHead-audio-v2-raw")))
RAW_WANT = ["battle_human-enemy", "battle_wildlife", "battle_enemy-iron", "battle_enemy-crystal", "battle_enemy-abyss", "battle_enemy-swarm", "battle_enemy-null",
            "boss_human", "boss_beast", "boss_machine", "boss_crystal", "boss_deep", "boss_swarm", "victory", "chapter_end", "finale"]
sys.path.insert(0, str(A2))
import measure  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
import voice_check  # noqa: E402  書き起こしで台詞と照らす
import device_pack  # noqa: E402  small_speaker
import master  # noqa: E402  voice_post（48kHz ステレオで動く）

SR = 16000
BGM_MAX_SEC = 90.0
BGM_LUFS = -16.0
VOICE_LUFS = -18.0
SFX_CAP = 1.6
SFX_V1_LIMIT = 1.9 * 1024 * 1024
BASE = "http://127.0.0.1:9140"
PRIORITY = ["f0_6", "f0_0", "f0_1", "f0_9"]  # 序章と主要人物。後は台詞の多い順（order）
VNAME = "ChaosHeadDemo {id}"


def write16(path, y):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    return path.stat().st_size


def lufs16(y):
    tmp = OUT / ".tmp_lufs.wav"
    write16(tmp, y)
    r = measure.loudness(tmp)
    tmp.unlink()
    return r["lufs"]


def to_lufs(y, target, ceiling=0.89):
    l = lufs16(y)
    if l is None or l < -60:
        return y
    y = y * 10 ** ((target - l) / 20)
    pk = np.abs(y).max()
    if pk > ceiling:  # 超えた分は柔らかく丸める（ピークだけを抑える）
        k = 0.8 * ceiling
        over = np.abs(y) > k
        a = np.abs(y[over])
        y[over] = np.sign(y[over]) * (k + (ceiling - k) * np.tanh((a - k) / (ceiling - k)))
    return y


# ---------------------------------------------------------------- BGM
def cut_loop(x, sr, max_sec, xf_sec=1.0):
    """max_sec より長い曲は、max_sec で切って、切った先の音を頭へ等電力で重ねる（継ぎ目が自然につながる）。"""
    L, xf = int(max_sec * sr), int(xf_sec * sr)
    if len(x) <= L:
        return x
    t = np.linspace(0, np.pi / 2, xf)
    head = x[L:L + xf] * np.cos(t) + x[:xf] * np.sin(t)
    return np.concatenate([head, x[xf:L]])


def do_bgm():
    man = json.loads((AUDIO / "assets/audio/v2/manifest.json").read_text())
    rep = {}
    for t in man["bgm"]:
        src = AUDIO / "assets/audio" / t["ogg"]
        if not src.exists():
            continue
        x, sr = measure.decode(src, 48000)
        x = x.mean(0)
        loop = t.get("loop")
        if loop:
            x = cut_loop(x, sr, BGM_MAX_SEC)  # loopCut のある曲は ogg が既にループ長（継ぎ目は音の班が作成済み）
        else:
            x = x[: int(BGM_MAX_SEC * sr)]
        y = signal.resample_poly(x, 1, 3)
        y = device_pack.small_speaker(y)
        y = to_lufs(y, BGM_LUFS)
        size = write16(OUT / "bgm" / f"{t['scene']}.wav", y)
        rep[t["scene"]] = {"bytes": size, "ms": int(len(y) / SR * 1000), "loop": bool(loop), "lufs": lufs16(y)}
        print("bgm", t["scene"], rep[t["scene"]], flush=True)
    # 仕上げ前の曲: ループの切り出しが無いので 90 秒で切り、頭と終わりを 1.5 秒ずつフェード（継ぎ目はフェードで鳴る。報告に書く）
    for name in RAW_WANT:
        src = RAW / f"{name}.wav"
        if name in rep or not src.exists():
            continue
        x, sr = measure.decode(src, 48000)
        x = x.mean(0)[: int(BGM_MAX_SEC * 48000)]
        y = signal.resample_poly(x, 1, 3)
        f = int(1.5 * SR)
        y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
        y = device_pack.small_speaker(y)
        y = to_lufs(y, BGM_LUFS)
        size = write16(OUT / "bgm" / f"{name}.wav", y)
        rep[name] = {"bytes": size, "ms": int(len(y) / SR * 1000), "loop": False, "raw": True, "lufs": lufs16(y)}
        print("bgm(raw)", name, rep[name], flush=True)
    return rep


# ---------------------------------------------------------------- SFX
def do_sfx():
    man = json.loads((AUDIO / "assets/audio/v2/manifest.json").read_text())
    v1 = {s["key"] for s in json.loads((DEMO / "assets/audio/manifest.json").read_text())["sfx"]}
    rep = {}
    for s in man["sfx"]:
        x, _ = measure.decode(AUDIO / "assets/audio" / s["ogg"], SR)
        y = x.mean(0)[: int(SFX_CAP * SR)]
        f = min(len(y), int(0.25 * SR)); y[-f:] *= np.linspace(1, 0, f) ** 2
        size = write16(OUT / "sfx" / f"{s['key']}.wav", device_pack.small_speaker(y))
        rep[s["key"]] = {"bytes": size, "ms": int(len(y) / SR * 1000), "v1": s["key"] in v1}
    tot = sum(r["bytes"] for r in rep.values() if r["v1"])
    print("sfx", len(rep), "v1 keys", sum(r["v1"] for r in rep.values()), "v1 bytes", tot, "limit", int(SFX_V1_LIMIT), flush=True)
    return rep


# ---------------------------------------------------------------- 声
def guard_tts(text, run_sec, stop):
    """/agent/generate は終わるまで返らない。走り出して run_sec を過ぎた自分の声の仕事（要約が text で始まる）を取り消して列を空ける"""
    seen = {}
    while not stop.wait(10):
        try:
            with urllib.request.urlopen(f"{BASE}/addon/v1/jobs", timeout=30) as r:
                jobs = json.load(r).get("jobs", [])
        except Exception:  # noqa: BLE001
            continue
        for j in jobs:
            if j.get("task") != "speech.tts.synthesize" or j.get("state") != "running" or (j.get("result") or {}).get("wait"):
                continue
            if not (j.get("summary") or "").startswith(text[:15]):
                continue
            t0 = seen.setdefault(j["id"], time.time())
            if time.time() - t0 > run_sec:
                try:
                    urllib.request.urlopen(urllib.request.Request(f"{BASE}/addon/v1/jobs/{urllib.parse.quote(j['id'], safe='')}", method="DELETE"), timeout=30).read()
                    print(time.strftime("%H:%M:%S"), "取り消し（時間切れ）", j["id"], flush=True)
                except Exception:  # noqa: BLE001
                    pass


def post(path, body, timeout=2400):
    req = urllib.request.Request(BASE + path, json.dumps(body).encode(), {"content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        return {"state": "http_error", "error": {"message": e.read().decode()[:600]}}
    except Exception as e:  # noqa: BLE001
        return {"state": "conn_error", "error": {"message": str(e)[:300]}}


def wait(res, max_sec=3600, run_sec=None):
    """仕事を待つ。run_sec: 走り出してからの上限（声。超えたら取り消して列を空ける。音の班の曲を待たせないため）"""
    t0 = time.time(); started = None
    while res.get("state") in ("queued", "running", "pending") and res.get("job_id"):
        if res.get("state") == "running" and not (res.get("result") or {}).get("wait") and started is None:
            started = time.time()
        if run_sec and started and time.time() - started > run_sec:
            try:
                urllib.request.urlopen(urllib.request.Request(f"{BASE}/addon/v1/jobs/{urllib.parse.quote(res['job_id'], safe='')}", method="DELETE"), timeout=30).read()
            except Exception:  # noqa: BLE001
                pass
            return {"state": "timeout", "error": {"message": f"走り出して {run_sec} 秒で終わらず取り消した"}}
        if (OUT / "STOP").exists() or time.time() - t0 > max_sec:
            return {"state": "aborted", "error": {"message": "STOP か時間切れ"}}
        time.sleep(3)
        try:
            with urllib.request.urlopen(f"{BASE}/addon/v1/jobs/{urllib.parse.quote(res['job_id'], safe='')}", timeout=60) as r:
                res = json.load(r)
        except Exception:  # noqa: BLE001
            time.sleep(5)
    return res


def kanji_numbers(text):
    d = "〇一二三四五六七八九"
    def conv(m):
        n = int(m.group())
        if n == 0:
            return "零"
        out = ""
        for unit, name in ((10000, "万"), (1000, "千"), (100, "百"), (10, "十"), (1, "")):
            q, n = divmod(n, unit)
            if q:
                out += ("" if q == 1 and name in ("千", "百", "十") else d[q] if q < 10 else conv_small(q)) + name
        return out
    def conv_small(q):
        return kanji_numbers(str(q))
    return re.sub(r"[0-9]+", conv, text)


def script_lines():
    s = json.loads((DEMO / "story/demo/script.json").read_text())
    voice_of = {c["id"]: c["voice"] for c in s["cast"]}
    # tier: 0 序章 / 1 各作戦の要所（出撃前の頭 2 行・大型機・勝利の頭 1 行）/ 2 終幕の頭 3 行 / 3 残り
    KEY = {"before": 2, "boss": 1, "victory": 1}
    L = [dict(l, tier=0) for l in s["prologue"]["lines"]]
    for st in s["steps"]:
        for k, a in st["scenes"].items():
            L += [dict(l, tier=1 if i < KEY.get(k, 0) else 3) for i, l in enumerate(a)]
    L += [dict(l, tier=2 if i < 3 else 3) for i, l in enumerate(s["finale"]["lines"])]
    for l in L:
        l["voice"] = voice_of[l["speaker"]]
    return L


def order(lines):
    first = {}
    for i, l in enumerate(lines):
        first.setdefault(l["voice"], i)
    rank = {v: i for i, v in enumerate(PRIORITY)}
    # 主要の 8 人の後は、台詞の多い人から（声を 1 人作るのに約 200 秒かかるので、少ない時間で多くの行に声を付ける）
    count = {}
    for l in lines:
        count[l["voice"]] = count.get(l["voice"], 0) + 1
    # 司令塔の指示（02:10）: 序章と各作戦の要所の行を先に。その中は並び順、残りは主要人物→台詞の多い人の順
    return sorted(range(len(lines)), key=lambda i: (lines[i]["tier"], i if lines[i]["tier"] < 3 else 0,
                                                    rank.get(lines[i]["voice"], 100 - count[lines[i]["voice"]] + first[lines[i]["voice"]] / 1000), i))


def trim_pad(y, pad=0.15, thr=0.02):
    pk = np.abs(y).max() or 1
    idx = np.where(np.abs(y) > pk * thr)[0]
    if not len(idx):
        return y
    p = int(pad * SR)
    return y[max(0, idx[0] - p): idx[-1] + p + 1]


def process_voice(raw, post_kind):
    x, _ = measure.decode(raw, 48000)
    x = master.voice_post(x, post_kind)
    y = signal.resample_poly(x.mean(0), 1, 3)
    y = trim_pad(y)
    return to_lufs(y, VOICE_LUFS)


def head_cut(y, verdict):
    """見本の文の混入を切る: 書き起こしの区切りで「休んでください」を含む区切りの終わりの後、最も静かな 20ms で切る"""
    segs = verdict.get("segments") or []
    hit = [sg for sg in segs if "休んで" in sg.get("text", "") or "よかった" in sg.get("text", "")]
    if not hit:
        return None
    t = max(sg["end"] for sg in hit)
    a, b = int(max(0, t - 0.3) * SR), int(min(len(y) / SR, t + 0.6) * SR)
    if b - a < 320:
        return None
    win = 320
    rms = [float(np.sqrt(np.mean(y[i:i + win] ** 2))) for i in range(a, b - win, 80)]
    at = a + int(np.argmin(rms)) * 80 + win // 2
    return to_lufs(trim_pad(y[at:]), VOICE_LUFS)


def do_voice():
    only = set(filter(None, os.environ.get("DEMO_VOICE_KEYS", "").split(",")))
    plan = json.loads((A2 / "voices.json").read_text())
    readings = plan["readings"]
    cast = {c["id"]: c for c in json.loads((A2 / "voice_cast_all.json").read_text())["cast"]}
    lines = script_lines()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "raw").mkdir(exist_ok=True)
    vstate = OUT / "voices.json"
    vids = json.loads(vstate.read_text()) if vstate.exists() else {}
    existing = {v.get("name"): v for v in post("/addon/v1/agent/voice/list", {}).get("voices", [])}
    fails = OUT / "failed.json"
    failed = json.loads(fails.read_text()) if fails.exists() else {}

    def ensure_voice(vid_key):
        if vid_key in vids:
            return vids[vid_key]
        name = VNAME.format(id=vid_key)
        v = existing.get(name)
        if not v:
            c = cast[vid_key]
            for attempt in range(3):
                t0 = time.time()
                r = wait(post("/addon/v1/agent/voice/create", {"name": name, "method": "design", "languages": ["ja"], "description": c["description"],
                                                               "seed": c["seed"], "emotions": ["neutral", "joy", "anger", "sorrow"]}))
                v = r.get("result") if isinstance(r.get("result"), dict) and r["result"].get("voice_id") else r
                print(time.strftime("%H:%M:%S"), "voice create", vid_key, v.get("voice_id"), round(time.time() - t0, 1), (r.get("error") or {}).get("message", "")[:200], flush=True)
                if v.get("voice_id"):
                    break
                time.sleep(20)
        if v and v.get("voice_id"):
            vids[vid_key] = v["voice_id"]
            vstate.write_text(json.dumps(vids, ensure_ascii=False, indent=1))
            return v["voice_id"]
        return None

    done_n = t_sum = 0
    for i in order(lines):
        l = lines[i]
        key, vk = l["key"], l["voice"]
        outp = OUT / "voice" / f"{key}.wav"
        raw = OUT / "raw" / f"{key}.wav"
        if only and key not in only:
            continue
        if not only and (outp.exists() or key in failed):  # 失敗（時間切れなど）は繰り返さない。やり直すときは failed.json を消すか DEMO_VOICE_KEYS で指定
            continue
        if (OUT / "STOP").exists():
            print("STOP", flush=True); return
        vid = ensure_voice(vk)
        if not vid:
            failed[key] = "voice 作成失敗"; fails.write_text(json.dumps(failed, ensure_ascii=False, indent=1)); continue
        text = l["text"]
        for k, v in readings.items():
            text = text.replace(k, v["tts"])
        text = kanji_numbers(text)  # 「2186年」で合成が終わらなかった（2 回）。数字は漢数字の読みで渡す
        # 作る → 書き起こして台詞と照らす（voice_check）。合格（似 0.8 以上・長さの比 0.85〜1.15）するまで 3 回まで。
        # 声の複製は見本の文（「…ゆっくり休んでください」）を頭に読むことがある。3 回とも不合格なら、見本の文の後の無音で頭を切って照らし直す。
        # それでも不合格なら声を出さない（文字だけ）。合格しない声は voice/ に置かない＝ SD へ出ない。
        best, verdict, res, best_y, best_v = None, None, None, None, None
        for attempt in range(3):
            t0 = time.time()
            stop = threading.Event()
            threading.Thread(target=guard_tts, args=(text, max(150, 4 * len(text)), stop), daemon=True).start()
            res = wait(post("/addon/v1/agent/generate", {"task": "speech.tts.synthesize", "content_language": "ja", "quality": "quality",
                                                         "input": {"text": text, "voice_id": vid, "emotion": "neutral"}}))
            stop.set()
            if not res.get("asset_id") and "cancel" in json.dumps(res, ensure_ascii=False).lower():
                res["state"] = "timeout"
            el = round(time.time() - t0, 1)
            if not res.get("asset_id"):
                print(time.strftime("%H:%M:%S"), key, vk, res.get("state"), el, (res.get("error") or {}).get("message", "")[:150], flush=True)
                if res.get("state") == "timeout" or (OUT / "STOP").exists():
                    break
                time.sleep(30); continue
            with urllib.request.urlopen(f"{BASE}/addon/v1/assets/{urllib.parse.quote(res['asset_id'], safe='')}/download", timeout=120) as r:
                raw.write_bytes(r.read())
            done_n += 1; t_sum += el
            y = process_voice(raw, cast[vk].get("post"))
            cand = OUT / "check" / f"{key}.{attempt}.wav"
            write16(cand, y)
            verdict = voice_check.check(cand, l["text"], key)
            print(time.strftime("%H:%M:%S"), key, vk, "合格" if verdict["ok"] else "不合格", verdict["sim"], verdict["len"], verdict["asr"][:40], el, flush=True)
            if verdict["ok"]:
                best = y; break
            if best_v is None or abs(verdict["len"] - 1) < abs(best_v["len"] - 1):
                best_y, best_v = y, verdict
        if best is None and best_y is not None:
            cut = head_cut(best_y, best_v)
            if cut is not None:
                cand = OUT / "check" / f"{key}.cut.wav"
                write16(cand, cut)
                v2 = voice_check.check(cand, l["text"], key)
                print(time.strftime("%H:%M:%S"), key, "頭を切って", "合格" if v2["ok"] else "不合格", v2["sim"], v2["len"], v2["asr"][:40], flush=True)
                if v2["ok"]:
                    best = cut
        if best is None:
            failed[key] = {"reason": "書き起こしが台詞と合わない（3 回と頭の切り詰め）", "asr": (verdict or {}).get("asr", ""), "sim": (verdict or {}).get("sim"), "len": (verdict or {}).get("len")} if verdict else ((res or {}).get("error") or "生成失敗")
            fails.write_text(json.dumps(failed, ensure_ascii=False, indent=1))
            outp.unlink(missing_ok=True)
            continue
        failed.pop(key, None)
        write16(outp, best)
        print("  ->", key, round(len(best) / SR, 2), "s", flush=True)
        do_report(quiet=True)
    fails.write_text(json.dumps(failed, ensure_ascii=False, indent=1))
    print("voice done; 平均", round(t_sum / max(done_n, 1), 1), "秒/行; 失敗", list(failed), flush=True)


def wavinfo(p):
    with wave.open(str(p)) as w:
        return {"bytes": p.stat().st_size, "ms": int(w.getnframes() / w.getframerate() * 1000)}


def do_report(quiet=False, bgm=None, sfx=None):
    rep = {"generated": time.strftime("%F %T"), "bgm": {}, "sfx": {}, "voice": {}}
    for kind in ("bgm", "sfx", "voice"):
        for p in sorted((OUT / kind).glob("*.wav")) if (OUT / kind).exists() else []:
            rep[kind][p.stem] = wavinfo(p)
    v1 = {s["key"] for s in json.loads((DEMO / "assets/audio/manifest.json").read_text())["sfx"]}
    rep["totals"] = {"bgm_bytes": sum(v["bytes"] for v in rep["bgm"].values()), "sfx_bytes_all": sum(v["bytes"] for v in rep["sfx"].values()),
                     "sfx_bytes_v1keys": sum(v["bytes"] for k, v in rep["sfx"].items() if k in v1), "sfx_v1_limit": int(SFX_V1_LIMIT),
                     "voice_bytes": sum(v["bytes"] for v in rep["voice"].values()), "voice_lines": len(rep["voice"])}
    f = OUT / "failed.json"
    rep["failed_lines"] = json.loads(f.read_text()) if f.exists() else {}
    f = OUT / "voices.json"
    rep["voice_ids"] = json.loads(f.read_text()) if f.exists() else {}
    (OUT / "report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1))
    if not quiet:
        print(json.dumps(rep["totals"]), flush=True)


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    OUT.mkdir(parents=True, exist_ok=True)
    if cmd in ("bgm", "all"):
        do_bgm()
    if cmd in ("sfx", "all"):
        do_sfx()
    if cmd in ("report", "bgm", "sfx", "all"):
        do_report()
    if cmd in ("voice", "all"):
        do_voice()


if __name__ == "__main__":
    main()
