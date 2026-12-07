"""Separate the gimballed ring, inner rotor and crawler base."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('rotor', (133, 67), [(123, 20), (143, 19), (142, 53), (172, 54), (174, 74),
                           (143, 79), (143, 115), (125, 115), (124, 80), (99, 79), (99, 54), (123, 54)]),
    ('ring', (126, 124), [(65, 25), (89, 6), (143, 0), (171, 16), (186, 43), (189, 83),
                            (167, 124), (137, 135), (101, 127), (65, 102)]),
    ('treads', (128, 141), [(39, 127), (88, 123), (122, 128), (151, 123), (210, 124), (219, 157), (39, 157)]),
)

if __name__ == '__main__':
    pack(ROOT, 'human-meridianring', ROOT / '../../sprites/human-meridianring.png',
         CUTS, ('treads', 'chassis', 'ring', 'rotor'), 'meridianRingParts')
