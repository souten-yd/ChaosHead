"""Separate the shovel jaw, shell and two contact groups."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('jaw', (171, 108), [(163, 87), (199, 87), (249, 105), (251, 150), (171, 152)]),
    ('front_feet', (146, 96), [(128, 94), (159, 89), (175, 113), (179, 158), (118, 158)]),
    ('rear_feet', (64, 98), [(31, 98), (61, 86), (102, 95), (123, 116), (118, 158), (11, 158)]),
    ('shell', (109, 92), [(7, 100), (27, 53), (67, 14), (123, 5), (172, 10),
                          (218, 34), (246, 66), (252, 106), (197, 82), (154, 74), (90, 81)]),
)

if __name__ == '__main__':
    pack(ROOT, 'wildlife-stoneshovel', ROOT / '../../sprites/wildlife-stoneshovel.png',
         CUTS, ('rear_feet', 'front_feet', 'chassis', 'jaw', 'shell'), 'stoneshovelParts')
