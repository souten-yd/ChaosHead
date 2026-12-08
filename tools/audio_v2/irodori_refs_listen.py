#!/usr/bin/env python3
"""見本の声を聴き比べる HTML を作る（標準ライブラリだけ）。wav は相対パスで参照する（<出力フォルダ>/listen.html と同じ階層に <id>/ がある）。
使い方: python irodori_refs_listen.py <出力フォルダ> <話者 id を並べたファイル> [件数=12]"""
import html, json, pathlib, sys

out = pathlib.Path(sys.argv[1])
order = pathlib.Path(sys.argv[2]).read_text().split()
n = int(sys.argv[3]) if len(sys.argv) > 3 else 12
index = json.loads((out / "index.json").read_text())
rows = []
for sid in [s for s in order if s in index][:n]:
    e = index[sid]
    cands = "".join(
        f'<div class="c{" chosen" if c["file"] == e["chosen"] else ""}"><b>{html.escape(c["file"])}</b>{" （選んだ）" if c["file"] == e["chosen"] else ""}'
        f'<audio controls preload="none" src="{sid}/{c["file"]}"></audio>'
        f'<small>誤り率 {c["cer"]} / {c["sec"]} 秒 / 先頭無音 {c["lead_sec"]} / 音割れ {c["clip_frac"]}'
        f'{" / 違反: " + "、".join(c["violations"]) if c["violations"] else ""}</small></div>' for c in e["candidates"])
    t = e.get("timbre", {})
    rows.append(f'<section><h2>{html.escape(e["name"])} <small>{sid}</small></h2><p class="cap">{html.escape(e["caption"])}</p>'
                f'<p class="ref">読ませた文: {html.escape(e["ref_text"])}</p>'
                f'<p class="ref">声の高さ（F0 中央値）{t.get("f0_median_hz")} Hz / 音色の明るさ（重心）{t.get("centroid_hz")} Hz</p>'
                f'<p class="why">{html.escape(e["reason"])}</p>{cands}</section>')
(out / "listen.html").write_text(f'''<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ChaosHead 見本の声（Irodori）</title>
<style>body{{font:15px/1.6 sans-serif;max-width:860px;margin:1rem auto;padding:0 1rem;background:#111;color:#ddd}}
section{{border:1px solid #333;border-radius:8px;padding:.6rem 1rem;margin:1rem 0}}h2{{margin:.2rem 0}}h2 small{{color:#888;font-weight:normal}}
.cap{{color:#cbd}}.ref,.why,small{{color:#999}}.c{{display:flex;flex-wrap:wrap;align-items:center;gap:.6rem;padding:.2rem 0}}.chosen b{{color:#8f8}}audio{{height:32px}}</style>
<h1>ChaosHead 見本の声（Irodori VoiceDesign・説明文だけで生成）</h1><p>主要 {min(n, len(rows))} 人。各人 3 本の候補から、書き起こしの誤り率・長さ・無音・音割れで 1 本を選んだ。</p>
{"".join(rows)}</html>''')
print("wrote", out / "listen.html", len(rows))
