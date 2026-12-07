"""story/roster_placement.json: every placed Codex painting exists, fits its role and stage, and builds."""
import sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import codex_roster  # noqa: E402


class CodexRosterTest(unittest.TestCase):
    def test_placement_has_no_errors(self):
        self.assertEqual(codex_roster.check(), [])

    def test_every_labelled_sprite_is_placed(self):
        placement = codex_roster.load()[0]
        used = {x for row in placement['stages'].values()
                for x in [row.get('boss'), row.get('base'), *row.get('skins', {}).values()] if x}
        self.assertEqual(set(placement['sprites']) - used, set())

    def test_build_covers_every_placed_stage(self):
        data = codex_roster.build()
        placement = codex_roster.load()[0]
        self.assertEqual(set(data['stages']), set(placement['stages']))
        for stage, row in data['stages'].items():
            for sprite in [row.get('boss'), row.get('base'), *row.get('skins', {}).values()]:
                if sprite:
                    self.assertTrue(any(k.startswith(sprite + '/') for k in data['sprites']), (stage, sprite))
        # the roster rides inside game/index.html (browser ZIP limit 95 MB): keep it small
        self.assertLess(sum(len(s['src']) for s in data['sprites'].values()), 1_000_000)


if __name__ == '__main__':
    unittest.main()
