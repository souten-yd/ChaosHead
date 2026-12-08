"""配布物の整合: ZIP の中身が、リポジトリの生成物（ブラウザ版・wasm・目録・版）と一致しているか。
目的: 生成物を作り直したのに dist/ を作り直し忘れる、版や catalogCrc がずれる、を捕まえる（Phase 2 の配布の要件）。
dist/ はコミットしない（GitHub Release `dev` に置く）。tools/build_playable_packs.py で作った手元の dist/ を、tools/publish_release.py が上げる前にこの試験で確かめる。dist/ が無ければ飛ばす。"""
import hashlib, json, re, unittest, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
def sha(b): return hashlib.sha256(b).hexdigest()

@unittest.skipUnless((DIST / 'chaoshead-browser-game.zip').exists(), 'dist not built')
class DistConsistency(unittest.TestCase):
    def test_browser_zip_matches_repository(self):
        with zipfile.ZipFile(DIST / 'chaoshead-browser-game.zip') as z:
            for name in ('game/index.html', 'game/core.wasm'):
                self.assertEqual(sha(z.read(name)), sha((ROOT / name).read_bytes()), f'{name} in the ZIP is stale: run tools/build_playable_packs.py')
    def test_sd_zip_manifest_matches_catalog(self):
        crc = json.loads((ROOT / 'runtime/catalog.json').read_text())['catalogCrc']
        header = re.search(r'kCatalogCrc=(\d+)u', (ROOT / 'runtime/generated/Catalog.h').read_text()).group(1)
        self.assertEqual(int(header), crc)
        with zipfile.ZipFile(DIST / 'chaoshead-cores3-sd.zip') as z:
            manifest = json.loads(z.read('ChaosHead/manifest.json'))
            self.assertEqual(manifest.get('catalogCrc'), crc, 'SD pack built from another catalog')
            app = json.loads(z.read('apps/chaoshead/app.json'))
            self.assertEqual(app['sha256'], sha(z.read('apps/chaoshead/app.bin')))
            # 目的: ランチャーのホームに専用の絵と色が出ること（M5BootLoader docs/app-guide.md 5.1）。
            # icon は 32×32 の RGB565 を base64 にしたもの。2048 バイトでないとランチャーは黙って無視して頭文字に戻す。
            import base64
            self.assertEqual(len(base64.b64decode(app['icon'])), 2048)
            self.assertRegex(app['color'], r'^#[0-9A-Fa-f]{6}$')
    def test_art_set_record_in_browser_and_sd_zips(self):
        # 目的: どの絵の組で作った包みか分かること。名前と manifest の sha256 が、今の CHAOSHEAD_ART の組と一致する。
        import os, sys
        sys.path.insert(0, str(ROOT / 'tools')); import art_set
        expected = art_set.record()
        with zipfile.ZipFile(DIST / 'chaoshead-browser-game.zip') as z:
            self.assertEqual(json.loads(z.read('art-set.json')), expected, 'browser ZIP built from another art set')
        with zipfile.ZipFile(DIST / 'chaoshead-cores3-sd.zip') as z:
            self.assertEqual(json.loads(z.read('ChaosHead/art-set.json')), expected, 'SD ZIP built from another art set')
        if expected['sha256']:
            self.assertEqual(expected['sha256'], sha((ROOT / expected['manifest']).read_bytes()))
    def test_versions_agree(self):
        version = re.search(r'CHAOS_VERSION\s+"([^"]+)"', (ROOT / 'ChaosHead/Version.h').read_text()).group(1)
        with zipfile.ZipFile(DIST / 'chaoshead-cores3-sd.zip') as z:
            self.assertEqual(json.loads(z.read('apps/chaoshead/app.json'))['version'], version)
        self.assertIn(version, (ROOT / 'README.md').read_text(), 'README does not state the firmware version')


@unittest.skipUnless((DIST / 'story-distribution.json').exists(), 'dist not built')
class StoryDistConsistency(unittest.TestCase):
    def test_story_browser_and_sd_payloads_match_real_manifest(self):
        manifest=json.loads((ROOT/'story/portrait_manifest.json').read_text())
        with zipfile.ZipFile(DIST/'chaoshead-browser-game.zip') as web,zipfile.ZipFile(DIST/'chaoshead-cores3-sd.zip') as sd:
            for name in ('index.html','bundle.js','dialogue_ui.js','portrait_manifest.json'):
                self.assertEqual(web.read('story/'+name),(ROOT/'story'/name).read_bytes())
            for record in manifest['records']:
                if record['format']=='rgb565le':
                    raw=sd.read('ChaosHead/story/'+record['path'])
                else:
                    raw=web.read('story/'+record['path'])
                self.assertEqual(sha(raw),record['sha256'])
    def test_arc_index_sd_sprite_matches_variant_manifest(self):
        rig = ROOT / 'design/redesign/roster/rigs/prism-arcindex'
        manifest = json.loads((rig / 'cores3.json').read_text())
        with zipfile.ZipFile(DIST / 'chaoshead-cores3-sd.zip') as sd:
            payload = sd.read('ChaosHead/story/variants/arc-index.rgb')
        self.assertEqual(sha(payload), manifest['sha256'])
        self.assertEqual(len(payload), manifest['frames'] * manifest['width'] * manifest['height'] * 2)
        self.assertEqual(payload, (rig / manifest['path']).read_bytes())

    def test_expansion_pack_matches_only_registered_exports(self):
        prefix = 'story/expansion/'
        manifest = json.loads((ROOT / prefix / 'manifest.json').read_text())
        with zipfile.ZipFile(DIST / 'chaoshead-story-expansion.zip') as pack:
            registered = {prefix + record['path'] for record in manifest['records']}
            packaged = {name for name in pack.namelist() if name.startswith(prefix + 'portraits/')}
            self.assertEqual(packaged, registered)
            self.assertEqual(json.loads(pack.read(prefix + 'manifest.json')), manifest)
            for record in manifest['records']:
                self.assertEqual(sha(pack.read(prefix + record['path'])), record['sha256'])

    def test_distribution_checksums_and_incomplete_flag(self):
        manifest=json.loads((DIST/'story-distribution.json').read_text())
        self.assertFalse(manifest['productionComplete'])
        for name,record in manifest['files'].items():
            raw=(DIST/name).read_bytes()
            self.assertEqual(len(raw),record['bytes'])
            self.assertEqual(sha(raw),record['sha256'])

if __name__ == '__main__': unittest.main()
