"""Cut painted parts along their original bearings."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('top_lock', (152, 87), [(143, 83), (161, 71), (189, 49), (246, 33), (249, 40), (208, 74), (177, 92), (151, 97), (143, 91)]),
    ('bottom_lock', (151, 115), [(142, 112), (161, 108), (206, 120), (249, 150), (249, 157), (213, 157), (168, 143), (147, 128)]),
    ('stern', (94, 102), [(7, 96), (75, 84), (101, 94), (107, 103), (90, 116), (57, 110), (8, 109)]),
)

if __name__ == '__main__':
    pack(ROOT, 'null-lacunawarden', ROOT / '../../sprites/null-lacunawarden.png',
         CUTS, ('top_lock', 'bottom_lock', 'stern', 'chassis'), 'lacunaWardenParts')
