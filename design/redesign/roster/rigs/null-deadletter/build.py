"""Separate the paired signal shutters and leg banks from the original artwork."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pack_pixels import pack

ROOT = Path(__file__).resolve().parent
CUTS = (
    ('left_legs', (100, 124), [(48, 114), (104, 114), (122, 125), (110, 157), (48, 157)]),
    ('right_legs', (154, 124), [(152, 114), (208, 114), (208, 157), (146, 157), (134, 125)]),
    ('left_shutter', (114, 90), [(85, 13), (121, 13), (122, 97), (113, 113), (83, 117)]),
    ('right_shutter', (141, 90), [(134, 13), (171, 13), (173, 117), (143, 113), (133, 97)]),
)

if __name__ == '__main__':
    pack(ROOT, 'null-deadletter', ROOT / '../../sprites/null-deadletter.png',
         CUTS, ('left_legs', 'right_legs', 'left_shutter', 'right_shutter', 'chassis'), 'deadletterParts')
