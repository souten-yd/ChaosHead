"""ブラウザ版の台詞の声: key の一致・符号化の道具・声の包みの中身。
目的: 台本の各行の voice key が、声を作った側（voice_full.collect）の key と食い違わないこと（食い違うと違う台詞の声が鳴る）、
道具が何度でも作り直せて log の「最後の記録」だけを採ること、包みを展開すると game/voice/ に入ること。
numpy が無い環境では符号化の試験だけ飛ばす（GPTSoVITS の venv など numpy のある python で走らせる）。
ゲームの切り替えは tools/verify_voice_web.cjs。"""
import json, shutil, subprocess, sys, tempfile, unittest, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools/audio_v2'))
import voice_keys, voice_pack  # noqa: E402

try:
    import numpy, scipy  # noqa: F401
    HAVE_NUMPY = shutil.which('ffmpeg') is not None
except ImportError:
    HAVE_NUMPY = False


def bundle_lines():
    text = (ROOT / 'story/bundle.js').read_text()
    data = json.loads(text[len('window.ChaosStoryData='):].rstrip().rstrip(';'))
    return [(l['voice'], l['speaker'], l['text']) for s in data['scenes'] for l in s['lines'] if 'voice' in l]


class VoiceKeys(unittest.TestCase):
    def test_every_story_line_has_the_key_voice_full_makes(self):
        want = voice_keys.collect(ROOT / 'story/rewrite')
        got = bundle_lines()
        self.assertEqual(len(want), 2274)
        self.assertEqual(len(got), len({k for k, _, _ in got}), 'key が重なっている')
        self.assertEqual({k for k, _, _ in want}, {k for k, _, _ in got})
        speakers = {k: s for k, s, _ in want}
        self.assertEqual([k for k, s, _ in got if speakers[k] != s], [], '話者が違う行')

    def test_text_drift_is_only_the_known_stale_build(self):
        # bundle.js は campaign.json / StoryData.h（wasm）から作る。story/rewrite の言い換えを入れた後に story/build_all.py を回すと 0 になる
        texts = {k: t for k, _, t in voice_keys.collect(ROOT / 'story/rewrite')}
        drift = [k for k, _, t in bundle_lines() if texts[k] != t]
        self.assertLessEqual(len(drift), 30, f'台本の本文がソースとずれている行が多い: {drift[:5]}（story/build_all.py を回す）')

    def test_key_shapes(self):
        self.assertEqual(voice_keys.stage_key(1, 'before', 0), 'chapter01/01/before/0')
        self.assertEqual(voice_keys.stage_key(100, 'victory', 3), 'chapter10/100/victory/3')
        self.assertEqual(voice_keys.file_name('transit/809/1'), 'transit__809__1')

    def test_encoder_reuses_the_shared_collect(self):
        self.assertIn('from voice_keys import collect', (ROOT / 'tools/audio_v2/voice_full.py').read_text())
        self.assertNotIn('def collect', (ROOT / 'tools/audio_v2/voice_full.py').read_text())


class VoicePack(unittest.TestCase):
    def test_pack_extracts_beside_the_game_and_keeps_the_limit(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d); v = d / 'voice'; v.mkdir()
            (v / 'a__0.opus').write_bytes(b'OggS-a'); (v / 'b__1.opus').write_bytes(b'OggS-b')
            index = {'format': 1, 'stamp': 's', 'count': 2, 'voices': {'a/0': {'file': 'a__0.opus', 'sec': 1}, 'b/1': {'file': 'b__1.opus', 'sec': 2}}}
            (v / 'index.json').write_text(json.dumps(index)); (v / 'index.js').write_text('window.ChaosVoiceIndex=' + json.dumps(index) + ';\n')
            out = d / 'pack.zip'
            self.assertGreater(voice_pack.build_pack(v, out), 0)
            with zipfile.ZipFile(out) as z:
                self.assertIsNone(z.testzip())
                self.assertEqual(sorted(z.namelist()), ['VOICE.txt', 'game/voice/a__0.opus', 'game/voice/b__1.opus', 'game/voice/index.js', 'game/voice/index.json'])
            with self.assertRaises(SystemExit):
                voice_pack.build_pack(v, d / 'big.zip', limit_bytes=10)
            self.assertFalse((d / 'big.zip').exists())

    def test_release_attaches_the_pack_only_when_present(self):
        text = (ROOT / 'tools/publish_release.py').read_text()
        self.assertIn("'chaoshead-voice-pack.zip'", text)
        self.assertIn('.exists()', text)
        self.assertIn('voice_pack.build_pack', (ROOT / 'tools/build_playable_packs.py').read_text())


@unittest.skipUnless(HAVE_NUMPY, 'numpy/scipy/ffmpeg needed')
class VoiceEncoder(unittest.TestCase):
    def test_last_record_wins_only_ok_is_encoded_and_rerun_is_cheap(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d); main = d / 'main'; (main / 'wav').mkdir(parents=True)
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'sine=frequency=300:duration=1.2', '-ar', '24000', '-ac', '1', str(main / 'wav/x__0.wav')], check=True)
            shutil.copy(main / 'wav/x__0.wav', main / 'wav/x__1.wav')
            rows = [{'key': 'x/0', 'status': 'rejected'}, {'key': 'x/0', 'status': 'ok', 'wav': 'wav/x__0.wav', 'post': 'none', 'radio': False},
                    {'key': 'x/1', 'status': 'ok', 'wav': 'wav/x__1.wav', 'post': 'none', 'radio': True},
                    {'key': 'x/2', 'status': 'sfx'}, {'key': 'x/1', 'status': 'ok', 'wav': 'wav/x__1.wav', 'post': 'none', 'radio': False}]
            (main / 'log.jsonl').write_text('\n'.join(json.dumps(r) for r in rows) + '\n')
            out = d / 'out'
            cmd = [sys.executable, str(ROOT / 'tools/audio_v2/voice_web.py'), str(main), str(out), '--jobs', '2']
            r = subprocess.run(cmd, capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0, 'ALLDONE が無いのに作った')
            (main / 'ALLDONE').write_text('')
            r = subprocess.run(cmd, capture_output=True, text=True); self.assertEqual(r.returncode, 0, r.stderr)
            index = json.loads((out / 'index.json').read_text())
            self.assertEqual(sorted(index['voices']), ['x/0', 'x/1'])
            self.assertTrue((out / 'index.js').read_text().startswith('window.ChaosVoiceIndex='))
            probe = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,channels', '-of', 'json', str(out / 'x__0.opus')], capture_output=True, text=True).stdout)
            self.assertEqual((probe['streams'][0]['codec_name'], probe['streams'][0]['channels']), ('opus', 1))
            self.assertAlmostEqual(index['voices']['x/0']['sec'], 1.2, delta=0.3)
            self.assertIn('(0 encoded)', subprocess.run(cmd, capture_output=True, text=True).stdout)


if __name__ == '__main__':
    unittest.main()
