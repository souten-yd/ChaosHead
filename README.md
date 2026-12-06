# CHAOS HEAD

A playable siege prototype for the browser and M5Stack CoreS3. Both versions use the same C++ combat and progression kernel. **CoreS3 builds use Arduino-ESP32 3.3.13**, pinned to pioarduino platform `55.03.313`, M5Unified `0.3.1` and M5GFX `0.3.1`.

## Play in a browser

Download and extract the [browser game ZIP](dist/chaoshead-browser-game.zip), then open `game/index.html`. You can also open [game/index.html](game/index.html) from a complete repository checkout. It embeds the 500 character images, articulated rig definitions, 10 fortress hulls and WebAssembly combat kernel. Keep `assets/audio/` and `preview/audio/audio-engine.js` in their repository locations for audio. No server is required.

Choose a fortress, assemble a ten-unit deck and start an operation. Deploy with the cards or keys `1`–`9` / `0`; AUTO deploys automatically. `Q W E R T` activate fortress equipment, `P` pauses, arrows or dragging move the camera. Destroy the opposing base to earn credits, unlock operations and upgrade equipment. Practice uses final equipment in operation 5 without changing progression. Progress is saved in this browser; it is separate from device NVS.

[Combat Lab](preview/index.html) inspects all characters, attacks, modifications and environments. [Sound Lab](preview/audio.html) previews 60 eight-bar BGM loops, 44 effects and five cinematic cues.

## Build CoreS3 firmware

```sh
python3 -m venv .runtime/build-env
.runtime/build-env/bin/pip install -r requirements-firmware.txt
PLATFORMIO_CORE_DIR="$PWD/.runtime/pio-core" .runtime/build-env/bin/pio run -e cores3
```

The firmware has a compile-time assertion rejecting any Arduino-ESP32 version other than **3.3.13**. `platformio.ini` selects CoreS3, 16MB flash, QSPI PSRAM (CoreS3 is QSPI; `cores3-launcher` env adds the launcher shim) and a 320×240 RGB565 framebuffer. Build output is under `.pio/build/cores3/`. No connected device is flashed by the build command. Preserve NVS when updating an existing device: do not erase the chip or flash the combined factory image over an existing save. The distributed SD pack contains an application image only.

## Prepare microSD

```sh
python3 -m venv .runtime/assets-env
.runtime/assets-env/bin/pip install -r requirements-assets.txt
.runtime/assets-env/bin/python tools/make_assets.py /path/to/sd-root
```

Alternatively, extract the matching [CoreS3 SD pack](dist/chaoshead-cores3-sd.zip) and copy its `ChaosHead/` directory to the card root.

The installer creates a canonical `ChaosHead/` directory without deleting unrelated card files. It retains all **500 original eight-frame RGB565 bodies**, adds articulated component data, 336 weapon identities, 200 fortress-part identities, ten hulls, four backgrounds, 100 external stage files and PCM audio. It writes a CRC-checked binary manifest and a readable SHA256 manifest. Insert the card before boot; hot insertion recovery is not implemented.

The original PNGs, manifests and RGB565 files remain in `assets/chaoshead-sprites/` and `assets/expansion/`. Stable IDs are `(faction_id << 8) | unit_id`; [runtime/factions.json](runtime/factions.json) fixes faction numbers. `0xffff` is reserved. [runtime/stages.json](runtime/stages.json) defines stage-specific enemy lineups. Regenerate the matching SD pack after changing asset formats or compiled metadata.

`tools/import_sprite_pack.py pack.zip sd-root` supports both the current 384×48 PNG / 48×48×8 RGB format and legacy 64×64 single-frame packs. It writes canonical faction paths, verifies hashes and updates manifest records. A changed body loses only its obsolete rig reference; source files are retained. Legacy still images do not acquire invented joint motion.

## CoreS3 controls and runtime

The hangar provides stage selection, ten independent fortress modification levels (five states each), ten-unit deck editing, seven weapon families and per-slot weapon/armor/frame upgrades. The deck editor browses all 200 friendly machines. Technology exchange changes combat statistics and appearance. Wildlife uses organic glands, claws, chitin and muscle evolution; it receives no mechanical equipment. Bosses have a second phase, distinct effects and boss music.

During battle, tap four deployment cards and use their arrows to browse the ten slots. ENERGY raises income; AUTO toggles deployment. The fortress button fires the selected equipment; its small arrow cycles unlocked artillery, shield, salvo, charged-particle cannon and black-hole cannon. Tilt or tap battlefield edges to scroll. HANGAR abandons the battle. Victory grants a single reward and unlocks progression.

Characters explicitly track Idle, Move, Attack, Hit, Death and Victory. Death finishes before a pool slot is reused. New rigs split original pixels into limbs, wings, tails, wheels or turrets and define 35 poses. The rest pose is pixel-exact against the original RGB565 artwork. Rigs are automatically fitted; per-character seam and motion-range refinement remains an artistic review item.

Only the deck, stage enemies/boss, selected backgrounds and required equipment are preloaded. Image cache: **4 MiB / 128 entries**; SFX cache: **2 MiB**. Application battle code uses fixed 64-fighter, 96-particle and 24-projectile pools, preallocated RLE scratch space and no image SD reads. Missing files, bad checksums, invalid manifests and allocation failures select fallback artwork instead of dereferencing missing assets.

BGM streams 16kHz mono PCM from microSD through three fixed buffers. Effects are immutable preloaded PCM. Playback release callbacks protect buffer lifetimes; streams and the speaker task stop before cached sounds are freed. Card IO is serialized between completed display transactions. The pinned M5GFX CoreS3 driver manages shared LCD D/C / SD MISO pin 35. Full-frame display transfer remains in use; dirty rectangles and experimental DMA changes await device measurements.

Legacy `stage`, `credits` and `up` NVS keys remain untouched. Migration preserves progression, credits, all legacy upgrade values and inherited combat bonuses. New CRC-protected saves have a backup; unknown/damaged blobs are preserved before recovery writes. Each fortress keeps its own modification level.

## Balance simulation

`python3 tools/simulate_campaign.py --tag after --seeds 1 2 3 4 5 6 7 8` builds `tools/sim/campaign_sim.cpp` (it includes `runtime/*.h` unchanged) and plays the whole campaign per seed with the autopilot from `defaultSave()`: win a stage, claim the reward, buy upgrades with a fixed policy (the slots the autopilot really deploys first, then fortress and technology), retry after a loss; a run stops after 10 straight losses. It also measures win rates for fresh decks with 0..103 purchases (`ladder.csv`). Output (CSV + JSON) goes to `evidence/balance/<tag>/` (about 2 s for 8 seeds); `SIM_CHEAP=1` switches to a naive cheapest-first purchase order. `--arena` runs `tools/sim/unit_arena.cpp` (cost-matched skirmishes of every unit in 6 situations) and `tools/analyze_units.py` summarises it. Unit statistics come from `tools/unit_stats.py`; stage numbers and line-ups from `tools/tune_stages.py` with the measured calibration `tools/stage_tuning.csv` (`campaign_sim tune`). `evidence/balance/before_after.csv` compares against the previous balance.

## Verification and boundaries

- Arduino-ESP32 **3.3.13 compilation: passed locally**; [build log](evidence/cores3-build.log).
- Native runtime under ASan/UBSan: ID/deck/stage/save validation, cache budget/allocator failures, corrupt assets, directional movement, all seven damaging attacks, death lifetime, organic boss phases, pool capacity, win/loss, rewards and all 500 rig files.
- All original 500 PNG/RGB pairs, checksums, references and exact rig rest poses: [asset report](evidence/runtime-assets.json). The largest tested stage image plan is recorded in the report; this is a computed asset size, **not a device memory or FPS measurement**.
- Browser manual deployment, actual audio playback, pause, damaging black-hole attacks, boss appearance, ordinary victory/defeat, independent upgrades, reward/unlock, save reload and corrupt-save recovery: [game report](evidence/browser-game.json).
- Existing Combat Lab and Sound Lab checks remain available. All 218 distributed audio files are decoded and checked for format, clipping and near-silence.
- GitHub Actions compiles the firmware and repeats native, asset and browser verification.

**Device upload, real LCD/SD contention, speaker quality, sustained audio streaming, PSRAM fragmentation, actual FPS/frame times, touch/IMU behavior and NVS power-loss behavior are NOT TESTED on hardware.** The firmware DIAG screen and battle `D` overlay expose FPS, frame/work time, load time, PSRAM free space, cache usage, blocked image-read attempts and audio queue gaps. Browser timings are never device performance evidence. All 100 stages are structurally checked. Campaign balance is measured by the native simulator below (autopilot player, fixed seeds); it has not been playtested by humans on the browser or the device.

See [runtime/README.md](runtime/README.md) for formats and reproduction commands, and [evidence/](evidence/) for review evidence.
