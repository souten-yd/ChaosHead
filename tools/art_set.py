"""Which artwork each unit uses: the original sheets or the redesigned set.

The originals (assets/chaoshead-sprites, assets/expansion) are never modified.  The redesign
lives in assets/redesign/ and lists the units it covers in manifest.json; every tool asks
this module for the sheet, the 8-frame RGB565 body and, for units drawn from the parts book,
the authored joint parts.  The originals are the default (user's choice 2026-12-06).

CHAOSHEAD_ART=<name> builds from the named set: assets/art-sets/<name>/manifest.json, or, for the
legacy name `redesign`, assets/redesign/manifest.json.  `original` (or unset) is the default.  An unknown name
stops with an error (never a silent fall back to the originals).  See assets/art-sets/README.md.
"""
from pathlib import Path
import json,os
ROOT=Path(__file__).resolve().parents[1]
import hashlib,re
SETS=ROOT/'assets/art-sets'
_cache=None;_manifest=None;_dir=None

def name():
    """The active set name (CHAOSHEAD_ART; empty or unset means original)."""
    return os.environ.get('CHAOSHEAD_ART') or 'original'
def set_dir(n=None):
    """Folder of set `n` (default: the active one), or None for the originals.  Unknown names raise SystemExit."""
    n=n or name()
    if n=='original':return None
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*',n):raise SystemExit(f'CHAOSHEAD_ART={n!r}: invalid set name')
    for d in (SETS/n,ROOT/'assets/redesign' if n=='redesign' else None):
        if d and (d/'manifest.json').is_file():return d
    raise SystemExit(f'CHAOSHEAD_ART={n!r}: no such art set (expected {SETS.relative_to(ROOT)}/{n}/manifest.json)')
def record():
    """What the active set is, for the distribution: name and manifest sha256 (originals: null)."""
    d=set_dir()
    return dict(name=name(),manifest=(d/'manifest.json').relative_to(ROOT).as_posix() if d else None,sha256=hashlib.sha256((d/'manifest.json').read_bytes()).hexdigest() if d else None)
def _root():
    global _dir
    if _dir is None:_dir=set_dir() or ROOT/'assets/redesign'      # originals never read from here: manifest() is empty
    return _dir
def manifest():
    global _manifest
    if _manifest is None:
        d=set_dir();_manifest=json.loads((d/'manifest.json').read_text()) if d else {}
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
    e=redesigned(key);return _root()/e['sheet'] if e else original_sheet(faction,side,uid)
def rgb(key,faction,side,uid):
    e=redesigned(key);return _root()/e['rgb'] if e else original_rgb(faction,side,uid)
def authored(key):
    """Joint parts and sockets written by the parts book, or None (silhouette-derived rig)."""
    e=redesigned(key)
    return json.loads((_root()/e['rig']).read_text()) if e and e.get('rig') else None
def relative_sheet(key,faction,side,uid):
    return '../'+sheet(key,faction,side,uid).relative_to(ROOT).as_posix()

# Fortress hulls, their upgrade parts, the four backgrounds and the weapon overlay parts switch
# together with the units.  The originals in assets/fortresses and assets/modular stay as they are.
def scenery():return manifest().get('scenery')
def hull_sheet(key):return _root()/f'fortresses/{key}/hull.png' if scenery() else ROOT/f'assets/fortresses/{key}/hull.png'
def hull_rgb(key):return _root()/f'fortresses/{key}/hull.rgb' if scenery() else ROOT/f'assets/fortresses/{key}/hull.rgb'
def base_rgb(part):return (_root() if scenery() else ROOT/'assets')/'modular/rgb/bases'/(part+'.rgb')
def background_rgb(kind):
    """Redesigned 640x132 background, or None (the pack then draws the original one)."""
    return _root()/f'backgrounds/{kind}.rgb' if scenery() else None
def weapons_redesigned():return bool(manifest().get('weapons'))
def weapons_json():return (_root() if weapons_redesigned() else ROOT/'assets')/'modular/weapons-parts.json'
def weapon_rgb(key):return (_root() if weapons_redesigned() else ROOT/'assets')/'modular/rgb/weapons'/(key+'.rgb')
