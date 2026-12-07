"""Cut the ray along its fin roots and caudal joint."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('tail', (106, 72), [(0, 68), (87, 62), (112, 65), (109, 80), (0, 86)]),
    ('upper_fin', (151, 61), [(80, 0), (148, 10), (201, 55), (161, 63), (120, 66), (97, 57)]),
    ('lower_fin', (147, 76), [(113, 76), (152, 71), (196, 66), (166, 125), (80, 159), (76, 144)]),
)

if __name__ == '__main__':
    pack(ROOT, 'wildlife-ribbonray', ROOT / '../../sprites/wildlife-ribbonray.png',
         CUTS, ('upper_fin', 'lower_fin', 'tail', 'chassis'), 'ribbonrayParts')
