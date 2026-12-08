"""Extract the expandable throat and two jumping legs."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('pouch', (160, 49), [(131, 48), (155, 33), (186, 26), (199, 44), (191, 70), (168, 84), (136, 84), (126, 73)]),
    ('rear_leg', (91, 86), [(77, 73), (106, 78), (115, 100), (99, 121), (113, 157), (45, 159), (50, 118)]),
    ('front_leg', (144, 90), [(132, 77), (164, 78), (176, 95), (158, 121), (202, 148), (202, 154), (131, 157), (123, 117)]),
)

if __name__ == '__main__':
    pack(ROOT, 'wildlife-reedpouch', ROOT / '../../sprites/wildlife-reedpouch.png',
         CUTS, ('rear_leg', 'front_leg', 'chassis', 'pouch'), 'reedPouchParts')
