"""Extract the grazer's visible limbs, neck and tail along the armor seams."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pack_pixels import pack

ROOT = Path(__file__).resolve().parent
CUTS = (
    ('head', (176, 104), [(167, 48), (255, 48), (255, 125), (184, 125), (176, 111), (171, 96)]),
    ('foreleg', (167, 116), [(160, 111), (177, 108), (184, 118), (202, 158), (160, 158), (162, 132)]),
    ('middleleg', (125, 119), [(118, 111), (136, 111), (145, 156), (105, 156), (106, 137)]),
    ('hindleg', (81, 119), [(74, 112), (91, 106), (92, 126), (87, 156), (54, 156), (55, 135)]),
    ('tail', (59, 118), [(0, 108), (48, 103), (68, 119), (51, 143), (0, 155)]),
)

if __name__ == '__main__':
    pack(ROOT, 'wildlife-basaltbell', ROOT / '../../sprites/wildlife-basaltbell.png',
         CUTS, ('tail', 'hindleg', 'middleleg', 'foreleg', 'chassis', 'head'), 'basaltbellParts')
