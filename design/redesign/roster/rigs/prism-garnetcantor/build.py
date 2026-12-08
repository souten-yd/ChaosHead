"""Cut painted parts along their original bearings."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('upper_petal', (87, 88), [(76, 81), (146, 55), (249, 48), (251, 60), (203, 81), (124, 96), (85, 100), (75, 95)]),
    ('lower_petal', (87, 110), [(76, 102), (126, 98), (205, 113), (250, 137), (252, 146), (183, 147), (124, 133), (83, 118), (75, 115)]),
)

if __name__ == '__main__':
    pack(ROOT, 'prism-garnetcantor', ROOT / '../../sprites/prism-garnetcantor.png',
         CUTS, ('upper_petal', 'lower_petal', 'chassis'), 'garnetCantorParts')
