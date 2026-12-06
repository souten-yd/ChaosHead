CHAOS HEAD: 100 allies + 100 enemies

Created with built-in image_gen. See prompts.json for generation prompts.
sprites/{ally,enemy}/00..99.png: transparent 384x48 sheets, eight 48x48 frames.
sd/ChaosHead/units/{ally,enemy}/00..99.rgb: little-endian RGB565,
8 contiguous frames, 36864 bytes/file, transparent key 0xf81f.
manifest.json: IDs, dimensions, animation description and RGB SHA256.
motion-200.gif: all 200 units in an animated catalog, 80ms/frame.
preview.png: static catalog.

Animation uses whole-sprite translation and bobbing, not articulated walking.
The source artwork is AI-generated and sliced on an equal 10x10 grid.
This is a motion catalog, not a screenshot or a measured device simulation.
PR #1 firmware currently supports IDs 0-39 per side and 64 pooled combatants.
IDs 40-99 require a firmware change. No firmware changes, PR updates or hardware
verification are included. Existing stage backgrounds are still required.
Copy the contents of sd/ onto SD to install unit files; this replaces matching
unit files on the target card. Keep a backup if installing over an existing pack.
Rebuild locally with: python3 build_pack.py
