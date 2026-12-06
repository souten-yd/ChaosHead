CHAOS HEAD: enemy mobile fortresses (prototype)  -  author: claude-added

Seven faction fortresses (enemy, enemy-iron, enemy-crystal, enemy-abyss, enemy-swarm, enemy-null, wildlife).
Facing LEFT (enemies face left; the allied fortresses in assets/fortresses face right). Ground row y=74 (same placement as the
allied hulls). NOT wired into the game; not verified on CoreS3 hardware.  Existing assets are only read, never modified.

Per faction folder:
  hull.png / hull.rgb            144x80 RGBA / 23040-byte little-endian RGB565, transparency key 0xf81f (opaque 0xf81f -> 0xf81e)
  idle.png move.png fire.png hit.png destroyed.png (+ .rgb)   frame strips of 144x80 frames: idle 4, move 4, fire 4, hit 2, destroyed 6
                                 (hull and level-0 weapons only; manifest bands.*.dy gives the body bob per frame for overlays)
  parts/lv1-armor, lv2-support, lv3-strategic, lv4-final   144x80 overlays in hull coordinates for the 5 modification levels
                                 (0 standard, 1 armour, 2 support weapons, 3 missiles+reactor+shield, 4 final weapon); draw cumulatively
  projectile.png / .rgb          4 frames of 24x12, flying left (shell / crystal beam / torpedo / needles / particle spear / acid / red bolt)
manifest.json: faction, name, mobility, colours, muzzle, sockets, levels (with muzzles), bands (frames, dy, sha256 of the RGB565),
  source sprite ids, "author": "claude-added".  atlas.png: the seven hulls side by side.

How they are made (tools/added/build_enemy_fortresses.py, helpers _fortress_kit.py / _fortress_designs.py / _fortress_parts.py, Pillow only):
 - Every shape is a non-antialiased mask shaded in 5 steps with a 1px dark outline, light from the upper left.
 - Colours come from the factions' own sprites (percentile ramp over every frame of every sprite of the faction); surface texture is
   the relative-brightness pattern of one real sprite (see source_sprites.texture_and_palette).
 - Real sprite pixels are pasted at 1x as turrets, escorts or the carried hive (source_sprites.pasted_1x).
 - Motion: tracks and wheels (iron), IK leg gaits (enemy, crystal, swarm, wildlife), sine tentacles (abyss), orbiting crescents and rings
   (null).  Destruction is generic: the upper hull splits into shards that fly and fall, the lower hull slumps, faction-coloured fireballs.
Rebuild:  python3 tools/added/build_enemy_fortresses.py   (repository root; also rewrites preview/enemy-fortress/evidence/compare.png)
Preview:  python3 -m http.server 8800 --directory <repo root>  then open /preview/enemy-fortress/
