"""Isolate the digging snout, front claws, and curling tail."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('tail', (54, 111), [(2, 72), (54, 70), (75, 81), (59, 97), (47, 111), (62, 127), (51, 146), (9, 144), (1, 114)]),
    ('snout', (188, 113), [(171, 109), (192, 104), (221, 113), (250, 131), (253, 156), (220, 154), (181, 137)]),
    ('foreclaws', (145, 110), [(127, 102), (146, 99), (166, 112), (179, 141), (175, 158), (120, 157), (117, 125)]),
    ('hindclaws', (84, 122), [(63, 120), (85, 111), (107, 128), (113, 152), (99, 157), (61, 155)]),
)

if __name__ == '__main__':
    pack(ROOT, 'wildlife-duneplow', ROOT / '../../sprites/wildlife-duneplow.png',
         CUTS, ('tail', 'hindclaws', 'foreclaws', 'chassis', 'snout'), 'dunePlowParts')
