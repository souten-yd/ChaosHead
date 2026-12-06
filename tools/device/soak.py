#!/usr/bin/env python3
"""連続戦闘（ステージ 1..100 を順に切り替え）を N 分回し、30 秒ごとの統計を CSV にする。
  soak.py --port P --minutes 30 --csv soak.csv [--present full|diff|dma] [--rle on|off]
途中で再起動（起動のログ行が出る）したら "REBOOT" として記録して止まる。報酬もセーブの変更も無い（練習の装備）。
"""
import argparse, csv, json, time
from chaosdev import Dev, add_port_arg

COLS = [("t_s", lambda j, t: t), ("stage", lambda j, t: j["stage"]), ("battles", lambda j, t: j["test"]["battles"]), ("fps", lambda j, t: j["fps"]),
        ("int_avg", lambda j, t: j["interval_ms"]["avg"]), ("int_p95", lambda j, t: j["interval_ms"]["p95"]), ("int_p99", lambda j, t: j["interval_ms"]["p99"]), ("int_max", lambda j, t: j["interval_ms"]["max"]),
        ("work_avg", lambda j, t: j["work_ms"]["avg"]), ("upd", lambda j, t: j["sections_ms"]["update"]["avg"]), ("draw", lambda j, t: j["sections_ms"]["draw"]["avg"]),
        ("push", lambda j, t: j["sections_ms"]["push"]["avg"]), ("sd", lambda j, t: j["sections_ms"]["sd"]["avg"]), ("audio", lambda j, t: j["sections_ms"]["audio"]["avg"]),
        ("psram_free", lambda j, t: j["psram"]["free"]), ("psram_min", lambda j, t: j["psram"]["min_since_reset"]), ("psram_largest", lambda j, t: j["psram"]["largest"]), ("psram_largest_min", lambda j, t: j["psram"]["largest_min_since_reset"]),
        ("int_free", lambda j, t: j["internal"]["free"]), ("int_min", lambda j, t: j["internal"]["min_since_reset"]), ("int_largest", lambda j, t: j["internal"]["largest"]),
        ("battle_img_reads", lambda j, t: j["battle_image_sd_reads"]), ("units", lambda j, t: j["units"]), ("audio_gaps", lambda j, t: j["audio_gaps"]), ("audio_errors", lambda j, t: j["audio_errors"]), ("lcd_checks", lambda j, t: j["test"].get("lcd_checks", 0)), ("lcd_bad", lambda j, t: j["test"].get("lcd_bad", 0)), ("lcd_worst", lambda j, t: j["test"].get("lcd_worst", 0))]

ap = argparse.ArgumentParser()
add_port_arg(ap)
ap.add_argument("--minutes", type=float, default=30)
ap.add_argument("--csv", required=True)
ap.add_argument("--present", default="dbufdiff", choices=["full", "diff", "dma", "dbuf", "dbufdiff"])
ap.add_argument("--rle", default="off", choices=["on", "off"])
ap.add_argument("--cap", type=int, default=33)
a = ap.parse_args()
d = Dev(a.port)
code = 0
try:
    for c in ("mute on", "present " + a.present, "rle on 512" if a.rle == "on" else "rle off", "cap %d" % a.cap):
        print(c, "->", d.cmd(c))
    r = d.cmd("soak %g" % a.minutes)
    print(r)
    if not r.startswith("OK"):
        raise SystemExit(1)
    t0 = time.time()
    end = t0 + a.minutes * 60 + 90
    with open(a.csv, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow([c[0] for c in COLS])
        while time.time() < end:
            ln = d.readline(timeout=2.0)
            if not ln:
                continue
            s = ln.decode(errors="replace")
            if s.startswith("SOAK ") or s.startswith("SOAK_DONE "):
                j = json.loads(s.split(" ", 1)[1])
                t = int(time.time() - t0)
                w.writerow([c[1](j, t) for c in COLS])
                f.flush()
                print("%5ds fps %.1f p99 %.1f psram_min %dK big_min %dK imgSD %d gaps %d" % (t, j["fps"], j["interval_ms"]["p99"], j["psram"]["min_since_reset"] // 1024, j["psram"]["largest_min_since_reset"] // 1024, j["battle_image_sd_reads"], j["audio_gaps"]), flush=True)
                if s.startswith("SOAK_DONE"):
                    break
            elif s.startswith("ChaosHead ") or "rst:" in s or "Guru Meditation" in s:
                print("REBOOT/CRASH:", s)
                w.writerow(["REBOOT", s])
                code = 2
                break
            elif s.startswith("ERR"):
                print(s)
                code = 1
                break
        else:
            print("TIMEOUT")
            code = 3
finally:
    d.close()
raise SystemExit(code)
