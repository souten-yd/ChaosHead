"""Cut painted parts along their original bearings."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('armored_tail', (91, 122), [(5, 87), (71, 87), (84, 102), (99, 108), (105, 125), (80, 136), (48, 151), (5, 151)]),
    ('sail', (143, 91), [(83, 93), (124, 35), (161, 33), (188, 50), (213, 90), (207, 98), (177, 91), (149, 98), (112, 105), (87, 111)]),
    ('jaw', (203, 105), [(194, 87), (219, 93), (252, 103), (250, 125), (221, 123), (197, 115)]),
    ('foreleg', (187, 117), [(177, 109), (200, 115), (213, 129), (233, 149), (232, 154), (177, 158), (165, 141)]),
)

if __name__ == '__main__':
    pack(ROOT, 'wildlife-marrowsail', ROOT / '../../sprites/wildlife-marrowsail.png',
         CUTS, ('armored_tail', 'sail', 'jaw', 'foreleg', 'chassis'), 'marrowSailParts')
