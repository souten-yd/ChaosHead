"""Cut painted parts along their original bearings."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('shutter', (43, 110), [(27, 105), (51, 106), (67, 112), (97, 156), (66, 157), (46, 147), (30, 124)]),
    ('lower_fork', (48, 101), [(45, 99), (82, 105), (115, 107), (252, 106), (251, 120), (136, 122), (74, 127), (50, 117)]),
)

if __name__ == '__main__':
    pack(ROOT, 'null-cassettediver', ROOT / '../../sprites/null-cassettediver.png',
         CUTS, ('shutter', 'lower_fork', 'chassis'), 'cassetteDiverParts')
