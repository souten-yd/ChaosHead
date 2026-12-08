"""Cut painted parts along their original bearings."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('tail', (58, 114), [(7, 30), (59, 29), (66, 62), (58, 86), (71, 99), (63, 125), (47, 134), (6, 114)]),
    ('wing', (145, 73), [(54, 43), (103, 41), (148, 60), (157, 75), (140, 84), (78, 85), (57, 73)]),
    ('claw', (181, 114), [(171, 110), (189, 104), (194, 93), (221, 93), (244, 112), (252, 148), (234, 151), (218, 134), (200, 129), (188, 144), (165, 142)]),
)

if __name__ == '__main__':
    pack(ROOT, 'swarm-broodsplice', ROOT / '../../sprites/swarm-broodsplice.png',
         CUTS, ('tail', 'wing', 'claw', 'chassis'), 'broodSpliceParts')
