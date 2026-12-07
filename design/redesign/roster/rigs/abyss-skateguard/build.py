"""Separate the pressure mantle and hinged sled runner."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('dorsal_flap', (163, 82), [(55, 56), (211, 48), (238, 76), (220, 86), (157, 92), (107, 83), (55, 81)]),
    ('lower_flap', (132, 98), [(4, 75), (72, 77), (122, 82), (162, 91), (170, 109), (111, 117), (50, 117), (2, 141)]),
    ('runner', (160, 142), [(47, 137), (149, 136), (175, 135), (246, 137), (241, 157), (44, 157)]),
)

if __name__ == '__main__':
    pack(ROOT, 'abyss-skateguard', ROOT / '../../sprites/abyss-skateguard.png',
         CUTS, ('dorsal_flap', 'chassis', 'runner', 'lower_flap'), 'skateGuardParts')
