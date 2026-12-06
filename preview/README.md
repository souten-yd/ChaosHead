# CHAOS HEAD Combat Lab

Open **index.html** directly in a browser. It includes every sprite and runs offline without a server or external libraries.

- 500 characters: original 200 + 50 organic creatures + 60 friendly alien machines + 40 technology hybrids + 150 hostile alien machines.
- Seven attack families for every character: beam, machine gun, sword, ram, special, strongest, finisher. Organic versions use electrical breath, spores, claws, charging, acid glands, shock roar and bioplasma. They never receive metallic gun parts or technology implants.
- Four modification levels; crystal, orbital and verdant exchange technology changes mounted parts, attack colors and displayed design multipliers. Original artwork remains available unchanged.
- Idle, movement, attack, hit, defeat and victory; inspect a selected character, compare upgrades or scroll the entire fleet. Body motion uses whole-sprite movement and rotation, not articulated walking.
- Four environments with layered scrolling and terrain effects; ten fortress hulls, previewable for either faction, with five upgrade levels, tracks, wheels, anti-gravity rings, mechanical legs, turrets, launchers, reactors and hangars. Final upgrades unlock full-battery salvos, a charged-particle cannon and a black-hole cannon. Available actions depend on installed equipment.
- Pause, single-step, speed, attachment markers, weapon tour, faction filters and optional full-fleet rendering.

`combat-profiles.json` is the game-independent catalog, including per-character opaque attachment points, attack families, upgrade definitions, technology design multipliers, fortress equipment and environment definitions. The multipliers are design data; this viewer has no damage simulation or progression economy. No firmware behavior is changed.

`combat.js` and `fortress.js` implement reusable Canvas parts. Shapes are cached at startup, and attack effects have fixed primitive budgets without accumulating particles. Normal fleet rendering culls rows outside its viewport. The telemetry reports browser CPU draw submission time, not GPU completion, device FPS or CoreS3 acceptance.

Generated reusable part textures and frame metadata are in `../assets/modular/`. RGB565 exports use tight rectangles and adjusted pivots to avoid transferring transparent padding on an MCU. The geometry source is the renderer; `window.CombatLab.exportParts()` returns the exact cached weapon and fortress atlases and pivot metadata. Source unit PNGs are normalized to face right internally and mirrored at composition time for enemies.

Rebuild from the repository root:

```sh
python3 tools/build_expansion.py
python3 tools/build_fortresses.py
python3 tools/build_combat_preview.py
# After browser verification exports modular atlases:
python3 tools/build_modular_rgb.py
python3 tools/build_portable.py
```

The first two commands require Pillow and all ten generated source atlases. Their prompts, per-faction themes, unit files and checksums are preserved in `../assets/expansion/`.

A 10-by-5 fortress modification catalog is available below the base controls; click any cell to inspect it.

Verify in Chromium with Playwright installed outside or inside the repository:

```sh
NODE_PATH=/path/to/node_modules node tools/verify_combat_preview.cjs
```

The verification opens the standalone file, checks all characters, attacks and upgrade combinations at several attack phases, exercises controls and filters, exports cached parts, measures local rendering, and saves screenshots. CoreS3 firmware integration, balance and physical-device memory/FPS testing remain pending. Existing firmware still selects only 40 IDs per side; expansion namespaces do not automatically unlock them.
