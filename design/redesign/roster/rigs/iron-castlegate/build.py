"""Cut painted parts along their original bearings."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('upper_claw', (193, 74), [(157, 62), (204, 50), (233, 57), (250, 78), (252, 107), (225, 99), (203, 88), (182, 90), (149, 79)]),
    ('lower_claw', (194, 120), [(157, 106), (184, 102), (207, 106), (250, 102), (250, 134), (219, 144), (189, 140), (158, 125)]),
    ('crawler', (82, 141), [(9, 127), (148, 127), (158, 148), (153, 156), (9, 157)]),
)

if __name__ == '__main__':
    pack(ROOT, 'iron-castlegate', ROOT / '../../sprites/iron-castlegate.png',
         CUTS, ('upper_claw', 'lower_claw', 'crawler', 'chassis'), 'castleGateParts')
