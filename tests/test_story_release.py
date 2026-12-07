"""Story release pipeline: which chapters ship, and what stops a broken chapter from shipping.

Purpose: new chapters are added by dropping story/chapterNN.json (+ art) and running
story/build_all.py, with no code change. These tests pin that contract:
- the release is derived from the chapter files (complete + contiguous, optional cap),
- a released chapter with a missing portrait, unknown speaker, bad CG, missing moment or a
  boss-scene mismatch fails the check, while an unfinished chapter never blocks the build,
- the committed build outputs match the chapter sources (a forgotten rebuild fails),
- CoreS3 (native C++) and the browser (WebAssembly) read the same release from
  runtime/StoryRelease.h through runtime/Campaign.h, so the decision is never written twice.
"""
import importlib.util, json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'story'))
spec = importlib.util.spec_from_file_location('check_release', ROOT / 'story/check_release.py')
check = importlib.util.module_from_spec(spec); spec.loader.exec_module(check)
release = check.release


def sandbox(keep_chapters=None):
    """A copy of the story sources. keep_chapters=N removes chapterNN.json beyond N, so the tests
    can add chapters even when the repository already ships all of them."""
    # The release mechanics are the same code for both scripts; they are pinned here with the
    # earlier script's layout (story/chapterNN.json), selected for this test only (ReleaseTests restores it).
    os.environ['CHAOS_STORY_SCRIPT'] = 'codex'
    directory = tempfile.TemporaryDirectory()
    root = Path(directory.name)
    shutil.copytree(ROOT / 'story', root / 'story', ignore=shutil.ignore_patterns('art', 'evidence', 'bundle.js', 'boss', 'source', 'sprites'))
    (root / 'runtime').mkdir()
    shutil.copyfile(ROOT / 'runtime/stages.json', root / 'runtime/stages.json')
    shutil.copyfile(ROOT / 'runtime/StoryBoss.h', root / 'runtime/StoryBoss.h')
    # The repository may hold chapters back (story/release.json); the sandbox starts without a cap.
    (root / 'story/release.json').unlink(missing_ok=True)
    if keep_chapters is not None:
        for path in (root / 'story').glob('chapter[0-9][0-9].json'):
            if int(path.stem[7:]) > keep_chapters:
                path.unlink()
    return directory, root


def edit(root, number, change):
    path = root / f'story/chapter{number:02d}.json'
    rows = json.loads(path.read_text())
    change(rows)
    path.write_text(json.dumps(rows, ensure_ascii=False))


def complete_chapter(root, number):
    """Author every stage of a chapter by reusing chapter 1's lines (structure only)."""
    template = json.loads((root / 'story/chapter01.json').read_text())
    rows = []
    for stage, source in zip(release.chapter_stages(number), template):
        row = json.loads(json.dumps(source))
        row['stage'] = stage
        if stage % 5 == 0 and 'boss' not in row['scenes']:
            row['scenes']['boss'] = row['scenes']['start']
        if stage % 5 and 'boss' in row['scenes']:
            del row['scenes']['boss']
        rows.append(row)
    (root / f'story/chapter{number:02d}.json').write_text(json.dumps(rows, ensure_ascii=False))


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.saved = os.environ.pop('CHAOS_STORY_SCRIPT', None)

    def tearDown(self):
        os.environ.pop('CHAOS_STORY_SCRIPT', None)
        if self.saved is not None:
            os.environ['CHAOS_STORY_SCRIPT'] = self.saved

    def test_repository_release_is_valid_and_built(self):
        errors, warnings, info = check.check_sources()
        self.assertEqual(errors, [])
        self.assertGreaterEqual(info['releasedChapters'], 5)
        self.assertEqual(check.check_generated(info=info), [])

    def test_unfinished_chapter_is_not_released_and_does_not_fail(self):
        directory, root = sandbox()
        with directory:
            edit(root, 1, lambda rows: rows.pop())  # chapter 1 now lacks stage 10
            info = release.compute(root)
            self.assertEqual(info['releasedChapters'], 0, 'later chapters must not ship past a gap')
            self.assertEqual(info['chapters'][0]['status'], 'writing')
            errors, _, _ = check.check_sources(root)
            self.assertEqual(errors, [])

    def test_new_chapter_ships_by_adding_its_file(self):
        directory, root = sandbox(keep_chapters=5)
        with directory:
            before = release.compute(root)['releasedChapters']
            for number in range(before + 1, 8):
                complete_chapter(root, number)
            self.assertEqual(release.compute(root)['releasedThrough'], 70)
            (root / 'story/release.json').write_text('{"maxChapter": 6}')
            info = release.compute(root)
            self.assertEqual(info['releasedThrough'], 60)
            self.assertEqual(info['chapters'][6]['status'], 'held')
            self.assertEqual(check.check_sources(root)[0], [])

    def test_broken_released_chapter_fails(self):
        cases = {
            'unknown speaker': lambda rows: rows[0]['scenes']['before'][0].__setitem__(0, 'nobody'),
            'empty text': lambda rows: rows[0]['scenes']['before'][0].__setitem__(1, ' '),
            'missing moment': lambda rows: rows[1]['scenes'].pop('victory'),
            'boss mismatch': lambda rows: rows[4]['scenes'].pop('boss'),
            'boss on plain stage': lambda rows: rows[0]['scenes'].__setitem__('boss', rows[0]['scenes']['start']),
            'bad expression': lambda rows: rows[0]['scenes']['start'][0].append({'expression': 'grin'}),
            'unknown option': lambda rows: rows[0]['scenes']['start'][0].append({'colour': 'red'}),
            'missing CG': lambda rows: rows[0]['scenes']['start'][0].append({'cg': 'cg/999.png'}),
            'stage outside chapter': lambda rows: rows[2].__setitem__('stage', 99),
        }
        for name, change in cases.items():
            with self.subTest(name):
                directory, root = sandbox()
                with directory:
                    edit(root, 1, change)
                    errors, _, _ = check.check_sources(root)
                    self.assertTrue(errors, name)

    def test_charon_stage_counts_as_boss_stage(self):
        """CHARON enters as a boss on 68 (no regular boss there): its "boss" moment is required, not an error."""
        self.assertEqual(check.charon_stages(ROOT), {68, 85, 100})
        directory, root = sandbox()
        with directory:
            edit(root, 7, lambda rows: rows[7]['scenes'].pop('boss'))
            errors, _, _ = check.check_sources(root)
            self.assertTrue(any('作戦68: boss stage has no "boss" scene' in e for e in errors), errors)

    def test_missing_portrait_blocks_only_released_chapters(self):
        directory, root = sandbox()
        with directory:
            speaker = json.loads((root / 'story/chapter01.json').read_text())[0]['scenes']['before'][0][0]
            (root / f'story/portraits/{speaker}/front.png').unlink()
            errors, _, _ = check.check_sources(root)
            self.assertTrue(any('no portrait' in e for e in errors))

    def test_forgotten_rebuild_is_detected(self):
        directory, root = sandbox()
        with directory:
            (root / 'game').mkdir()
            edit(root, 1, lambda rows: rows[0]['scenes']['before'][0].__setitem__(1, '書き換えた台詞'))
            errors = check.check_generated(root)
            self.assertTrue(any('stale' in e for e in errors))

    def test_release_header_follows_new_chapter(self):
        directory, root = sandbox(keep_chapters=5)
        with directory:
            shutil.copyfile(ROOT / 'runtime/StoryData.h', root / 'runtime/StoryData.h')
            (root / 'runtime/StoryRelease.h').write_text(release.header(root=root))
            self.assertIn('kReleasedThrough=50;', release.header(root=root))
            complete_chapter(root, 6)
            self.assertIn('kReleasedThrough=60;', release.header(root=root))
            errors = check.check_generated(root)
            self.assertTrue(any('StoryRelease.h is stale' in e for e in errors))

    def expected_flow(self, info):
        """The rules in runtime/Campaign.h written out from release.py's numbers."""
        through = info['releasedThrough']
        rows = []
        for stage in (1, 2, 10, 11, 41, 50, 51, 60, 61, 100):
            ok = 1 <= stage <= through
            rows.append([stage, int(ok), int(ok and stage % 10 == 1), int(ok and stage % 10 == 0)])
        cont = [[u, min(max(u, 1), 100) if min(max(u, 1), 100) <= through else 0] for u in (0, 1, 7, 50, 51, 100, 120)]
        return dict(through=through, stages=rows, cont=cont)

    def test_cores3_and_browser_share_the_release_rules(self):
        info = release.compute()
        expected = self.expected_flow(info)
        stages = ','.join(str(r[0]) for r in expected['stages'])
        unlocked = ','.join(str(r[0]) for r in expected['cont'])
        compiler = shutil.which('g++') or shutil.which('clang++')
        if compiler:
            with tempfile.TemporaryDirectory() as tmp:
                source = Path(tmp) / 'flow.cpp'
                source.write_text('#include <cstdio>\n#include <initializer_list>\n#include "%s"\nint main(){using namespace chaos::story;'
                                  'printf("%%d\\n",int(kReleasedThrough));for(int s:{%s})printf("%%d %%d %%d %%d\\n",s,released(s),opensChapter(s),closesChapter(s));'
                                  'for(int u:{%s})printf("%%d %%d\\n",u,continueStage(u));}' % (ROOT / 'runtime/Campaign.h', stages, unlocked))
                subprocess.run([compiler, '-std=c++17', str(source), '-o', str(Path(tmp) / 'flow')], check=True)
                lines = subprocess.run([str(Path(tmp) / 'flow')], check=True, capture_output=True, text=True).stdout.split('\n')
            self.assertEqual(int(lines[0]), expected['through'])
            rows = [list(map(int, l.split())) for l in lines[1:] if l]
            self.assertEqual(rows, expected['stages'] + expected['cont'])
        node = shutil.which('node')
        if node:
            script = ('const fs=require("fs");WebAssembly.instantiate(fs.readFileSync(process.argv[1])).then(({instance})=>{const c=instance.exports;'
                      'c.__wasm_call_ctors?.();c.initialize();const out=[c.storyReleasedThrough()];'
                      'for(const s of [%s])out.push([s,c.storyReleased(s),c.storyOpensChapter(s),c.storyClosesChapter(s)]);'
                      'for(const u of [%s])out.push([u,c.storyContinueStage(u)]);console.log(JSON.stringify(out))})' % (stages, unlocked))
            out = json.loads(subprocess.run([node, '-e', script, str(ROOT / 'game/core.wasm')], check=True, capture_output=True, text=True).stdout)
            self.assertEqual(out[0], expected['through'], 'game/core.wasm is stale')
            self.assertEqual(out[1:], expected['stages'] + expected['cont'])
        if not compiler and not node:
            self.skipTest('no C++ compiler or node')


if __name__ == '__main__':
    unittest.main()


class RewriteScriptTests(unittest.TestCase):
    """The restructured script (story/rewrite, docs/STORY_REWRITE.md) builds through the same
    pipeline as the default script, never mixes with it, and keeps its promise to the user:
    species are met chapter by chapter, not all in the first five operations."""

    def setUp(self):
        self.saved = os.environ.get('CHAOS_STORY_SCRIPT')

    def tearDown(self):
        if self.saved is None:
            os.environ.pop('CHAOS_STORY_SCRIPT', None)
        else:
            os.environ['CHAOS_STORY_SCRIPT'] = self.saved

    def test_default_script_is_the_rewrite_and_codex_still_builds(self):
        os.environ.pop('CHAOS_STORY_SCRIPT', None)
        self.assertEqual(release.script_name(), 'rewrite')
        self.assertEqual(release.compute()['script'], 'rewrite')
        self.assertEqual(release.compute()['releasedThrough'], 100)
        os.environ['CHAOS_STORY_SCRIPT'] = 'codex'
        self.assertNotIn('script', release.compute())
        self.assertEqual(release.cast_additions(), [])
        errors, _, _ = check.check_sources()
        self.assertEqual(errors, [], 'the earlier script must keep building with --script codex')

    def test_rewrite_sources_pass_the_release_check(self):
        os.environ['CHAOS_STORY_SCRIPT'] = 'rewrite'
        errors, warnings, info = check.check_sources()
        self.assertEqual(errors, [])
        self.assertGreaterEqual(info['releasedChapters'], 5)
        self.assertEqual(info['script'], 'rewrite')
        lines, title = release.opening_source()
        self.assertTrue(title and title['title'] and len(lines) >= 10, 'title call and prologue')
        for path in (ROOT / 'story/rewrite').glob('chapter[0-9][0-9].json'):
            self.assertEqual(json.loads(path.read_text())['author'], release.REWRITE_AUTHOR, path.name)

    def test_species_are_met_chapter_by_chapter(self):
        os.environ['CHAOS_STORY_SCRIPT'] = 'rewrite'
        faction = {c['id']: c['factionKey'] for c in json.loads((ROOT / 'story/characters.json').read_text())}
        faction.update({c['id']: c['factionKey'] for c in release.cast_additions()})
        first = {'human-ally': 1, 'human-enemy': 1, 'wildlife': 1, 'enemy-iron': 2, 'ally-verdant': 3,
                 'ally-prism': 4, 'enemy-crystal': 4, 'ally-orbit': 5, 'hybrid': 6, 'enemy-abyss': 7,
                 'enemy-swarm': 7, 'enemy-null': 9}
        for number, rows in release.chapter_sources().items():
            for row in rows:
                for pairs in row['scenes'].values():
                    for speaker, *_ in pairs:
                        self.assertGreaterEqual(number, first[faction[speaker]],
                                                f'作戦{row["stage"]}: {speaker} ({faction[speaker]}) speaks before its chapter')

    def test_pending_portrait_never_blocks_a_release(self):
        os.environ['CHAOS_STORY_SCRIPT'] = 'rewrite'
        pending = {c['id'] for c in release.cast_additions()}
        self.assertTrue(pending)
        _, warnings, _ = check.check_sources()
        used = {w.split(': ')[1].split()[0] for w in warnings if w.endswith('(pending)')}
        self.assertLessEqual(used, pending)
