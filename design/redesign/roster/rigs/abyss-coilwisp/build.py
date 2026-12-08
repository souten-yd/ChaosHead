"""Separate the painted coilwisp at the visible articulations."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('shell', (88, 87), [(29,0),(134,0),(151,38),(144,91),(128,106),(53,100),(27,73)]),
    ('tendrils', (123, 105), [(114,92),(160,76),(225,75),(231,117),(234,155),(150,159),(113,135)]),
    ('fins', (91, 113), [(52,96),(116,102),(127,133),(115,154),(43,153),(35,106)]),
)

if __name__ == '__main__':
    pack(ROOT, 'abyss-coilwisp', ROOT / '../../sprites/abyss-coilwisp.png',
         CUTS, ('shell', 'tendrils', 'fins', 'chassis'), 'coilWispParts')
