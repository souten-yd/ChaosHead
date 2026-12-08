"""Separate the painted parts at their visible bearings."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('rear_drive', (62, 116), [(5,71),(54,71),(58,96),(72,99),(78,112),(68,123),(50,121),(43,106),(5,106)]),
    ('front_drive', (182, 126), [(175,115),(204,117),(211,134),(206,158),(177,158),(173,138)]),
)

if __name__ == '__main__':
    pack(ROOT, 'orbit-argosyskiff', ROOT / '../../sprites/orbit-argosyskiff.png',
         CUTS, ('rear_drive', 'front_drive', 'chassis'), 'argosySkiffParts')
