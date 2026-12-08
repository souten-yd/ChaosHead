"""Separate the telescoping radar mast and steering wheels."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('scope', (98, 27), [(77, 0), (120, 0), (123, 20), (116, 33), (80, 36)]),
    ('mast', (99, 90), [(86, 31), (107, 31), (107, 91), (86, 91)]),
    ('rear_wheels', (92, 139), [(54, 127), (112, 123), (132, 131), (133, 158), (53, 158)]),
    ('front_wheel', (172, 138), [(148, 124), (189, 121), (194, 147), (184, 158), (146, 158)]),
)

if __name__ == '__main__':
    pack(ROOT, 'human-reedrunner', ROOT / '../../sprites/human-reedrunner.png',
         CUTS, ('rear_wheels', 'front_wheel', 'mast', 'chassis', 'scope'), 'reedRunnerParts')
