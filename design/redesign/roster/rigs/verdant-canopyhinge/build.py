"""Separate the climbing claw, balancing claw and root leg pairs."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('high_claw', (145, 37), [(139, 1), (168, 0), (202, 14), (203, 56), (188, 63), (163, 38), (141, 54)]),
    ('low_claw', (133, 88), [(126, 74), (153, 75), (190, 89), (191, 123), (166, 142), (149, 118), (130, 105)]),
    ('rear_roots', (105, 102), [(88, 99), (111, 94), (115, 119), (101, 141), (89, 158), (49, 158)]),
    ('front_roots', (130, 111), [(118, 104), (138, 109), (173, 133), (191, 158), (101, 158), (107, 132)]),
)

if __name__ == '__main__':
    pack(ROOT, 'verdant-canopyhinge', ROOT / '../../sprites/verdant-canopyhinge.png',
         CUTS, ('rear_roots', 'front_roots', 'chassis', 'low_claw', 'high_claw'), 'canopyHingeParts')
