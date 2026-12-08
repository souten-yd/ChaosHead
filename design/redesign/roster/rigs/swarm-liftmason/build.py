"""Separate the painted parts at their visible articulations."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('lift', (113, 64), [(78,6),(136,0),(146,12),(135,30),(138,54),(120,65),(83,66)]),
    ('rear_legs', (107, 86), [(92,76),(124,77),(132,105),(117,125),(122,157),(66,158),(65,132)]),
    ('front_legs', (142, 79), [(134,75),(164,73),(171,99),(165,123),(183,155),(139,157),(124,133)]),
    ('claw', (157, 58), [(151,47),(176,47),(191,59),(194,83),(168,86),(150,71)]),
)

if __name__ == '__main__':
    pack(ROOT, 'swarm-liftmason', ROOT / '../../sprites/swarm-liftmason.png',
         CUTS, ('lift', 'rear_legs', 'front_legs', 'claw', 'chassis'), 'liftMasonParts')
