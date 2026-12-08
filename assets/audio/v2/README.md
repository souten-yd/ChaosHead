# CHAOS HEAD 音 v2（作り直し・試聴中）

v1（この上の `assets/audio/`）は上書きしていません。ゲームは既定で v2 が鳴ります（2026-12-07 に利用者が決定）。旧の v1 に戻すには次のどちらかを使います（選んだ方を覚えます）。

- URL に `?audio=v1` を付ける（`?audio=v2` で新へ）
- 見出しの「音: 旧/新」を押す

配布の ZIP には v1 の BGM が入っていないので、ZIP では旧へ戻せません（釦も出ません）。

効果音は key ごとに選んだ方が鳴ります（`sfx_pick.json`。2026-12-07 の選択は `defeat` だけ手元の合成 `sfx/`、残りの 57 は Stable Audio `sfx_sa/`）。

機器（CoreS3・StopWatch）も 0.4.2 から v2 が鳴ります（`device.json`・`tools/audio_v2/device_audio.py`。勢力×役は manifest の maps、効果音は `sfx_pick.json` で選び、16 kHz モノラルの 17〜19 秒のループと v1 と同じ 44 の key に作り直す）。

設計は [docs/AUDIO_REDESIGN.md](../../../docs/AUDIO_REDESIGN.md)、新旧の聞き比べは [preview/audio-v2.html](../../../preview/audio-v2.html) にあります。

- `bgm/`: 場面・勢力・ボスの曲
  - ControlDeck SonicForge の music.generate（ACE-Step 1.5 turbo、手元の GPU）で生成しました。
  - ループの継ぎ目・音量は `tools/audio_v2/master.py` で整えました。
  - 主題の変奏（richter_cold・sunken_city・title_call）は、同じ生成からの DSP で作りました。
  - 《ヘッド》（head_presence）は手元の合成です。
- `sfx/`: 効果音
  - v1 と同じ 44 の key に、物語専用の 14 を加えました。
  - `tools/audio_v2/sfx_synth.py` の手元の合成です。録音・外部の音源・学習済みモデルは使っていません。
- `cues/`: 必殺技・大型機の 12 秒の演出（v1 と同じ時刻）
- `voice/`: 人物の声の見本
  - SonicForge の Qwen3-TTS（VoiceDesign・seed 固定）で作りました。
  - 配役表は `tools/audio_v2/voices.json` です。
- `manifest.json`: 長さ・LUFS・真のピーク・ループの継ぎ目の測定値・生成の注文文（prompt）・job id
  - author は `claude-v2` です。
  - ACE-Step の seed は SonicForge が返さないので null です。同じ注文文でも同じ曲にはなりません。

作り直す手順:
1. `tools/audio_v2/generate.py`
2. `sfx_synth.py`
3. `voice_gen.py`
4. `master.py`
5. `tools/build_browser_game.py`
6. `tools/audio_v2/build_listen.py`
7. `tools/audio_v2/device_audio.py plan`（機器の音の切り出し・長さ・音量を決め直す）→ `tools/build_runtime_pack.py`
