#!/usr/bin/env python3
"""新旧の音を聞き比べる試聴の頁 preview/audio-v2.html を作る。
使い方: python3 tools/audio_v2/build_listen.py [--audio-v2 <manifest>] [--out <html>] [--audio-root <相対>]
音のファイルは assets/audio/ から読む。v1 は変えない。外部の CDN・フォントは使わない。"""
import argparse, json
from pathlib import Path

TEMPLATE = r'''<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>CHAOS HEAD — 音の聞き比べ（旧 / 新）</title>
<style>
:root{color-scheme:dark;--bg:#070b10;--panel:#0d141c;--line:#2a3948;--ink:#dfe8ef;--muted:#8a9bad;--cyan:#6fe3ee;--amber:#f2c14e}
*{box-sizing:border-box}html{background:var(--bg)}
body{margin:0;color:var(--ink);font:14px/1.6 system-ui,"Noto Sans CJK JP","Hiragino Sans",sans-serif;overflow-x:hidden}
main{max-width:1100px;margin:auto;padding:14px 12px 40px}
h1{font-size:20px;margin:6px 0;letter-spacing:.08em}h2{font-size:16px;margin:26px 0 8px;color:var(--cyan);border-bottom:1px solid var(--line);padding-bottom:4px}h3{font-size:13px;margin:14px 0 4px;color:var(--amber)}
p,li{color:var(--muted);margin:4px 0}a{color:var(--cyan)}
.row{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1.5fr) minmax(0,1.5fr);gap:8px;padding:8px;border:1px solid var(--line);background:var(--panel);margin:6px 0}
.row>div{min-width:0}.nm{font-weight:600;word-break:break-word}.meta{font-size:11px;color:var(--muted);word-break:break-word}
.lbl{font-size:11px;letter-spacing:.1em;color:var(--muted)}.old .lbl{color:#c9a96b}.new .lbl{color:var(--cyan)}
audio{width:100%;height:40px;margin:2px 0;max-width:100%}
button{font:inherit;color:var(--ink);background:#0a121a;border:1px solid #33475a;padding:10px 14px;min-height:44px;cursor:pointer;touch-action:manipulation}
button:hover{border-color:var(--cyan)}
.none{color:var(--muted);font-style:italic;padding:8px 0}
details{margin-top:4px;font-size:12px;color:var(--muted)}summary{cursor:pointer;min-height:32px;padding:4px 0}details pre{white-space:pre-wrap;word-break:break-all;margin:4px 0;font:11px/1.5 ui-monospace,monospace}
table{border-collapse:collapse;width:100%}td,th{border:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top;word-break:break-word}
.go{display:inline-block;padding:12px 18px;border:1px solid var(--cyan);background:#0f4a57;color:#fff;text-decoration:none;margin:6px 0;min-height:44px}
@media(max-width:700px){.row{grid-template-columns:minmax(0,1fr)}}
</style>
<main>
<h1>CHAOS HEAD — 音の聞き比べ（旧 / 新）</h1>
<p>使い方: 各行の「旧」「新」のプレーヤーを押して聞き比べます。一度に鳴るのは 1 つだけ（別のを押すと前は止まります）。ループの曲は「継ぎ目を聞く」で終わりの 4 秒前から再生し、頭へ戻る所を聞けます。ゲームの既定は新しい音です（<code>?audio=v1</code> で旧へ戻せます）。</p>
<a class="go" id="gameLink" href="#">ゲームを新しい音で開く</a>
<h2>場面の音楽</h2><div id="scenes"></div>
<h2>効果音</h2><div id="sfx"></div>
<h2>声の見本</h2><div id="voices"></div>
</main>
<script>
/*__DATA__*/
const $=id=>document.getElementById(id),el=(t,p={},...c)=>{const e=Object.assign(document.createElement(t),p);e.append(...c);return e};
$('gameLink').href=GAME;
const fmt=s=>s==null?'-':(+s).toFixed(1)+'秒',src=o=>ROOT+o;
const player=entry=>el('audio',{controls:true,preload:'none',src:src(entry.ogg)});
document.addEventListener('play',e=>{for(const a of document.querySelectorAll('audio'))if(a!==e.target&&!a.paused)a.pause()},true);
const seamBtn=(a,dur)=>el('button',{textContent:'継ぎ目を聞く',onclick:()=>{a.loop=true;a.currentTime=Math.max(0,(a.duration||dur)-4);a.play()}});
const lookup=(list,key)=>(list||[]).find(e=>e.key===key);
function oldBox(items){const d=el('div',{className:'old'},el('div',{className:'lbl',textContent:'旧'}));if(!items.length)d.append(el('div',{className:'none',textContent:'旧: なし（新しい場面）'}));for(const o of items)d.append(el('div',{className:'meta',textContent:o.name||o.key}),player(o));return d}
function newBox(t,loop){const d=el('div',{className:'new'},el('div',{className:'lbl',textContent:'新'}));const a=player(t);d.append(a);if(loop)d.append(seamBtn(a,t.duration));return d}
function info(t){const d=el('div',{},el('div',{className:'nm',textContent:t.sceneName||t.name||t.key}),el('div',{className:'meta',textContent:`長さ ${fmt(t.duration)} / ${t.peak100ms!=null?'最大100ms '+t.peak100ms+' dBFS':'LUFS '+(t.lufs??'-')} / TP ${t.truePeak??'-'} / ループ ${t.loop?'あり':'なし'}${t.bpm?' / BPM '+t.bpm:''}`}));
 const g=t.generator||{};d.append(el('details',{},el('summary',{textContent:'生成の情報'}),el('pre',{textContent:`prompt: ${t.prompt||t.method||'-'}\n道具: ${g.engine||'-'}\njob: ${g.job_id||'-'}\nseed: ${g.seed??'-'}`})));return d}
const GROUPS=[['title','タイトル'],['prologue','プロローグ'],['hangar','格納庫'],['voyage','航行'],['talk','会話'],['battle','通常戦'],['boss','ボス戦'],['assault','強襲'],['result','結果'],['finale','終幕'],['story','物語の場面（主題の変奏・ヘッド）']];
const bgm=V2.bgm||[],sceneRow=t=>el('div',{className:'row'},info(t),oldBox((t.compare||[]).map(k=>lookup(V1.bgm,k)).filter(Boolean)),newBox(t,t.loop));
for(const [g,label] of GROUPS){const items=bgm.filter(t=>t.group===g);if(!items.length)continue;$('scenes').append(el('h3',{textContent:label}),...items.map(sceneRow))}
const other=bgm.filter(t=>!GROUPS.some(g=>g[0]===t.group));if(other.length)$('scenes').append(el('h3',{textContent:'その他'}),...other.map(sceneRow));
const CATS=[['武器',/^(beam_fire|machinegun|sword|ram_impact|missile_launch|rail|organic_(beam|spore|claw|ram|acid)|base_artillery)/],['被弾・シールド',/^(shield|base_hit|unit_hit|organic_hit)/],['着弾・爆発',/(_impact|_destroy)$/],['大型機・ボス',/^(boss|organic_roar)/],['必殺技',/^(ultimate|particle|blackhole|organic_ultimate)/],['UI',/^(ui_|unit_select|upgrade|exchange|base_engine|base_deploy)/],['勝敗',/^(victory|defeat)$/],['物語専用（新しい音）',/^(story_|text_advance)/]];
// 必殺技・ボスは着弾・爆発より先に判定する
const ORDER=['必殺技','大型機・ボス','被弾・シールド','着弾・爆発','武器','UI','勝敗','物語専用（新しい音）'];
const catOf=k=>{for(const n of ORDER){const re=CATS.find(c=>c[0]===n)[1];if(re.test(k))return n}return 'その他'};
const all=[...(V2.sfx||[]).map(s=>({...s,kind:'sfx'})),...(V2.cues||[]).map(s=>({...s,kind:'cues'}))];
for(const n of [...CATS.map(c=>c[0]),'その他']){const items=all.filter(s=>catOf(s.key)===n);if(!items.length)continue;$('sfx').append(el('h3',{textContent:n}));
 for(const s of items){const o=lookup(V1[s.kind],s.compare||s.key)||lookup(V1.sfx,s.compare||s.key)||lookup(V1.cues,s.compare||s.key);
  const alt=(V2.sfxAlt||[]).find(x=>x.key===s.key);const nb=newBox(s,false);nb.querySelector('.lbl').textContent=alt?'新（手元の合成）':'新';
  if(alt){const ab=newBox(alt,false);ab.querySelector('.lbl').textContent='新（Stable Audio 生成）'+(alt.clipped?' 【割れあり】（平らに切れた所 '+alt.rawClipRuns+' か所）・既定に採らない':' 割れなし');nb.append(ab)}
  $('sfx').append(el('div',{className:'row'},info({...s,name:(o&&o.name)||s.key}),oldBox(o?[o]:[]),nb))}}
const vo=V2.voices||{cast:[],lines:[]};
if((vo.cast||[]).length){const tb=el('table',{},el('tr',{},...['人物','声の説明','seed'].map(t=>el('th',{textContent:t}))));for(const c of vo.cast)tb.append(el('tr',{},el('td',{textContent:c.name}),el('td',{textContent:c.description}),el('td',{textContent:String(c.seed??'-')})));$('voices').append(tb)}
for(const l of vo.lines||[])$('voices').append(el('div',{className:'row'},el('div',{},el('div',{className:'nm',textContent:l.speaker}),el('div',{className:'meta',textContent:`${l.key} / ${l.emotion||''} / ${fmt(l.duration)} / LUFS ${l.lufs??'-'}`})),el('div',{},el('div',{textContent:l.text}),el('div',{className:'meta',textContent:`書き起こし: ${l.asr||'-'}（近さ ${l.asrSimilarity??'-'}・長さの比 ${l.asrLengthRatio??'-'}）${l.needsReview?' 【読みを耳で確かめる】':''}`})),newBox(l,false)));
if((vo.rejected||[]).length){$('voices').append(el('h3',{textContent:`採らなかった台詞 ${vo.rejected.length} 件（書き起こしが元の文より長い・見本の文の混入や暴走）`}));for(const r of vo.rejected)$('voices').append(el('div',{className:'meta',textContent:`${r.key}: ${r.reason} 長さの比 ${r.asrLengthRatio} / 書き起こし: ${String(r.asr||'').slice(0,80)}`}))}
</script></html>
'''

root = Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser()
ap.add_argument('--audio-v2', default=str(root / 'assets/audio/v2/manifest.json'))
ap.add_argument('--out', default=str(root / 'preview/audio-v2.html'))
ap.add_argument('--audio-root', default='../assets/audio/', help='HTML から見た assets/audio/ の相対位置')
ap.add_argument('--game-url', default='../game/index.html?audio=v2')
a = ap.parse_args()
v1 = json.loads((root / 'assets/audio/manifest.json').read_text())
v2p = Path(a.audio_v2)
if not v2p.is_file():
    raise SystemExit(f'v2 manifest がありません: {v2p}')
v2 = json.loads(v2p.read_text())
keep = ('key', 'name', 'ogg', 'duration')
v1min = {k: [{f: e[f] for f in keep} for e in v1[k]] for k in ('bgm', 'sfx', 'cues')}
data = ('const V1=' + json.dumps(v1min, ensure_ascii=False) + ';\nconst V2=' + json.dumps(v2, ensure_ascii=False) +
        ';\nconst ROOT=' + json.dumps(a.audio_root) + ';\nconst GAME=' + json.dumps(a.game_url) + ';')
out = Path(a.out)
out.write_text(TEMPLATE.replace('/*__DATA__*/', data.replace('</', '<\\/')))
print('試聴の頁:', out, '(場面', len(v2.get('bgm', [])), '・効果音', len(v2.get('sfx', [])), '・cue', len(v2.get('cues', [])), '・台詞', len((v2.get('voices') or {}).get('lines', [])), ')')
