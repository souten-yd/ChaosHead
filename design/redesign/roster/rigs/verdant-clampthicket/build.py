"""Separate the two shell leaves and the rooted walking limbs."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('crown', (132, 43), [(61, 37), (89, 10), (122, 0), (154, 9), (194, 21),
                           (214, 46), (199, 54), (155, 41), (117, 49), (87, 49)]),
    ('skirt', (126, 53), [(56, 43), (101, 30), (146, 42), (168, 67), (158, 98), (131, 131), (107, 109), (53, 87)]),
    ('foreleg', (164, 94), [(151, 83), (178, 76), (208, 111), (218, 157), (158, 157), (157, 116)]),
    ('hindlegs', (94, 104), [(68, 87), (110, 95), (133, 112), (119, 157), (38, 157), (42, 122)]),
)

if __name__ == '__main__':
    pack(ROOT, 'verdant-clampthicket', ROOT / '../../sprites/verdant-clampthicket.png',
         CUTS, ('hindlegs', 'foreleg', 'chassis', 'skirt', 'crown'), 'clampThicketParts')
