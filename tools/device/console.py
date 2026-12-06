#!/usr/bin/env python3
"""ChaosHead の 1 行コマンドを送る。
  console.py --port /dev/ttyACM0 -c "stats"            1 件だけ送って返事を表示
  console.py --port /dev/ttyACM0                       対話（標準入力の 1 行 = 1 コマンド。help で一覧）
  console.py --port ... --listen 60                    60 秒、出てくる行をそのまま表示（ログの観察）
"""
import argparse, sys, time
from chaosdev import Dev, add_port_arg

ap = argparse.ArgumentParser()
add_port_arg(ap)
ap.add_argument("-c", "--command", action="append", help="送るコマンド（複数可）")
ap.add_argument("--timeout", type=float, default=10.0)
ap.add_argument("--listen", type=float, default=0, help="秒。受信した行を表示するだけ")
a = ap.parse_args()
d = Dev(a.port)
try:
    if a.listen:
        end = time.time() + a.listen
        while time.time() < end:
            ln = d.readline(timeout=0.5)
            if ln:
                print(ln.decode(errors="replace"), flush=True)
    elif a.command:
        for c in a.command:
            if c.split()[:1] in (["sdls"],):
                print("\n".join(d.cmd(c, a.timeout, until=b"END")))
            else:
                print(d.cmd(c, a.timeout))
    else:
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            try:
                if line.split()[0] == "sdls":
                    print("\n".join(d.cmd(line, a.timeout, until=b"END")))
                else:
                    print(d.cmd(line, a.timeout))
            except TimeoutError as e:
                print("TIMEOUT", e)
finally:
    d.close()
