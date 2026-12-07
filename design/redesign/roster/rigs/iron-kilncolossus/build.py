"""Separate the mill wheel, drive arm and articulated crawler legs."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('drive_arm', (153, 79), [(143, 56), (168, 58), (195, 63), (208, 82), (190, 99), (161, 100), (144, 89)]),
    ('mill', (204, 79), [(171, 47), (193, 28), (223, 31), (246, 49), (246, 107), (222, 128), (178, 121), (167, 99)]),
    ('rear_legs', (62, 107), [(22, 102), (102, 99), (119, 122), (112, 157), (9, 157), (9, 127)]),
    ('front_legs', (167, 107), [(119, 103), (185, 102), (213, 123), (238, 157), (122, 157)]),
)

if __name__ == '__main__':
    pack(ROOT, 'iron-kilncolossus', ROOT / '../../sprites/iron-kilncolossus.png',
         CUTS, ('rear_legs', 'front_legs', 'chassis', 'mill', 'drive_arm'), 'kilnColossusParts')
