Cached modular textures exported from the offline Canvas renderer.
weapons-parts.png/json: 336 entries in 48x32 source cells.
bases-parts.png/json: 200 entries in 192x112 source cells.
All textures have alpha transparency. JSON gives tightly cropped source rectangles and adjusted pivots (possibly negative).
Draw a part at local origin minus pivot; do not assume a fixed cell-sized transfer.

Weapons are drawn relative to the selected unit's normalized opaque socket;
organisms use dedicated bone/claw/gland shapes instead of mechanical weapons.
Fortress parts contain per-hull mount offsets, and share a body-relative local origin through their adjusted pivots.
Upgrades reuse the same hull; no full-frame animation sheets are needed for
beam fire, tracers, sword rotation, recoil, shield expansion or charge effects.

The authoritative geometry and fixed effect loops are in preview/combat.js and
preview/fortress.js. Export again via window.CombatLab.exportParts(), or run the
Playwright verification to regenerate these atlases. RGBA atlases are not
loaded by the existing CoreS3 firmware; a game-side importer and renderer are
still required. The viewer includes original RGB565 body assets separately.

RGB exports: rgb-manifest.json and rgb/ contain 536 tightly cropped little-endian
RGB565 parts, with 0xf81f transparency. Only transfer each part rectangle.
Build them after browser export using python3 tools/build_modular_rgb.py.
