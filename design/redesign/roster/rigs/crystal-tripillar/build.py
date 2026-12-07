"""Extract the three crystal columns and bracing leg groups."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('tall', (123, 68), [(96, 59), (112, 26), (144, 0), (153, 12), (156, 48), (145, 66), (116, 73)]),
    ('rear_crystal', (75, 78), [(60, 77), (63, 54), (83, 20), (95, 25), (96, 63), (87, 74)]),
    ('front_crystal', (162, 74), [(147, 71), (154, 57), (169, 44), (179, 49), (176, 74), (158, 79)]),
    ('rear_legs', (77, 106), [(46, 102), (82, 98), (104, 110), (105, 158), (26, 158)]),
    ('front_legs', (147, 106), [(111, 101), (155, 96), (174, 104), (204, 156), (108, 158)]),
)

if __name__ == '__main__':
    pack(ROOT, 'crystal-tripillar', ROOT / '../../sprites/crystal-tripillar.png',
         CUTS, ('rear_crystal', 'front_crystal', 'tall', 'rear_legs', 'front_legs', 'chassis'), 'triPillarParts')
