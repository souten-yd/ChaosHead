"""Separate the painted parts at their visible bearings."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('top_petal', (129, 45), [(113,1),(157,0),(169,39),(168,72),(151,75),(128,58),(119,47)]),
    ('rear_petal', (99, 91), [(64,60),(90,51),(112,61),(111,83),(105,109),(97,129),(68,127),(64,102)]),
    ('lower_petal', (126, 126), [(113,119),(141,116),(169,108),(170,139),(152,159),(90,158),(90,140)]),
)

if __name__ == '__main__':
    pack(ROOT, 'prism-fresnellatch', ROOT / '../../sprites/prism-fresnellatch.png',
         CUTS, ('top_petal', 'rear_petal', 'lower_petal', 'chassis'), 'fresnelLatchParts')
