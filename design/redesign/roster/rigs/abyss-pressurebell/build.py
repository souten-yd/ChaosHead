"""Separate buoyancy bell, bladder cluster and trailing oral arms."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('bladders', (84, 37), [(38, 20), (78, 20), (99, 37), (101, 59), (70, 60), (37, 43)]),
    ('left_arms', (111, 68), [(39, 59), (112, 54), (125, 69), (115, 100), (89, 158), (33, 158)]),
    ('right_arms', (160, 58), [(132, 52), (198, 48), (201, 79), (174, 133), (111, 156), (86, 155), (119, 103)]),
)

if __name__ == '__main__':
    pack(ROOT, 'abyss-pressurebell', ROOT / '../../sprites/abyss-pressurebell.png',
         CUTS, ('left_arms', 'right_arms', 'chassis', 'bladders'), 'pressureBellParts')
