"""Cut painted parts along their original bearings."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('upper_shell', (120, 90), [(7, 108), (52, 78), (134, 74), (236, 73), (239, 92), (156, 101), (100, 97), (63, 110), (8, 116)]),
    ('oar_top', (165, 107), [(155, 100), (174, 96), (218, 86), (253, 87), (253, 104), (221, 119), (170, 120), (155, 112)]),
    ('oar_bottom', (159, 133), [(147, 124), (174, 119), (231, 121), (253, 128), (255, 143), (201, 149), (175, 145), (152, 141)]),
)

if __name__ == '__main__':
    pack(ROOT, 'abyss-choirvault', ROOT / '../../sprites/abyss-choirvault.png',
         CUTS, ('upper_shell', 'oar_top', 'oar_bottom', 'chassis'), 'choirVaultParts')
