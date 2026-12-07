# CHAOS HEAD のラボ（機体ラボ・ポーズ一覧・サウンドラボ）

ゲームの見出しの「LAB」から開く 3 つの頁。どれも 1 ファイルで開け、見た目はゲーム本体と同じ（`lab-theme.css`・`tools/lab_bundle.py`）。

| 頁 | 中身 | 作る | 確かめる |
|---|---|---|---|
| `index.html` 機体ラボ | 「戦闘の機体」: 戦闘と同じ順（物語の配置 → 勢力の関節つきの機体 → Arc Index → 共通の芯）で 1 体を描く。勢力・描き方で絞り込み、名前や key で探し、動き（待機・移動・攻撃 3 種・被弾・撃破）を切り替え、速さ・コマ送り・位置。出る作戦（`runtime/catalog.json`）と、物語の配置で Codex の roster の絵に替わる作戦（`story/roster_placement.json`）を添える。その下に、従来の改造・交流技術・移動要塞・全機体の一覧 | `tools/build_combat_preview.py`（`template.html`・`battle-lab.js`・`combat.js`） | `tools/verify_rig_lab.cjs`・`tools/verify_combat_preview.cjs` |
| `poses.html` ポーズ一覧 | 共通の芯の 500 体 × 35 ポーズ | `tools/build_pose_viewer.py` | — |
| `audio.html` サウンドラボ | 既定は新（v2）。勢力と役の BGM・場面の曲・物語の場面の指定（台本の `audio_cues.json`）・効果音（`sfx_pick.json` で選んだ方。他方と旧も聞ける）・必殺技の演出・声の見本。旧（v1）は切り替えで | `tools/build_audio_preview.py`（`audio/template.html`・`audio/app.js`） | `tools/verify_sound_lab.cjs` |

`audio-v2.html`（旧と新の聞き比べ）と `sfx-compare.html`（効果音の選び直し）はサウンドラボの下から開く。

- 機体の描き方は写していない。Codex の機体（`design/faction-mechanics/*.js`）、戦闘の登録（`game/faction-rigs.js`）、`game/app.js` の roster・Arc Index の描く関数を、`tools/lab_bundle.py` が組み立てのときに読み込む。元の形が変わると組み立てが止まる。
- 重くしない決まり: 一覧は止め絵で、見えている札だけ描く（外れたら canvas を手放す）。動くのは選んだ 1 体。画面の外の canvas は描かない。音は押したときだけ。
- 機体の絵は可逆の WebP で埋め込む（画素は同じ・大きさは約半分）。

以下は、機体ラボの下半分（改造・要塞。もとの Combat Lab）の説明。

# CHAOS HEAD Combat Lab

Open **index.html** directly in a browser. It includes every sprite and runs offline without a server or external libraries.

- 500 characters: original 200 + 50 organic creatures + 60 friendly alien machines + 40 technology hybrids + 150 hostile alien machines.
- Seven attack families for every character: beam, machine gun, sword, ram, special, strongest, finisher. Organic versions use electrical breath, spores, claws, charging, acid glands, shock roar and bioplasma. They never receive metallic gun parts or technology implants.
- Four modification levels; crystal, orbital and verdant exchange technology changes mounted parts, attack colors and displayed design multipliers. Original artwork remains available unchanged.
- Idle, movement, attack, hit, defeat and victory; inspect a selected character, compare upgrades or scroll the entire fleet. Body motion uses whole-sprite movement and rotation, not articulated walking.
- Four environments with layered scrolling and terrain effects; ten fortress hulls, previewable for either faction, with five upgrade levels, tracks, wheels, anti-gravity rings, mechanical legs, turrets, launchers, reactors and hangars. Final upgrades unlock full-battery salvos, a charged-particle cannon and a black-hole cannon. Available actions depend on installed equipment.
- Pause, single-step, speed, attachment markers, weapon tour, faction filters and optional full-fleet rendering.

`combat-profiles.json` is the game-independent catalog, including per-character opaque attachment points, attack families, upgrade definitions, technology design multipliers, fortress equipment and environment definitions. The multipliers are design data; this viewer has no damage simulation or progression economy. No firmware behavior is changed.

`combat.js` and `fortress.js` implement reusable Canvas parts. Shapes are cached at startup, and attack effects have fixed primitive budgets without accumulating particles. Normal fleet rendering culls rows outside its viewport. The telemetry reports browser CPU draw submission time, not GPU completion, device FPS or CoreS3 acceptance.

Generated reusable part textures and frame metadata are in `../assets/modular/`. RGB565 exports use tight rectangles and adjusted pivots to avoid transferring transparent padding on an MCU. The geometry source is the renderer; `window.CombatLab.exportParts()` returns the exact cached weapon and fortress atlases and pivot metadata. Source unit PNGs are normalized to face right internally and mirrored at composition time for enemies.

Rebuild from the repository root:

```sh
python3 tools/build_expansion.py
python3 tools/build_fortresses.py
python3 tools/build_combat_preview.py
# After browser verification exports modular atlases:
python3 tools/build_modular_rgb.py
python3 tools/build_portable.py
```

The first two commands require Pillow and all ten generated source atlases. Their prompts, per-faction themes, unit files and checksums are preserved in `../assets/expansion/`.

A 10-by-5 fortress modification catalog is available below the base controls; click any cell to inspect it.

Verify in Chromium with Playwright installed outside or inside the repository:

```sh
NODE_PATH=/path/to/node_modules node tools/verify_combat_preview.cjs
```

The verification opens the standalone file, checks all characters, attacks and upgrade combinations at several attack phases, exercises controls and filters, exports cached parts, measures local rendering, and saves screenshots. CoreS3 firmware integration, balance and physical-device memory/FPS testing remain pending. Existing firmware still selects only 40 IDs per side; expansion namespaces do not automatically unlock them.
