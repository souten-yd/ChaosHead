"""Extract the two impact rams and the anvil shield from the painted sprite."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('near_ram', (135, 25), [(106, 12), (129, 0), (152, 0), (170, 18),
                             (171, 49), (189, 80), (188, 124), (165, 124), (143, 87), (125, 40)]),
    ('far_ram', (182, 29), [(161, 12), (200, 10), (213, 30), (218, 56),
                            (237, 92), (231, 128), (213, 128), (196, 94), (180, 58)]),
    ('shield', (104, 108), [(93, 112), (108, 96), (145, 98), (168, 118),
                            (246, 126), (247, 159), (84, 159)]),
)

if __name__ == '__main__':
    pack(ROOT, 'iron-anvilwarden', ROOT / '../../sprites/iron-anvilwarden.png',
         CUTS, ('chassis', 'far_ram', 'shield', 'near_ram'), 'anvilwardenParts')
