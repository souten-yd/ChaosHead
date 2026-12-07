"""声の包み（chaoshead-voice-pack.zip）を作る。標準ライブラリだけ（tools/build_playable_packs.py と試験が使う）。
入力は voice_web.py の出力フォルダ。ZIP の中は game/voice/<key>.opus ・ index.json ・ index.js ・ VOICE.txt。
ブラウザ版の ZIP と同じフォルダへ展開すれば game/voice/ が game/index.html の横に出来て、ゲームが鳴らす。
opus は圧縮済みなので STORED。"""
import json
import zipfile
from pathlib import Path


def build_pack(voice_dir, out_zip, limit_bytes=1_900_000_000):
    voice_dir, out_zip = Path(voice_dir), Path(out_zip)
    index = json.loads((voice_dir / "index.json").read_text())
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_STORED) as z:
        for key in sorted(index["voices"]):
            name = index["voices"][key]["file"]
            z.write(voice_dir / name, "game/voice/" + name)
        for name in ("index.json", "index.js"):
            z.write(voice_dir / name, "game/voice/" + name)
        z.writestr("VOICE.txt", "ChaosHead story voice pack (%d lines, Ogg Opus mono, %s).\n"
                   "Extract this archive into the same folder as chaoshead-browser-game.zip, so that game/voice/ sits next to game/index.html.\n"
                   "Open game/index.html: story lines then speak. Settings has the voice volume and on/off. Without this pack the game plays silently as before.\n"
                   "The voices are generated (TTS). ?voice=<folder> reads another folder.\n" % (index["count"], index["stamp"]))
    size = out_zip.stat().st_size
    if size >= limit_bytes:
        out_zip.unlink()
        raise SystemExit(f"{out_zip.name} が上限を超えました: {size:,} bytes")
    return size
