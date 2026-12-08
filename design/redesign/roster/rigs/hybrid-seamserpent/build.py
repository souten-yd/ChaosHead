"""Separate the painted seamserpent at its visible joints."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('tail', (52, 69), [(3,51),(66,47),(67,78),(57,104),(64,156),(4,159)]),
    ('midsection', (104, 83), [(60,55),(104,50),(122,71),(128,104),(111,133),(58,119)]),
    ('head', (171, 92), [(156,76),(194,61),(247,60),(253,91),(229,112),(190,116),(155,107)]),
)

if __name__ == '__main__':
    pack(ROOT, 'hybrid-seamserpent', ROOT / '../../sprites/hybrid-seamserpent.png',
         CUTS, ('tail', 'midsection', 'head', 'chassis'), 'seamSerpentParts')
