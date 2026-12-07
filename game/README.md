# Browser prototype

Open `index.html` locally, with `../assets/audio/` and `../preview/audio/audio-engine.js` in place. The browser game contains the character/fortress images, joint definitions and a WebAssembly build of the same C++ simulation used by CoreS3. It does not need a web server.

Deploy with the ten cards or keys 1–9/0. AUTO handles deployment. Q/W/E/R/T use fortress equipment; P pauses; arrows or dragging pan. Energy buys units and income; victory earns credits for equipment, fortress modifications and technology exchange. Ten fortress types retain independent modification levels. Practice starts operation 5 with final equipment and gives no rewards.

Save data is stored locally as the shared CRC-protected save structure. Invalid/unknown data is backed up before reset; device NVS is separate. The game intentionally has no account or network backend.

`core.cpp` exports the portable kernel; `app.js` implements input, presentation and audio. `tools/build_browser_game.py` embeds current data and renderer code into the portable HTML. Source images are retained in the repository. Automatic joint rigs need per-character artistic review; this is a playable prototype, not full balance or hardware acceptance.

## 遊びの手触り（runtime/Play.h・ブラウザと CoreS3 共通）

- 初登場の勢力（kStages から決まる）・連勝（保存しない）・勝った戦いの評価 S/A/B・初回突破・改造できるか・戦闘中の合図（BossSoon / Danger / Finish、閾値は Play.h の定数）を C++ で判定する。ブラウザは `core.play*` の口から読み、CoreS3 は同じヘッダを直接使う。
- 格納庫では戦場パネルを隠し、出撃で出す。スマホ（CSS 幅 < 600px）は戦場の基準を約 400 ワールド px にして機体を大きく見せる。
- OS の「視差効果を減らす」（prefers-reduced-motion）では揺れ・閃光・警報の点滅を弱める。

The browser battle renderer uses the Faction Mechanics Lab's ridge mantis rig
for the existing `wildlife-00` catalog entry (including the stage 2 boss).
The shared combat kernel supplies position, facing and animation state.
The battle renderer draws the mantis's melee pose without the lab's sample
projectile. This entry retains its catalog ID, combat stats and stage placement.
CoreS3 continues to use its current sprite assets for this entry.

Stage 2 also uses the rock gecko (`wildlife-02`), mudhorn (`wildlife-05`),
shingle woodlouse (`wildlife-06`) and salt hare (`wildlife-10`) rigs. Their
attack poses use claw reach, a horn thrust, a shell roll and a leaping kick.

All stage 2 enemy types now use these rigs, including the tidecup leech
(`wildlife-03`), flintback (`wildlife-04`) and reed flying fish
(`wildlife-07`).

The heat kite (`wildlife-15`), sulfur ray (`wildlife-16`) and volcanic
sail polyp (`wildlife-40`) use airborne poses in later battles. The kite
and ray's pressure waves follow the battle engine's selected target.

The crag crab (`wildlife-08`), ground-tremor dragon (`wildlife-25`),
gorge colony (`wildlife-31`) and cloud manta (`wildlife-48`) also use lab
rigs during their campaign encounters, including their appearances as bosses.

Stage 6 uses articulated Swarm formations for all eight enemy entries. The
boss Meridian flies as two independent rings. Contact attacks compress or
advance the formation, while beam types track the kernel's target.

Swarm rig coverage also includes every enemy and boss in stages 13, 20, 27
and 34. The new mappings include a two-block walking caisson, alternating
rows of the Bastion Relay and the Helical Loom's counter-rotating columns.

The browser also covers all enemy entries in Swarm stages 41 and 48.
Stage 48's Asterism Fleet flies as three independent squads. The Tidal Weir
uses four gates when encountered as the boss in stages 83, 90 and 97.

All 30 existing Swarm catalog entries now have distinct articulated browser
rigs. The browser test reads every Swarm stage's enemy list and boss from
the shared stage definitions and checks their battle poses.

Stages 7 and 14 also use articulated Null units for every enemy and boss.
Address Zero moves its isolation layers independently. Switchframe opens
alternate sides, and the remaining units use individual plates, forks or
rotating housings.

Null rig coverage extends through stages 21, 28, 35 and 42, including the
Parity Seesaw, Key Cascade, Root Vault and Quarantine Dome boss assignments.

All 30 existing Null entries now use distinct articulated rigs. Silent
Citadel opens five isolation shells in sequence when it appears as the
boss in stages 84, 91 and 98. The browser pose test covers every Null stage.

Iron has nineteen campaign rigs covering all enemy types and bosses in
stages 3, 10, 17, 24 and 31. These include the Foundry's linked carts,
the Bogie Hammer's turning tool and the Rollingmill Fort's three rollers.

All 30 Iron campaign slots now have distinct articulated rigs. Late stages
include the twin-body Roller Coupler and the Blast Keep, which opens its
layered armor to extend the furnace cannon in stages 80, 87 and 94.

Crystal has twenty campaign rigs, covering all enemies and bosses in
stages 4, 11, 18, 25 and 32. These include the Stratum's shifting layers,
the Moirage's floating reflector array and the Mantle Ledger's jointed legs.

All 30 Crystal campaign slots now have distinct articulated rigs. Late
encounters include Lamella Veil's folding crystal fan and Caustic Crown,
whose seven faceted shells open around its core in stages 81, 88 and 95.

Abyss has nineteen articulated campaign rigs covering all enemies and
bosses in stages 5, 12, 19, 26 and 33. The Vent Cathedral flexes six
compliant arms. The Trench Lancer moves on jointed legs, and the
Thermocline shifts its flotation chambers.

All 30 Abyss campaign slots now have distinct articulated rigs. Hadal
Heart, the boss in stages 82, 89 and 96, contracts six pressure chambers
in sequence around a central valve.

Seventeen Human Army entries use articulated campaign rigs. These cover
the complete enemy rosters of stages 1 and 8 and stage 15's Redoubt Column.
The first stage boss Lockdown braces on three legs, and the stage 8 boss
Perimeter Citadel unfolds its shielding.

The faction mechanics sketches listed above are available for review in the
lab. Campaign play defaults to the established raster art. Append
`?art=prototype` to the browser game URL to review the sketches in battle.
See the [artwork production notes](../design/faction-mechanics/ARTWORK.md).

The browser campaign displays illustrated articulated sprites for Telltale
(`enemy-27`, stage 15) and Basalt Bell Grazer (`wildlife-08`, the stage 9
boss). Both are bundled for offline play. Their existing catalog IDs and
shared combat data drive the animations. CoreS3 loads the illustrated variants from the matching SD pack.
