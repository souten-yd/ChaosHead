#!/usr/bin/env python3
"""新しい版の台本（story/rewrite）の全台詞の声を作る。生成物はリポジトリの外に置く。
使い方: python3 -I tools/audio_v2/voice_full.py <story/rewrite のある根> <出力フォルダ> [話者 id ...]
- 台詞: prologue・chapter01〜10・transit。key は <ファイル>/<作戦>/<場面>/<行>（transit は transit/<id>/<行>）。
- 読み: story/rewrite/tts_readings.json（長い語から当てる）と docs/STORY_TTS_READINGS.md の記号の決まり。
  …… は間・〈……〉は長い間・《》は読まない（無線の印。radio=true を記録し後の加工で無線の質感）・『』は読む・
  〈コッ……コッ〉などオトツノの打音と〈ガッ、ガッ〉〈ホゥ……ホゥ〉などの鳴き声は声にしない（sfx として記録し飛ばす）。
- 配役: tools/audio_v2/voice_cast_all.json（expansion の人物は exp_<id> を先に引く）＋ cast_additions.json。
  試聴の見本で作った声（voices.json）はそのまま使う。新しく作る声は見本の文を短い「はい。わかりました。」にして混入を防ぐ。
- 読ませ方（--mode）: raw＝原文 / dict＝変換辞書 / kana＝辞書の後に漢字の語をひらがなに書き下す。
- 書き起こしは Haas-ja（CPU）。元の文（辞書を当てた正しい読み）と書き起こしを両方かなに直して比べ、読みの違う語（misread）を記録する。
- 関門: かなの付け足しの比 >1.12（混入・暴走。読みの置き換えは数えない）か誤り率 >0.4 なら句読点を変えて最大 3 回。通らない行は rejected として残す（採らない）。
- GPU: 1 行ごとに card0 の空きが MIN_FREE_GIB 以上か確かめてから投げる（導入班の評価と分け合う）。radiance は起こさない。
- 声の元（--engine）: qwen3＝従来（英語の description から Qwen3 の design で声を作る）／irodori＝見本の声（refs/<id>/chosen.wav と ref_text。
  irodori_refs.py・irodori_refs_score.py で作る）を SonicForge の clone の声（rights_confirmed・reference_text 付き）にして、routing.engine=tts.irodori で読ませる。
  読みの辞書は voice_full 側（--mode dict）で当てる。SonicForge 側の /addon/v1/readings に同じ辞書を入れる時は二重にかけない（どちらか片方）。
  見本の置き場は --refs（既定は環境変数 CHAOSHEAD_IRODORI_REFS）。後加工（post）は従来どおり配役表から引いて、ログに残す（後段で当てる）。
- ログは 1 行 1 件の JSON（log.jsonl）に足していく。途中で止めても続きから再開できる。STOP ファイルで止まる。
"""
import wave
import json
import os
import queue
import threading
import pathlib
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zlib

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from voice_gen import BASE, post, wait  # noqa: E402
import reading as R  # noqa: E402  pyopenjtalk の入った Python で動かす

REFS_DIR = pathlib.Path(".")  # --engine irodori の時に main() が決める
MIN_FREE_GIB = float(os.environ.get("MIN_FREE_GIB", "4"))
SAFE_SAMPLE = "はい。わかりました。"
SEC_PER_CHAR = 0.3  # 実測（2026-12-07）: GPU を独り占めのとき、かなに書き下した文で 1 字あたり約 0.15 秒。暴走した合成は約 500 秒続く
KNOCK = re.compile(r"〈[コッ…ッ\s、。]*〉")


def vram_free_gib():
    try:
        out = subprocess.run(["rocm-smi", "--showmeminfo", "vram", "--json"], capture_output=True, text=True, timeout=30).stdout
        d = json.loads(out)["card0"]
        return (int(d["VRAM Total Memory (B)"]) - int(d["VRAM Total Used Memory (B)"])) / 2**30
    except Exception:
        return 99.0


def wait_free():
    t0 = time.time()
    while vram_free_gib() < MIN_FREE_GIB:
        if time.time() - t0 > 600 and int(time.time() - t0) % 600 < 16:
            print("waiting for VRAM", round(vram_free_gib(), 1), flush=True)
        time.sleep(15)


def spoken_sec(path, thresh=0.03):
    """声のある長さ（秒）。頭と尻の無音を voice_web.py と同じ決まり（50 ms の RMS が全体の thresh 倍未満）で除く。
    包みでは無音を削るので、「止まらない」の関門もこの長さで見る（全体の長さだと「読め。」「守る。」のような
    短い台詞が前後の無音だけで 1 かな 0.7 秒を超え、正しい声を落とした・2026-12-08）"""
    import numpy as np
    with wave.open(str(path)) as w:
        sr, ch, sw, raw = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.readframes(w.getnframes())
    if sw == 3:  # 24 bit（SonicForge の Irodori の出力）: 下に 0 を足して 32 bit として読む
        b = np.frombuffer(raw, np.uint8).reshape(-1, 3)
        raw = np.concatenate([np.zeros((len(b), 1), np.uint8), b], 1).tobytes(); sw = 4
    x = np.frombuffer(raw, {1: "u1", 2: "<i2", 4: "<i4"}[sw]).astype(np.float32)
    x = (x - 128 if sw == 1 else x).reshape(-1, ch).mean(1) / float(2 ** (8 * sw - 1) if sw > 1 else 128)
    win = max(1, int(0.05 * sr))
    if len(x) < win:
        return len(x) / sr
    env = np.sqrt(np.convolve(x * x, np.ones(win) / win, mode="valid"))
    idx = np.where(env > np.sqrt(np.mean(x * x)) * thresh)[0]
    return (idx[-1] + win - idx[0]) / sr if len(idx) else len(x) / sr


def is_call(text):
    """〈ガッ、ガッ、ガッ〉〈ホゥ……ホゥ〉のような獣の鳴き声だけの行か。
    書き起こしで確かめられず関門を通らないので、打音と同じく声にしない（2026-12-08 利用者の指示で 25 行を作り直した時に決めた）。
    〈ソフィア〉のような名前を呼ぶ行は鳴き声にしない: 3 字以下のカタカナの同じ音が 2 回以上続く行だけ。"""
    t = text.strip()
    if not (t.startswith("〈") and t.endswith("〉")):
        return False
    toks = [x for x in re.split(r"[、。…！？\s]+", t[1:-1]) if x]
    return len(toks) >= 2 and len(set(toks)) <= 2 and all(re.fullmatch(r"[ァ-ヶー]{1,3}", x) for x in toks)


from voice_keys import collect, walk  # noqa: E402  key の規則は voice_keys.py に 1 つだけ置く


def clean(text):
    """記号の決まり（STORY_TTS_READINGS.md）。返り値は (読ませる文, 無線か)"""
    radio = text.strip().startswith("《") and text.strip().endswith("》")  # 行ごと《》で包んだ行だけが無線。語の《》は名前の印
    t = KNOCK.sub("", text)
    t = t.replace("〈……〉", "。……。").replace("――", "…").replace("《", "").replace("》", "").replace("『", "").replace("』", "")
    # 〈〉（心の声・鳴き声の印）は読ませない。残すと Irodori が終わりに一音（「よ」「巣」「ろう」）を足しやすい
    # （2026-12-08 全台詞の後回しの行で 35 行中 30 行）。心の声らしさは種族の加工の側で付ける
    t = t.replace("〈", "").replace("〉", "")
    return re.sub(r"^[\s。、…]+", "", t).strip(), radio


def apply_dict(t, readings):
    for term, reading in readings:
        t = t.replace(term.replace("《", "").replace("》", ""), reading)
    return t


def make_text(text, readings, mode):
    """mode: raw＝原文のまま / dict＝変換辞書だけ / kana＝辞書の後、漢字の語を読みのひらがなに書き下す"""
    t, radio = clean(text)
    ref = apply_dict(t, readings)  # 比べる基準の読み（辞書が正しい読みを決める）
    if mode == "raw":
        return t, ref, radio
    if mode == "dict":
        return ref, ref, radio
    return R.write_down(ref), ref, radio


def cast_for(sid, cast, adds):
    c = cast.get("exp_" + sid) or cast.get(sid)
    if c:
        return {"id": sid, "name": c["name"], "description": c["description"], "seed": c["seed"], "post": c.get("post", "none"), "cast_id": c["id"]}
    a = adds.get(sid)
    if a:
        return {"id": sid, "name": a["name"], "description": a["description"], "seed": zlib.crc32(sid.encode()) % 2147483647, "post": a["post"], "cast_id": sid}
    return None


ADD_DESC = {  # cast_additions.json に声の注文文が無いので、話し方の欄から起こした
    "f0_20": ("A 14-year-old Japanese girl. Bright, quick, chatty voice, slightly breathless; sings softly when scared.", "none"),
    "f3_10": ("A crystalline being speaking Japanese, with a clear, faintly chime-like timbre. Very old and very slow, long luminous pauses between phrases, gentle and grave.", "glass"),
    "f4_10": ("A 10-year-old Japanese child born in orbit. Curious, quick questions, precise with numbers, clear light voice.", "radio_band"),
    "f6_10": ("A 22-year-old Japanese young man, fused bio-prosthetic body. Small hesitant voice, soft and shy.", "none"),
    "f10_10": ("A swarm-mind insect speaking Japanese, with a thin, clicking, precise delivery. A lone individual, speaks in short separated syllables.", "none"),
    "f5_10": ("A plant-symbiont youth speaking Japanese, with a soft, breathy, gentle quality. Polite but slightly awkward phrasing, earnest.", "breath_chorus"),
}


def upload_wav(path):
    """見本の wav を SonicForge の uploads に渡して upload_id を得る（multipart。標準ライブラリだけ）"""
    boundary = "----chaosheadirod" + uuid_hex()
    data = pathlib.Path(path).read_bytes()
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"ref.wav\"\r\nContent-Type: audio/wav\r\n\r\n").encode() + data + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(BASE + "/addon/v1/uploads", body, {"content-type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.load(r)


def uuid_hex():
    import uuid
    return uuid.uuid4().hex


def irodori_voice(sid, name, refs):
    """見本の声（chosen.wav＋ref_text）から clone の声を作る。返り値は voice/create の応答（voice_id を持つ）"""
    ent = refs.get(sid)
    wav = ent and (REFS_DIR / sid / "chosen.wav")
    if not ent or not wav.exists():
        return {"error": f"見本の声が無い: {sid}"}
    up = upload_wav(wav)
    uid = up.get("upload_id") or up.get("id")
    body = {"name": name, "method": "clone", "languages": ["ja"], "upload_id": uid, "reference_text": ent["ref_text"], "rights_confirmed": True,
            "engine": "tts.irodori"}  # SonicForge 0.10.1〜: 声の engine を持たせる（Irodori は書き起こしを使わないが、記録として渡す）
    return wait(post("/addon/v1/agent/voice/create", body))


def variant(t, i):
    """言葉を変えずに句読点だけ変えて別の結果を引く（同じ文・同じ声なら毎回同じ音が返るため）。"""
    body = t.rstrip("。！？…")
    vs = [t, "……" + t, t.replace("、", "。"), body + "……", body + "！", "……" + t.replace("、", "。")]
    vs = list(dict.fromkeys(vs))  # 「、」の無い文などで同じになる案は除く
    return vs[i % len(vs)]


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("root", help="story/rewrite のある根")
    ap.add_argument("out")
    ap.add_argument("--mode", default="dict", choices=["raw", "dict", "kana"])
    ap.add_argument("--engine", default="qwen3", choices=["qwen3", "irodori"], help="読ませる engine（既定は従来の Qwen3）")
    ap.add_argument("--refs", help="見本の声の置き場（irodori の時。<refs>/index.json と <refs>/<id>/chosen.wav）。既定は環境変数 CHAOSHEAD_IRODORI_REFS")
    ap.add_argument("--readings", help="変換辞書（既定は <root>/story/rewrite/tts_readings.json）")
    ap.add_argument("--keys", help="この key だけ作る（1 行 1 key のファイル）")
    ap.add_argument("--redo", action="store_true", help="--keys の行は済んでいても作り直す（辞書を直した後の確かめ）")
    ap.add_argument("--variant-start", type=int, default=0, help="句読点の変え方の何番目から始めるか（前に 0〜2 を試して落ちた行の作り直しは 3）")
    ap.add_argument("--deferred", choices=["skip", "only"], default="skip",
                    help="止まりやすい行（〈…〉で囲まれた行・1 かな 0.7 秒の関門で落ちた行）を後回しにする（skip）か、それだけ作る（only）")
    ap.add_argument("--attempts", type=int, default=2, help="作り直しの最大回数（読ませ方を比べる時は 1 にして公平にする）")
    ap.add_argument("--parallel", type=int, default=1, help="SonicForge へ同時に投げる本数")
    ap.add_argument("--limit-factor", type=float, default=3.0, help="打ち切り: 期待の時間（字数 × SEC_PER_CHAR）の何倍で切るか（0 で切らない）")
    ap.add_argument("--serial", action="store_true", help="書き起こしを合成と重ねない（比べる用）")
    ap.add_argument("--min-limit", type=float, default=60.0, help="打ち切りの下限（秒）")
    ap.add_argument("--accept-keys", help="人が聞いて（または書き起こしを読んで）採ると決めた行（1 行に「key<TAB>理由」）。"
                    "同音の書き分け（塔/等・人ごと/他人事）で関門に落ちる行だけに使う。暴走（付け足しの比 > 1.5）と打ち切りは採らない")
    ap.add_argument("speakers", nargs="*")
    a = ap.parse_args()
    root, out = pathlib.Path(a.root), pathlib.Path(a.out)
    global REFS_DIR
    refs = {}
    if a.engine == "irodori":
        rp = a.refs or os.environ.get("CHAOSHEAD_IRODORI_REFS")
        if not rp:
            sys.exit("--engine irodori には --refs（見本の声の置き場）が要ります")
        REFS_DIR = pathlib.Path(rp)
        refs = json.loads((REFS_DIR / "index.json").read_text())
    only = set(a.speakers)
    want = set(pathlib.Path(a.keys).read_text().split()) if a.keys else None
    accept = {}
    if a.accept_keys:
        for ln in pathlib.Path(a.accept_keys).read_text().splitlines():
            if ln.strip():
                k, _, why = ln.partition("\t")
                accept[k.strip()] = why.strip() or "人の判定で採る"
    rw = root / "story/rewrite"
    out.mkdir(parents=True, exist_ok=True)
    rpath = pathlib.Path(a.readings) if a.readings else rw / "tts_readings.json"
    readings = sorted(((r["term"], r["reading"]) for r in json.loads(rpath.read_text())["readings"]), key=lambda x: -len(x[0]))
    cast = {c["id"]: c for c in json.loads((HERE / "voice_cast_all.json").read_text())["cast"]}
    adds = {}
    for c in json.loads((rw / "cast_additions.json").read_text())["characters"]:
        desc, postk = ADD_DESC.get(c["id"], ("A Japanese speaker, natural voice.", "none"))
        adds[c["id"]] = {**c, "description": desc, "post": postk}
    sample = {c["id"]: c for c in json.loads((HERE / "voices.json").read_text())["cast"]}
    lines = collect(rw)
    logp = out / "log.jsonl"
    done = set()
    if logp.exists():
        for l in logp.read_text().splitlines():
            r = json.loads(l)
            if r.get("status") in ("ok", "rejected", "sfx", "skipped"):
                done.add(r["key"])
    if a.redo and want:
        done -= want
    lock = threading.Lock()
    defp = out / "deferred.jsonl"
    deferred = {json.loads(l)["key"] for l in defp.read_text().splitlines()} if defp.exists() else set()

    def defer(key, why):
        with lock:
            if key not in deferred:
                deferred.add(key)
                with defp.open("a") as f:
                    f.write(json.dumps({"key": key, "reason": why, "at": round(time.time(), 1)}, ensure_ascii=False) + "\n")
    (out / "lines.json").write_text(json.dumps([{"key": k, "speaker": s, "text": t} for k, s, t in lines], ensure_ascii=False, indent=0))
    existing = {v.get("name"): v for v in post("/addon/v1/agent/voice/list", {}).get("voices", [])}
    vids = {}
    log = logp.open("a")
    stats = {"ok": 0, "rejected": 0, "timeout": 0, "gens": 0, "t0": time.time()}

    def write(rec):
        with lock:
            log.write(json.dumps(rec, ensure_ascii=False) + "\n"); log.flush()

    # 1) 声の用意（作る前に全部そろえる。声の作成は 1 本ずつ）
    todo = []
    for key, sid, text in lines:
        if key in done or (only and sid not in only) or (want is not None and key not in want):
            continue
        tt, ref, radio = make_text(text, readings, a.mode)
        if not re.search(r"[ぁ-んァ-ヶ一-龠A-Za-z0-9]", tt) or is_call(text):
            write({"key": key, "speaker": sid, "text": text, "status": "sfx", "note": "沈黙（〈……〉）・打音・鳴き声だけの行。声にしない"}); continue
        # 〈…〉で囲まれた行（鳴き声・独白・心の声）は 0.7.0 で止まらずに上限まで喋りやすい（1 回 14 分）。普通の行を先に作る
        wrapped = text.strip().startswith("〈") and text.strip().endswith("〉")
        if a.deferred == "skip" and (wrapped or key in deferred):
            if wrapped:
                defer(key, "〈…〉で囲まれた行")
            continue
        if a.deferred == "only" and not (wrapped or key in deferred):
            continue
        if sid not in vids:
            s = sample.get(sid) if a.engine == "qwen3" else None
            if s:  # 試聴の見本で作った声をそのまま使う
                vname = f"ChaosHead {s['id']} {s['name']}" + (f" r{s['rev']}" if s.get("rev") else "")
                c = {"id": sid, "name": s["name"], "post": s.get("post", "none"), "description": s["description"], "seed": s["seed"], "sample_text": s.get("sample_text")}
            else:
                c = cast_for(sid, cast, adds)
                if not c:
                    write({"key": key, "speaker": sid, "text": text, "status": "skipped", "note": "配役表に無い話者"}); continue
                c["sample_text"] = SAFE_SAMPLE
                vname = f"ChaosHead full {sid} {c['name']}"
            if a.engine == "irodori":
                if not c:
                    write({"key": key, "speaker": sid, "text": text, "status": "skipped", "note": "配役表に無い話者"}); continue
                # 名前は ChaosHead-irodori-<話者 id> にそろえる（リーダーの決め）。見本を作り直したら本番側で同名の声を消してから流す
                vname = f"ChaosHead-irodori-{sid}" if (REFS_DIR / sid / "chosen.wav").exists() else None
                if not vname:
                    write({"key": key, "speaker": sid, "text": text, "status": "skipped", "note": "見本の声が無い話者"}); continue
            v = existing.get(vname)
            if not v and a.engine == "irodori":
                wait_free()
                v = irodori_voice(sid, vname, refs)
                v = v.get("result") if isinstance(v.get("result"), dict) and v["result"].get("voice_id") else v
                print(sid, c["name"], "irodori voice", v.get("voice_id"), flush=True)
            elif not v:
                wait_free()
                body = {"name": vname, "method": "design", "languages": ["ja"], "description": c["description"], "seed": c["seed"], "emotions": ["neutral", "anger"]}
                if c.get("sample_text"):
                    body["sample_text"] = c["sample_text"]
                v = wait(post("/addon/v1/agent/voice/create", body))
                v = v.get("result") if isinstance(v.get("result"), dict) and v["result"].get("voice_id") else v
                print(sid, c["name"], "voice", v.get("voice_id"), flush=True)
            if not v.get("voice_id"):
                write({"key": key, "speaker": sid, "text": text, "status": "error", "error": str(v)[:300]}); continue
            vids[sid] = (v["voice_id"], c)
        if sid in vids:
            todo.append({"key": key, "sid": sid, "text": text, "tts": tt, "ref": ref, "radio": radio, "attempt": 0, "best": None})

    # 2) 合成（GPU・a.parallel 本を同時に投げる）と書き起こし（CPU・別のスレッド）を重ねる
    genq, asrq = queue.Queue(), queue.Queue()
    for job in todo:
        genq.put(job)
    pending = [len(todo)]

    def limit_sec(n):
        return float("inf") if a.limit_factor <= 0 else max(a.min_limit, a.limit_factor * SEC_PER_CHAR * n)

    def cancel_running(text):
        """打ち切った合成の job を、要約（読ませた文の頭）で探して取り消す"""
        try:
            with urllib.request.urlopen(f"{BASE}/addon/v1/jobs?limit=20", timeout=30) as r:
                jobs = json.load(r)["jobs"]
            for j in jobs:
                if j["state"] in ("queued", "running") and (j.get("summary") or "")[:20] == text[:20]:
                    urllib.request.urlopen(urllib.request.Request(f"{BASE}/addon/v1/jobs/{urllib.parse.quote(j['id'], safe='')}", method="DELETE"), timeout=30).read()
        except Exception as e:  # noqa: BLE001
            print("cancel failed", str(e)[:120], flush=True)

    def gen_worker():
        while True:
            job = genq.get()
            if job is None:
                return
            try:
                gen_one(job)
            except Exception as e:  # noqa: BLE001  1 行の思わぬ失敗でスレッドごと止まらないように
                print("gen error", job["key"], repr(e)[:200], flush=True)
                job["errors"] = job.get("errors", 0) + 1
                if job["errors"] < 3:
                    time.sleep(30); genq.put(job)
                else:
                    job["best"] = job["best"] or {"status": "error", "error": repr(e)[:300]}
                    finish(job)

    def gen_one(job):
        if True:
            if (out / "STOP").exists():
                finish(job, stop=True); return
            vid, c = vids[job["sid"]]
            t = variant(job["tts"], job["attempt"] + a.variant_start)
            # seed は記録用。SonicForge 0.7.0／0.9.0 とも clone では要求の seed を使わず声の seed を使う
            # （2026-12-07 司令塔の実測: seed を変えても md5 が同じ）。別の結果は句読点の違いで引く。
            seed = (zlib.crc32(job["key"].encode()) + 7919 * job["attempt"]) % 2147483647
            wait_free()
            t0 = time.time()
            lim, timed_out = limit_sec(len(t)), False
            body = {"task": "speech.tts.synthesize", "content_language": "ja", "quality": "quality", "seed": seed,
                    "input": {"text": t, "voice_id": vid, "emotion": "neutral"}}
            if a.engine == "irodori":
                body["routing"] = {"engine": "tts.irodori"}  # clone の声は既定で Qwen3 の持ち物なので engine を明示する
            try:
                # /agent/generate は終わるまで返らないので、HTTP の待ち時間を上限にする（暴走の打ち切り）
                req = urllib.request.Request(BASE + "/addon/v1/agent/generate", json.dumps(body).encode(), {"content-type": "application/json"})
                with urllib.request.urlopen(req, timeout=None if lim == float("inf") else lim) as r:
                    res = json.load(r)
                while res.get("state") in ("queued", "running", "pending"):
                    if time.time() - t0 > lim:
                        raise TimeoutError
                    time.sleep(1)
                    with urllib.request.urlopen(f"{BASE}/addon/v1/jobs/{urllib.parse.quote(res['job_id'], safe='')}", timeout=60) as r:
                        res = json.load(r)
            except urllib.error.HTTPError as e:
                res = {"state": "http_error", "error": {"message": e.read().decode()[:600]}}
            except TimeoutError:  # socket.timeout も TimeoutError
                timed_out = True
                cancel_running(t)
            except OSError as e:  # SonicForge の再起動などでつながらない: 待ってから同じ試し（seed も同じ）を投げ直す
                print("connection error, retry in 30s:", str(e)[:120], flush=True)
                time.sleep(30)
                genq.put(job)
                return
            gen_sec = round(time.time() - t0, 1)
            with lock:
                stats["gens"] += 1
            if timed_out:
                with lock:
                    stats["timeout"] += 1
                cand = {"tts_text": t, "seed": seed, "attempt": job["attempt"] + 1, "elapsed": gen_sec, "status": "rejected", "reason": f"打ち切り（{lim:.0f} 秒を超えた・暴走）", "kanaErrorRate": 9}
                settle(job, cand, retry_ok=True); return
            if not res.get("asset_id"):
                settle(job, {"tts_text": t, "seed": seed, "status": "error", "error": str(res.get("error"))[:300]}, retry_ok=False); return
            with urllib.request.urlopen(f"{BASE}/addon/v1/assets/{urllib.parse.quote(res['asset_id'], safe='')}/download", timeout=120) as r:
                data = r.read()
            item = (job, {"tts_text": t, "seed": seed, "attempt": job["attempt"] + 1, "elapsed": gen_sec, "data": data})
            if a.serial:
                check(*item)  # 重ねない（比べる用）: 書き起こしが済むまで次を投げない
            else:
                asrq.put(item)

    def asr_worker():
        while True:
            item = asrq.get()
            if item is None:
                return
            check(*item)

    def check(job, cand):
        if True:
            tmp = out / f"tmp-{threading.get_ident()}.wav"
            tmp.write_bytes(cand["data"])
            asr_t = R.haas(tmp)
            cer, ratio, words, added = R.compare_full(job["ref"], asr_t)
            dur = spoken_sec(tmp)
            spc = round(dur / max(1, len(R.kana(job["ref"]))), 3)
            # 関門: 長さの比 >1.12 は混入・暴走。誤り率 >0.4 は別の文。
            # 1 かなあたり 0.7 秒超は止まらずに上限まで喋った行（後ろの小声は書き起こしに出ない。
            # 実測 2026-12-07 の SonicForge 0.9.0: 1 字 1 秒の上限ちょうどの長さで返った。普通は 0.15〜0.3 秒）
            # 混入・暴走は「付け足し」の比で見る（読みの置き換えで伸びた長さは誤り率の側・2026-12-08）
            # 6 かな以下の短い台詞は 1 語でも 2 秒前後かかる（「読め。」2 かなで 1.8 秒・2026-12-08）ので、1 かなの秒数では
            # 見ず、声のある長さが 4 秒以内なら止まらずに喋り続けたとはみなさない
            nk = len(R.kana(job["ref"]))
            calm = spc <= 0.7 or (nk <= 6 and dur <= 4.0)
            ok = added <= 1.12 and cer <= 0.4 and calm
            if not ok and job["key"] in accept and added <= 1.5 and calm:
                ok = True
                cand["judge"] = accept[job["key"]]
            cand.update({"ref_text": job["ref"], "asr": asr_t, "kanaErrorRate": cer, "kanaLengthRatio": ratio, "kanaAddedRatio": added, "secPerKana": spc, "misread": words, "status": "ok" if ok else "rejected"})
            if not ok:
                cand["reason"] = ("混入・暴走（元の文に無い声が足されている）" if added > 1.12 else
                                  "書き起こしが元の文と離れている（誤り率 > 0.4）" if cer > 0.4 else
                                  f"止まらない（1 かな {spc} 秒・上限まで喋り続けた）")
            settle(job, cand, retry_ok=not (ok and cer <= 0.1))

    def settle(job, cand, retry_ok):
        b = job["best"]
        if b is None or (cand["status"] == "ok" and b["status"] != "ok") or (cand["status"] == b["status"] and cand.get("kanaErrorRate", 9) < b.get("kanaErrorRate", 9)):
            job["best"] = cand
        job["attempt"] += 1
        if a.deferred == "skip" and "止まらない" in (cand.get("reason") or "") and cand["status"] != "ok":
            defer(job["key"], cand["reason"]); finish(job, deferred=True); return
        if retry_ok and job["attempt"] < a.attempts:
            genq.put(job)
        else:
            finish(job)

    def finish(job, stop=False, deferred=False):
        b = job["best"] or {"status": "stopped"}
        data = b.pop("data", None)
        vid, c = vids[job["sid"]]
        rec = {"key": job["key"], "speaker": job["sid"], "name": c["name"], "engine": a.engine, "voice_id": vid, "post": c.get("post"), "radio": job["radio"], "mode": a.mode, "text": job["text"], **b, "doneAt": round(time.time(), 1), "parallel": a.parallel}
        if (stop and not data) or deferred:
            rec["status"] = "stopped"  # 後回しの行は記録しない（後回しの列で作る）
        if rec["status"] == "ok":
            p = out / "wav" / (job["key"].replace("/", "__") + ".wav")
            p.parent.mkdir(exist_ok=True)
            p.write_bytes(data)
            rec["wav"] = str(p.relative_to(out))
            rec["needsReview"] = bool(rec.get("misread")) and rec["kanaErrorRate"] > 0.05
        if rec["status"] != "stopped":
            write(rec)
        with lock:
            if rec["status"] in ("ok", "rejected"):
                stats[rec["status"]] += 1
            pending[0] -= 1
            n = stats["ok"] + stats["rejected"]
            if n and n % 25 == 0 and rec["status"] in ("ok", "rejected"):
                el = time.time() - stats["t0"]
                print(f"{time.strftime('%H:%M')} 済み {n}/{len(todo)} ok {stats['ok']} 不採用 {stats['rejected']} 打ち切り {stats['timeout']} {round(3600 * n / el)} 行/時", flush=True)
            if pending[0] == 0:
                for _ in range(a.parallel):
                    genq.put(None)
                asrq.put(None)

    if not todo:
        print("nothing to do", flush=True); return
    ths = [threading.Thread(target=gen_worker, daemon=True) for _ in range(a.parallel)] + [threading.Thread(target=asr_worker, daemon=True)]
    for th in ths:
        th.start()
    for th in ths:
        th.join()
    el = time.time() - stats["t0"]
    n = stats["ok"] + stats["rejected"]
    summary = {"mode": a.mode, "parallel": a.parallel, "lines": n, "ok": stats["ok"], "rejected": stats["rejected"], "timeouts": stats["timeout"],
               "generations": stats["gens"], "start": round(stats["t0"], 1), "end": round(time.time(), 1), "seconds": round(el), "linesPerHour": round(3600 * n / max(1, el), 1)}
    print("done", json.dumps(summary, ensure_ascii=False), flush=True)
    with (out / "runs.jsonl").open("a") as f:
        f.write(json.dumps({**summary, "finished": time.strftime("%Y-%m-%d %H:%M")}, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
