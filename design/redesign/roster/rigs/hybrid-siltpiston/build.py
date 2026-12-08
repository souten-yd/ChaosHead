"""Partition the painted siltpiston at its visible joints."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('piston', (99, 57), [(76,39),(109,36),(129,62),(127,96),(85,106),(10,91),(4,75),(38,62)]),
    ('rear_foot', (36, 107), [(16,97),(65,91),(64,121),(112,157),(22,158),(30,131)]),
    ('front_foot', (157, 100), [(137,93),(172,88),(187,118),(236,128),(241,154),(153,157),(129,122)]),
)

if __name__ == '__main__':
    pack(ROOT, 'hybrid-siltpiston', ROOT / '../../sprites/hybrid-siltpiston.png',
         CUTS, ('piston', 'rear_foot', 'front_foot', 'chassis'), 'siltPistonParts')
