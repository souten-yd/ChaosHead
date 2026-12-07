"""Extract three root legs and two forward leaves along the painted hinges."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pack_pixels import pack

ROOT = Path(__file__).resolve().parent
CUTS = (
    ('forward_leaf', (182, 54), [(177, 23), (255, 22), (255, 58), (200, 55), (178, 62), (169, 53)]),
    ('middle_leaf', (140, 51), [(130, 24), (196, 21), (185, 37), (168, 52), (142, 59), (130, 53)]),
    ('fore_root', (179, 99), [(165, 96), (190, 96), (218, 114), (224, 158), (155, 158), (167, 116)]),
    ('middle_root', (118, 100), [(109, 96), (128, 94), (143, 109), (141, 154), (81, 158), (88, 115)]),
    ('hind_root', (54, 100), [(43, 94), (63, 96), (65, 117), (64, 158), (2, 158), (17, 118)]),
)

if __name__ == '__main__':
    pack(ROOT, 'verdant-rootlantern', ROOT / '../../sprites/verdant-rootlantern.png',
         CUTS, ('hind_root', 'middle_root', 'fore_root', 'chassis', 'middle_leaf', 'forward_leaf'),
         'rootlanternParts')
