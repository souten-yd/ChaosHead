"""Separate the stilt's legs into alternating groups and isolate its feelers."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('feelers', (162, 26), [(149, 0), (204, 4), (208, 79), (187, 91), (160, 45)]),
    ('left_legs', (82, 38), [(52, 40), (89, 31), (92, 66), (79, 159), (49, 159)]),
    ('middle_legs', (112, 40), [(94, 32), (127, 31), (133, 67), (124, 158), (91, 158)]),
    ('right_legs', (145, 42), [(127, 33), (160, 35), (172, 70), (174, 158), (128, 158)]),
)

if __name__ == '__main__':
    pack(ROOT, 'wildlife-marshstilt', ROOT / '../../sprites/wildlife-marshstilt.png',
         CUTS, ('left_legs', 'right_legs', 'middle_legs', 'chassis', 'feelers'), 'marshStiltParts')
