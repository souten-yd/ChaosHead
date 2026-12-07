"""Layer the crescent shield over the painted neck and walking legs."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('shield', (139, 74), [(106, 51), (141, 15), (177, 1), (219, 1), (178, 24),
                           (158, 52), (158, 75), (183, 104), (221, 105), (224, 115), (185, 131), (144, 111), (120, 87)]),
    ('neck', (169, 83), [(156, 54), (177, 16), (218, 24), (216, 47), (192, 65), (183, 91), (162, 92)]),
    ('front_legs', (156, 114), [(128, 115), (160, 105), (183, 120), (203, 158), (127, 158)]),
    ('rear_legs', (94, 114), [(68, 113), (104, 103), (118, 120), (129, 158), (51, 158)]),
)

if __name__ == '__main__':
    pack(ROOT, 'crystal-crescentkeeper', ROOT / '../../sprites/crystal-crescentkeeper.png',
         CUTS, ('rear_legs', 'front_legs', 'chassis', 'neck', 'shield'), 'crescentKeeperParts')
