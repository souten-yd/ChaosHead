"""Separate the painted assembly at its visible joints."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('upper_fin', (101, 74), [(43,48),(81,13),(165,0),(160,9),(123,29),(104,59),(105,75),(83,80)]),
    ('lower_fin', (103, 96), [(75,94),(109,92),(119,113),(163,150),(159,158),(103,150),(56,120),(50,107)]),
    ('drive', (72, 83), [(43,52),(73,50),(98,68),(98,105),(75,117),(44,111),(41,74)]),
)

if __name__ == '__main__':
    pack(ROOT, 'orbit-needleescort', ROOT / '../../sprites/orbit-needleescort.png',
         CUTS, ('upper_fin', 'lower_fin', 'drive', 'chassis'), 'needleEscortParts')
