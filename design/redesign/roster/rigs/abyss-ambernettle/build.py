"""Separate the painted ambernettle at the visible articulations."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('bell', (146, 44), [(87,0),(187,0),(212,17),(218,58),(192,81),(115,79),(85,64)]),
    ('rear_filaments', (122, 76), [(90,72),(129,68),(141,96),(112,126),(62,158),(36,155),(37,113)]),
    ('front_filaments', (162, 74), [(143,64),(192,65),(192,99),(160,133),(110,157),(68,154),(109,117)]),
)

if __name__ == '__main__':
    pack(ROOT, 'abyss-ambernettle', ROOT / '../../sprites/abyss-ambernettle.png',
         CUTS, ('bell', 'rear_filaments', 'front_filaments', 'chassis'), 'amberNettleParts')
