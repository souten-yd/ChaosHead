"""Separate the signal crest and opposed walking limbs."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('crest', (167, 96), [(68, 28), (102, 0), (154, 0), (208, 40),
                           (198, 59), (182, 90), (173, 102), (153, 78), (110, 54)]),
    ('forelegs', (150, 110), [(145, 109), (180, 99), (221, 106),
                               (226, 159), (147, 159), (120, 134)]),
    ('hindlegs', (79, 109), [(66, 99), (97, 94), (119, 111),
                             (117, 147), (80, 159), (31, 159), (31, 124)]),
)

if __name__ == '__main__':
    pack(ROOT, 'swarm-scarletarbiter', ROOT / '../../sprites/swarm-scarletarbiter.png',
         CUTS, ('hindlegs', 'forelegs', 'chassis', 'crest'), 'scarletArbiterParts')
