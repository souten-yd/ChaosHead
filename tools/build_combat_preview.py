"""Build a portable offline HTML and explicit combat profiles for all 200 sprites.
Reads original PNGs without changing the artwork. No dependencies beyond Pillow.
"""
import base64
import json
import struct
from pathlib import Path
import sys
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parent))
import art_set
import lab_bundle
import renderer_bundle

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / 'assets/chaoshead-sprites'
OUT = ROOT / 'preview'
FAMILIES = ['偵察機', '防衛機', '射撃機', '近接機', '戦車', '飛行機', '砲撃機', '重装機', '多脚機', '指揮機']
PRIMARY = ['machinegun', 'ram', 'machinegun', 'sword', 'beam', 'beam', 'special', 'machinegun', 'ram', 'beam']
ATTACKS = {
    'beam': {'name': 'ビーム', 'part': '収束砲', 'duration': 1.8, 'range': 108, 'effect': 'beam', 'budget': 4},
    'machinegun': {'name': 'マシンガン', 'part': '三連機関砲', 'duration': 1.8, 'range': 92, 'effect': 'tracer', 'budget': 6},
    'sword': {'name': 'ソード', 'part': '関節式ビームブレード', 'duration': 1.8, 'range': 38, 'effect': 'slash', 'budget': 5},
    'ram': {'name': '体当たり', 'part': '衝角・推進器', 'duration': 1.8, 'range': 32, 'effect': 'impact', 'budget': 4},
    'special': {'name': '特殊兵装', 'part': '誘導弾ポッド', 'duration': 2.2, 'range': 100, 'effect': 'missile', 'budget': 8},
    'strongest': {'name': '最強武器', 'part': '展開式レールキャノン', 'duration': 2.6, 'range': 120, 'effect': 'rail', 'budget': 5},
    'finisher': {'name': '必殺技', 'part': 'リミッター解除・双砲', 'duration': 3.0, 'range': 120, 'effect': 'overdrive', 'budget': 8},
}
units = []
for side in ('ally', 'enemy'):
    for uid in range(100):
        path = art_set.sheet(f'{side}-{uid:02}', 'human-'+side, side, uid)      # redesigned sheet when the unit has one
        im = Image.open(path).convert('RGBA')
        # Normalize coordinates to face right, so every overlay uses the same rig.
        first = im.crop((0, 0, 48, 48))
        if side == 'enemy':
            first = first.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        alpha = first.getchannel('A')
        occupied = [(x,y) for y in range(48) for x in range(48) if alpha.getpixel((x,y)) >= 200]
        assert occupied, path
        xmin = min(x for x,y in occupied)
        xmax = max(x for x,y in occupied)
        ymin = min(y for x,y in occupied)
        ymax = max(y for x,y in occupied)
        # Sample actual opaque silhouette: weapon socket ends two pixels inside
        # its front edge, and armor sockets sit within the body span.
        target_y = round(ymin + (ymax-ymin)*(.52 if uid//10 in (4,5,8) else .58))
        ys = sorted(set(y for x,y in occupied), key=lambda y:abs(y-target_y))
        weapon_y = next(y for y in ys if any(x > 24 and yy == y for x,yy in occupied))
        row_x = sorted(x for x,y in occupied if y == weapon_y)
        weapon_x = min(row_x,key=lambda x:abs(x-(row_x[-1]-2)))
        def socket(fraction, height):
            tx = round(xmin+(xmax-xmin)*fraction)
            ty = round(ymin+(ymax-ymin)*height)
            return list(min(occupied,key=lambda xy:(xy[0]-tx)**2+(xy[1]-ty)**2))
        family = uid//10
        units.append(dict(key=f'{side}-{uid:02}', side=side, id=uid,
            name=f'{"A" if side=="ally" else "E"}-{uid:02} {FAMILIES[family]}',
            family=family, variant=uid%10,
            primary=PRIMARY[family], special='special', strongest='strongest', finisher='finisher',
            sockets=dict(weapon=[weapon_x,weapon_y],shoulder=socket(.42,.40),
                         rear=socket(.18,.57),core=socket(.5,.58)),
            bounds=[xmin,ymin,xmax,ymax],
            sheet=lab_bundle.webp_sheet(path)))
# Expand the same rig contract to biological units and alien machines.
for u in units:
    u.update(faction='human-'+u['side'], factionName='人類・'+('味方' if u['side']=='ally' else '敵'), kind='machine', palette=u['side'], technology='native')
expansion=ROOT/'assets/expansion'
if (expansion/'manifest.json').exists():
    briefs={b['key']:b for b in json.loads((expansion/'briefs.json').read_text())}
    entries=json.loads((expansion/'manifest.json').read_text())
    organic_primary=['sword','ram','ram','beam','ram','ram','special','special','machinegun','strongest']
    for entry in entries:
        b=briefs[entry['faction']]
        path=art_set.sheet(entry['key'],entry['faction'],b['side'],entry['id'])
        first=Image.open(path).convert('RGBA').crop((0,0,48,48))
        if b['side']=='enemy':first=first.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        alpha=first.getchannel('A')
        occupied=[(x,y) for y in range(48) for x in range(48) if alpha.getpixel((x,y))>=200]
        xmin=min(x for x,y in occupied);xmax=max(x for x,y in occupied)
        ymin=min(y for x,y in occupied);ymax=max(y for x,y in occupied)
        def socket(fraction,height):
            tx=xmin+(xmax-xmin)*fraction;ty=ymin+(ymax-ymin)*height
            return list(min(occupied,key=lambda xy:(xy[0]-tx)**2+(xy[1]-ty)**2))
        family=min(9,entry['id']*10//b['count'])
        technology='prism' if 'prism' in b['key'] else 'orbit' if 'orbit' in b['key'] else 'verdant' if 'verdant' in b['key'] else 'native'
        if b['key']=='hybrid':technology=['prism','orbit','verdant','prism'][entry['id']//10]
        units.append(dict(key=entry['key'],side=b['side'],id=entry['id'],name=f'{b["name"]} {entry["id"]:02}',family=family,variant=entry['id']%10,
            faction=b['key'],factionName=b['name'],kind=b['kind'],palette=b['key'],technology=technology,
            primary=organic_primary[family] if b['kind']=='organic' else ['beam','machinegun','sword','ram','special'][entry['id']%5],special='special',strongest='strongest',finisher='finisher',
            sockets=dict(weapon=socket(.88,.42) if b['kind']=='organic' else socket(.86,.56),shoulder=socket(.42,.40),rear=socket(.18,.57),core=socket(.5,.58)),bounds=[xmin,ymin,xmax,ymax],
            sheet=lab_bundle.webp_sheet(path)))
# Units drawn from the parts book carry exact sockets (weapon mount on the arm or turret).
for u in units:
    spec=art_set.authored(u['key'])
    if spec:u['sockets']=spec['sockets']
joint_path=ROOT/'runtime/joints.json'
if joint_path.exists():
    joints=json.loads(joint_path.read_text());joint_data=joints['units']
    for u in units:u['rig']=joint_data[u['key']]
data = dict(version=1, technologyDefinitions={'native':{'name':'固有技術','power':1,'armor':1,'range':1}, 'prism':{'name':'光晶技術','power':1.25,'armor':1.05,'range':1.2}, 'orbit':{'name':'環星技術','power':1.1,'armor':1.3,'range':1.05}, 'verdant':{'name':'翠脈技術','power':1.15,'armor':1.2,'range':1.1}}, factions=(json.loads((expansion/'briefs.json').read_text()) if (expansion/'briefs.json').exists() else []), attacks=ATTACKS, upgrades=[
    dict(level=0,name='標準機',parts=[]),
    dict(level=1,name='武装改修',parts=['weapon_collar','shoulder_armor']),
    dict(level=2,name='重装強化',parts=['weapon_collar','shoulder_armor','backpack','reactor']),
    dict(level=3,name='最終改造',parts=['weapon_collar','shoulder_armor','backpack','reactor','wing','stabilizer'])
], units=units)
data['motion']=joints['motion']
data['bases']=[dict(side=side,levels=[
    dict(level=0,name='移動司令車',parts=['hull','turret'],actions=['move','artillery','hit']),
    dict(level=1,name='装甲・砲塔増設',parts=['hull','turret','armor'],actions=['move','artillery','hit']),
    dict(level=2,name='迎撃・誘導弾増設',parts=['hull','turret','armor','missile','shield','reactor'],actions=['move','artillery','missile','shield','hit']),
    dict(level=3,name='戦略主砲・格納庫増設',parts=['hull','turret','armor','missile','shield','reactor','main','hangar'],actions=['move','artillery','missile','main','shield','deploy','hit'])
],sockets={'artillery':[134,25],'missile':[32,28],'main':[141,21],'hangar':[35,60]}) for side in ('ally','enemy')]
fortress_root=ROOT/'assets/fortresses'
data['fortresses']=json.loads((fortress_root/'manifest.json').read_text())
for b in data['fortresses']:
    b['sheet']='data:image/png;base64,'+base64.b64encode(art_set.hull_sheet(b['key']).read_bytes()).decode()
for base in data['bases']:
    base['levels'].append(dict(level=4,name='最終戦略改造',parts=['hull','turret','armor','missile','shield','reactor','main','hangar','capacitor','singularity'],actions=['move','artillery','missile','main','shield','deploy','hit','strongest','charged','blackhole']))
data['environments']=[dict(key=k,parallaxSpeeds=[5,12,26],effects=e) for k,e in [('city','industrial skyline'),('desert','dunes'),('snow','snowflakes'),('volcano','lava seams')]]
OUT.mkdir(exist_ok=True)
if art_set.weapons_redesigned():
    # Redesigned weapon overlay parts: RGBA pixels per key, drawn by weapon() instead of its own shapes.
    art={}
    for e in json.loads(art_set.weapons_json().read_text())['entries']:
        raw=art_set.weapon_rgb(e['key']).read_bytes();rgba=bytearray()
        for v in struct.unpack('<'+'H'*(len(raw)//2),raw):rgba+=bytes(((v>>11)*255//31,((v>>5)&63)*255//63,(v&31)*255//31,0 if v==0xf81f else 255))
        art[e['key']]=[e['width'],e['height'],*e['pivot'],base64.b64encode(bytes(rgba)).decode()]
    data['weaponArt']=art
# JSON retains portable relative source paths instead of duplicated base64 data.
profiles = json.loads(json.dumps(data))
for u in profiles['units']:
    u['sheet'] = art_set.relative_sheet(u['key'],u['faction'],u['side'],u['id'])
for b in profiles['fortresses']:
    b['sheet']='../'+art_set.hull_sheet(b['key']).relative_to(ROOT).as_posix()
(OUT/'combat-profiles.json').write_text(json.dumps(profiles,ensure_ascii=False,indent=2)+'\n')
# The battle's own drawing (Codex's rigs, the roster paintings, Arc Index) and where each unit fights: tools/lab_bundle.py.
lab = lab_bundle.battle_data(ROOT)
catalog = json.loads((ROOT / 'runtime/catalog.json').read_text())
data['units'] = renderer_bundle.with_catalog_additions(units, catalog)
compact = dict(ensure_ascii=False, separators=(',', ':'))
html = (OUT/'template.html').read_text().replace('/*__LAB_THEME__*/', lab_bundle.theme(ROOT)).replace('/*__LAB_NAV__*/', lab_bundle.nav('index.html'))
html = html.replace('<!--__UNIT_COUNT__-->', str(len(data['units'])))
html = html.replace('/*__DATA__*/', 'const DATA = '+json.dumps(data,**compact)+';\nconst LAB = '+json.dumps(lab,**compact)+';')
html = html.replace('/*__RENDERER__*/',(OUT/'joints.js').read_text()+'\n'+(OUT/'combat.js').read_text()+'\n'+(OUT/'fortress.js').read_text())
battle = lab_bundle.battle_script(ROOT)
html = html.replace('/*__BATTLE__*/', battle).replace('/*__BATTLE_LAB__*/', (OUT/'battle-lab.js').read_text())
(OUT/'index.html').write_text(html)
assert len(units)==500 and len({u['key'] for u in units})==500
assert all(u['primary'] in ATTACKS for u in units)
assert all(0<=xy<48 for u in units for point in u['sockets'].values() for xy in point)
print(f'Built offline preview: {len(data["units"])} rigs, 7 attacks, 4 upgrade levels; {(OUT/"index.html").stat().st_size:,} bytes')
