"""Cut painted parts along their original bearings."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('root_tail', (53, 109), [(6, 42), (76, 40), (77, 83), (59, 94), (63, 110), (48, 124), (6, 116)]),
    ('hind_root', (80, 111), [(72, 107), (93, 112), (96, 127), (130, 155), (39, 155), (39, 129)]),
    ('rake', (152, 107), [(143, 100), (167, 102), (181, 98), (181, 117), (248, 115), (251, 157), (183, 158), (156, 136), (139, 123)]),
)

if __name__ == '__main__':
    pack(ROOT, 'verdant-graftraker', ROOT / '../../sprites/verdant-graftraker.png',
         CUTS, ('root_tail', 'hind_root', 'rake', 'chassis'), 'graftRakerParts')
