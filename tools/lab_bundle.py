"""Shared pieces of the lab pages (preview/index.html, poses.html, audio.html, audio-v2.html, sfx-compare.html).

- theme()/nav(): one look for every lab page (the palette of the game, docs/DESIGN_FABLE.md).
- webp_sheet(): unit sheets as lossless WebP (same pixels, about half the bytes of the PNG) for the lab pages only.
  The game keeps its own embedding (tools/renderer_bundle.py).
- battle_script()/battle_data(): the drawing code and tables the browser battle uses, so the lab shows a unit the way
  the battle draws it: story placement (Codex's roster) -> faction rig -> Arc Index -> the shared core.
  Nothing is copied by hand: Codex's rig sources (design/faction-mechanics/*.js), game/faction-rigs.js and the
  drawing functions of game/app.js are read at build time. If their shape changes, the build stops (assert).
"""
from pathlib import Path
import base64, io, json, re, sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

PAGES = [('index.html', '機体ラボ'), ('poses.html', 'ポーズ一覧'), ('audio.html', 'サウンドラボ')]


def theme(root=ROOT):
    return (root / 'preview/lab-theme.css').read_text()


def nav(active, prefix='', game='../game/index.html'):
    """The header every lab page shares. active: file name of the current page."""
    links = ''.join(f'<a href="{prefix}{name}"{" aria-current=\"page\"" if name == active else ""}>{label}</a>' for name, label in PAGES)
    return ('<header class="labhead"><div class="brand"><div class="eyebrow">CHAOS HEAD / LAB</div>'
            f'<div class="logo">CHAOS <b>HEAD</b></div></div><nav class="links" aria-label="ラボの頁">'
            f'<a href="{game}" class="back">ゲームへ戻る</a>{links}</nav></header>')


def webp_sheet(path):
    from PIL import Image
    data = io.BytesIO()
    Image.open(path).convert('RGBA').save(data, 'WEBP', lossless=True, method=4, exact=True)
    return 'data:image/webp;base64,' + base64.b64encode(data.getvalue()).decode()


def _cut(text, start, end, what):
    a = text.find(start)
    assert a >= 0, f'{what}: start marker not found: {start[:50]}'
    b = text.find(end, a)
    assert b > a, f'{what}: end marker not found: {end[:50]}'
    return text[a:b]


def battle_script(root=ROOT):
    """JS that defines window.LabBattle: Codex's rigs (all of them), the battle's rig table and the battle's own
    drawing functions for the roster paintings and Arc Index."""
    rigs = root / 'design/faction-mechanics'
    names = [n for n in re.findall(r'<script src="([^"]+)"></script>', (rigs / 'index.html').read_text())
             if n not in ('duel-profiles.js', 'duel.js', 'lab.js')]
    assert len(names) >= 30, 'design/faction-mechanics/index.html: rig sources not found'
    sources = '\n'.join((rigs / n).read_text() for n in names)
    lab = (rigs / 'lab.js').read_text()
    factions = _cut(lab, 'const factions = [', '\nconst units', 'lab.js factions')
    machine = _cut(lab, 'function limb(', '\nfunction draw(now)', 'lab.js renderMachine')
    table = (root / 'game/faction-rigs.js').read_text()
    tail = 'return drawFactionRig;'
    assert table.rstrip().endswith(tail), 'game/faction-rigs.js: unexpected ending'
    table = table.rstrip()[:-len(tail)] + 'drawFactionRig.rigs=campaignRigs;' + tail
    app = (root / 'game/app.js').read_text()
    codex = _cut(app, 'const CODEX=DATA.codexRoster', '\nfunction drawCharon', 'app.js roster and Arc Index drawing')
    codex = codex.replace('const CODEX=DATA.codexRoster', 'const CODEX=LAB.codexRoster', 1)   # the lab keeps the roster table beside DATA
    for name in ('function codexLook(', 'function drawCodexUnit(', 'function drawCodexBase(', 'function drawArcIndex(', 'function codexTop('):
        assert name in codex, 'app.js: ' + name
    view = re.search(r"VIEW_H=(\d+),GROUND=VIEW_H-(\d+)", app)
    attacks = re.search(r"const ATTACKS=(\[[^\]]+\]);", app)
    states = re.search(r"const STATE=(\[[^\]]+\]);", app)
    defeat = re.search(r"const DEFEAT_CLIP=(\{[^}]+\});", app)
    assert view and attacks and states and defeat, 'app.js: constants'
    arc = root / 'design/redesign/roster/rigs/prism-arcindex'
    arc_script = '\n'.join((arc / n).read_text() for n in ('parts.js', 'render.js'))
    return (arc_script + '\nwindow.LabBattle=(()=>{let ctx;const tau=Math.PI*2;\n' + sources + '\n' + factions + '\n' + machine +
            '\nconst drawFactionRig=(()=>{\n' + table + '\n})();\n'
            f'const VIEW_H={view.group(1)},GROUND=VIEW_H-{view.group(2)},ATTACKS={attacks.group(1)},STATE={states.group(1)},DEFEAT_CLIP={defeat.group(1)};\n'
            # what the battle's functions read from the game: the stage (metrics[13]), the camera and the shared renderer R
            'const metrics=new Float64Array(32);let camera=0;const R={star,glowLine,ring,jointAltitude};'
            'const arcIndexRig=new ArcIndexRenderer(window.ArcIndexParts);\n' + codex +
            '\nreturn {drawFactionRig,factions,VIEW_H,GROUND,ATTACKS,STATE,DEFEAT_CLIP,CODEX,codexLook,codexBase,codexTop,drawCodexUnit,drawCodexBase,drawArcIndex,arcIndexRig,'
            'setStage(n){metrics[13]=n},renderMachine(c,unit,mode,t){ctx=c;try{renderMachine(unit,mode,t)}finally{ctx=null}}};\n})();')


def battle_data(root=ROOT):
    """Tables the lab needs beside the units: where each unit fights and which stages swap its look."""
    import codex_roster
    catalog = json.loads((root / 'runtime/catalog.json').read_text())
    placement = json.loads((root / 'story/roster_placement.json').read_text())
    return dict(stages=catalog['stages'], runtimeKeys=[u['runtimeKey'] for u in catalog['units']],
                codexRoster=codex_roster.build(root), placementAuthor=placement.get('author'))
