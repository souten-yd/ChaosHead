"""Separate the Gyromantis wings, striking limbs and running legs."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('wing', (145, 56), [(39, 21), (86, 20), (149, 49), (148, 60), (88, 68), (44, 61), (38, 47)]),
    ('sickle', (171, 63), [(166, 74), (181, 47), (195, 46), (216, 66), (218, 122), (195, 122), (192, 79)]),
    ('foreleg', (155, 83), [(141, 85), (159, 79), (183, 156), (169, 159), (146, 118)]),
    ('hindlegs', (122, 87), [(124, 78), (140, 84), (129, 157), (55, 159), (55, 129), (94, 100)]),
)

if __name__ == '__main__':
    pack(ROOT, 'swarm-gyromantis', ROOT / '../../sprites/swarm-gyromantis.png',
         CUTS, ('hindlegs', 'foreleg', 'wing', 'chassis', 'sickle'), 'gyromantisParts')
