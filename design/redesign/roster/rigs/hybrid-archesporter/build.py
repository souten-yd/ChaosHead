"""Partition the painted archesporter at its visible joints."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('arch', (119, 73), [(69, 12),(166,0),(164,16),(144,43),(148,73),(107,80),(70,65)]),
    ('rear_legs', (90, 90), [(66,82),(106,81),(117,111),(117,158),(41,158),(40,121)]),
    ('front_legs', (149, 94), [(131,80),(172,86),(179,116),(190,158),(120,158),(120,109)]),
)

if __name__ == '__main__':
    pack(ROOT, 'hybrid-archesporter', ROOT / '../../sprites/hybrid-archesporter.png',
         CUTS, ('arch', 'rear_legs', 'front_legs', 'chassis'), 'archesPorterParts')
