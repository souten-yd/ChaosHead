#!/usr/bin/env python3
"""効果音を key ごとに「手元の合成」と「Stable Audio（SonicForge の生成）」で聞き比べる頁 preview/sfx-compare.html を作る。
使い方: python3 tools/audio_v2/build_sfx_compare.py [--audio-v2 <manifest>] [--out <html>]
- 自動では鳴らさない（preload=none・押したときだけ鳴る・一度に 1 つ）。
- 割れ（生の音で満値に貼り付いた所の数）・LUFS・100 ms の最大を並べる。
- 各 key で「どちらを採るか」を選べ、選んだ結果は端末に覚え、JSON で写せる（採否の判断は人がする）。
外部の CDN・フォントは使わない。"""
import argparse, json
from pathlib import Path

TEMPLATE = r'''<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>CHAOS HEAD — 効果音の聞き比べ（手元の合成 / Stable Audio）</title>
<style>
:root{color-scheme:dark;--bg:#070b10;--panel:#0d141c;--line:#2a3948;--ink:#dfe8ef;--muted:#8a9bad;--cyan:#6fe3ee;--amber:#f2c14e;--red:#ff6b5c}
*{box-sizing:border-box}html{background:var(--bg)}
body{margin:0;color:var(--ink);font:14px/1.6 system-ui,"Noto Sans CJK JP","Hiragino Sans",sans-serif;overflow-x:hidden}
main{max-width:1100px;margin:auto;padding:14px 12px 40px}
h1{font-size:20px;margin:6px 0;letter-spacing:.06em}h2{font-size:16px;margin:24px 0 8px;color:var(--cyan);border-bottom:1px solid var(--line);padding-bottom:4px}
p{color:var(--muted);margin:4px 0}a{color:var(--cyan)}
.row{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.4fr) minmax(0,1.4fr);gap:8px;padding:8px;border:1px solid var(--line);background:var(--panel);margin:6px 0}
.row>div{min-width:0}.nm{font-weight:600;word-break:break-word}.meta{font-size:11px;color:var(--muted);word-break:break-word}
.lbl{font-size:11px;letter-spacing:.08em}.a .lbl{color:var(--cyan)}.b .lbl{color:var(--amber)}
.bad{color:var(--red);font-weight:600}
audio{width:100%;height:40px;margin:2px 0}
label.pick{display:flex;align-items:center;gap:8px;min-height:44px;cursor:pointer}label.pick input{width:22px;height:22px}
button{font:inherit;color:var(--ink);background:#0a121a;border:1px solid #33475a;padding:10px 14px;min-height:44px;cursor:pointer}
textarea{width:100%;min-height:120px;background:#0a121a;color:var(--ink);border:1px solid var(--line);font:12px ui-monospace,monospace}
.sum{position:sticky;top:0;background:var(--bg);padding:6px 0;z-index:1;border-bottom:1px solid var(--line)}
@media(max-width:700px){.row{grid-template-columns:minmax(0,1fr)}}
</style>
<main>
<h1>CHAOS HEAD — 効果音の聞き比べ</h1>
<p>key ごとに「手元の合成」と「Stable Audio」（SonicForge __SAVER__ の生成）を並べました。押したときだけ鳴ります（一度に 1 つ）。音量は種類ごとの目標にそろえてあります。</p>
<p>「割れ」は生成した生の音で、満値に平らに貼り付いた所の数です。割れありの音は既定に採らない約束です。</p>
<p><a href="audio-v2.html">新旧の聞き比べ（BGM・声）へ</a></p>
<div class="sum" id="sum"></div>
<div id="list"></div>
<h2>選んだ結果</h2>
<p>最初は、いまの既定（<code>assets/audio/v2/sfx_pick.json</code>・2026-12-07 に選んだもの）が選ばれています。変えると、この端末に覚えます。下の欄の JSON を写して知らせてください。</p>
<button id="reset">既定の選択に戻す</button>
<button id="copy">JSON を写す</button>
<textarea id="out" readonly></textarea>
</main>
<script>
const SFX=__DATA__;
const $=id=>document.getElementById(id),el=(t,p={},...c)=>{const e=Object.assign(document.createElement(t),p);e.append(...c);return e};
const DEFAULT_PICK=__PICK__;
const KEY='chaoshead.sfxPick',pick=(()=>{try{const s=localStorage.getItem(KEY);return s?JSON.parse(s):{...DEFAULT_PICK}}catch(e){return{...DEFAULT_PICK}}})();
let playing=null;
function player(src){const a=el('audio',{controls:true,preload:'none',src:'../assets/audio/'+src});a.addEventListener('play',()=>{if(playing&&playing!==a)playing.pause();playing=a});return a}
const f=(v,d=1)=>v==null?'-':Number(v).toFixed(d);
function side(cls,label,o,clip){const d=el('div',{className:cls},el('div',{className:'lbl',textContent:label}));if(!o){d.append(el('div',{className:'meta',textContent:'なし'}));return d}
 d.append(player(o.ogg),el('div',{className:'meta',textContent:`${f(o.duration,2)} 秒 / LUFS ${f(o.lufs)} / 100ms の最大 ${f(o.peak100ms)} dB`}));
 if(clip)d.append(el('div',{className:o.clipped?'meta bad':'meta',textContent:o.clipped?`割れあり（貼り付き ${o.rawClipRuns} か所・満値 ${o.rawFullScale} 標本）`:`割れなし（貼り付き ${o.rawClipRuns}・満値 ${o.rawFullScale}）`}));
 if(o.prompt)d.append(el('div',{className:'meta',textContent:'注文: '+o.prompt}));return d}
function save(){localStorage.setItem(KEY,JSON.stringify(pick));$('out').value=JSON.stringify(pick,null,1);
 const n=Object.keys(pick).length,sa=Object.values(pick).filter(v=>v==='stable_audio').length;
 $('sum').textContent=`全 ${SFX.length} key・割れあり ${SFX.filter(s=>s.alt&&s.alt.clipped).length}・選んだ ${n}（Stable Audio ${sa}・手元の合成 ${n-sa}）`}
for(const s of SFX){const name='p_'+s.key,radios=el('div',{});
 for(const [v,t] of [['synth','手元の合成を採る'],['stable_audio','Stable Audio を採る']]){const r=el('input',{type:'radio',name,value:v,checked:pick[s.key]===v,disabled:v==='stable_audio'&&(!s.alt||s.alt.clipped)});r.onchange=()=>{pick[s.key]=v;save()};radios.append(el('label',{className:'pick'},r,t))}
 $('list').append(el('div',{className:'row'},el('div',{},el('div',{className:'nm',textContent:s.key}),el('div',{className:'meta',textContent:`${s.category}・${s.note||''}`}),radios),side('a','手元の合成'+(DEFAULT_PICK[s.key]!=='stable_audio'?'（既定）':''),s.synth,false),side('b','Stable Audio'+(DEFAULT_PICK[s.key]==='stable_audio'?'（既定）':''),s.alt,true)))}
$('reset').onclick=()=>{localStorage.removeItem(KEY);location.reload()};
$('copy').onclick=()=>{$('out').select();try{navigator.clipboard.writeText($('out').value)}catch(e){}};
save();
</script>
'''


def main():
    root = Path(__file__).resolve().parents[2]
    ap = argparse.ArgumentParser()
    ap.add_argument('--audio-v2', default=str(root / 'assets/audio/v2/manifest.json'))
    ap.add_argument('--out', default=str(root / 'preview/sfx-compare.html'))
    a = ap.parse_args()
    man = json.loads(Path(a.audio_v2).read_text())
    alt = {s['key']: s for s in man.get('sfxAlt', [])}
    keep = ('ogg', 'duration', 'lufs', 'peak100ms', 'clipped', 'rawClipRuns', 'rawFullScale', 'prompt')
    rows = [{'key': s['key'], 'category': s.get('category'), 'note': s.get('note'),
             'synth': {k: s.get(k) for k in keep if k in s},
             'alt': {k: alt[s['key']].get(k) for k in keep} if s['key'] in alt else None} for s in man.get('sfx', [])]
    ver = sorted({s.get('sonicforge') or '0.7.0' for s in alt.values()}) or ['-']
    pp = Path(a.audio_v2).parent / 'sfx_pick.json'
    pick = json.loads(pp.read_text()).get('pick', {}) if pp.is_file() else {}
    html = TEMPLATE.replace('__PICK__', json.dumps(pick)).replace('__DATA__', json.dumps(rows, ensure_ascii=False)).replace('__SAVER__', '・'.join(ver))
    Path(a.out).write_text(html)
    print('効果音の聞き比べ:', a.out, '（key', len(rows), '・Stable Audio', len(alt), '・割れあり', sum(1 for s in alt.values() if s.get('clipped')), '）')


if __name__ == '__main__':
    main()
