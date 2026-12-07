"""Split the two paddle legs, keel shell and leading head."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('keel', (104, 57), [(5, 40), (75, 20), (131, 19), (181, 36), (199, 59), (166, 76), (89, 66), (45, 66)]),
    ('head', (167, 82), [(158, 77), (190, 55), (244, 63), (252, 84), (245, 103), (165, 116), (150, 102)]),
    ('rear_paddle', (79, 80), [(60, 70), (94, 69), (100, 90), (81, 116), (121, 149), (116, 159), (17, 159), (17, 106)]),
    ('front_paddle', (133, 105), [(114, 99), (148, 94), (158, 119), (200, 140), (201, 151), (134, 153), (106, 119)]),
)

if __name__ == '__main__':
    pack(ROOT, 'wildlife-dunekeel', ROOT / '../../sprites/wildlife-dunekeel.png',
         CUTS, ('front_paddle', 'rear_paddle', 'chassis', 'head', 'keel'), 'duneKeelParts')
