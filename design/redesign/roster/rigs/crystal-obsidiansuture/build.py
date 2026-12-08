"""Cut painted parts along their original bearings."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('upper_sickle', (176, 35), [(147, 35), (170, 20), (199, 19), (223, 36), (251, 56), (252, 75), (230, 67), (200, 56), (170, 52), (145, 52)]),
    ('lower_sickle', (175, 137), [(144, 124), (176, 119), (214, 117), (252, 99), (251, 145), (229, 156), (175, 157), (148, 143)]),
    ('crystal_carriage', (98, 79), [(79, 55), (146, 54), (169, 67), (197, 77), (202, 89), (181, 104), (173, 121), (130, 124), (82, 105)]),
)

if __name__ == '__main__':
    pack(ROOT, 'crystal-obsidiansuture', ROOT / '../../sprites/crystal-obsidiansuture.png',
         CUTS, ('upper_sickle', 'lower_sickle', 'crystal_carriage', 'chassis'), 'obsidianSutureParts')
