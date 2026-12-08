"""Separate the upper and lower crystal blades at their bearings."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('upper_blade', (131, 90), [(119, 69), (153, 48), (250, 36), (251, 45),
                                (186, 72), (153, 80), (137, 94), (119, 93)]),
    ('lower_blade', (139, 111), [(134, 109), (151, 111), (148, 128), (115, 150),
                                (75, 157), (6, 158), (6, 149), (56, 134), (106, 118)]),
)

if __name__ == '__main__':
    pack(ROOT, 'crystal-cleavearray', ROOT / '../../sprites/crystal-cleavearray.png',
         CUTS, ('upper_blade', 'lower_blade', 'chassis'), 'cleaveArrayParts')
