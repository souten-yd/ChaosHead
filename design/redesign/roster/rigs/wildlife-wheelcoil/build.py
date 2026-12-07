"""Cut the leading head and tail tip at the rolled shell's seam."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('head', (105, 125), [(99, 111), (111, 102), (132, 102), (156, 115), (161, 129), (142, 146), (105, 153), (101, 138)]),
    ('tip', (173, 111), [(168, 101), (189, 100), (191, 121), (173, 142), (146, 157), (133, 154), (156, 135)]),
)

if __name__ == '__main__':
    pack(ROOT, 'wildlife-wheelcoil', ROOT / '../../sprites/wildlife-wheelcoil.png',
         CUTS, ('tip', 'chassis', 'head'), 'wheelCoilParts')
