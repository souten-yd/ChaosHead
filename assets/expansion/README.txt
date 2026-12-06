CHAOS HEAD expansion: 300 additional unique units
Built-in image_gen source atlases and exact prompts are preserved per faction.
briefs.json records the themes, counts and grid layouts.
manifest.json records IDs, RGBA sheet paths, RGB565 paths and SHA256 checksums.

wildlife: 50 entirely organic creatures (bone, chitin, hide, glands, spores).
ally-prism / ally-orbit / ally-verdant: 20 friendly machines each.
hybrid: 40 human machines incorporating exchanged alien technology.
enemy-iron / enemy-crystal / enemy-abyss / enemy-swarm / enemy-null: 30 each.

Each PNG sheet is 384x48: eight contiguous 48x48 translation-only frames.
RGB files are little-endian RGB565, 36864 bytes each, 0xf81f transparent key.
Expanded IDs are namespaced by faction. Existing firmware does not load these
namespaces; use the HTML preview and combat-profiles.json to inspect them.
Original organic artwork never includes mechanical gun attachments. The viewer
uses organs, claws, spores and evolutionary growth for attacks and upgrades.
Rebuild: python3 tools/build_expansion.py (repository root, Pillow required).
