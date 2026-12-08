"""Separate the sensor vane and the two skating assemblies."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('vane', (60, 45), [(47, 42), (60, 9), (76, 1), (205, 1), (201, 10),
                        (145, 25), (102, 37), (64, 53), (49, 52)]),
    ('rear_skate', (69, 91), [(55, 79), (82, 82), (94, 98), (67, 119),
                              (53, 142), (79, 158), (13, 158), (12, 144), (34, 108)]),
    ('front_skate', (182, 102), [(170, 87), (194, 89), (208, 108),
                                (226, 138), (246, 152), (241, 158), (179, 158), (179, 132), (160, 113)]),
)

if __name__ == '__main__':
    pack(ROOT, 'null-sextant', ROOT / '../../sprites/null-sextant.png',
         CUTS, ('rear_skate', 'front_skate', 'chassis', 'vane'), 'sextantParts')
