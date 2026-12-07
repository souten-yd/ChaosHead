"""Pack the three disconnected drones from their original transparent atlas."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pack_pixels import pack

ROOT = Path(__file__).resolve().parent
CUTS = (
    ('support', (49, 122), [(0, 0), (87, 0), (87, 159), (0, 159)]),
    ('cutter', (137, 123), [(88, 0), (180, 0), (180, 159), (88, 159)]),
)

if __name__ == '__main__':
    pack(ROOT, 'swarm-shearstitch', ROOT / '../../sprites/swarm-shearstitch.png',
         CUTS, ('support', 'cutter', 'relay'), 'shearstitchParts', base_name='relay')
