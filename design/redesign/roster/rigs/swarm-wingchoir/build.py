"""Separate the painted wing fans and pendulous segmented abdomen."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('upper_wings', (157, 54), [(46, 0), (117, 0), (148, 15), (172, 50), (157, 58), (95, 46), (48, 21)]),
    ('lower_wings', (148, 60), [(44, 52), (91, 45), (152, 52), (161, 63), (120, 72), (47, 80)]),
    ('tail_tip', (125, 112), [(103, 103), (144, 105), (143, 137), (117, 159), (99, 130)]),
    ('abdomen', (143, 69), [(133, 62), (155, 63), (147, 90), (135, 116), (108, 113), (99, 95), (109, 75)]),
)

if __name__ == '__main__':
    pack(ROOT, 'swarm-wingchoir', ROOT / '../../sprites/swarm-wingchoir.png',
         CUTS, ('upper_wings', 'lower_wings', 'tail_tip', 'abdomen', 'chassis'), 'wingChoirParts')
