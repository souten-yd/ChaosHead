"""Cut painted parts along their original bearings."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('wing', (124, 52), [(10, 2), (86, 0), (127, 41), (137, 51), (120, 57), (94, 49), (59, 60), (12, 51)]),
    ('abdomen', (100, 68), [(11, 70), (70, 48), (105, 51), (111, 71), (89, 81), (56, 104), (11, 110)]),
    ('needle', (189, 76), [(176, 69), (196, 66), (213, 69), (249, 107), (249, 157), (228, 156), (229, 122), (199, 93), (181, 89)]),
)

if __name__ == '__main__':
    pack(ROOT, 'swarm-censerneedle', ROOT / '../../sprites/swarm-censerneedle.png',
         CUTS, ('wing', 'abdomen', 'needle', 'chassis'), 'censerNeedleParts')
