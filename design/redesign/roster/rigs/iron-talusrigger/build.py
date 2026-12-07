"""Cut the illustrated Talus Rigger into a chassis and a three-joint arm."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pack_pixels import pack

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / '../../sprites/iron-talusrigger.png'
# Cut the moving assembly around the shoulder, elbow and wrist housings.
CUTS = (
    ('claw', (215, 78), [(188, 78), (210, 73), (225, 69), (255, 71), (255, 125), (188, 125)]),
    ('forearm', (178, 43), [(177, 24), (240, 24), (240, 75), (210, 78), (184, 59), (174, 51)]),
    ('boom', (126, 67), [(106, 53), (134, 39), (176, 25), (184, 49), (147, 67), (136, 74), (108, 74)]),
)


if __name__ == '__main__':
    pack(ROOT, 'iron-talusrigger', SOURCE, CUTS, ('chassis', 'boom', 'forearm', 'claw'), 'talusParts')
