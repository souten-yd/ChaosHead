# CHAOS HEAD
Near-future SF side-scrolling siege game for M5Stack StopWatch C152.

## Build
Open ChaosHead/ChaosHead.ino in Arduino IDE. Install M5Stack board package >=3.3.7, select M5StopWatch, install M5Unified >=0.2.15 and M5GFX >=0.2.21 plus dependencies. Connect USB and compile/upload. See https://docs.m5stack.com/en/arduino/stopwatch/program .

## Controls
Tilt left/right to scroll (accelerometer-based tilt, calibrated at boot). Tap unit cards to deploy, arrows to switch pages, ENERGY to improve battle income, AUTO to toggle automatic deployment, HANGAR to abandon the current battle and return to upgrades. Victory awards credits and unlocks stages. Weapon, armor, frame and base upgrades persist via Preferences.

## Prototype scope
100 procedurally scaled stages, 40 unit configurations (8 archetypes x 5 tiers), 64 pooled combatants, 96 pooled particles, 33ms frame scheduling target, PSRAM RGB565 framebuffer. Full-screen transfer currently used; dirty-region rendering, distinct artwork, audio, handcrafted stage patterns and balance testing remain future work. Actual gyro-rate control is not implemented; tilt uses the IMU accelerometer. Save stores progression and upgrades, not mid-battle state. Firmware compilation, device upload and measured FPS have not yet been verified.
