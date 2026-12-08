"""Separate the curled tail and the two adhesive foot groups."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('tail', (78, 80), [(2, 3), (97, 3), (97, 41), (57, 57), (92, 72), (82, 89), (28, 87), (2, 62)]),
    ('rear_pads', (83, 94), [(43, 93), (86, 85), (104, 94), (92, 110), (40, 130), (6, 129), (6, 103)]),
    ('front_pads', (152, 106), [(137, 111), (173, 105), (221, 110), (252, 116), (252, 153), (73, 158), (67, 126)]),
)

if __name__ == '__main__':
    pack(ROOT, 'wildlife-cliffpad', ROOT / '../../sprites/wildlife-cliffpad.png',
         CUTS, ('tail', 'rear_pads', 'front_pads', 'chassis'), 'cliffPadParts')
