"""Which artwork each unit uses: the original sheets or the redesigned set.

The originals (assets/chaoshead-sprites, assets/expansion) are never modified.  The redesign
lives in assets/redesign/ and lists the units it covers in manifest.json; every tool asks
this module for the sheet, the 8-frame RGB565 body and, for units drawn from the parts book,
the authored joint parts.  The originals are the default (user's choice 2026-12-06); set CHAOSHEAD_ART=redesign to build from the redesign.
"""
from pathlib import Path
import json,os
ROOT=Path(__file__).resolve().parents[1]
REDESIGN=ROOT/'assets/redesign'
_cache=None;_manifest=None

def manifest():
    global _manifest
    if _manifest is None:
        path=REDESIGN/'manifest.json'
        _manifest=json.loads(path.read_text()) if path.exists() and os.environ.get('CHAOSHEAD_ART','original')=='redesign' else {}
    return _manifest
def entries():
    global _cache
    if _cache is None:_cache={e['key']:e for e in manifest().get('units',[])}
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

# Fortress hulls, their upgrade parts, the four backgrounds and the weapon overlay parts switch
# together with the units.  The originals in assets/fortresses and assets/modular stay as they are.
def scenery():return manifest().get('scenery')
def hull_sheet(key):return REDESIGN/f'fortresses/{key}/hull.png' if scenery() else ROOT/f'assets/fortresses/{key}/hull.png'
def hull_rgb(key):return REDESIGN/f'fortresses/{key}/hull.rgb' if scenery() else ROOT/f'assets/fortresses/{key}/hull.rgb'
def base_rgb(part):return (REDESIGN if scenery() else ROOT/'assets')/'modular/rgb/bases'/(part+'.rgb')
def background_rgb(kind):
    """Redesigned 640x132 background, or None (the pack then draws the original one)."""
    return REDESIGN/f'backgrounds/{kind}.rgb' if scenery() else None
def weapons_redesigned():return bool(manifest().get('weapons'))
def weapons_json():return (REDESIGN if weapons_redesigned() else ROOT/'assets')/'modular/weapons-parts.json'
def weapon_rgb(key):return (REDESIGN if weapons_redesigned() else ROOT/'assets')/'modular/rgb/weapons'/(key+'.rgb')
