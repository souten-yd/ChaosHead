# Browser prototype

Open `index.html` locally, with `../assets/audio/` and `../preview/audio/audio-engine.js` in place. The browser game contains the character/fortress images, joint definitions and a WebAssembly build of the same C++ simulation used by CoreS3. It does not need a web server.

Deploy with the ten cards or keys 1–9/0. AUTO handles deployment. Q/W/E/R/T use fortress equipment; P pauses; arrows or dragging pan. Energy buys units and income; victory earns credits for equipment, fortress modifications and technology exchange. Ten fortress types retain independent modification levels. Practice starts operation 5 with final equipment and gives no rewards.

Save data is stored locally as the shared CRC-protected save structure. Invalid/unknown data is backed up before reset; device NVS is separate. The game intentionally has no account or network backend.

Settings (`settings.js`, dialog `#settings`): music and effect volume, story, text speed, auto-advance, load readout (FPS), title intro length, swapping the kept progress back, reset by pressing twice. Open it from the title or the header's 設定. The item rules and the stored bytes are `runtime/Settings.h` (same as CoreS3); they are stored in localStorage `chaoshead.settings` when the dialog closes. Brightness, tilt and the launcher exist only on CoreS3.

`core.cpp` exports the portable kernel; `app.js` implements input, presentation and audio. `tools/build_browser_game.py` embeds current data and renderer code into the portable HTML. Source images are retained in the repository. Automatic joint rigs need per-character artistic review; this is a playable prototype, not full balance or hardware acceptance.

## 遊びの手触り（runtime/Play.h・ブラウザと CoreS3 共通）

- 初登場の勢力（kStages から決まる）・連勝（保存しない）・勝った戦いの評価 S/A/B・初回突破・改造できるか・戦闘中の合図（BossSoon / Danger / Finish、閾値は Play.h の定数）を C++ で判定する。ブラウザは `core.play*` の口から読み、CoreS3 は同じヘッダを直接使う。
- 格納庫では戦場パネルを隠し、出撃で出す。スマホ（CSS 幅 < 600px）は戦場の基準を約 400 ワールド px にして機体を大きく見せる。
- OS の「視差効果を減らす」（prefers-reduced-motion）では揺れ・閃光・警報の点滅を弱める。

The browser campaign displays illustrated articulated sprites for Telltale
(`enemy-27`, stage 15) and Basalt Bell Grazer (`wildlife-08`, stage 9). Both are bundled for offline play. Their existing catalog IDs and
shared combat data drive the animations. CoreS3 loads the illustrated variants from the matching SD pack before battle.
The illustrated cache has its own 3 MiB limit. It checks the stage boss,
enemy roster and allied deck in that order, and uses the existing sprite
renderer for uncached variants.

Bellows Annelid uses the existing `hybrid-38` deck entry with its stock
ram loadout. The two contact shoes retain their shape while the body
stretches. Modified equipment uses the catalog renderer. The original
production artwork and the raster rig process are documented in
[Artwork production](../design/redesign/roster/ARTWORK.md).

Stage 9 lists the Grazer in its regular roster and has boss spawning disabled.
The separate finisher animation is available in the roster rig preview.

Periapsis Sled uses `ally-orbit-00`. The illustrated rig supports the
stock beam and the special and finisher weapon selections, with separate
gimbal and drive poses. Upgraded equipment uses the catalog renderer.

Shearstitch uses `enemy-swarm-02` in the existing enemy roster. Its three
independently illustrated drones advance, split vertically or converge in
the preview. The standard encounter uses its catalog sword attack.

Talus Rigger uses the existing `enemy-iron-03` slot in stage 3. Its three
linked joints have distinct ram, pullback and press-down poses. The default
encounter uses the existing ram attack, while the other poses are available
in the roster rig preview.

Veil Cathedral uses `enemy-crystal-08` in the existing Crystal roster.
Its four legs move independently, with separate shutter and tower poses
for the ram, crystal-wall deployment and resonance finisher. The standard
encounter uses the catalog ram attack.

Tide Mantle uses `enemy-abyss-05`. Its membrane undulates independently of
the pressure hoops. The browser campaign beam has a pressure-wave
visual, and the preview shows separate reverse-thrust and finisher poses.

Deadletter uses `enemy-null-04` in the existing Null roster. It opens both
signal shutters on the catalog Special attack. The preview also shows
the inverse shutter motion of its Finisher pose.

Root Lantern uses `ally-verdant-00`. The illustrated rig has three
independent root legs and two leaf shutters. Its stock beam, Special and
Finisher selections use distinct poses.

Breakwater Liftrunner uses `ally-50`. Both lift fans tilt independently
while its front ramp has distinct beam, braking and finisher poses.

Gyromantis uses the existing `enemy-swarm-07` sword unit. Five layers
retain the original illustration at rest. The running legs counter-swing
and the sickle folds before the sweep. The RGB565 atlas also includes the
wing flare and finisher poses for the corresponding attack states.

Ribbon Ray appears in stage 2 as `wildlife-07`. The upper and lower fins
fold in opposite directions on the ramming approach. The finisher pose
uses an alternating fin roll and a tail sweep. The original sprite is
preserved pixel for pixel at rest.

Anvil Warden uses the Iron boss slot `enemy-iron-29`. Its tracked chassis,
shield and two hydraulic rams form four layers. The standard special
attack lifts the shield and drives the nearer ram down. The boss finisher
adds a second, staggered ram strike while keeping the shared damage rules.

Scarlet Arbiter uses the Swarm slot `enemy-swarm-29` and enters as a boss
in stage 90 when the enemy fortress reaches 55% HP. The two leg layers
counter-swing during movement. The special attack raises the red sensory
crest, and the finisher folds it back before a lunge.

Manta Scout uses allied Orbit slot `ally-orbit-01`. Its swept wings and
two thrust rings bank independently. The stock machinegun adds a short
recoil cycle, while the special and finisher use separate braking and
diving poses. Other loadouts retain the existing equipment renderer.

Stoneshovel uses `wildlife-09` in stages 9 and 16. The foot groups
alternate during movement and brace on attack. The shell and shovel
jaw drop together during the alternate digging attack.

Reedstrider uses `wildlife-06` in stage 2. Its hock joints follow the
thighs during running and takeoff, with the tail counterbalancing both
legs. The normal charge uses a leap, and the alternate finisher adds an
extended kick.

Spine Courier uses allied hybrid slot `hybrid-39`. Its painted cargo
rack, tail and two leg groups articulate independently. The stock
special attack braces the legs and lowers the cargo rack. The
alternate finisher compresses and springs forward.

Parallax uses the Null relay slot `enemy-null-05`. Its aerial angles
into a beam shot while the two vector vanes stabilize the hollow frame.
The special clip spreads the vanes and the finisher shifts the frame
forward as the vanes fold.

Crescent Keeper uses `enemy-crystal-29` for the stage 95 boss. Its two
leg groups brace as the articulated shield tilts forward. The boss
finisher swings the shield sideways, with the neck counterbalancing.
The existing chapter-specific boss placements in stages 25 and 60
remain available.

Skate Guard uses `enemy-abyss-18` in the stage 40 boss slot. The two
mantle flaps undulate with a phase offset. The ram lowers the sled
runner, while the boss finisher pulls back and surges forward.

Wheel Bailiff articulates the stage 15 boss `enemy-28` using the
same painting as its story placement. The support leg braces the
single-wheel chassis and the claw follows the shoulder as the arm
reaches in the finisher. The story painting remains the browser
fallback while the articulated layers load.

Pressure Bell articulates the stage 65 boss placement on `wildlife-40`.
The oral arms trail at different phases during movement. Its finisher
compresses the bell, swells the pressure bladders and releases the arms
in a quick snap. The stage retains its existing boss damage rules.

Wing Choir articulates the stage 55 boss placement on `enemy-swarm-23`.
The wing fans flap with a phase offset. The boss finisher folds them
into a dive, then counterbalances with the abdomen and its hinged tip
as the wings open for recovery.

Tripillar articulates the stage 60 boss placement on `enemy-crystal-25`.
It angles its three crystal columns in sequence during the finisher,
with the rear legs bracing the final recoil. The regular beam uses a
separate aiming pose.

Fork Sentinel uses allied Prism slot `ally-prism-05`. The floating
core rises separately from its plinth, while the forks rotate around
their own pivots. Beam aiming, the special focus and the finisher
discharge use separate poses.

Clamp Thicket uses allied Verdant slot `ally-verdant-04`. Its roots
alternate during movement and brace as the canopy opens. The finisher
first opens the two leaves and then snaps them shut during the lunge.

Hinge Bulwark articulates the stage 17 story skin on `enemy-iron-10`.
The linkage follows the blast shield as it tilts for a shot or braces
against impact. The finisher swings the shield forward while the tracks
and chassis counter the recoil.

Shard Ledger articulates the stage 35 boss placement on `enemy-null-15`.
Three plates drift independently around the core. They open for the
beam, gather during the special and separate before closing again in
the finisher. The combat simulation still uses the original boss slot.

Wheelcoil articulates the stage 86 story skin on `wildlife-47`. Its
shell rolls through a continuous cycle, then the head and tail hinge
away from the shell seam during the attack. The finisher pulls back
and releases into a forward surge.

Dune Plow articulates the stage 86 story skin on `wildlife-48`. Its
claws alternate while moving, then brace as the snout digs low. The
finisher loads its forelimbs before the snout lifts in a forward shove.

Dune Keel articulates the third stage 86 story skin on `wildlife-46`.
The broad hind paddle pushes off as the front paddle folds. The
finisher compresses the body before an upward surge with the keel
tilted back.

Kiln Colossus uses the stage 80 boss variant of `enemy-iron-29`.
It walks on alternating crawler legs and raises its mill wheel before
driving it down. The same catalog key still uses Anvil Warden in stages
87 and 94 and for regular enemies. CoreS3 preloads the stage variant
within the existing illustrated cache budget.

Meridian Ring is the stage 50 boss variant of `enemy-46`. The inner
rotor spins inside a separately tilting ring, and the crawler base
braces as the ring snaps forward on the finisher. Regular units with
the same key continue to use their standard art.

Ring Cordon is the regular enemy variant of `enemy-59` at stage 50.
Its orbital frame banks separately from the two thruster banks. The
thrusters tilt to brake, then counter-rotate during the finisher pose.
Both runtime renderers can now select a stage-specific regular enemy
variant independently of the boss variant.

The enemy Manta Scout in stage 50 uses `enemy-66` and the same painted
rig as the allied scout. The enemy bakes face left and use the stock
special-attack braking pose. The allied slot retains its machinegun.
All three story placements in the stage now have illustrated rigs.

Plumb Triad (`enemy-crystal-14` in stage 46) shifts its load between
fine legs and lowers the probe during its stock special. Root Grip
(`ally-verdant-02`) uses two root grapples that alternate during
climbing and swing independently in sword, special and finisher poses.

Switchspan (`ally-54`) pivots the bridge deck and moves its hydraulic
strut through a separate brace and a forward slam. Hoist Kite
(`ally-orbit-04`) counter-tilts its paired nacelles as the cradle
swings, then lowers the cradle during its stock special.

Stage 23 now uses the articulated Cliff Pad (`wildlife-26`) and Canopy
Hinge (`wildlife-27`) variants. Cliff Pad springs from its adhesive pads
and lashes with its tail. Canopy Hinge braces on root legs and brings
its two claw arms together on the finisher pose.

Stage 44 uses articulated Reed Pouch (`wildlife-28`) and Marsh Stilt
(`wildlife-32`) variants. Reed Pouch jumps, then inflates and contracts
its throat in the finisher pose. Marsh Stilt alternates the long leg
groups, lowers its shell to brace and thrusts its feelers forward.

Stage 51 uses articulated Arches Porter (`wildlife-29`), Silt Piston
(`wildlife-32`) and Burrow Tender (`wildlife-23`). They respectively
rear and stomp, compress the rear piston and leap, and flex the tail
while lowering the drill. These variants are selected only in stage 51.

Stage 58 uses articulated Seam Serpent (`wildlife-24`), Span Stalker
(`wildlife-38`) and the existing Spine Courier design (`wildlife-33`).
Seam Serpent leads with an offset wave along its body, while Span
Stalker braces its legs before striking with its neck.

Stage 61 uses three articulated Abyss variants. Coil Wisp
(`enemy-abyss-17`) sweeps its tendrils, Amber Nettle (`enemy-abyss-19`)
contracts the bell as its filaments trail, and Tail Shunt
(`enemy-abyss-27`) twists its trunk to swing the fan tail.

Reed Runner telescopes its mast and swivels its rangefinder in stages
8 and 64, using the original machinegun and beam attack settings
respectively. The existing Reedstrider, Stoneshovel, Gyromantis,
Parallax and Ribbon Ray rigs also animate their story placements in
stages 9, 16, 20, 42 and 72.

Lift Mason (`enemy-swarm-07` in stage 13) rocks its cargo lift as it
walks and braces before its claw strike. Echo Weaver (`wildlife-22`
in stage 37) moves each tail with a different phase while its ears
and fins open and close during the attack.

Existing rigs now animate the story appearances for Skate Guard (5),
Crescent Keeper (25), Clamp Thicket (30), Fork Sentinel (31), Tide
Mantle (40), Talus Rigger and Anvil Warden (45), and Deadletter (70).
The stage variants retain the attack types already assigned to their
catalog slots.

Stage 20 uses separate illustrated assets for its shared
`enemy-swarm-08` catalog key. Scarlet Arbiter is selected for the
boss and Gyromantis for the regular enemy. CoreS3 preloads both atlases
using role-specific cache entries.

Snow Relay (`ally-55`) uses hinged skis for braking and a short vault,
with a separate rangefinder tilt when firing. Needle Escort
(`ally-orbit-06`) banks the two fins independently, recoils in bursts
and reverses fin angles before the finisher dash.

CoreS3 also displays the eleven configured story fortress paintings.
Run `python3 tools/build_story_fortresses.py` to regenerate their RGB565
assets and firmware table. The SD installer verifies the payloads.
Only the stage's enemy fortress is loaded before battle, with the
standard fortress renderer as fallback.

Each CoreS3 story fortress atlas also includes a hit flash and a
darkened wreck frame. HP decreases start recoil, and a destroyed
fortress sinks toward the ground. The three frames are all loaded
before battle and use the same transparency mask.

Sextant is an original Null design on `enemy-null-10`. Its painted
ceramic vane tilts for beam aiming while the skate feet move in
opposition. It braces the legs for the special pose and swings the
vane forward on the finisher.

Sextant's beam starts at the painted emitter in both renderers. The
browser mirrors its source coordinate with the sprite. The build
exports the same anchor in CoreS3 atlas coordinates for the firmware
beam effect; targeting and damage continue to use the shared kernel.

Spindle Choir is an original Swarm design on `enemy-swarm-12`.
The two tendrils each have a root joint and a tip that follows its
parent. They lag behind the hull while drifting, fan out for the
special and snap forward on the finisher pose.

Cleave Array is an original Crystal design on `enemy-crystal-12`.
The two blades bank independently for flight, spread for the special
and counter-swing in the finisher pose.

Crank Ram is an original Iron design on `enemy-iron-13` in stages
17, 24, 31 and 38. Its bracing legs counter-step while the shoulder,
elbow and shield move as a joint chain. The finisher winds back before
driving the shield forward.

Torsion Mule (`ally-56`) plants its legs and works a forward
manipulator. Silt Bellows (`wildlife-14`) uses a continuous texture
with width changes propagated across its soft body, so no joint
seams open as it stretches for a lunge.

Argosy Skiff (`ally-orbit-05`) banks and reverses its two independently
hinged nacelles. Fresnel Latch (`ally-prism-10`) opens three crystal
petals around an amber emitter. Both record their beam origins
in the source art and the CoreS3 atlas coordinates.

Kiln Gate is the Iron midboss painting for stage 10. Its furnace
chassis, hammer and three near-side legs use separate painted
layers. The shared attack IDs select a forward charge, a braced
wind-up or a hammer strike. The shipped RGB565 atlas is scoped to
the boss slot on this stage.

ボス演習は、作戦10・75・85・90・95・100を選んで「演習」を押すと
その作戦のボスが固有の3手で攻撃する。新規の敵機が対応する作戦でも
「演習」を押すと選択した作戦で戦える。その他の作戦では作戦5で演習する。
CoreS3とStopWatchでも同じ攻撃表と演習編成を使う。

新規の味方機は所属派閥の一覧からデッキに編成できる。独立IDは
派閥番号と機体番号128以降の組み合わせで、既存デッキと同じ形式で保存する。
