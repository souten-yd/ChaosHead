"""Separate the rotating aerial and two vector vanes."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('aerial', (145, 32), [(137, 9), (205, 0), (205, 10), (155, 26), (151, 33), (138, 32)]),
    ('rear_vane', (86, 63), [(48, 55), (86, 57), (92, 66), (70, 74), (48, 72)]),
    ('front_vane', (174, 113), [(166, 111), (178, 109), (207, 120), (208, 132), (174, 131)]),
)

if __name__ == '__main__':
    pack(ROOT, 'null-parallax', ROOT / '../../sprites/null-parallax.png',
         CUTS, ('rear_vane', 'front_vane', 'chassis', 'aerial'), 'parallaxParts')
