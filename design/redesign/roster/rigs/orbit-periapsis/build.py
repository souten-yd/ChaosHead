"""Extract the drive and gimbal along the illustrated pivot housings."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pack_pixels import pack

ROOT = Path(__file__).resolve().parent
CUTS = (
    ('drive', (78, 132), [(0, 105), (75, 105), (82, 115), (81, 146), (72, 158), (0, 158)]),
    ('ring', (129, 83), [(114, 78), (131, 55), (175, 54), (175, 115), (131, 114), (121, 93)]),
)

if __name__ == '__main__':
    pack(ROOT, 'orbit-periapsis', ROOT / '../../sprites/orbit-periapsis.png',
         CUTS, ('drive', 'ring', 'chassis'), 'periapsisParts')
