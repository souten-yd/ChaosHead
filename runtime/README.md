# Shared runtime and asset contract

`Combat.h`, `Progression.h`, `Animation.h` and `Types.h` are used directly by CoreS3 and the freestanding browser WebAssembly build. No separate JavaScript battle simulation exists.

- `factions.json`: append-only numeric identities; never reorder/renumber existing factions.
- `stages.json`: 100 external stage definitions, up to eight ordinary enemy identities and a boss identity each.
- `joints.json`: automatically extracted original-pixel masks, parent joints and six explicit clips for all 500 characters.
- `generated/`: reproducible compiled catalog, validated stage fallbacks and image dimensions/pivots. Source data, encoder versions and native audio identities contribute to the SD compatibility CRC.

## Formats

All integer fields are little endian. See packed structures in `AssetFormat.h` for the authoritative layout.

`manifest.bin`: 20-byte `CHMF` header, version 1, count ≤2048, exact record byte length, records CRC32 and compiled catalog compatibility CRC. Each 140-byte record contains kind, stable ID, byte length, CRC32, bounded canonical path and SHA256. Runtime validates bounds, duplicate IDs and paths, then verifies loaded data by CRC32. The desktop installer and verifier additionally check every SHA256.

`*.chr`: `CHR1`, version 1, 35 poses, component descriptors, per-pose weapon sockets and RLE RGB565 component frames. State ranges are Idle 0–3 / Move 4–11 / Attack 12–19 / Hit 20–22 / Death 23–30 / Victory 31–34. Clip FPS and loop flags live in `Animation.h`. Each unique component frame has bounded run-length data; parsers validate runs, frame tables, offsets, dimensions and frame maps. A fixed scratch buffer decodes only the currently drawn component. Neither SD reads nor heap allocation are needed to decode a combat pose.

Weapons retain 336 identities and add precomputed attack/death rotations; fortress textures retain 200 identities and ten base hulls. Runtime imports mirror enemy components and adjust pivots once offline. Original source bodies stay as eight contiguous 48×48 frames (36864 bytes) with transparency `0xf81f`. Source PNG sheets are 384×48; legacy single-frame importer inputs may be 64×64.

`stages/NNN.bin`: packed 40-byte `StageConfig`, loaded and validated at stage start. Invalid/missing data uses the compiled validated fallback. BGM/effects are PCM16 little-endian WAV, 16000Hz mono; RIFF chunks, format and data bounds are checked.

## Local checks

```sh
python3 tools/build_joint_rigs.py
python3 tools/build_runtime_pack.py
python3 tools/verify_runtime_assets.py
python3 -m unittest discover -s tests -p 'test_*.py' -v
g++ -std=c++17 -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer tests/runtime_core_test.cpp -o /tmp/runtime-tests
/tmp/runtime-tests .runtime/sd
python3 tools/build_wasm.py --compiler /path/to/clang++ --linker /path/to/wasm-ld
python3 tools/build_combat_preview.py
python3 tools/build_browser_game.py
NODE_PATH=/path/to/node_modules node tools/verify_combat_preview.cjs
NODE_PATH=/path/to/node_modules node tools/verify_sound_lab.cjs
NODE_PATH=/path/to/node_modules node tools/verify_browser_game.cjs
python3 tools/verify_audio.py
```

The asset tools require Pillow; audio synthesis/verification additionally requires NumPy and ffmpeg. Browser verification uses Playwright 1.65.2 with Chromium. WebAssembly needs a Clang build with the wasm32 target and `wasm-ld`. On Ubuntu, `clang-18` and `lld-18` work with the CI command. The checked-in browser kernel was also exercised locally with Clang 17.

## Hardware acceptance remains open

Compile success and host simulations do not verify an actual CoreS3. Test an SD containing the matching installer output; exercise deck selection, a normal battle, each attack family, damage/death, boss phase, all fortress equipment, victory/defeat, reward and save/reboot. Record DIAG values with audio enabled and disabled, long-run queue gaps and PSRAM free space. Test missing/truncated/CRC-bad files and a missing card. Do not describe the 30FPS target as achieved until these measurements exist. Full-frame transfer remains intentional until measurements justify DMA or dirty-region work.

Primary build/board references: [Arduino-ESP32 3.3.13](https://github.com/espressif/arduino-esp32/releases/tag/3.3.13), [pinned pioarduino release](https://github.com/pioarduino/platform-espressif32/releases/tag/55.03.313), [M5Stack CoreS3](https://docs.m5stack.com/en/core/CoreS3), [M5Unified speaker source](https://github.com/m5stack/M5Unified/blob/0.3.1/src/utility/Speaker_Class.hpp).

### CoreS3 faction artwork

The campaign uses shared animation pose indices with 35 RGB565 frames
per unit baked from the browser battle renderer. The SD pack includes 165
wildlife and alien-faction rigs and 17 Human Army rigs. The firmware draws target-dependent attack effects separately.
Rebuild the browser bundle with `python3 tools/build_browser_game.py`, then
run `node tools/build_faction_cores3.cjs` with Playwright and Chromium
available. `python3 story/install_sd.py /path/to/sd-root` verifies and
installs the atlas files in `ChaosHead/story/variants/`.

The device preloads only atlases required by the starting stage. The
stage roster plus its boss bounds the cache to nine atlases (282,240 bytes
each). Missing media, failed allocation, invalid size or a CRC mismatch
leave the existing unit renderer available per unit. Rendering uses the
preloaded pixels throughout battle. Device timing and LCD appearance
require hardware verification.

The Iron, Crystal, Abyss and Human Army exports fit the full animation envelope inside each frame so
linked carts and long tool arms remain visible. CoreS3 draws the attack's
targeting effects separately.

The faction-mechanics atlases in this section are experimental geometry
studies. Firmware defaults to the established raster artwork. Build with
`-DCHAOS_EXPERIMENTAL_FACTION_ART` to exercise the prototype atlases on CoreS3.

Telltale and Basalt Bell Grazer are raster artwork variants enabled in the
standard firmware. The same browser renderer bakes the 35 poses per unit.
After building the browser game, run
`node tools/build_faction_cores3.cjs --illustrated` with Playwright and
Chromium. The SD installer verifies and installs both illustrated atlases.
A failed preload falls back to the existing unit artwork.
