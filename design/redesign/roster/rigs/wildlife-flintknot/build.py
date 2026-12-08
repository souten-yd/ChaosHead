"""Cut painted parts along their original bearings."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('tail', (55, 119), [(6, 44), (86, 44), (101, 67), (71, 74), (48, 99), (67, 108), (64, 125), (51, 143), (6, 134)]),
    ('hind_leg', (88, 120), [(71, 108), (100, 112), (111, 128), (112, 157), (59, 158), (57, 140)]),
    ('head', (172, 97), [(151, 66), (179, 62), (219, 67), (251, 107), (251, 135), (224, 130), (210, 120), (182, 125), (158, 116)]),
    ('fore_leg', (166, 126), [(150, 117), (177, 118), (194, 134), (201, 155), (148, 158), (142, 143)]),
)

if __name__ == '__main__':
    pack(ROOT, 'wildlife-flintknot', ROOT / '../../sprites/wildlife-flintknot.png',
         CUTS, ('tail', 'hind_leg', 'head', 'fore_leg', 'chassis'), 'flintKnotParts')
