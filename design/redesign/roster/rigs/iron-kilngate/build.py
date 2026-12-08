"""Extract the foundry ram and visible near-side legs at their bearings."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from pack_pixels import pack

CUTS = (
    ('hammer', (176, 100), [(164,93),(174,88),(183,90),(189,68),(252,68),(252,133),(210,132),(181,115),(169,110)]),
    ('front_leg', (148, 114), [(130,110),(156,110),(171,122),(163,137),(176,158),(130,158),(128,137)]),
    ('middle_leg', (89, 116), [(80,109),(104,109),(108,125),(99,144),(111,158),(62,158),(68,142),(69,124)]),
    ('rear_leg', (33, 111), [(20,108),(48,105),(54,117),(39,131),(44,151),(6,153),(7,133)]),
)

if __name__ == '__main__':
    pack(ROOT, 'iron-kilngate', ROOT / '../../sprites/iron-kilngate.png',
         CUTS, ('rear_leg', 'middle_leg', 'front_leg', 'chassis', 'hammer'), 'kilnGateParts')
