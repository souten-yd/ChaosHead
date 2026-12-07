"""Cut the crystal shutters and four stone legs along the painted seams."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pack_pixels import pack

ROOT = Path(__file__).resolve().parent
CUTS = (
    ('front_near', (161, 113), [(152, 109), (169, 110), (174, 136), (183, 158), (149, 158), (154, 141)]),
    ('back_near', (78, 113), [(72, 106), (89, 110), (82, 127), (76, 155), (47, 157), (51, 139)]),
    ('front_far', (181, 117), [(177, 114), (189, 111), (211, 154), (181, 157), (173, 134)]),
    ('back_far', (99, 116), [(86, 115), (109, 114), (104, 135), (105, 154), (77, 153)]),
    ('rear_shutter', (100, 91), [(65, 65), (93, 49), (109, 68), (111, 91), (94, 103), (72, 90)]),
    ('tower', (145, 92), [(129, 0), (163, 0), (162, 70), (155, 93), (132, 101), (121, 91)]),
)

if __name__ == '__main__':
    pack(ROOT, 'crystal-veilcathedral', ROOT / '../../sprites/crystal-veilcathedral.png',
         CUTS, ('front_far', 'back_far', 'front_near', 'back_near', 'chassis', 'rear_shutter', 'tower'),
         'cathedralParts')
