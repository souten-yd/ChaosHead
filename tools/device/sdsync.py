#!/usr/bin/env python3
"""tools/build_runtime_pack.py（または make_assets.py）が作った SD の素材（ChaosHead/ ディレクトリ）を、USB シリアル越しに CoreS3 の SD へ差分だけ送る。
  sdsync.py --port P --src .runtime/sd            SD のルート（中に ChaosHead/）、または ChaosHead/ そのものを指す
  sdsync.py --port P --src .runtime/sd --dry-run  送る物の一覧だけ
  sdsync.py --port P --src ... --verify           サイズが同じ物も機器側で sha256 を計算して照合する（遅い）
  sdsync.py --port P --src ... --delete-extra     src に無い /ChaosHead/ 以下の物を機器から消す
差分の決め方: 機器の一覧（sdls -r）のサイズ、および機器の /ChaosHead/.sha256sum（前回の同期で書く sha256 の台帳）と、手元の sha256 を比べる。
台帳に無い物は機器側で sha256 を測る。manifest.bin / manifest.json は最後に送る（途中で切れても古い台帳と整合した状態が残るように）。
送り終えたら sdinit（機器が素材を読み直す）。戦闘中・bench/soak 中は機器が拒否する。送る途中で切れても元のファイルは壊れない（.tmp へ書いて CRC を確かめてから置き換え）。
"""
import argparse, hashlib, os, sys, time, zlib
from chaosdev import Dev, add_port_arg

SIDECAR = "/ChaosHead/.sha256sum"
LAST = ("manifest.bin", "manifest.json")


def local_tree(src):
    base = src
    if os.path.isdir(os.path.join(src, "ChaosHead")):
        base = os.path.join(src, "ChaosHead")
    files = {}
    for root, _, names in os.walk(base):
        for n in names:
            p = os.path.join(root, n)
            rel = os.path.relpath(p, base).replace(os.sep, "/")
            files["/ChaosHead/" + rel] = p
    return files


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def device_list(d):
    out = {}
    for ln in d.cmd("sdls /ChaosHead -r", timeout=60, until=b"END"):
        if ln.startswith("ERR"):
            raise SystemExit("sdls: " + ln)
        if ln.startswith("F "):
            _, path, size = ln.split(" ", 2)
            out[path] = int(size)
    return out


def device_get(d, path):
    d.ser.reset_input_buffer()
    d.send("sdget " + path)
    while True:
        ln = d.readline(timeout=5)
        if ln.startswith(b"ERR"):
            return None
        if ln.startswith(b"DATA "):
            n = int(ln.split()[1])
            data = d.read_exact(n, timeout=30)
            d.readline(timeout=5)  # 改行だけ
            d.readline(timeout=5)  # OK crc
            return data
        if not ln:
            raise TimeoutError("sdget")


def device_sha(d, path):
    r = d.cmd("sdsha " + path, timeout=120)
    return r.split()[2] if r.startswith("OK") else None


def device_put(d, path, data):
    crc = zlib.crc32(data) & 0xFFFFFFFF
    d.ser.reset_input_buffer()
    d.send("sdput %s %d %08x" % (path, len(data), crc))
    while True:
        ln = d.readline(timeout=10)
        if ln.startswith(b"READY "):
            block = int(ln.split()[1])
            break
        if ln.startswith(b"ERR"):
            raise IOError(ln.decode())
        if not ln:
            raise TimeoutError("sdput ready")
    for o in range(0, len(data), block):
        d.ser.write(data[o:o + block])
        ack = d.ser.read(1)
        if ack != b".":
            rest = (ack + d.readline(timeout=2)).decode(errors="replace")
            raise IOError("sdput: " + rest)
    r = d.readline(timeout=30).decode()
    if not r.startswith("OK"):
        raise IOError("sdput: " + r)


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
add_port_arg(ap)
ap.add_argument("--src", required=True)
ap.add_argument("--dry-run", action="store_true")
ap.add_argument("--verify", action="store_true")
ap.add_argument("--delete-extra", action="store_true")
ap.add_argument("--no-reload", action="store_true")
a = ap.parse_args()

local = local_tree(a.src)
if "/ChaosHead/manifest.bin" not in local:
    sys.exit("src に ChaosHead/manifest.bin が無い")
print("手元 %d ファイル、sha256 を計算..." % len(local), flush=True)
sums = {p: sha256_file(f) for p, f in local.items()}
d = Dev(a.port, timeout=10)
try:
    info = d.cmd("sdinfo")
    print(info)
    if '"mounted":1' not in info.replace(" ", ""):
        sys.exit("SD が使えない（未挿入・マウント失敗）。")
    remote = device_list(d)
    side = {}
    data = device_get(d, SIDECAR) if SIDECAR in remote else None
    if data:
        for ln in data.decode(errors="replace").splitlines():
            if "  " in ln:
                s, p = ln.split("  ", 1)
                side[p] = s
    todo = []
    for p in sorted(local, key=lambda x: (os.path.basename(x) in LAST, x)):
        size = os.path.getsize(local[p])
        if remote.get(p) != size:
            todo.append((p, "new" if p not in remote else "size"))
        elif a.verify or p not in side:
            s = device_sha(d, p)
            if s != sums[p]:
                todo.append((p, "sha"))
        elif side[p] != sums[p]:
            todo.append((p, "changed"))
    extra = [p for p in remote if p not in local and p != SIDECAR and not p.endswith(".tmp")]
    print("送る %d / 同じ %d / 機器だけにある %d" % (len(todo), len(local) - len(todo), len(extra)))
    if a.dry_run:
        for p, why in todo[:50]:
            print(" ", why, p)
        sys.exit(0)
    t0 = time.time()
    sent = 0
    for i, (p, why) in enumerate(todo, 1):
        data = open(local[p], "rb").read()
        device_put(d, p, data)
        sent += len(data)
        print("[%d/%d] %s %s (%d B, %.0f KB/s)" % (i, len(todo), why, p, len(data), sent / 1024 / max(0.1, time.time() - t0)), flush=True)
    if a.delete_extra:
        for p in extra:
            print("rm", p, d.cmd("sdrm " + p))
    sidecar = "".join("%s  %s\n" % (sums[p], p) for p in sorted(sums)).encode()
    device_put(d, SIDECAR, sidecar)
    if not a.no_reload:
        print(d.cmd("sdinit", timeout=60))
    print("完了 %.0f 秒" % (time.time() - t0))
finally:
    d.close()
