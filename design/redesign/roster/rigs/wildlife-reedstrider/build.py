"""Split the painted running legs, hocks and counterbalancing tail."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('tail', (117, 46), [(46, 30), (83, 30), (122, 39), (116, 52), (46, 59)]),
    ('rear_hock', (92, 94), [(86, 91), (101, 94), (95, 115), (82, 138), (103, 156), (57, 159), (55, 126)]),
    ('front_hock', (138, 94), [(128, 90), (146, 90), (182, 120), (211, 157), (170, 159), (143, 113)]),
    ('rear_thigh', (128, 56), [(115, 51), (140, 53), (127, 70), (96, 100), (83, 96), (98, 76)]),
    ('front_thigh', (152, 55), [(143, 54), (165, 54), (150, 79), (142, 100), (125, 96), (134, 75)]),
)

if __name__ == '__main__':
    pack(ROOT, 'wildlife-reedstrider', ROOT / '../../sprites/wildlife-reedstrider.png',
         CUTS, ('tail', 'rear_hock', 'rear_thigh', 'front_hock', 'front_thigh', 'chassis'), 'reedstriderParts')
