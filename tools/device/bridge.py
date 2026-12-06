#!/usr/bin/env python3
"""USB シリアルを 1 本だけ開いたまま保ち、127.0.0.1 の TCP で道具に貸す中継。

CoreS3 の USB-Serial-JTAG は、ポートを開き直すと機器がリセットされることがある（2026-12-06 実機で確認:
開くたびにランチャーへ戻った）。この中継を常駐させ、他の道具は --port socket://127.0.0.1:7781 で使う。
同時に使える道具は 1 つ（新しい接続が来たら古い接続を閉じる）。機器からの出力は --log にも追記する。
"""
import argparse, select, socket, sys, time
import serial

ap = argparse.ArgumentParser()
ap.add_argument("--port", required=True)
ap.add_argument("--listen", type=int, default=7781)
ap.add_argument("--log")
a = ap.parse_args()
ser = serial.Serial(a.port, 115200, timeout=0)
srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind(("127.0.0.1", a.listen)); srv.listen(1); srv.setblocking(False)
log = open(a.log, "ab") if a.log else None
client = None
print("bridge %s <-> 127.0.0.1:%d" % (a.port, a.listen), flush=True)
while True:
    rl = [srv, ser] + ([client] if client else [])
    r, _, _ = select.select(rl, [], [], 0.5)
    if srv in r:
        c, _ = srv.accept()
        if client: client.close()
        client = c; client.setblocking(True)
    if ser in r:
        d = ser.read(65536)
        if d:
            if log: log.write(d); log.flush()
            if client:
                try: client.sendall(d)
                except OSError: client.close(); client = None
    if client and client in r:
        try: d = client.recv(65536)
        except OSError: d = b""
        if not d: client.close(); client = None
        else: ser.write(d)
