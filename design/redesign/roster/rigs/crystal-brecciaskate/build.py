"""Cut painted parts along their original bearings."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('gimbal', (74, 121), [(5, 76), (89, 89), (95, 105), (80, 126), (58, 130), (44, 116), (5, 109)]),
    ('ski', (102, 139), [(8, 133), (65, 130), (120, 132), (166, 143), (152, 156), (6, 158)]),
    ('blade', (201, 141), [(192, 135), (220, 134), (225, 139), (250, 136), (252, 157), (186, 158), (181, 146)]),
)

if __name__ == '__main__':
    pack(ROOT, 'crystal-brecciaskate', ROOT / '../../sprites/crystal-brecciaskate.png',
         CUTS, ('gimbal', 'ski', 'blade', 'chassis'), 'brecciaSkateParts')
