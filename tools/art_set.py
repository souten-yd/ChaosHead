"""Which artwork each unit uses: the original sheets or the redesigned set.

The originals (assets/chaoshead-sprites, assets/expansion) are never modified.  The redesign
lives in assets/redesign/ and lists the units it covers in manifest.json; every tool asks
this module for the sheet, the 8-frame RGB565 body and, for units drawn from the parts book,
the authored joint parts.  Set CHAOSHEAD_ART=original to build everything from the originals.
"""
from pathlib import Path
import json,os
ROOT=Path(__file__).resolve().parents[1]
REDESIGN=ROOT/'assets/redesign'
_cache=None

def entries():
    global _cache
    if _cache is None:
        path=REDESIGN/'manifest.json'
        _cache={e['key']:e for e in json.loads(path.read_text())['units']} if path.exists() and os.environ.get('CHAOSHEAD_ART','redesign')!='original' else {}
    return _cache
def original_sheet(faction,side,uid):
    return ROOT/(f'assets/chaoshead-sprites/sprites/{side}/{uid:02}.png' if faction.startswith('human-') else f'assets/expansion/{faction}/sprites/{uid:02}.png')
def original_rgb(faction,side,uid):
    return ROOT/(f'assets/chaoshead-sprites/sd/ChaosHead/units/{side}/{uid:02}.rgb' if faction.startswith('human-') else f'assets/expansion/sd/ChaosHead/units/{faction}/{uid:02}.rgb')
def redesigned(key):return entries().get(key)
def sheet(key,faction,side,uid):
    e=redesigned(key);return REDESIGN/e['sheet'] if e else original_sheet(faction,side,uid)
def rgb(key,faction,side,uid):
    e=redesigned(key);return REDESIGN/e['rgb'] if e else original_rgb(faction,side,uid)
def authored(key):
    """Joint parts and sockets written by the parts book, or None (silhouette-derived rig)."""
    e=redesigned(key)
    return json.loads((REDESIGN/e['rig']).read_text()) if e and e.get('rig') else None
def relative_sheet(key,faction,side,uid):
    return '../'+sheet(key,faction,side,uid).relative_to(ROOT).as_posix()
