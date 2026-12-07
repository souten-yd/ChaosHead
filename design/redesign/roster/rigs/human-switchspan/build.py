"""Extract the deployable bridge deck, tread and hydraulic strut."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('deck', (123, 105), [(112, 97), (156, 94), (249, 96), (249, 109), (217, 116), (147, 116), (118, 112)]),
    ('strut', (119, 125), [(112, 121), (126, 114), (171, 113), (191, 110), (181, 123), (142, 132), (119, 136)]),
    ('tread', (87, 143), [(7, 131), (84, 130), (142, 132), (147, 146), (136, 158), (12, 158)]),
)

if __name__ == '__main__':
    pack(ROOT, 'human-switchspan', ROOT / '../../sprites/human-switchspan.png',
         CUTS, ('tread', 'strut', 'chassis', 'deck'), 'switchSpanParts')
