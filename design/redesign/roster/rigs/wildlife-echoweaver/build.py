"""Separate the painted parts at their visible articulations."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('upper_tail', (82, 106), [(3,95),(49,85),(88,95),(104,106),(93,121),(52,118),(6,124)]),
    ('lower_tail', (90, 121), [(5,121),(54,116),(96,118),(111,123),(95,145),(48,150),(6,147)]),
    ('ears', (216, 112), [(184,76),(220,76),(247,79),(246,116),(197,119)]),
    ('fins', (157, 127), [(113,121),(162,119),(196,128),(196,147),(121,159),(107,145)]),
)

if __name__ == '__main__':
    pack(ROOT, 'wildlife-echoweaver', ROOT / '../../sprites/wildlife-echoweaver.png',
         CUTS, ('upper_tail', 'lower_tail', 'ears', 'fins', 'chassis'), 'echoWeaverParts')
