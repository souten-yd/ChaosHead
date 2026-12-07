"""Cut the pressure hoops and soft mantle from the illustrated sprite."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pack_pixels import pack

ROOT = Path(__file__).resolve().parent
CUTS = (
    ('front_hoop', (141, 49), [(117, 0), (217, 0), (217, 52), (185, 60), (166, 47), (141, 55), (128, 36)]),
    ('rear_hoops', (96, 57), [(51, 12), (135, 12), (157, 38), (126, 42), (97, 56), (79, 60), (51, 61)]),
    ('mantle', (100, 97), [(31, 73), (73, 71), (104, 82), (109, 97), (97, 115), (90, 157), (31, 158)]),
)

if __name__ == '__main__':
    pack(ROOT, 'abyss-tidemantle', ROOT / '../../sprites/abyss-tidemantle.png',
         CUTS, ('mantle', 'rear_hoops', 'front_hoop', 'chassis'), 'tidemantleParts')
