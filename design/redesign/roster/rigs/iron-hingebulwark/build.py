"""Extract the hinged blast shield, hydraulic linkage and track group."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('shield', (190, 115), [(181, 2), (210, 1), (225, 12), (226, 151), (187, 157), (185, 96)]),
    ('linkage', (155, 99), [(148, 94), (175, 45), (187, 42), (190, 56), (172, 87), (170, 103)]),
    ('treads', (115, 136), [(34, 131), (62, 127), (106, 129), (123, 123), (179, 122),
                            (193, 133), (189, 157), (36, 157)]),
)

if __name__ == '__main__':
    pack(ROOT, 'iron-hingebulwark', ROOT / '../../sprites/iron-hingebulwark.png',
         CUTS, ('treads', 'chassis', 'linkage', 'shield'), 'hingeBulwarkParts')
