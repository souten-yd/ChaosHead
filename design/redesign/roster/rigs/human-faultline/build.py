"""Cut painted parts along their original bearings."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('rear_leg', (67, 89), [(55, 78), (82, 77), (88, 89), (69, 104), (59, 121), (87, 155), (8, 157), (11, 140), (31, 111), (38, 89)]),
    ('piledriver', (168, 94), [(155, 85), (173, 78), (214, 57), (224, 52), (239, 56), (251, 124), (251, 158), (211, 158), (207, 115), (195, 115), (169, 106), (156, 102)]),
)

if __name__ == '__main__':
    pack(ROOT, 'human-faultline', ROOT / '../../sprites/human-faultline.png',
         CUTS, ('rear_leg', 'piledriver', 'chassis'), 'faultlineParts')
