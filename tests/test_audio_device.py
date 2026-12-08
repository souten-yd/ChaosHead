"""機器（CoreS3 の SD・StopWatch の HTTP）の音が音 v2 から作られ、ファームが鳴らす枠と key がすべて埋まるか。音は鳴らさない。

目的と根拠:
- 0.4.2 で機器の音を v1 から v2 へ替えた（tools/audio_v2/device_audio.py・assets/audio/v2/device.json）。
- ファームは BGM を「勢力×5＋役」の id、効果音を kSoundNames（runtime/generated/Images.h）の並びの id で引く。
  id が 1 つでも欠けると、その場面は黙って無音になる（AudioBank.play は鳴らさずに戻る）。ここで欠けを捕まえる。
- 大きさは StopWatch の RAM の決まり（曲の置き場 1800 KB・効果音の置き場 2 MB）を超えないこと。
"""
import json, re, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools/audio_v2'))
import catalog, device_audio as D  # noqa: E402

V2 = ROOT / 'assets/audio/v2'


class DeviceAudioPlan(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads((V2 / 'device.json').read_text())
        cls.v1 = json.loads((ROOT / 'assets/audio/manifest.json').read_text())
        cls.v2 = json.loads((V2 / 'manifest.json').read_text())
        cls.factions = json.loads((ROOT / 'runtime/catalog.json').read_text())['factions']

    def test_every_faction_role_slot_has_a_v2_track(self):
        slots = self.plan['bgm']['slots']
        self.assertEqual([s['id'] for s in slots], list(range(60)))
        for s in slots:
            self.assertEqual(s['id'], self.factions.index(s['faction']) * 5 + D.ROLES.index(s['role']))
            self.assertIn(s['scene'], self.plan['bgm']['tracks'])
        self.assertEqual(set(self.plan['bgm']['tracks']), {s['scene'] for s in slots}, '使わない曲を SD に入れない')

    def test_slots_follow_the_v2_manifest_like_the_browser(self):
        # 同じ勢力・役でブラウザ版と機器が同じ曲を鳴らす（catalog.compose が maps で当てるのと同じ）
        cat = catalog.compose(self.v1, catalog.load_v2(V2 / 'manifest.json'))
        scene_of = {t['key']: t['scene'] for t in self.v2['bgm']}
        for e in cat['bgm']:
            sid = self.factions.index(e['faction']) * 5 + D.ROLES.index(e['role'])
            self.assertEqual(self.plan['bgm']['slots'][sid]['scene'], scene_of[e['key']], e['key'])

    def test_sound_keys_keep_the_firmware_order(self):
        names = re.search(r'kSoundNames\[\]=\{([^}]*)\}', (ROOT / 'runtime/generated/Images.h').read_text()).group(1)
        names = re.findall(r'"([a-z_]+)"', names)
        self.assertEqual([s['key'] for s in self.plan['sfx']], names)
        self.assertEqual([s['id'] for s in self.plan['sfx']], list(range(len(names))))

    def test_every_sound_the_firmware_plays_is_installed(self):
        # ファームと runtime/ の文字列のうち、効果音の key（v1 か v2）に当たるものはすべて SD に入っている
        known = {s['key'] for s in self.v1['sfx']} | {s['key'] for s in self.v2['sfx']}
        src = ''.join(p.read_text(errors='ignore') for d in ('ChaosHead', 'runtime') for p in (ROOT / d).glob('*.[hc]*'))
        used = set(re.findall(r'"([a-z_]+)"', src)) & known
        installed = {s['key'] for s in self.plan['sfx']}
        self.assertGreaterEqual(len(used), 30)
        self.assertEqual(used - installed, set(), 'ファームが鳴らすのに SD に無い効果音')

    def test_sources_follow_sfx_pick(self):
        pick = json.loads((V2 / 'sfx_pick.json').read_text())['pick']
        for s in self.plan['sfx']:
            want = f"v2/sfx_sa/{s['key']}.ogg" if pick[s['key']] == 'stable_audio' else f"v2/sfx/{s['key']}.ogg"
            self.assertEqual(s['ogg'], want, s['key'])
        for c in self.plan['cues']:
            self.assertEqual(c['ogg'], f"v2/cues/{c['key']}.ogg")

    def test_plan_matches_current_sources(self):
        # v2 の ogg を作り直したのに device.json が古い、を捕まえる（render も同じ理由で止まる）
        self.assertEqual(self.plan['recipe'], D.RECIPE)
        for e in list(self.plan['bgm']['tracks'].values()) + self.plan['sfx'] + self.plan['cues']:
            self.assertEqual(D.sha256(ROOT / 'assets/audio' / e['ogg']), e['oggSha256'], e['ogg'])

    def test_sizes_fit_the_stopwatch_memory(self):
        tracks = sorted((t['bytes'] for t in self.plan['bgm']['tracks'].values()), reverse=True)
        self.assertLessEqual(tracks[0], D.TRACK_MAX_BYTES)
        self.assertLessEqual(sum(tracks[:3]), 1800 * 1024, '戦闘曲＋ボス曲＋物語の曲が kTrackBudget に入らない')
        sfx = sum(s['bytes'] for s in self.plan['sfx'])
        v1 = sum(44 + 2 * int(round(s['duration'] * 16000)) for s in self.v1['sfx'])
        self.assertLessEqual(sfx, v1, '効果音の合計が v1 より増えた（StopWatch の取り寄せと置き場）')
        self.assertLess(sfx, 2 * 1024 * 1024)
        for t in self.plan['bgm']['tracks'].values():
            self.assertEqual(t['bytes'], 44 + 2 * t['length'])
            self.assertGreaterEqual(t['seconds'], D.LOOP_MIN_SEC)
            self.assertGreaterEqual(t['seamRatio'], 0.5, '継ぎ目に穴')

    def test_charge_sounds_are_not_shorter_than_v1(self):
        # 溜め・発射の長さはファームの演出の時間に合わせてある。v2 の音が v1 より短いときだけ短くなる
        for s in self.plan['sfx']:
            self.assertGreaterEqual(s['seconds'] + 1e-3, min(s['v1Seconds'], s['sourceSeconds']), s['key'])


@unittest.skipUnless((ROOT / '.runtime/sd/ChaosHead/manifest.json').exists(), 'SD not built')
class DeviceAudioInstalled(unittest.TestCase):
    def test_sd_records_point_at_v2_files(self):
        plan = json.loads((V2 / 'device.json').read_text())
        rec = {(r['kind'], r['id']): r for r in json.loads((ROOT / '.runtime/sd/ChaosHead/manifest.json').read_text())['records']}
        for s in plan['bgm']['slots']:
            self.assertEqual(rec[(8, s['id'])]['path'], f"/ChaosHead/audio/bgm/{s['scene']}.wav")
        for s in plan['sfx']:
            self.assertEqual(rec[(9, s['id'])]['bytes'], s['bytes'])
        for c in plan['cues']:
            self.assertEqual(rec[(10, c['id'])]['bytes'], c['bytes'])
        self.assertFalse((ROOT / '.runtime/sd/ChaosHead/audio/bgm/human-ally').exists(), 'v1 の WAV が残っている')


if __name__ == '__main__':
    unittest.main()
