# Browser prototype

Open `index.html` locally, with `../assets/audio/` and `../preview/audio/audio-engine.js` in place. The browser game contains the character/fortress images, joint definitions and a WebAssembly build of the same C++ simulation used by CoreS3. It does not need a web server.

Deploy with the ten cards or keys 1–9/0. AUTO handles deployment. Q/W/E/R/T use fortress equipment; P pauses; arrows or dragging pan. Energy buys units and income; victory earns credits for equipment, fortress modifications and technology exchange. Ten fortress types retain independent modification levels. Practice starts operation 5 with final equipment and gives no rewards.

Save data is stored locally as the shared CRC-protected save structure. Invalid/unknown data is backed up before reset; device NVS is separate. The game intentionally has no account or network backend.

`core.cpp` exports the portable kernel; `app.js` implements input, presentation and audio. `tools/build_browser_game.py` embeds current data and renderer code into the portable HTML. Source images are retained in the repository. Automatic joint rigs need per-character artistic review; this is a playable prototype, not full balance or hardware acceptance.
