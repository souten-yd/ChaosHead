"""Split the two articulated tendrils without changing the source pose."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('rear_tip', (43, 119), [(10, 145), (22, 127), (41, 113), (50, 117), (42, 130), (25, 143), (25, 158), (10, 158)]),
    ('rear_root', (55, 85), [(45, 81), (64, 79), (65, 92), (55, 117), (41, 126), (35, 117), (44, 103)]),
    ('front_tip', (191, 112), [(181, 110), (202, 100), (230, 91), (251, 94), (251, 104), (229, 109), (211, 118), (186, 120)]),
    ('front_root', (160, 88), [(150, 82), (169, 83), (175, 102), (194, 107), (196, 120), (175, 120), (158, 104)]),
)

if __name__ == '__main__':
    pack(ROOT, 'swarm-spindlechoir', ROOT / '../../sprites/swarm-spindlechoir.png',
         CUTS, ('rear_tip', 'rear_root', 'front_tip', 'front_root', 'chassis'), 'spindleChoirParts')
