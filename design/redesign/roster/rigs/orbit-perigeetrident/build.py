"""Cut painted parts along their original bearings."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('upper_prong', (88, 102), [(69, 100), (76, 78), (230, 75), (235, 94), (121, 102), (95, 108)]),
    ('lower_prong', (88, 134), [(73, 133), (97, 132), (120, 138), (233, 137), (236, 150), (108, 158), (83, 155)]),
    ('drive', (61, 116), [(6, 97), (50, 94), (68, 106), (65, 125), (49, 135), (6, 134)]),
)

if __name__ == '__main__':
    pack(ROOT, 'orbit-perigeetrident', ROOT / '../../sprites/orbit-perigeetrident.png',
         CUTS, ('upper_prong', 'lower_prong', 'drive', 'chassis'), 'perigeeTridentParts')
