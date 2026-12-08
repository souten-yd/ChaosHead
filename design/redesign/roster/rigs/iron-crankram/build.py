"""Separate the two bracing legs and the hinged ram assembly."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('shield', (209, 95), [(191, 76), (213, 33), (235, 36), (252, 64), (253, 145),
                           (225, 155), (192, 148), (188, 116)]),
    ('forearm', (165, 94), [(146, 79), (175, 76), (202, 72), (205, 112), (182, 127), (157, 116)]),
    ('upper_arm', (138, 67), [(126, 53), (152, 58), (178, 80), (169, 100), (148, 105), (129, 87)]),
    ('rear_leg', (34, 104), [(13, 94), (56, 91), (59, 114), (51, 135), (68, 158), (5, 158), (8, 119)]),
    ('front_leg', (69, 115), [(55, 107), (88, 107), (100, 126), (122, 152), (59, 155), (56, 134)]),
)

if __name__ == '__main__':
    pack(ROOT, 'iron-crankram', ROOT / '../../sprites/iron-crankram.png',
         CUTS, ('front_leg', 'rear_leg', 'chassis', 'upper_arm', 'forearm', 'shield'), 'crankRamParts')
