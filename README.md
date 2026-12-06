# CHAOS HEAD
## Combat Lab: 500 characters and 10 mobile fortresses
[Download the standalone HTML](preview/index.html) and open it locally, or use the [portable pack](dist/chaoshead-combat-lab.zip). The HTML embeds all artwork and works offline. [Viewer instructions and limitations](preview/README.md).

- Original 200 characters plus 50 organic creatures, three friendly civilizations with 20 machines each, 40 technology hybrids, and five hostile civilizations with 30 machines each.
- Seven attack families, four character modification stages, three exchange technologies, and previews of idle, movement, attack, hit, defeat and victory. Creatures use organic organs and evolutionary growth instead of metal weapons.
- Ten mobile fortress hulls, five upgrade stages each, four environments, artillery, missiles, main cannon, shields and deployment. Final upgrades add full-battery salvos, charged-particle fire and a black-hole cannon.
- Cached modular parts, per-character opaque attachment points, fixed-budget effects and a full-fleet drawing option. [Combat profiles](preview/combat-profiles.json) and [reusable part atlases](assets/modular/) are included.

![Black-hole cannon preview](preview/evidence/fortress-blackhole.png)

This is a browser asset and motion preview. Body motion uses translation and rotation; articulated walking, game balance and firmware integration are not included. The firmware below still selects IDs 0-39 per side. Browser verification and screenshots are in [preview/evidence](preview/evidence/); CoreS3 memory/FPS and hardware behavior remain unverified.

## Original music and sound pack
[Sound Lab](preview/audio.html) previews 12 faction themes with five eight-bar loops each (60 BGM), 44 effects and five twelve-second cinematic music cues. It includes charge, release and impact sequences for ultimate weapons, charged-particle fire and black-hole cannons, plus boss encounter and transformation cues.

[Download sound pack](dist/chaoshead-sound-pack.zip). Extract it and open `preview/audio.html`; audio files are relative local assets. The source score, original synthesis code, stereo OGG, mono PCM WAV, hashes, measurements and playback checks are included. See [audio documentation](assets/audio/README.md). The sounds have not been tested through a CoreS3 amplifier or speaker.

## 200-unit sprite artwork
The [sprite pack](assets/chaoshead-sprites/README.txt) contains 100 allied and 100 enemy designs, transparent PNG sheets, RGB565 SD files, source atlases, generation prompts, and a reproducible pack builder. [Download ZIP](assets/chaoshead-sprites/chaoshead-200-sprites.zip).

![200-unit motion catalog](assets/chaoshead-sprites/motion-200.gif)

Each unit has eight frames of simple whole-sprite translation and bobbing, not articulated walking. The current firmware uses IDs 0-39 per side; IDs 40-99 require firmware changes. This catalog is not a device capture. Hardware verification remains pending. To install, first generate stage backgrounds as below, then copy the pack's `sd/ChaosHead/units` over the SD unit directory (back up existing assets first).

## Game
SF siege game for M5Stack CoreS3 (320x240 landscape).
Open ChaosHead/ChaosHead.ino in Arduino IDE, install M5Stack board package and M5Unified with M5GFX dependencies, select M5Stack CoreS3 and upload via USB.
Tilt to scroll; tap cards to deploy; arrows change pages. ENERGY improves income; AUTO toggles automatic deployment; HANGAR abandons battle. Victory unlocks stages and awards credits. Four permanent upgrades are stored in Preferences.
100 procedurally scaled stages, 40 configurations (8 archetypes x 5 tiers), pooled combatants and particles, animated procedural unit silhouettes and simple speaker tones. 33 ms frame scheduling target; full-screen RGB565 framebuffer uses 153600 bytes, internal allocation requested. No BGM, dirty-region rendering or gyro-rate control yet. Bitmap SD asset support is implemented but unverified on hardware. Tilt uses accelerometer. Firmware compilation, upload, memory availability and FPS are unverified.

## SD asset pack
Install Python Pillow (`python -m pip install Pillow`), then run `python tools/make_assets.py /path/to/sd`. Insert the card before boot. CoreS3 SD SPI pins: SCK36/MISO35/MOSI37/CS4. Stage start loads the selected background and all currently eligible ally/enemy frames into PSRAM. No SD reads during battle. Missing/truncated assets or allocation failure release the cache and use basic procedural art. Cache is freed on returning to hangar.
Format: little-endian RGB565, magenta 0xf81f transparent for units; 8 contiguous 48x48 frames per unit, 640x132 opaque stage background. Maximum cache 3,118,080 bytes plus 153,600-byte framebuffer. Generator creates 80 unit files and 100 backgrounds, approximately 20 MB total. Artwork is procedural starter art, not the concept illustrations. No SD audio, manifest parsing, or SD save backup yet. Hardware and compile verification pending.
