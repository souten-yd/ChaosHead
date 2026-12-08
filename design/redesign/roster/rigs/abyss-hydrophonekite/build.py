"""Cut painted parts along their original bearings."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('tail', (150, 100), [(4, 74), (150, 74), (163, 92), (150, 115), (125, 139), (4, 139)]),
    ('top_fin', (198, 79), [(188, 78), (200, 65), (226, 43), (251, 40), (248, 61), (219, 80), (202, 86)]),
    ('lower_fin', (200, 119), [(195, 114), (213, 115), (249, 139), (254, 158), (224, 158), (199, 131)]),
)

if __name__ == '__main__':
    pack(ROOT, 'abyss-hydrophonekite', ROOT / '../../sprites/abyss-hydrophonekite.png',
         CUTS, ('tail', 'top_fin', 'lower_fin', 'chassis'), 'hydrophoneKiteParts')
