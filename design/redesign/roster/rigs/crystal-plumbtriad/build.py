"""Isolate the lens and the surveyor's three legs."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('lens', (131, 48), [(110, 0), (130, 0), (177, 24), (175, 37), (144, 45), (142, 56), (111, 47)]),
    ('left_leg', (116, 60), [(108, 58), (119, 58), (110, 90), (84, 157), (75, 157), (86, 112)]),
    ('right_leg', (136, 61), [(135, 57), (146, 63), (174, 118), (179, 157), (168, 157), (153, 111)]),
    ('probe', (123, 72), [(119, 69), (130, 71), (125, 106), (113, 157), (104, 156), (117, 111)]),
)

if __name__ == '__main__':
    pack(ROOT, 'crystal-plumbtriad', ROOT / '../../sprites/crystal-plumbtriad.png',
         CUTS, ('left_leg', 'right_leg', 'probe', 'chassis', 'lens'), 'plumbTriadParts')
