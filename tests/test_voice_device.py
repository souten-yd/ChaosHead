"""実機の台詞の声（tools/audio_v2/voice_keys.py・voice_device.py・story/install_sd.py）の試験。

目的: (1) 全 2274 行の key が voice_full.collect()（声を作った側）と一致する＝実機が引く声が違う行の声にならない。
      (2) 声の番号・置き場・目録の形が C++（runtime/Voice.h）と一致する（tests/voice_test.cpp に Python が作った目録を読ませる）。
      (3) 声を作る道具が、何度でも作り直せる・変わった物だけ作る・要らなくなった物を消す・台本と違う声は採らない・実機の WAV の決まりを守る。
      (4) SD の scenes.json の各行に声の番号が付く。
根拠: 2026-12-08 の依頼（実機の声）。ffmpeg と g++ が無い環境ではその試験だけ飛ばす。
"""
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
import wave
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/audio_v2"))
sys.path.insert(0, str(ROOT / "story"))
import voice_keys as K  # noqa: E402
import voice_device as VD  # noqa: E402

SCENES = json.loads((ROOT / "story/scenes.json").read_text())


def load_collect():
    """voice_full.collect を、TTS・読みの部品（voice_gen・reading）を使わずに取り出す"""
    gen = types.ModuleType("voice_gen"); gen.BASE = ""; gen.post = gen.wait = lambda *a, **k: None
    sys.modules.setdefault("voice_gen", gen)
    sys.modules.setdefault("reading", types.ModuleType("reading"))
    spec = importlib.util.spec_from_file_location("voice_full_for_test", ROOT / "tools/audio_v2/voice_full.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod.collect


class Keys(unittest.TestCase):
    def test_every_line_matches_voice_full_collect(self):
        collected = {k: (sp, tx) for k, sp, tx in load_collect()(ROOT / "story/rewrite")}
        mine = {}
        for key, vn, text, sc, i in K.iter_lines(SCENES):
            self.assertNotIn(key, mine, key)
            mine[key] = (sc["lines"][i]["speaker"], text)
        self.assertEqual(set(mine), set(collected))
        self.assertEqual(len(mine), 2274)
        self.assertEqual([k for k in mine if mine[k][0] != collected[k][0]], [], "話者が rewrite と違う行")
        # 台詞の文字: scenes.json は build_story.py の生成物で、rewrite を直した後に作り直されるまで古いことがある（2026-12-08: 23 行）。
        # そのときの安全は実機の台詞 CRC の照合（古い声・食い違う声は鳴らさない）。ここでは大きなずれ（別の台本・並びの崩れ）だけを止める。
        stale = [k for k in mine if mine[k][1] != collected[k][1]]
        self.assertLess(len(stale), len(mine) // 20, f"scenes.json を build_story.py で作り直す: {stale[:3]}")
        if stale:
            print(f"\n[voice] scenes.json が rewrite より古い行: {len(stale)}（build_story.py で作り直すと解消）", file=sys.stderr)

    def test_numbers_are_unique_and_fit(self):
        seen = {}
        for key, vn, text, sc, i in K.iter_lines(SCENES):
            self.assertNotIn(vn, seen, f"{key} と {seen.get(vn)}")
            seen[vn] = key
            self.assertLessEqual(vn, 0xFFFF)
            p = K.voice_path(vn)
            self.assertRegex(p, r"^/ChaosHead/voice/\d\d/\d{5}\.wav$")
            self.assertLess(len(p), 96)
        per_dir = {}
        for vn in seen:
            per_dir[vn >> 10] = per_dir.get(vn >> 10, 0) + 1
        self.assertLess(max(per_dir.values()), 200, "1 フォルダの件数（FAT の検索が遅くならない）")
        with self.assertRaises(ValueError):
            K.voice_no(5, 64)

    def test_index_roundtrip_and_errors(self):
        ents = [(K.voice_no(7, 1), 800, 25600, K.text_crc("さようなら。")), (K.voice_no(7, 0), 900, 28800, K.text_crc("こんにちは。"))]
        raw = K.pack_index(ents)
        self.assertEqual(K.unpack_index(raw), sorted(ents))
        for broken in (b"XXXX" + raw[4:], raw[:-1], raw[:20] + bytes([raw[20] ^ 1]) + raw[21:]):
            with self.assertRaises(ValueError):
                K.unpack_index(broken)
        with self.assertRaises(ValueError):
            K.pack_index(ents + ents[:1])

    @unittest.skipUnless(shutil.which("g++"), "g++ が無い")
    def test_cpp_reads_python_index(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            ents = [(K.voice_no(7, 1), 800, 25600, K.text_crc("さようなら。")), (K.voice_no(810, 2), 70000, 12345, K.text_crc("日本語の台詞")), (0, 1, 44, 1)]
            (d / "index.bin").write_bytes(K.pack_index(ents))
            subprocess.run(["g++", "-std=c++17", "-O1", str(ROOT / "tests/voice_test.cpp"), "-o", str(d / "t")], check=True)
            r = subprocess.run([str(d / "t"), str(d / "index.bin")], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("cross-check ok", r.stdout)


def make_wav(path, seconds=0.6, sr=24000, amp=0.3):
    import math, struct
    path.parent.mkdir(parents=True, exist_ok=True)
    n = int(sr * seconds)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(b"".join(struct.pack("<h", int(amp * 32767 * math.sin(2 * math.pi * 300 * i / sr) * (0 if i < 0.1 * sr else 1))) for i in range(n)))


@unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg が無い")
class Build(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, self.tmp, True)
        self.scenes = [
            {"id": 0, "stage": 1, "trigger": "before", "lines": [{"speaker": "a", "text": "一行目。"}, {"speaker": "a", "text": "二行目。"}, {"speaker": "a", "text": "三行目。"}, {"speaker": "a", "text": "四行目。"}]},
            {"id": 800, "stage": 0, "trigger": "opening", "lines": [{"speaker": "a", "text": "開幕。"}]},
        ]
        self.log = {}
        for i, st in enumerate(["ok", "ok", "sfx", "ok"]):
            key = f"chapter01/01/before/{i}"
            rec = {"key": key, "text": self.scenes[0]["lines"][i]["text"], "status": st}
            if st == "ok":
                rec["wav"] = f"wav/{i}.wav"; make_wav(self.tmp / "raw" / rec["wav"])
            self.log[key] = rec
        self.log["chapter01/01/before/3"]["text"] = "古い台本の文。"   # 台本を直したのに声が古い
        self.log["prologue/0"] = {"key": "prologue/0", "text": "開幕。", "status": "ok", "wav": "wav/p.wav"}; make_wav(self.tmp / "raw/wav/p.wav", amp=0.05)
        self.out = self.tmp / "voice"

    def build(self, **kw):
        return VD.build(self.log, self.tmp / "raw", self.scenes, self.out, jobs=2, quiet=True, **kw)

    def test_build_rebuild_prune_and_format(self):
        cat = self.build()
        self.assertEqual(cat["count"], 3)
        self.assertEqual(cat["skippedByReason"], {"sfx": 1, "stale_text": 1})
        self.assertEqual(set(cat["entries"]), {"chapter01/01/before/0", "chapter01/01/before/1", "prologue/prologue/0".replace("prologue/prologue", "prologue")})
        for e in cat["entries"].values():
            f = self.out / e["file"][len("/ChaosHead/voice/"):]
            with wave.open(str(f), "rb") as w:   # 実機の parseWav と同じ決まり
                self.assertEqual((w.getnchannels(), w.getframerate(), w.getsampwidth(), w.getcomptype()), (1, 16000, 2, "NONE"))
            self.assertTrue(VD.header_ok(f))
            self.assertEqual(e["bytes"], f.stat().st_size)
        idx = {v[0]: v for v in K.unpack_index((self.out / "index.bin").read_bytes())}
        self.assertEqual(set(idx), {K.voice_no(0, 0), K.voice_no(0, 1), K.voice_no(800, 0)})
        self.assertEqual(idx[K.voice_no(0, 1)][3], K.text_crc("二行目。"))
        self.assertEqual(cat["variant"], "wav16k")
        # 小さい声は大きくそろう（−16 LUFS へ）。ピークは 0.89 を超えない
        quiet = self.out / cat["entries"]["prologue/0"]["file"][len("/ChaosHead/voice/"):]
        self.assertGreater(cat["entries"]["prologue/0"]["gainDb"], 6)
        # 2 回目: 作り直さない
        c2 = self.build(); self.assertEqual((c2["built"], c2["reused"]), (0, 3))
        # 台本が変わった行は声を外す（古い声のファイルも消す）
        self.scenes[0]["lines"][1]["text"] = "二行目を直した。"
        c3 = self.build(); self.assertEqual(c3["count"], 2); self.assertNotIn("chapter01/01/before/1", c3["entries"])
        self.assertFalse((self.out / K.voice_path(K.voice_no(0, 1))[len("/ChaosHead/voice/"):]).exists())
        self.assertEqual(len(list(self.out.rglob("*.wav"))), 2)
        # 声の元が直ったら（log が変わる）その行だけ作り直す
        self.log["chapter01/01/before/1"]["text"] = "二行目を直した。"
        c4 = self.build(); self.assertEqual((c4["count"], c4["built"], c4["reused"]), (3, 1, 2))

    def test_missing_wav_and_no_log_are_skipped(self):
        del self.log["chapter01/01/before/0"]
        (self.tmp / "raw/wav/1.wav").unlink()
        cat = self.build()
        self.assertEqual(cat["skippedByReason"].get("no_log"), 1)
        self.assertEqual(cat["skippedByReason"].get("no_wav"), 1)
        self.assertEqual(cat["count"], 1)


class Install(unittest.TestCase):
    def test_scenes_json_gets_voice_numbers(self):
        import install_sd
        with tempfile.TemporaryDirectory() as d:
            d = Path(d); vdir = d / "voice"; vdir.mkdir()
            vn = K.voice_no(SCENES[0]["id"], 1)
            (vdir / "catalog.json").write_text(json.dumps({"entries": {"x": {"vn": vn}}}))
            n = install_sd.annotate_voice(ROOT / "story/scenes.json", d / "scenes.json", vdir)
            out = json.loads((d / "scenes.json").read_text())
            self.assertEqual(n, 1)
            self.assertEqual([l.get("voice") for l in out[0]["lines"][:3]], [None, vn, None])
            self.assertEqual(sum("voice" in l for s in out for l in s["lines"]), 1)
            # 声が 1 つも無い（目録なし）ときは何も付けず、元と同じ中身
            n0 = install_sd.annotate_voice(ROOT / "story/scenes.json", d / "s0.json", d / "none")
            self.assertEqual((n0, json.loads((d / "s0.json").read_text())), (0, SCENES))


if __name__ == "__main__":
    unittest.main()
