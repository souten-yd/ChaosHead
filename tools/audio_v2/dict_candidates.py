#!/usr/bin/env python3
"""全台詞の書き起こしから、読み違いの語の候補を集める（変換辞書に足す前に人が見る）。
使い方: python3 tools/audio_v2/dict_candidates.py <voice-full/main> [最小の回数]
- misread（かなに直して比べたときに違った語）のうち、漢字を含む 2 字以上の語を、同じ表記ごとに数える。
- 出力: <dir>/dict_candidates.json（表記・正しいと思っている読み・聞こえた読み・行）と、画面に上位の一覧。
- 辞書に足すのは人が確かめた物だけ。足した後は voice_full.py --keys <行> --redo で作り直し、書き起こしで直ったか確かめる。"""
import collections
import json
import pathlib
import re
import sys

KANJI = re.compile(r"[一-龠々]")


def main():
    d = pathlib.Path(sys.argv[1])
    mn = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    rows = [json.loads(l) for l in (d / "log.jsonl").read_text().splitlines()]
    last = {}
    for r in rows:
        if r.get("status") in ("ok", "rejected"):
            last[r["key"]] = r
    agg = collections.defaultdict(list)
    for r in last.values():
        for w in r.get("misread") or []:
            s = w["surface"]
            if not KANJI.search(s) or len(w["expected"]) < 2 or len(s) > 8:
                continue
            agg[s].append({"key": r["key"], "expected": w["expected"], "heard": w["heard"], "asr": r.get("asr"), "text": r.get("text")})
    out = [{"surface": s, "expected": v[0]["expected"], "count": len(v), "examples": v[:5]} for s, v in sorted(agg.items(), key=lambda x: -len(x[1])) if len(v) >= mn]
    (d / "dict_candidates.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"行 {len(last)}・候補 {len(out)}（{mn} 回以上）")
    for c in out[:60]:
        print(f"- {c['surface']}（{c['expected']}）×{c['count']}: " + " / ".join(f"{e['key']}→{e['heard']}" for e in c["examples"][:3]))


if __name__ == "__main__":
    main()
