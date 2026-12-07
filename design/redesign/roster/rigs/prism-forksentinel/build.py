"""Separate the independently floating core, base and paired antennae."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('left_fork', (108, 47), [(95, 0), (133, 0), (135, 18), (118, 29), (118, 49), (97, 56)]),
    ('right_fork', (134, 46), [(121, 21), (133, 7), (170, 0), (173, 14), (142, 35), (148, 50), (128, 54)]),
    ('core', (128, 85), [(82, 47), (159, 44), (176, 76), (159, 108), (141, 124), (113, 125), (83, 104)]),
)

if __name__ == '__main__':
    pack(ROOT, 'prism-forksentinel', ROOT / '../../sprites/prism-forksentinel.png',
         CUTS, ('chassis', 'left_fork', 'right_fork', 'core'), 'forkSentinelParts')
