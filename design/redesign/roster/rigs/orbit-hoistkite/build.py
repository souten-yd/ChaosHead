"""Separate the hoist cradle and paired vectoring nacelles."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('rear_nacelle', (43, 65), [(3, 26), (65, 25), (68, 53), (62, 83), (27, 94), (4, 86)]),
    ('front_nacelle', (216, 64), [(190, 29), (250, 26), (253, 83), (229, 92), (204, 88), (191, 70)]),
    ('cradle', (125, 105), [(115, 102), (143, 101), (150, 119), (173, 130), (171, 158), (90, 158), (87, 132)]),
)

if __name__ == '__main__':
    pack(ROOT, 'orbit-hoistkite', ROOT / '../../sprites/orbit-hoistkite.png',
         CUTS, ('cradle', 'rear_nacelle', 'chassis', 'front_nacelle'), 'hoistKiteParts')
