#!/usr/bin/env python3
"""ランチャー（M5BootLoader）入りの CoreS3・StopWatch へ配る正式の版を作る。

ControlDeck の目録（backend/app/companion/apps.py の import_latest）は、GitHub の最新の正式 Release（pre-release でない）から
`manifest.json` と機種ごとの bin を取り込む。形は SplashBox・ChaosWatch と同じ:
  {"id":"chaoshead","version":"x.y.z","size":…,"sha256":…,"file":"chaoshead-stopwatch-launcher.bin",
   "boards":{"stopwatch":{"file","size","sha256"},"cores3":{"file","size","sha256"}}}

使い方:
  python3 tools/make_device_release.py 0.3.0                 # .pio の 2 つの像から out/device-release/ を作る（書き込みはしない）
  python3 tools/make_device_release.py 0.3.0 --publish       # 上に加えて GitHub に正式 Release v0.3.0 を作る
前提: ChaosHead/Version.h の CHAOS_VERSION が同じ版で、`pio run -e cores3-launcher -e stopwatch-launcher` 済み。
素材（SD と同じ ChaosHead/ の木）は dist/chaoshead-cores3-sd.zip。StopWatch はこれを ControlDeck の置き場から HTTP で取る。
"""
import argparse, hashlib, json, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOARDS = {"stopwatch": ("stopwatch-launcher", "chaoshead-stopwatch-launcher.bin"),
          "cores3": ("cores3-launcher", "chaoshead-cores3-launcher.bin")}
SLOT_MAX = 4 * 1024 * 1024  # ランチャーのアプリの面に置ける上限（M5BootLoader の区画の目安）


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("version")
    ap.add_argument("--out", default=str(ROOT / "out/device-release"))
    ap.add_argument("--publish", action="store_true")
    ap.add_argument("--notes", help="Release ノートのファイル（日本語）")
    a = ap.parse_args()
    if not re.fullmatch(r"\d+\.\d+\.\d+", a.version):
        sys.exit("版は x.y.z")
    declared = re.search(r'CHAOS_VERSION\s+"([^"]+)"', (ROOT / "ChaosHead/Version.h").read_text()).group(1)
    if declared != a.version:
        sys.exit(f"ChaosHead/Version.h の CHAOS_VERSION（{declared}）が {a.version} と違う")
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    boards = {}
    for board, (env, name) in BOARDS.items():
        src = ROOT / ".pio/build" / env / "firmware.bin"
        data = src.read_bytes()
        if b"CDLAUNCHER-SHIM:1" not in data:
            sys.exit(f"{env}: ランチャーの shim が入っていない")
        if len(data) > SLOT_MAX:
            sys.exit(f"{env}: {len(data)} バイトはアプリの面に入らない")
        if a.version.encode() not in data:
            sys.exit(f"{env}: 像に版 {a.version} が見つからない（ビルドし直す）")
        shutil.copyfile(src, out / name)
        boards[board] = {"file": name, "size": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    top = boards["stopwatch"]
    icon = json.loads((ROOT / "assets/app-icon/app-icon.json").read_text())  # ホームの絵と色（M5BootLoader docs/app-guide.md 5.1）
    manifest = {"id": "chaoshead", "version": a.version, "size": top["size"], "sha256": top["sha256"], "file": top["file"], "boards": boards,
                "color": icon["color"], "icon": icon["icon"]}
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(json.dumps(manifest, ensure_ascii=False, indent=1))
    if a.publish:
        files = [str(out / "manifest.json")] + [str(out / b["file"]) for b in boards.values()]
        cmd = ["gh", "release", "create", f"v{a.version}", *files, "--title", f"ChaosHead {a.version}", "--latest"]
        cmd += ["--notes-file", a.notes] if a.notes else ["--notes", f"ChaosHead {a.version}"]
        subprocess.run(cmd, check=True, cwd=ROOT)


if __name__ == "__main__":
    main()
