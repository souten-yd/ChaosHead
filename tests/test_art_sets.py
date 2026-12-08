"""絵の組の切り替え（tools/art_set.py）の試験。
目的: (1) 既定（original）と既存の redesign の解決結果が、一般化の前と 1 バイトも変わらないこと、
(2) 名前を指定した組（試験の中で一時に作る架空の小さな組。リポジトリに絵は足さない）に切り替わること、
(3) 知らない名前・不正な名前は黙って original に落ちずに止まること、(4) 記録（record）が manifest の sha256 になること。
根拠: 新しい機体の組を「置いて名前を指定するだけ」で差し込む口の約束（assets/art-sets/README.md）。"""
import hashlib, json, os, shutil, subprocess, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / 'tools'
SETS = ROOT / 'assets/art-sets'

PROBE = r'''
import json,sys
sys.path.insert(0,%r)
import art_set as a
r=a.REF if hasattr(a,'REF') else None
keys=%r
out=dict(manifest=bool(a.manifest()),scenery=bool(a.scenery()),weapons=a.weapons_redesigned(),record=a.record())
rel=lambda p:None if p is None else str(p.relative_to(a.ROOT))
out['hull']=[rel(a.hull_sheet('bastion')),rel(a.hull_rgb('bastion'))]
out['base']=rel(a.base_rgb('x/ally/y'));out['bg']=rel(a.background_rgb(0))
out['wj']=rel(a.weapons_json());out['wr']=rel(a.weapon_rgb('k'))
out['units']={k:[rel(a.sheet(k,f,s,i)),rel(a.rgb(k,f,s,i)),a.authored(k) is not None,a.relative_sheet(k,f,s,i)] for k,f,s,i in keys}
print(json.dumps(out))
'''
def probe(env_art, keys):
    env = {k: v for k, v in os.environ.items() if k != 'CHAOSHEAD_ART'}
    if env_art is not None: env['CHAOSHEAD_ART'] = env_art
    p = subprocess.run([sys.executable, '-c', PROBE % (str(TOOLS), keys)], env=env, capture_output=True, text=True, cwd=ROOT)
    return p

def legacy(redesign, keys):
    """一般化の前の art_set.py の解決（参照実装）。"""
    R = ROOT / 'assets/redesign'
    m = json.loads((R / 'manifest.json').read_text()) if redesign else {}
    ent = {e['key']: e for e in m.get('units', [])}
    sc = m.get('scenery'); wp = bool(m.get('weapons'))
    def orig_sheet(f, s, i): return ROOT / (f'assets/chaoshead-sprites/sprites/{s}/{i:02}.png' if f.startswith('human-') else f'assets/expansion/{f}/sprites/{i:02}.png')
    def orig_rgb(f, s, i): return ROOT / (f'assets/chaoshead-sprites/sd/ChaosHead/units/{s}/{i:02}.rgb' if f.startswith('human-') else f'assets/expansion/sd/ChaosHead/units/{f}/{i:02}.rgb')
    rel = lambda p: None if p is None else str(p.relative_to(ROOT))
    out = dict(manifest=bool(m), scenery=bool(sc), weapons=wp)
    out['hull'] = [rel(R / 'fortresses/bastion/hull.png' if sc else ROOT / 'assets/fortresses/bastion/hull.png'), rel(R / 'fortresses/bastion/hull.rgb' if sc else ROOT / 'assets/fortresses/bastion/hull.rgb')]
    out['base'] = rel((R if sc else ROOT / 'assets') / 'modular/rgb/bases/x/ally/y.rgb')
    out['bg'] = rel(R / 'backgrounds/0.rgb' if sc else None)
    out['wj'] = rel((R if wp else ROOT / 'assets') / 'modular/weapons-parts.json')
    out['wr'] = rel((R if wp else ROOT / 'assets') / 'modular/rgb/weapons/k.rgb')
    out['units'] = {}
    for k, f, s, i in keys:
        e = ent.get(k)
        sh = R / e['sheet'] if e else orig_sheet(f, s, i)
        out['units'][k] = [rel(sh), rel(R / e['rgb'] if e else orig_rgb(f, s, i)), bool(e and e.get('rig')), '../' + rel(sh)]
    return out

def sample_keys():
    m = json.loads((ROOT / 'assets/redesign/manifest.json').read_text())
    keys = [[e['key'], e['faction'], 'ally' if e['faction'].endswith('ally') else 'enemy', e['id']] for e in m['units']]
    keys.append(['ally-99', 'human-ally', 'ally', 99])      # redesign に無い機体: 元の絵のまま
    keys.append(['zz-00', 'orbit', 'enemy', 0])             # 拡張の派閥
    return keys

class DefaultAndRedesignUnchanged(unittest.TestCase):
    def check(self, env_art, redesign):
        keys = sample_keys()
        p = probe(env_art, keys)
        self.assertEqual(p.returncode, 0, p.stderr)
        got = json.loads(p.stdout); got.pop('record')
        self.assertEqual(got, legacy(redesign, keys))
    def test_default_is_original_and_identical_to_before(self): self.check(None, False)
    def test_explicit_original_is_the_default(self): self.check('original', False)
    def test_empty_name_is_original(self): self.check('', False)
    def test_redesign_identical_to_before(self): self.check('redesign', True)
    def test_original_record_is_null(self):
        got = json.loads(probe(None, []).stdout)['record']
        self.assertEqual(got, dict(name='original', manifest=None, sha256=None))
    def test_redesign_record_hashes_manifest(self):
        got = json.loads(probe('redesign', []).stdout)['record']
        self.assertEqual(got['sha256'], hashlib.sha256((ROOT / 'assets/redesign/manifest.json').read_bytes()).hexdigest())

class NamedSet(unittest.TestCase):
    def setUp(self):
        self.name = f'zz-test-{os.getpid()}'
        self.dir = SETS / self.name
        (self.dir / 'sprites/human-ally').mkdir(parents=True)
        (self.dir / 'rigs/human-ally').mkdir(parents=True)
        (self.dir / 'rigs/human-ally/00.json').write_text('{}')
        (self.dir / 'manifest.json').write_text(json.dumps(dict(version=1, units=[dict(
            key='ally-00', faction='human-ally', id=0, width=48, height=48, frames=8, sha256='0' * 64,
            sheet='sprites/human-ally/00.png', rgb='sd/ChaosHead/units/human-ally/00.rgb', rig='rigs/human-ally/00.json')])))
    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)
        try: SETS.rmdir()          # 試験が作った空の assets/art-sets だけ消す（README があれば残る）
        except OSError: pass
    def test_named_set_switches_only_listed_units(self):
        p = probe(self.name, [['ally-00', 'human-ally', 'ally', 0], ['ally-01', 'human-ally', 'ally', 1]])
        self.assertEqual(p.returncode, 0, p.stderr)
        out = json.loads(p.stdout)
        base = f'assets/art-sets/{self.name}/'
        self.assertEqual(out['units']['ally-00'], [base + 'sprites/human-ally/00.png', base + 'sd/ChaosHead/units/human-ally/00.rgb', True, '../' + base + 'sprites/human-ally/00.png'])
        self.assertEqual(out['units']['ally-01'][0], 'assets/chaoshead-sprites/sprites/ally/01.png')       # 書かれていない機体は元の絵
        self.assertFalse(out['scenery']); self.assertEqual(out['hull'][0], 'assets/fortresses/bastion/hull.png')
        self.assertEqual(out['record'], dict(name=self.name, manifest=base + 'manifest.json',
            sha256=hashlib.sha256((self.dir / 'manifest.json').read_bytes()).hexdigest()))
    def test_named_set_does_not_touch_redesign(self):
        out = json.loads(probe(self.name, [['ally-05', 'human-ally', 'ally', 5]]).stdout)
        self.assertEqual(out['units']['ally-05'][0], 'assets/chaoshead-sprites/sprites/ally/05.png')

class UnknownNames(unittest.TestCase):
    def test_unknown_name_stops(self):
        p = probe('no-such-set-xyz', [])
        self.assertNotEqual(p.returncode, 0)
        self.assertIn('no such art set', p.stderr)
        self.assertEqual(p.stdout.strip(), '')       # original に落ちて何かを出力してはいけない
    def test_invalid_names_stop(self):
        for bad in ('../redesign', 'a/b', '.hidden', 'Original '):
            p = probe(bad, [])
            self.assertNotEqual(p.returncode, 0, bad)
    def test_rebuild_script_stops_on_unknown_name(self):
        env = dict(os.environ, CHAOSHEAD_ART='no-such-set-xyz')
        p = subprocess.run(['sh', str(TOOLS / 'rebuild_art.sh')], env=env, capture_output=True, text=True, cwd=ROOT)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn('no such art set', p.stderr)

if __name__ == '__main__':
    unittest.main()
