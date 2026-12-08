"""Separate the lower legs and the articulated forward manipulator."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('arm', (126, 42), [(109, 12),(153, 3),(177, 16),(176, 34),(153, 29),(139, 43),(115, 49)]),
    ('tool', (171, 28), [(164, 19),(222, 16),(250, 22),(250, 41),(220, 46),(167, 36)]),
    ('rear_leg', (75, 84), [(51, 75),(88, 73),(94, 98),(69, 125),(85, 157),(10, 158),(13, 119)]),
    ('front_leg', (151, 83), [(135, 73),(166, 77),(176, 94),(157, 115),(206, 153),(204, 158),(130, 158),(126, 127)]),
)

if __name__ == '__main__':
    pack(ROOT, 'ally-torsionmule', ROOT / '../../sprites/ally-torsionmule.png',
         CUTS, ('rear_leg', 'front_leg', 'chassis', 'arm', 'tool'), 'torsionMuleParts')
