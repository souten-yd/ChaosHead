"""Split the painted rescue ramp and its two vectoring lift fans."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pack_pixels import pack

ROOT = Path(__file__).resolve().parent
CUTS = (
    ('ramp', (172, 139), [(167, 136), (181, 120), (255, 122), (255, 157), (175, 157), (165, 146)]),
    ('rear_fan', (34, 129), [(4, 128), (27, 124), (44, 127), (44, 150), (4, 150)]),
    ('fore_fan', (69, 137), [(42, 136), (62, 131), (82, 136), (82, 159), (42, 159)]),
)

if __name__ == '__main__':
    pack(ROOT, 'ally-breakwater', ROOT / '../../sprites/ally-breakwater.png',
         CUTS, ('rear_fan', 'fore_fan', 'ramp', 'chassis'), 'breakwaterParts')
