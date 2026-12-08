"""Pack the continuous soft body as a single deformable texture."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

if __name__ == '__main__':
    pack(ROOT, 'wildlife-siltbellows', ROOT / '../../sprites/wildlife-siltbellows.png',
         (), ('chassis',), 'siltBellowsParts')
