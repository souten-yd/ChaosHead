"""台詞の声の key の規則（1 か所）。voice_full.py（声を作る）・voice_web.py（ブラウザ用に符号化）・
story/build_story.py（台本の各行へ key を付ける）が同じ関数を使う。
key は "<ファイル>/<作戦 2 桁>/<場面>/<行番号>"（prologue/<i>、transit/<id>/<i>）。
"""
import json
import re


def collect(rw):
    lines = []
    for name in ["prologue"] + [f"chapter{i:02d}" for i in range(1, 11)]:
        d = json.loads((rw / f"{name}.json").read_text())
        if name == "prologue":
            for i, l in enumerate(d["lines"]):
                lines.append((f"prologue/{i}", l[0], l[1]))
            continue
        for st in d["stages"]:
            for scene, ls in st.get("scenes", {}).items():
                for i, l in enumerate(ls):
                    if isinstance(l, list) and len(l) >= 2:
                        lines.append((f"{name}/{st['stage']:02d}/{scene}/{i}", l[0], l[1]))
            # scenes 以外に台詞を持つ場合（分岐など）も拾う
            for k, v in st.items():
                if k == "scenes":
                    continue
                for path, sp, tx in walk(v, [f"{name}/{st['stage']:02d}/{k}"]):
                    lines.append((path, sp, tx))
    for t in json.loads((rw / "transit.json").read_text()):
        for i, l in enumerate(t["lines"]):
            lines.append((f"transit/{t['id']}/{i}", l["speaker"], l["text"]))
    return lines


def walk(o, path):
    if isinstance(o, list):
        if len(o) >= 2 and isinstance(o[0], str) and isinstance(o[1], str) and re.fullmatch(r"f\d+_\d+", o[0]):
            yield "/".join(path), o[0], o[1]; return
        for i, x in enumerate(o):
            yield from walk(x, path + [str(i)])
    elif isinstance(o, dict):
        if "speaker" in o and "text" in o:
            yield "/".join(path), o["speaker"], o["text"]; return
        for k, v in o.items():
            yield from walk(v, path + [k])


def file_name(key):
    """key → ファイル名の幹。/ を __ に（wav も opus も同じ規則）"""
    return key.replace("/", "__")


def stage_key(stage, trigger, index):
    """台本の場面（作戦 stage・場面名 trigger）の index 行目の key。chapter は 10 作戦ごと"""
    return f"chapter{(stage - 1) // 10 + 1:02d}/{stage:02d}/{trigger}/{index}"
