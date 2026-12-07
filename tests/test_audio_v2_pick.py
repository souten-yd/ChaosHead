"""音 v2 の効果音の既定（key ごとの選択 sfx_pick.json）が、ゲームへ埋め込む catalog と配布の ZIP に正しく入るか。音は鳴らさない。"""
import json, sys, unittest, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools/audio_v2'))
import catalog  # noqa: E402

V2 = ROOT / 'assets/audio/v2'


@unittest.skipUnless((V2 / 'sfx_pick.json').exists(), 'no v2 pick')
class SfxPick(unittest.TestCase):
    def setUp(self):
        self.man = json.loads((V2 / 'manifest.json').read_text())
        self.pick = json.loads((V2 / 'sfx_pick.json').read_text())['pick']
        v1 = json.loads((ROOT / 'assets/audio/manifest.json').read_text())
        self.cat = {e['key']: e for e in catalog.compose(v1, catalog.load_v2(V2 / 'manifest.json'))['sfx']}

    def test_every_key_has_a_choice(self):
        self.assertEqual(set(self.pick), {s['key'] for s in self.man['sfx']})
        self.assertTrue(set(self.pick.values()) <= {'synth', 'stable_audio'})

    def test_catalog_follows_the_choice(self):
        for k, v in self.pick.items():
            want = f'v2/sfx_sa/{k}.ogg' if v == 'stable_audio' else f'v2/sfx/{k}.ogg'
            self.assertEqual(self.cat[k]['ogg'], want, k)
            self.assertTrue((ROOT / 'assets/audio' / want).is_file(), want)

    def test_chosen_stable_audio_is_not_clipped_and_level_matches(self):
        alt = {s['key']: s for s in self.man['sfxAlt']}
        syn = {s['key']: s for s in self.man['sfx']}
        for k, v in self.pick.items():
            if v != 'stable_audio':
                continue
            self.assertFalse(alt[k]['clipped'], k)
            self.assertLessEqual(alt[k]['truePeak'], -0.5, k)
            # 混ぜて鳴らしても一つだけ大きすぎ・小さすぎにならない: 100 ms の最大が手元の合成（種類ごとの目標）から ±4 dB 以内
            if syn[k].get('peak100ms') is not None:
                self.assertLessEqual(abs(alt[k]['peak100ms'] - syn[k]['peak100ms']), 4.0, k)

    @unittest.skipUnless((ROOT / 'dist/chaoshead-browser-game.zip').exists(), 'dist not built')
    def test_zip_has_the_chosen_files(self):
        with zipfile.ZipFile(ROOT / 'dist/chaoshead-browser-game.zip') as z:
            names = set(z.namelist())
        for k in self.pick:
            self.assertTrue('assets/audio/' + self.cat[k]['ogg'] in names, 'ZIP に無い: ' + self.cat[k]['ogg'])
        self.assertTrue('assets/audio/v2/sfx_pick.json' in names, 'ZIP に sfx_pick.json が無い')


if __name__ == '__main__':
    unittest.main()
