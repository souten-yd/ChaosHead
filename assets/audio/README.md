# CHAOS HEAD original sound pack

12 faction themes × 5 eight-bar loops = **60 BGM tracks**, **44 sound effects**, and **5 twelve-second music-and-effect cinematic cues**. Play them in [Sound Lab](../../preview/audio.html).

The themes follow the visual catalog: human allies, human enemies, organic wildlife, the three friendly alien civilizations, hybrid machines, and the five hostile civilizations. `themes.json` records each theme's original motif, scale, key, meter, instrumentation and intended character. Each theme has frontier, battle, assault, boss and awakening arrangements. These are short repeating game loops, not full-length songs.

All audio was composed and synthesized locally from original additive/FM voices, percussion and noise using a deterministic score. No recordings, downloaded songs, model weights or third-party melodies are used. Source: [compose_audio.py](../../tools/compose_audio.py).

- `bgm/<faction>/`: five loops per theme.
- `sfx/`: weapon, organism, fortress, boss, charge, release, impact and interface sounds.
- `cues/`: boss encounter, boss transformation, ultimate release, charged-particle cannon and black-hole cannon. Weapon cues charge at 0s, fire at 3.2s, hit at 4.3s and leave a musical tail.
- `.ogg`: 48 kHz stereo Vorbis for browser use.
- `.wav`: 16 kHz mono signed 16-bit PCM for a device importer.
- `manifest.json`: exact durations, score parameters, hashes, loop flags and master peak/RMS levels.

The browser player crossfades music, ducks it during dramatic effects, limits simultaneous effect voices to eight and cancels pending sequence timers on stop. CoreS3 SD streaming, amplifier level, actual speaker quality and device polyphony have not been verified. Audio decoding, clipping checks and browser playback are reported separately in `../../preview/audio/verification.json` and `browser-verification.json`.

Rebuild with Python 3 + NumPy and ffmpeg/libvorbis installed:

```sh
python tools/compose_audio.py
python tools/build_audio_preview.py
python tools/verify_audio.py
```

The score is deterministic. Vorbis container serials may vary between encodes; the generated manifest always hashes the actual files. The master sample peak is limited before encoding, and all distributed files are decoded again to check for clipping, near-silence and invalid formats. These checks do not replace listening on the target speaker.
