"""Partition the painted burrowtender at its visible joints."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('tail', (66, 120), [(2,109),(33,100),(77,95),(79,122),(64,152),(3,155)]),
    ('auger', (186, 110), [(178,89),(201,85),(250,106),(253,134),(228,140),(187,124)]),
    ('claw', (162, 115), [(144,113),(168,103),(191,108),(197,134),(178,157),(151,155)]),
)

if __name__ == '__main__':
    pack(ROOT, 'hybrid-burrowtender', ROOT / '../../sprites/hybrid-burrowtender.png',
         CUTS, ('tail', 'auger', 'claw', 'chassis'), 'burrowTenderParts')
