"""Separate the two root grapples and the climbing brace."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('upper_root', (119, 41), [(112, 32), (130, 35), (147, 54), (181, 54),
                               (189, 69), (186, 92), (172, 95), (165, 75), (142, 81), (117, 58)]),
    ('lower_root', (119, 104), [(113, 91), (130, 92), (153, 108), (178, 127),
                                (184, 153), (169, 157), (162, 135), (131, 117), (113, 120)]),
    ('brace', (94, 60), [(70, 31), (101, 25), (107, 50), (97, 100), (86, 110), (66, 100), (64, 65)]),
)

if __name__ == '__main__':
    pack(ROOT, 'verdant-rootgrip', ROOT / '../../sprites/verdant-rootgrip.png',
         CUTS, ('brace', 'lower_root', 'chassis', 'upper_root'), 'rootGripParts')
