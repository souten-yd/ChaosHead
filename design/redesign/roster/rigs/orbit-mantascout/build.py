"""Separate the scout's swept wings and thrust rings."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('far_ring', (157, 67), [(147, 34), (174, 32), (196, 55), (192, 73), (156, 78)]),
    ('near_ring', (137, 119), [(112, 114), (130, 104), (159, 101), (172, 119), (154, 136), (109, 144)]),
    ('far_wing', (132, 79), [(3, 30), (124, 28), (150, 49), (154, 69), (140, 83), (112, 78), (42, 56)]),
    ('near_wing', (119, 100), [(99, 92), (131, 95), (129, 113), (84, 134), (5, 155), (10, 142), (36, 109)]),
)

if __name__ == '__main__':
    pack(ROOT, 'orbit-mantascout', ROOT / '../../sprites/orbit-mantascout.png',
         CUTS, ('far_wing', 'far_ring', 'chassis', 'near_wing', 'near_ring'), 'mantaScoutParts')
