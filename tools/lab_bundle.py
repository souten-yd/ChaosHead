"""Shared pieces of the lab pages (preview/index.html, poses.html, audio.html, audio-v2.html, sfx-compare.html).

- theme()/nav(): one look for every lab page (the palette of the game, docs/DESIGN_FABLE.md).
- webp_sheet(): unit sheets as lossless WebP (same pixels, about half the bytes of the PNG) for the lab pages only.
  The game keeps its own embedding (tools/renderer_bundle.py).
- battle_script()/battle_data(): the drawing code and tables the browser battle uses, so the lab shows a unit the way
  the battle draws it: story placement (Codex's roster) -> faction rig -> Arc Index -> the shared core.
  The illustrated rig sources and game drawing functions are bundled at build time.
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


def illustrated_script(root=ROOT):
    painted_rigs=root / "design/redesign/roster/rigs"
    if str(painted_rigs.parent) not in sys.path:
        sys.path.insert(0, str(painted_rigs.parent))
    from painted_batches import browser_source
    catalog = json.loads((root / 'runtime/catalog.json').read_text())
    painted_script='\n'.join((painted_rigs / name).read_text() for name in ('survey-layers.js', 'painted-keyframes.js'))+'\n'+'\n'.join((painted_rigs/rig/name).read_text()
        for rig in ('army-telltale','wildlife-basaltbell','orbit-periapsis','swarm-shearstitch','iron-talusrigger','crystal-veilcathedral','abyss-tidemantle','null-deadletter','verdant-rootlantern','ally-breakwater','swarm-gyromantis','wildlife-ribbonray','iron-anvilwarden','swarm-scarletarbiter','orbit-mantascout','wildlife-stoneshovel','wildlife-reedstrider','hybrid-spinecourier','null-parallax','crystal-crescentkeeper','abyss-skateguard','human-wheelbailiff','abyss-pressurebell','swarm-wingchoir','crystal-tripillar','prism-forksentinel','verdant-clampthicket','iron-hingebulwark','null-shardledger','wildlife-wheelcoil','wildlife-duneplow','wildlife-dunekeel','iron-kilncolossus','human-meridianring','orbit-ringcordon','crystal-plumbtriad','verdant-rootgrip','human-switchspan','orbit-hoistkite','wildlife-cliffpad','verdant-canopyhinge','wildlife-reedpouch','wildlife-marshstilt','hybrid-archesporter','hybrid-siltpiston','hybrid-burrowtender','hybrid-seamserpent','hybrid-spanstalker','abyss-coilwisp','abyss-ambernettle','abyss-tailshunt','human-reedrunner','swarm-liftmason','wildlife-echoweaver','human-snowrelay','orbit-needleescort','null-sextant','swarm-spindlechoir','crystal-cleavearray','iron-crankram','ally-torsionmule','wildlife-siltbellows','orbit-argosyskiff','prism-fresnellatch','iron-kilngate','abyss-hydrophonekite','verdant-graftraker','swarm-censerneedle','crystal-brecciaskate','wildlife-flintknot','null-cassettediver','orbit-perigeetrident','iron-castlegate','abyss-choirvault','human-faultline','prism-garnetcantor','swarm-broodsplice','crystal-obsidiansuture','wildlife-marrowsail','null-lacunawarden') for name in ('parts.js','render.js'))
    annelid_png=(painted_rigs.parent/'sprites/hybrid-bellows-annelid.png').read_bytes()
    painted_script+='\nconst annelidEmbedded="data:image/png;base64,'+base64.b64encode(annelid_png).decode()+'";\n'
    painted_script+=(painted_rigs/'hybrid-bellows-annelid/render.js').read_text()+'\n'
    painted_script+=browser_source(painted_rigs.parent, catalog)+(root/'game/illustrated-rigs.js').read_text()
    return painted_script


def battle_script(root=ROOT):
    """Embed the same illustrated and story drawing functions as the game."""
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
    return (arc_script + '\nwindow.LabBattle=(()=>{\n' + illustrated_script(root) + '\n'
            f'const VIEW_H={view.group(1)},GROUND=VIEW_H-{view.group(2)},ATTACKS={attacks.group(1)},STATE={states.group(1)},DEFEAT_CLIP={defeat.group(1)};\n'
            'const metrics=new Float64Array(32);let camera=0;const R={star,glowLine,ring,jointAltitude,weapon};'
            'const arcIndexRig=new ArcIndexRenderer(window.ArcIndexParts);\n' + codex +
            '\nreturn {drawIllustratedRig,illustratedRigFor,illustratedRigs,VIEW_H,GROUND,ATTACKS,STATE,DEFEAT_CLIP,CODEX,codexLook,codexBase,codexTop,drawCodexUnit,drawCodexBase,drawArcIndex,arcIndexRig,'
            'setStage(n){metrics[13]=n}};\n})();')


def battle_data(root=ROOT):
    """Tables the lab needs beside the units: where each unit fights and which stages swap its look."""
    import codex_roster
    catalog = json.loads((root / 'runtime/catalog.json').read_text())
    placement = json.loads((root / 'story/roster_placement.json').read_text())
    return dict(stages=catalog['stages'], runtimeKeys=[u['runtimeKey'] for u in catalog['units']+catalog.get('additions', [])],
                codexRoster=codex_roster.build(root), placementAuthor=placement.get('author'))
