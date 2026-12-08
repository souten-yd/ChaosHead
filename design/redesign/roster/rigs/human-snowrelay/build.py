"""Separate the painted assembly at its visible joints."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('skis', (191, 117), [(170,111),(226,106),(250,137),(249,157),(145,157),(144,141)]),
    ('tread', (75, 135), [(10,119),(128,117),(147,126),(141,155),(13,156)]),
    ('sensor', (164, 76), [(143,55),(186,55),(194,69),(186,83),(147,82)]),
)

if __name__ == '__main__':
    pack(ROOT, 'human-snowrelay', ROOT / '../../sprites/human-snowrelay.png',
         CUTS, ('skis', 'tread', 'sensor', 'chassis'), 'snowRelayParts')
