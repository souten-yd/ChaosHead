"""Keep the original paint while separating the walking limbs and cargo."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('tail', (58, 76), [(2, 69), (52, 63), (66, 72), (53, 89), (1, 117)]),
    ('cargo', (106, 61), [(73, 47), (130, 43), (135, 66), (111, 94), (85, 91)]),
    ('rear_legs', (69, 91), [(49, 86), (79, 88), (94, 103), (111, 156), (7, 157), (9, 118)]),
    ('front_legs', (153, 94), [(123, 104), (143, 92), (167, 88), (184, 107), (239, 155), (119, 157)]),
)

if __name__ == '__main__':
    pack(ROOT, 'hybrid-spinecourier', ROOT / '../../sprites/hybrid-spinecourier.png',
         CUTS, ('tail', 'rear_legs', 'front_legs', 'chassis', 'cargo'), 'spineCourierParts')
