"""Extract the free-floating plates without modifying the painted core."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('left_plate', (110, 34), [(77, 44), (109, 0), (128, 0), (115, 39), (103, 66), (78, 126)]),
    ('upper_plate', (140, 25), [(129, 0), (143, 4), (178, 42), (179, 57), (151, 36), (136, 17)]),
    ('lower_plate', (148, 101), [(148, 81), (178, 58), (175, 84), (156, 129), (124, 159), (130, 128)]),
)

if __name__ == '__main__':
    pack(ROOT, 'null-shardledger', ROOT / '../../sprites/null-shardledger.png',
         CUTS, ('left_plate', 'upper_plate', 'lower_plate', 'chassis'), 'shardLedgerParts')
