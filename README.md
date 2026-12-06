# CHAOS HEAD
## 200-unit sprite artwork
The [sprite pack](assets/chaoshead-sprites/README.txt) contains 100 allied and 100 enemy designs, transparent PNG sheets, RGB565 SD files, source atlases, generation prompts, and a reproducible pack builder. [Download ZIP](assets/chaoshead-sprites/chaoshead-200-sprites.zip).

![200-unit motion catalog](assets/chaoshead-sprites/motion-200.gif)

Each unit has eight frames of simple whole-sprite translation and bobbing, not articulated walking. The current firmware uses IDs 0-39 per side; IDs 40-99 require firmware changes. This catalog is not a device capture. Hardware verification remains pending. To install, first generate stage backgrounds as below, then copy the pack's `sd/ChaosHead/units` over the SD unit directory (back up existing assets first).

## Game
SF siege game for M5Stack CoreS3 (320x240 landscape).
Open ChaosHead/ChaosHead.ino in Arduino IDE, install M5Stack board package and M5Unified with M5GFX dependencies, select M5Stack CoreS3 and upload via USB.
Tilt to scroll; tap cards to deploy; arrows change pages. ENERGY improves income; AUTO toggles automatic deployment; HANGAR abandons battle. Victory unlocks stages and awards credits. Four permanent upgrades are stored in Preferences.
100 procedurally scaled stages, 40 configurations (8 archetypes x 5 tiers), pooled combatants and particles, animated procedural unit silhouettes and simple speaker tones. 33 ms frame scheduling target; full-screen RGB565 framebuffer uses 153600 bytes, internal allocation requested. No BGM, bitmap artwork, dirty-region rendering or gyro-rate control yet. Tilt uses accelerometer. Firmware compilation, upload, memory availability and FPS are unverified.

## SD asset pack
Install Python Pillow (`python -m pip install Pillow`), then run `python tools/make_assets.py /path/to/sd`. Insert the card before boot. CoreS3 SD SPI pins: SCK36/MISO35/MOSI37/CS4. Stage start loads the selected background and all currently eligible ally/enemy frames into PSRAM. No SD reads during battle. Missing/truncated assets or allocation failure release the cache and use basic procedural art. Cache is freed on returning to hangar.
Format: little-endian RGB565, magenta 0xf81f transparent for units; 8 contiguous 48x48 frames per unit, 640x132 opaque stage background. Maximum cache 3,118,080 bytes plus 153,600-byte framebuffer. Generator creates 80 unit files and 100 backgrounds, approximately 20 MB total. Artwork is procedural starter art, not the concept illustrations. No SD audio, manifest parsing, or SD save backup yet. Hardware and compile verification pending.
