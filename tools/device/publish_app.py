#!/usr/bin/env python3
"""ビルドした firmware.bin を、ChaosHead 自身の sdput で SD の /apps/chaoshead/ へ置く（ランチャーの「SD から導入」用。M5BootLoader docs/rules.md 3 章）。
  publish_app.py --port P [--bin .pio/build/cores3-launcher/firmware.bin]
書くのは app.bin と app.json（{"name":"ChaosHead","version":"…","sha256":"…"}）。版は ChaosHead/Version.h の CHAOS_VERSION。
書いたあと機器側で sha256 を計算して読み戻し、手元と照合する。app.json は app.bin の照合が通ってから書く。戦闘中は機器が拒否する。
その後ランチャーへ戻り（LAUNCHER ボタン）、一覧から導入する。
"""
import argparse, hashlib, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chaosdev import Dev, add_port_arg
import sdsync_lib as lib

root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ap = argparse.ArgumentParser()
add_port_arg(ap)
ap.add_argument("--bin", default=os.path.join(root, ".pio/build/cores3-launcher/firmware.bin"))
a = ap.parse_args()
version = re.search(r'CHAOS_VERSION\s+"([^"]+)"', open(os.path.join(root, "ChaosHead/Version.h")).read()).group(1)
data = open(a.bin, "rb").read()
sha = hashlib.sha256(data).hexdigest()
meta = json.dumps({"name": "ChaosHead", "version": version, "sha256": sha}, separators=(",", ":")).encode()
d = Dev(a.port, timeout=10)
try:
    if '"mounted":1' not in d.cmd("sdinfo").replace(" ", ""):
        sys.exit("SD が使えない")
    lib.put(d, "/apps/chaoshead/app.bin", data)
    got = lib.sha(d, "/apps/chaoshead/app.bin")
    if got != sha:
        sys.exit("sha256 不一致: 機器 %s / 手元 %s（app.json は書かない）" % (got, sha))
    lib.put(d, "/apps/chaoshead/app.json", meta)
    print("OK app.bin %d B sha256 %s version %s" % (len(data), sha, version))
finally:
    d.close()
