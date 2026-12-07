"""Separate the orbital frame and its two vectoring thruster banks."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('frame', (121, 78), [(37, 0), (81, 0), (136, 19), (196, 64), (241, 119), (239, 130), (168, 117), (103, 87), (43, 33)]),
    ('rear_thrusters', (66, 115), [(14, 107), (70, 103), (86, 128), (85, 156), (27, 159), (13, 134)]),
    ('front_thrusters', (112, 118), [(103, 110), (149, 107), (166, 122), (153, 155), (101, 159), (96, 132)]),
)

if __name__ == '__main__':
    pack(ROOT, 'orbit-ringcordon', ROOT / '../../sprites/orbit-ringcordon.png',
         CUTS, ('rear_thrusters', 'front_thrusters', 'chassis', 'frame'), 'ringCordonParts')
