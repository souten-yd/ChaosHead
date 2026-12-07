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
            for name in ('game/index.html', 'game/core.wasm', 'preview/index.html', 'preview/poses.html',
                         'design/faction-mechanics/index.html', 'design/faction-mechanics/faction-parts.generated.js'):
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

    def test_faction_sd_sprites_match_variant_manifest(self):
        folder = ROOT / 'design/faction-mechanics/cores3'
        records = json.loads((folder / 'manifest.json').read_text())['records']
        with zipfile.ZipFile(DIST / 'chaoshead-cores3-sd.zip') as sd:
            for record in records:
                name = record['path']
                payload = sd.read('ChaosHead/story/variants/' + name)
                self.assertEqual(len(payload), 282240, name)
                self.assertEqual(sha(payload), record['sha256'], name)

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
