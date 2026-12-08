"""Separate the painted spanstalker at its visible joints."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('rear_leg', (63, 58), [(53,47),(75,52),(67,81),(56,118),(81,150),(81,157),(30,157),(35,120)]),
    ('front_leg', (108, 58), [(95,49),(120,51),(118,76),(141,113),(179,152),(178,157),(122,157),(122,135),(97,101)]),
    ('neck', (130, 29), [(123,22),(153,5),(181,0),(220,6),(225,22),(178,27),(142,40),(128,42)]),
)

if __name__ == '__main__':
    pack(ROOT, 'hybrid-spanstalker', ROOT / '../../sprites/hybrid-spanstalker.png',
         CUTS, ('rear_leg', 'front_leg', 'neck', 'chassis'), 'spanStalkerParts')
