# CHAOS HEAD

A playable siege prototype for the browser and M5Stack CoreS3 (firmware **v0.4.3**). Both versions use the same C++ combat and progression kernel. **CoreS3 builds use Arduino-ESP32 3.3.13**, pinned to pioarduino platform `55.03.313`, M5Unified `0.3.1` and M5GFX `0.3.1`.

## Play in a browser

Download and extract the [browser game ZIP](https://github.com/souten-yd/ChaosHead/releases/download/dev/chaoshead-browser-game.zip), then open `game/index.html`. You can also open [game/index.html](game/index.html) from a complete repository checkout. It embeds the 500 character images, articulated rig definitions, 10 fortress hulls and WebAssembly combat kernel. Keep `assets/audio/` and `preview/audio/audio-engine.js` in their repository locations for audio. No server is required.

The game opens on the title screen (ASHEN HORIZON): **New game** (keeps the previous progress in this browser and can swap it back from Settings), **Continue** and **Settings** (music/effect volume, story, text speed, auto-advance, load readout, reset; also reachable from the header while playing, stored in this browser); the menu rules are `runtime/Title.h`, shared with CoreS3. Choose a fortress, assemble a ten-unit deck and start an operation. Deploy with the cards or keys `1`–`9` / `0`; AUTO deploys automatically. `Q W E R T` activate fortress equipment, `P` pauses, arrows or dragging move the camera. Destroy the opposing base to earn credits, unlock operations and upgrade equipment. Practice uses final equipment in operation 5 without changing progression. Progress is saved in this browser; it is separate from device NVS.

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

Alternatively, extract the matching [CoreS3 SD pack](https://github.com/souten-yd/ChaosHead/releases/download/dev/chaoshead-cores3-sd.zip) and copy its `ChaosHead/` directory to the card root. With the [souten-yd/M5BootLoader](https://github.com/souten-yd/M5BootLoader) launcher, also copy `apps/` and install ChaosHead from the launcher's SD list (`apps/chaoshead/app.bin` is the `cores3-launcher` build). `tools/device/` updates a USB-connected device without reflashing the launcher: `bridge.py` keeps the serial port open (reopening resets a CoreS3), `sdsync.py` sends only changed files, `flash_ota3.sh` writes only ChaosHead's own app slot; see [docs/HARDWARE_TEST.md](docs/HARDWARE_TEST.md).

The installer creates a canonical `ChaosHead/` directory without deleting unrelated card files. It retains all **500 original eight-frame RGB565 bodies**, adds articulated component data, 336 weapon identities, 200 fortress-part identities, ten hulls, four backgrounds, 100 external stage files and PCM audio. It writes a CRC-checked binary manifest and a readable SHA256 manifest. Insert the card before boot; hot insertion recovery is not implemented.

The original PNGs, manifests and RGB565 files remain in `assets/chaoshead-sprites/` and `assets/expansion/`. Stable IDs are `(faction_id << 8) | unit_id`; [runtime/factions.json](runtime/factions.json) fixes faction numbers. `0xffff` is reserved. [runtime/stages.json](runtime/stages.json) defines stage-specific enemy lineups. Regenerate the matching SD pack after changing asset formats or compiled metadata.

`tools/import_sprite_pack.py pack.zip sd-root` supports both the current 384×48 PNG / 48×48×8 RGB format and legacy 64×64 single-frame packs. It writes canonical faction paths, verifies hashes and updates manifest records. A changed body loses only its obsolete rig reference; source files are retained. Legacy still images do not acquire invented joint motion.

## CoreS3 controls and runtime

CoreS3 also boots into the same title menu; New game copies the previous NVS save to `save2prev` before writing a fresh one. The hangar provides stage selection, ten independent fortress modification levels (five states each), ten-unit deck editing, seven weapon families and per-slot weapon/armor/frame upgrades. The deck editor browses all 200 friendly machines. Technology exchange changes combat statistics and appearance. Wildlife uses organic glands, claws, chitin and muscle evolution; it receives no mechanical equipment. Bosses have a second phase, distinct effects and boss music.

During battle, tap four deployment cards and use their arrows to browse the ten slots. ENERGY raises income; AUTO toggles deployment. The fortress button fires the selected equipment; its small arrow cycles unlocked artillery, shield, salvo, charged-particle cannon and black-hole cannon. Tilt or tap battlefield edges to scroll. RETREAT abandons the battle. Settings open from the title's 設定, the hangar's SETUP button or one click of the power key (hangar/title): one item at a time, with the bottom band ▲前 / 変える / ▼次 (touching the top, middle or bottom of the screen does the same; the middle's left half lowers a value, the right half raises it). Items: music volume, effect volume, brightness, story on/off, text speed, auto-advance, tilt on/off, tilt sensitivity, tilt calibration, load overlay, the diagnostics screen (FPS, memory, tilt and SOUND test buttons), reset to defaults (press twice), return to the launcher (launcher build) and close. They are stored in NVS namespace `chaoscfg` when the screen closes and survive power-off; the item rules and the stored bytes are `runtime/Settings.h`, shared with the browser. Save data is never touched. Victory grants a single reward and unlocks progression.

Characters explicitly track Idle, Move, Attack, Hit, Death, Victory and Defeat (the winning side celebrates, the losing side is shown defeated). Targets are generation-checked handles, so a reused pool slot is never attacked by mistake; a target that dies, moves out of range or falls behind during a swing makes the attacker retarget or whiff. Death finishes before a pool slot is reused. New rigs split original pixels into limbs, wings, tails, wheels or turrets and define 35 poses. The rest pose is pixel-exact against the original RGB565 artwork. Rigs are automatically fitted and checked by `tools/check_joint_rigs.py` over 17,500 poses (detached parts, seam gaps, torn or sinking parts); [preview/poses.html](preview/poses.html) shows all 35 poses of every unit.

The original artwork is the default. A redesigned set (`assets/redesign/`, parts-book units, smaller weapons, cleaned fortresses) can be built with `CHAOSHEAD_ART=redesign sh tools/rebuild_art.sh`; the originals are never modified.

Only the deck, stage enemies/boss, selected backgrounds and required equipment are preloaded. Image cache: **4 MiB / 128 entries**; SFX cache: **2 MiB**. Application battle code uses fixed 64-fighter, 96-particle and 24-projectile pools, preallocated RLE scratch space and no image SD reads. Missing files, bad checksums, invalid manifests and allocation failures select fallback artwork instead of dereferencing missing assets.

BGM streams 16kHz mono PCM from microSD through three fixed buffers. Effects are immutable preloaded PCM. Playback release callbacks protect buffer lifetimes; streams and the speaker task stop before cached sounds are freed. Card IO is serialized between completed display transactions. The pinned M5GFX CoreS3 driver manages shared LCD D/C / SD MISO pin 35. Units, weapons, fortresses and backgrounds are written straight from their RLE data into an internal-RAM framebuffer; the frame is copied to a PSRAM shadow that is sent by DMA while the next frame is drawn, and only changed 32×16 tiles are sent (`present dbufdiff`; `present full` restores whole-frame transfer). The battle HUD is redrawn every other frame. Each speed technique was measured on the device and adopted only when it helped: see [docs/PERF_OPTIONS.md](docs/PERF_OPTIONS.md).

Legacy `stage`, `credits` and `up` NVS keys remain untouched. Migration preserves progression, credits, all legacy upgrade values and inherited combat bonuses. New CRC-protected saves have a backup; unknown/damaged blobs are preserved before recovery writes. Each fortress keeps its own modification level.

## Balance simulation

`python3 tools/simulate_campaign.py --tag after --seeds 1 2 3 4 5 6 7 8` builds `tools/sim/campaign_sim.cpp` (it includes `runtime/*.h` unchanged) and plays the whole campaign per seed with the autopilot from `defaultSave()`: win a stage, claim the reward, buy upgrades with a fixed policy (the slots the autopilot really deploys first, then fortress and technology), retry after a loss; a run stops after 10 straight losses. It also measures win rates for fresh decks with 0..103 purchases (`ladder.csv`). Output (CSV + JSON) goes to `evidence/balance/<tag>/` (about 2 s for 8 seeds); `SIM_CHEAP=1` switches to a naive cheapest-first purchase order. `--arena` runs `tools/sim/unit_arena.cpp` (cost-matched skirmishes of every unit in 6 situations) and `tools/analyze_units.py` summarises it. Unit statistics come from `tools/unit_stats.py`; stage numbers and line-ups from `tools/tune_stages.py` with the measured calibration `tools/stage_tuning.csv` (`campaign_sim tune`). `evidence/balance/before_after.csv` compares against the previous balance; `evidence/balance/PLAY_BRUSHUP.md` and `play_before_after.csv` record the play-feel brush-up (target curve, economy, per-stage before/after; `tools/compare_balance.py`, `tools/patch_stage_tuning.py`).

## Verification and boundaries

- Arduino-ESP32 **3.3.13 compilation: passed locally**; [build log](evidence/cores3-build.log).
- Native runtime under ASan/UBSan: ID/deck/stage/save validation, cache budget/allocator failures, corrupt assets, directional movement, all seven damaging attacks, death lifetime, organic boss phases, pool capacity, win/loss, rewards and all 500 rig files.
- All original 500 PNG/RGB pairs, checksums, references and exact rig rest poses: [asset report](evidence/runtime-assets.json). The largest tested stage image plan is recorded in the report; this is a computed asset size, **not a device memory or FPS measurement**.
- Browser manual deployment, actual audio playback, pause, damaging black-hole attacks, boss appearance, ordinary victory/defeat, independent upgrades, reward/unlock, save reload and corrupt-save recovery: [game report](evidence/browser-game.json).
- Existing Combat Lab and Sound Lab checks remain available. Since firmware 0.4.2 the device audio (CoreS3 SD and the StopWatch HTTP copy) is made from the v2 sound set (`assets/audio/v2`, `tools/audio_v2/device_audio.py`, decisions in `assets/audio/v2/device.json`): 60 faction×role BGM slots share 20 beat-aligned 17–19 s loops, and 44 effects and 5 cues keep the v1 keys and order. `tools/verify_audio.py` decodes every installed WAV and checks format, size budgets, clipping, near-silence and loop seams ([report](evidence/audio-device-verification.json)); `--v1` still checks the 218 original v1 files.
- GitHub Actions compiles both firmware builds (`cores3`, `cores3-launcher`), repeats native, asset and browser verification and builds nothing into the repository: distribution ZIPs are attached to the [`dev` release](https://github.com/souten-yd/ChaosHead/releases/tag/dev) by `tools/publish_release.py`, which runs `tests/test_dist.py` against the freshly built `dist/` before uploading.
- **On the device (CoreS3, 2026-12-06, sound muted):** normal battle (stage 40, ~30 units) averages about 29 fps before the every-other-frame HUD (about 33 fps with it), but the 95th-percentile frame is about 50 ms, so **30 fps is not claimed**; the 60-unit stress bench runs at about 16 fps. Image SD reads in battle: 0. BGM queue gaps: 0. LCD read-back equals the framebuffer (0 differing pixels in 8 modes and 18 checks during a 10-minute soak). Raw data: [evidence/device/](evidence/device/).

**Not yet tested on hardware:** a 30-minute soak, NVS power-loss behaviour, SD removal/corruption at runtime, speaker quality with BGM and effects together, and human playtesting of touch/IMU feel. The firmware diagnostics screen (Settings › 診断の画面) and battle `D` overlay expose FPS, frame/work time, load time, PSRAM free space, cache usage, blocked image-read attempts and audio queue gaps. Browser timings are never device performance evidence. All 100 stages are structurally checked. Campaign balance is measured by the native simulator below (autopilot player, fixed seeds); it has not been playtested by humans on the browser or the device.

See [runtime/README.md](runtime/README.md) for formats and reproduction commands, and [evidence/](evidence/) for review evidence.

## ASHEN HORIZON — work in progress

[Story Lab](story/index.html) has 65 actual base portraits and profiles, plus 65 expansion portraits that double every faction's roster ([story/expansion](story/expansion)). All 100 stages, the opening, the ending and the epilogue have individually authored scripts (editorial review pending), and the chapter transits aboard Asteria have their own shipboard conversations. Since 2026-12-07 the default script is the rewrite (story/rewrite, all 100 stages released; [docs/STORY_REWRITE.md](docs/STORY_REWRITE.md)); the earlier script still builds with `python3 story/build_all.py --script codex`. A `release.json` beside a script (`{"maxChapter": N}`) can hold chapters back. The browser and both CoreS3 builds share the C++ dialogue state machine, the release table (runtime/StoryRelease.h, runtime/Campaign.h) and the travel timeline (runtime/Travel.h), with a separate CRC story save. Full portrait animation and story hardware validation remain incomplete. [Progress and evidence](story/README.md). Adding a chapter: drop `story/chapterNN.json` (+ art) and run `python3 story/build_all.py`; the browser game plays story for every fully authored chapter and runs later stages as plain battles ([pipeline](docs/STORY_PIPELINE.md)). PR #2 stays draft; development CI is not production acceptance.
