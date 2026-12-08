#!/usr/bin/env python3
"""ランチャー（M5BootLoader）入りの CoreS3・StopWatch へ配る正式の版を作る。

ControlDeck の目録（backend/app/companion/apps.py の import_latest）は、GitHub の最新の正式 Release（pre-release でない）から
`manifest.json` と機種ごとの bin を取り込む。形は SplashBox・ChaosWatch と同じ:
  {"id":"chaoshead","version":"x.y.z","size":…,"sha256":…,"file":"chaoshead-stopwatch-launcher.bin",
   "boards":{"stopwatch":{"file","size","sha256"},"cores3":{"file","size","sha256"}},
   "data":{"file":"chaoshead-cores3-sd.zip","size","sha256","root":"ChaosHead/","catalogCrc","files","bytes"}}
「data」は機器の素材（SD と ControlDeck の置き場に入る ChaosHead/ の木）。ControlDeck は bin と対で取り込む:
  zip の sha256 を照合 → root で始まる項目だけを、名前をそのまま置き場へ展開（apps/・firmware/・INSTALL.txt は除く）
  → 項目の数 files と合計 bytes を照合 → ChaosHead/manifest.json の catalogCrc と manifest.bin の頭（16 バイト目から
  uint32 LE）が data.catalogCrc と同じことを照合 → 置き場を入れ替え、その後で bin を目録に出す。
  catalogCrc はファームの kCatalogCrc（runtime/catalog.json）。違えば機器は INVALID MANIFEST になるので Release を作らない。

使い方:
  python3 tools/make_device_release.py 0.3.0                 # .pio の 2 つの像から out/device-release/ を作る（書き込みはしない）
  python3 tools/make_device_release.py 0.3.0 --publish       # 上に加えて GitHub に正式 Release v0.3.0 を作る
前提: ChaosHead/Version.h の CHAOS_VERSION が同じ版で、`pio run -e cores3-launcher -e stopwatch-launcher` 済み。
素材（SD と同じ ChaosHead/ の木）は dist/chaoshead-cores3-sd.zip。StopWatch はこれを ControlDeck の置き場から HTTP で取る。
"""
import argparse, hashlib, json, re, shutil, struct, subprocess, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOARDS = {"stopwatch": ("stopwatch-launcher", "chaoshead-stopwatch-launcher.bin"),
          "cores3": ("cores3-launcher", "chaoshead-cores3-launcher.bin")}
DATA_ZIP = ROOT / "dist/chaoshead-cores3-sd.zip"
DATA_ROOT = "ChaosHead/"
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
    data = data_entry()
    shutil.copyfile(DATA_ZIP, out / DATA_ZIP.name)
    top = boards["stopwatch"]
    icon = json.loads((ROOT / "assets/app-icon/app-icon.json").read_text())  # ホームの絵と色（M5BootLoader docs/app-guide.md 5.1）
    manifest = {"id": "chaoshead", "version": a.version, "size": top["size"], "sha256": top["sha256"], "file": top["file"], "boards": boards,
                "data": data, "color": icon["color"], "icon": icon["icon"]}
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(json.dumps(manifest, ensure_ascii=False, indent=1))
    if a.publish:
        files = [str(out / "manifest.json")] + [str(out / b["file"]) for b in boards.values()] + [str(out / DATA_ZIP.name)]
        cmd = ["gh", "release", "create", f"v{a.version}", *files, "--title", f"ChaosHead {a.version}", "--latest"]
        cmd += ["--notes-file", a.notes] if a.notes else ["--notes", f"ChaosHead {a.version}"]
        subprocess.run(cmd, check=True, cwd=ROOT)


def data_entry():
    """素材の zip を確かめ、manifest の data 欄を作る。ファームの catalogCrc と食い違えば止める。"""
    crc = json.loads((ROOT / "runtime/catalog.json").read_text())["catalogCrc"]
    raw = DATA_ZIP.read_bytes()
    with zipfile.ZipFile(DATA_ZIP) as z:
        items = [i for i in z.infolist() if not i.is_dir() and i.filename.startswith(DATA_ROOT)]
        meta = json.loads(z.read(DATA_ROOT + "manifest.json"))
        head = z.read(DATA_ROOT + "manifest.bin")[:20]
    if head[:4] != b"CHMF":
        sys.exit("素材の manifest.bin の頭が CHMF でない")
    got = {"manifest.json": meta.get("catalogCrc"), "manifest.bin": struct.unpack_from("<I", head, 16)[0]}
    for where, value in got.items():
        if value != crc:
            sys.exit(f"素材の {where} の catalogCrc（{value}）がファーム（{crc}）と違う。build_runtime_pack.py と build_playable_packs.py をやり直す")
    return {"file": DATA_ZIP.name, "size": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "root": DATA_ROOT,
            "catalogCrc": crc, "files": len(items), "bytes": sum(i.file_size for i in items)}


if __name__ == "__main__":
    main()
