"""Separate the wheel, retractable support and two-joint grabbing arm."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('claw', (175, 72), [(168, 65), (186, 71), (198, 87), (198, 117), (169, 118), (153, 94)]),
    ('upper_arm', (138, 61), [(128, 53), (153, 49), (177, 62), (181, 83), (157, 81), (128, 72)]),
    ('support', (85, 83), [(75, 64), (101, 66), (119, 87), (123, 110), (115, 135), (102, 135), (94, 110), (70, 90)]),
    ('wheel', (113, 124), [(69, 94), (143, 91), (153, 121), (149, 150), (130, 158), (77, 158), (68, 144)]),
)

if __name__ == '__main__':
    pack(ROOT, 'human-wheelbailiff', ROOT / '../../sprites/human-wheelbailiff.png',
         CUTS, ('wheel', 'chassis', 'support', 'upper_arm', 'claw'), 'wheelBailiffParts')
