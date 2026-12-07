"""Extract the optical head and upper telescoping rail from the painted sprite."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pack_pixels import pack

ROOT = Path(__file__).resolve().parent
CUTS = (
    ('lens', (139, 15), [(129, 0), (171, 0), (171, 27), (130, 27)]),
    ('rail', (141, 42), [(130, 0), (171, 0), (171, 41), (130, 41)]),
)

if __name__ == '__main__':
    pack(ROOT, 'army-telltale', ROOT / '../../sprites/army-telltale.png',
         CUTS, ('rail', 'lens', 'chassis'), 'telltaleParts')
