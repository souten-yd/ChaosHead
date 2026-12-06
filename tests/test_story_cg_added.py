"""Claude が足したイベント CG（story/cg_added.json）が authored の CG と混ざらず、切れば元に戻ること。
目的: 利用者の依頼「追加したものは分かるようにし、Codex の物と混ぜない・ダメなら作り直させる」を守る。
  - 追加の絵は author=claude-added で cg/added/ にだけあり、authored の cg_manifest.json には入らない
  - cg_assign.json の追加の絵には authored の fallback があり、追加を切ると attach_cg.py がそれを使う
  - 第4〜5章の出撃前の 20 場面はすべて場面ごとの表で選ばれている（順送りに戻っていない）"""
import json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STORY = ROOT / 'story'


class AddedCG(unittest.TestCase):
    def test_added_pictures_are_marked_and_apart(self):
        added = json.loads((STORY / 'cg_added.json').read_text())
        authored = json.loads((STORY / 'cg_manifest.json').read_text())
        self.assertTrue(added['records'])
        for r in added['records']:
            self.assertEqual(r['author'], 'claude-added')
            self.assertTrue(r['path'].startswith('cg/added/'))
            self.assertTrue(200 <= r['id'] <= 254)
            self.assertTrue((STORY / r['source']).is_file())
        self.assertFalse([r for r in authored['records'] if 'added' in r['path']])

    def test_every_added_assignment_has_an_authored_fallback(self):
        scenes = json.loads((STORY / 'cg_assign.json').read_text())['scenes']
        authored = {r['path'] for r in json.loads((STORY / 'cg_manifest.json').read_text())['records']}
        for key, entry in scenes.items():
            if entry['cg'].startswith('cg/added/'):
                self.assertIn(entry.get('fallback'), authored, key)
            else:
                self.assertIn(entry['cg'], authored, key)
        self.assertEqual(sorted(int(k.split(':')[0]) for k in scenes if k.endswith(':before')), list(range(31, 51)))

    def test_switching_added_off_uses_the_fallbacks(self):
        with tempfile.TemporaryDirectory() as tmp:
            story = Path(tmp) / 'story'
            shutil.copytree(STORY, story, ignore=shutil.ignore_patterns('evidence', 'portraits', 'art', 'bundle.js', 'boss', 'navigation'))
            env = dict(os.environ, CHAOSHEAD_CG_ADDED='0')
            subprocess.run([sys.executable, str(story / 'attach_cg.py')], check=True, env=env, capture_output=True)
            refs = json.loads((story / 'cg_refs.json').read_text())
            scenes = json.loads((story / 'cg_assign.json').read_text())['scenes']
            self.assertFalse([v for v in refs.values() if v.startswith('cg/added/')])
            for key, entry in scenes.items():
                self.assertEqual(refs[key], entry.get('fallback', entry['cg']), key)


if __name__ == '__main__':
    unittest.main()
