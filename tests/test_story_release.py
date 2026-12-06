"""Story release pipeline: which chapters ship, and what stops a broken chapter from shipping.

Purpose: new chapters are added by dropping story/chapterNN.json (+ art) and running
story/build_all.py, with no code change. These tests pin that contract:
- the release is derived from the chapter files (complete + contiguous, optional cap),
- a released chapter with a missing portrait, unknown speaker, bad CG, missing moment or a
  boss-scene mismatch fails the check, while an unfinished chapter never blocks the build,
- the committed build outputs match the chapter sources (a forgotten rebuild fails).
"""
import importlib.util, json, shutil, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'story'))
spec = importlib.util.spec_from_file_location('check_release', ROOT / 'story/check_release.py')
check = importlib.util.module_from_spec(spec); spec.loader.exec_module(check)
release = check.release


def sandbox():
    directory = tempfile.TemporaryDirectory()
    root = Path(directory.name)
    shutil.copytree(ROOT / 'story', root / 'story', ignore=shutil.ignore_patterns('art', 'evidence', 'bundle.js', 'boss', 'source', 'sprites'))
    (root / 'runtime').mkdir()
    shutil.copyfile(ROOT / 'runtime/stages.json', root / 'runtime/stages.json')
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
        directory, root = sandbox()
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


if __name__ == '__main__':
    unittest.main()
