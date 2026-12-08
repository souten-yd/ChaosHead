"""Separate the painted tailshunt at the visible articulations."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('tail_fan', (119, 108), [(109,101),(137,83),(157,73),(202,74),(219,104),(211,140),(176,156),(130,141)]),
    ('trunk', (120, 48), [(39,36),(77,26),(126,27),(150,39),(125,68),(83,84),(113,101),(128,113),(115,131),(50,120),(35,91)]),
    ('head', (152, 34), [(132,9),(151,0),(188,0),(214,13),(218,32),(191,49),(151,49)]),
)

if __name__ == '__main__':
    pack(ROOT, 'abyss-tailshunt', ROOT / '../../sprites/abyss-tailshunt.png',
         CUTS, ('tail_fan', 'trunk', 'head', 'chassis'), 'tailShuntParts')
