CHAOS HEAD: 10 mobile fortress hulls x 5 modular modification levels
The source atlas was created using built-in image_gen; prompt.txt preserves the
exact prompt. catalog.json records the ten distinct engineering themes.

manifest.json contains hull paths, RGB565 SHA256, opaque mount points, mobility
systems, accents, technologies and the five modification levels.
Each hull: 144x80 RGBA PNG and 23040-byte little-endian RGB565, transparency 0xf81f.
The hull is shared across modification levels. Armor, turrets, missile pods,
reactors, hangars, capacitors and singularity emitters are composited separately.
Their cached part atlas and pivots are exported to ../modular/bases-parts.*.

In the HTML, final modification unlocks full-battery salvos, a charged-particle
cannon and a black-hole cannon. These are visual action previews, not a physics
simulation or implemented CoreS3 combat logic.
Rebuild: python3 tools/build_fortresses.py (repository root, Pillow required).
