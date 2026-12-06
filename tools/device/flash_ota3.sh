#!/usr/bin/env bash
# 開発機（USB の CoreS3・ランチャー入り）の ChaosHead の面（ota_3 0x820000・0xE0000）だけを書き換えて起動する。
# 区画表・nvs・ランチャー・他のアプリの面には書かない。中継（chaoshead-bridge）を止めて書き、起動後に中継を戻す。
# 使い方: tools/device/flash_ota3.sh [.pio/build/cores3-launcher/firmware.bin]
set -euo pipefail
BIN=${1:-.pio/build/cores3-launcher/firmware.bin}
MAC=44:1B:F6:E3:A1:A0           # この機器だけ（StopWatch は別の MAC）
SLOT=0x820000; LIMIT=$((0xE0000 - 0x1000))   # 面の後ろ 4KB は名乗りの種
PY=~/.platformio/penv/bin/python; ESPTOOL=~/.platformio/penv/bin/esptool
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
WORK=${CHAOS_FLASH_WORK:-/tmp/claude-1000/chaoshead-flash}; mkdir -p "$WORK"
size=$(stat -c%s "$BIN"); [ "$size" -le "$LIMIT" ] || { echo "ERR: $size バイトは面（$LIMIT）に入らない"; exit 2; }
grep -aq "CDLAUNCHER-SHIM:1" "$BIN" || { echo "ERR: shim の目印が無い（cores3-launcher でビルドしたか）"; exit 2; }
PORT=""
for d in /dev/ttyACM*; do udevadm info -q property -n "$d" | grep -q "ID_SERIAL=.*_${MAC}$" && PORT=$d; done
[ -n "$PORT" ] || { echo "ERR: CoreS3（$MAC）が見つからない"; exit 2; }
# 1 回だけ ota_3 で起動させる otadata（seq=4、面は 4 つ）。shim が起動の最初に消す
"$PY" - "$WORK/otadata.bin" <<'EOF'
import struct,binascii,sys
seq=4;e=struct.pack('<I',seq)+b'\xff'*20+struct.pack('<I',0xffffffff)+struct.pack('<I',binascii.crc32(struct.pack('<I',seq),0xFFFFFFFF))
open(sys.argv[1],'wb').write(e+b'\xff'*(4096-len(e)))
EOF
cp "$BIN" "$WORK/app.bin"
systemctl --user stop chaoshead-bridge 2>/dev/null || true; sleep 1
if fuser "$PORT" >/dev/null 2>&1; then echo "ERR: $PORT を別のプロセスが使っている"; fuser -v "$PORT"; exit 3; fi
"$ESPTOOL" --port "$PORT" -b 921600 --after hard-reset write-flash $SLOT "$WORK/app.bin" 0xe000 "$WORK/otadata.bin" 2>&1 | grep -E "Hash|rror"
systemctl --user reset-failed chaoshead-bridge 2>/dev/null || true; sleep 0.3
systemd-run --user --unit=chaoshead-bridge "$PY" "$ROOT/tools/device/bridge.py" --port "$PORT" --log "$WORK/device.log" >/dev/null
sleep 5
"$PY" "$ROOT/tools/device/console.py" --port socket://127.0.0.1:7781 -c ping
