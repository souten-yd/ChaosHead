"""Evidence images for the redesigned units: sheets with the game's weapon overlay, real-size
320x240 battle mock-ups laid out like ChaosHead/Renderer.h, and the before/after catalogue.

    python3 tools/build_redesign_evidence.py

Reads preview/combat-profiles.json (sheet, weapon socket) and the modular weapon parts; writes
evidence/redesign/*.png.  The HUD in the battle mock-ups is a placeholder, not the firmware's.
"""
from pathlib import Path
from PIL import Image,ImageDraw
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import art_set
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'evidence/redesign'
BG=(28,40,56,255)
profiles=json.loads((ROOT/'preview/combat-profiles.json').read_text());UNITS={u['key']:u for u in profiles['units']}
WEAPONS={e['key']:e for e in json.loads(art_set.weapons_json().read_text())['entries']}
BASES={e['key']:e for e in json.loads((ROOT/'assets/modular/bases-parts.json').read_text())['entries']}
TYPES=[t['key'] for t in json.loads((ROOT/'assets/fortresses/catalog.json').read_text())]
PARTS=['hull','armor','turret','missile','main','hangar','shield','reactor','capacitor','singularity'];MIN_LEVEL=[0,1,0,2,3,3,2,2,4,4]

def from_rgb(raw,w,h):
    im=Image.new('RGBA',(w,h));px=im.load()
    for i in range(w*h):
        v=raw[2*i]|raw[2*i+1]<<8
        if v!=0xf81f:px[i%w,i//w]=((v>>11)*255//31,((v>>5)&63)*255//63,(v&31)*255//31,255)
    return im
_weapon={}
def weapon(u,attack=None):
    pal=u['side'] if u['faction'].startswith('human-') else u['faction'];key=f'{pal}/{attack or u["primary"]}/0'
    if key not in _weapon:
        e=WEAPONS[key];_weapon[key]=(from_rgb(art_set.weapon_rgb(key).read_bytes(),e['width'],e['height']),e['pivot'])
    return _weapon[key]
def sprite(u,original=False,armed=True,attack=None):
    """96x96 tile, the 48x48 cell at (24,24), facing as in the game; the weapon is laid over the socket."""
    path=art_set.original_sheet(u['faction'],u['side'],u['id']) if original else art_set.sheet(u['key'],u['faction'],u['side'],u['id'])
    cell=Image.open(path).convert('RGBA').crop((0,0,48,48));enemy=u['side']=='enemy'
    if enemy:cell=cell.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    tile=Image.new('RGBA',(96,96),(0,0,0,0));tile.alpha_composite(cell,(24,24))
    if armed and not original:
        image,pivot=weapon(u,attack);x,y=u['sockets']['weapon'];tile.alpha_composite(image,(24+x-pivot[0],24+y-pivot[1]))
    return tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if enemy else tile

def sheet(keys,name,cols=10,scale=3,original=False,armed=True,cell=(64,56)):
    rows=(len(keys)+cols-1)//cols;im=Image.new('RGBA',(cols*cell[0],rows*cell[1]),BG)
    for i,k in enumerate(keys):
        t=sprite(UNITS[k],original,armed);im.alpha_composite(t.crop((48-cell[0]//2,72-cell[1],48+cell[0]//2,72)),((i%cols)*cell[0],(i//cols)*cell[1]))
    OUT.mkdir(parents=True,exist_ok=True)
    (im.resize((im.width*scale,im.height*scale),Image.Resampling.NEAREST) if scale>1 else im).save(OUT/name)

def fortress(im,kind,level,side,x,original=False,baseline=154):
    """Drawn like Renderer::fortress: every part of the level at its pivot; the enemy side is mirrored."""
    for part,name in enumerate(PARTS):
        if level<MIN_LEVEL[part]:continue
        key=f'{TYPES[kind]}/{"enemy" if side else "ally"}/{name}';e=BASES[key];path=ROOT/'assets/modular/rgb/bases'/(key+'.rgb') if original else art_set.base_rgb(key)
        image=from_rgb(path.read_bytes(),e['width'],e['height']);px,py=e['pivot']
        if side:image=image.transpose(Image.Transpose.FLIP_LEFT_RIGHT);px=e['width']-1-px
        im.alpha_composite(image,(x+(143 if side else 0)-px,baseline-74-py))
def backdrop(kind,original=False):
    import build_runtime_pack
    raw=build_runtime_pack.background(kind) if original or not art_set.background_rgb(kind) else art_set.background_rgb(kind).read_bytes()
    return from_rgb(raw,640,132)
def hangar(kind,level,name,original=False):
    """320x240 hangar mock-up: the fortress with its upgrade parts on the panel colour of the firmware's hangar."""
    im=Image.new('RGBA',(320,240),(8,16,26,255));d=ImageDraw.Draw(im);d.rectangle((8,30,311,150),fill=(15,29,46,255),outline=(40,70,90,255))
    fortress(im,kind,level,0,88,original,134)
    d=ImageDraw.Draw(im);d.text((10,8),f'HANGAR  {TYPES[kind]}  Lv{level}'+('  BEFORE' if original else ''),fill=(200,214,224,255))
    for i in range(4):d.rectangle((8+i*77,160,80+i*77,230),outline=(40,70,90,255),fill=(12,24,36,255))
    im.convert('RGB').save(OUT/name);im.convert('RGB').resize((640,480),Image.Resampling.NEAREST).save(OUT/name.replace('.png','@2x.png'))
def c565(v):return ((v>>11)*255//31,((v>>5)&63)*255//63,(v&31)*255//31,255)
def battle(placed,name,title,original=False,scene=0,forts=((0,2,0,-88),(3,2,1,262))):
    """placed: [(screen x of the cell centre, unit key, attack or None)].  Ground y=155, cell top y=110."""
    im=Image.new('RGBA',(320,240),(6,12,20,255));im.alpha_composite(backdrop(scene,original).crop((60,0,380,132)),(0,25));d=ImageDraw.Draw(im)
    d.rectangle((0,155,319,164),fill=c565(0x2104));d.line((0,155,319,155),fill=c565(0x4b8e))
    for kind,level,side,x in forts:fortress(im,kind,level,side,x,original)
    for x,key,attack in sorted(placed):
        t=sprite(UNITS[key],original,True,attack);im.alpha_composite(t,(x-48,110-24))
    d=ImageDraw.Draw(im);d.rectangle((0,0,319,24),fill=(8,16,26,255));d.rectangle((0,165,319,239),fill=(8,16,26,255))
    d.rectangle((6,9,126,13),fill=(20,36,48,255));d.rectangle((6,9,112,13),fill=(46,196,214,255));d.rectangle((194,9,314,13),fill=(40,22,26,255));d.rectangle((228,9,314,13),fill=(214,70,60,255))
    d.text((146,6),'E 180',fill=(210,220,228,255));d.text((4,27),title,fill=(120,140,160,255))
    for i in range(5):d.rectangle((6+i*63,172,62+i*63,232),outline=(40,70,90,255),fill=(12,24,36,255))
    OUT.mkdir(parents=True,exist_ok=True);im.convert('RGB').save(OUT/name)
    im.convert('RGB').resize((640,480),Image.Resampling.NEAREST).save(OUT/name.replace('.png','@2x.png'))

def main():
    done={}
    for u in profiles['units']:
        if art_set.redesigned(u['key']):done.setdefault(u['faction'],[]).append(u['key'])
    for faction,keys in done.items():
        cols=10 if faction.startswith('human-') else 5
        sheet(keys,f'{faction}-new.png',cols);sheet(keys,f'{faction}-new-1x.png',cols,1);sheet(keys,f'{faction}-before.png',cols,original=True)
    allies=[(40,'ally-44',None),(70,'ally-72',None),(96,'ally-14',None),(118,'ally-25',None),(138,'ally-20',None),(160,'ally-98',None),(182,'ally-04',None),(128,'ally-51',None)]
    enemies=[(214,'enemy-21',None),(232,'enemy-13',None),(252,'enemy-26',None),(270,'enemy-88',None),(292,'enemy-45',None),(306,'enemy-79',None)]
    battle(allies+enemies,'battle-human.png','REDESIGN');battle(allies+enemies,'battle-human-before.png','BEFORE',True)
    mix=[(44,'ally-verdant-16',None),(70,'ally-prism-06',None),(96,'ally-orbit-06',None),(120,'hybrid-22',None),(144,'hybrid-37',None),(170,'ally-33','sword'),
         (204,'wildlife-00',None),(226,'enemy-swarm-06',None),(248,'enemy-crystal-06',None),(268,'enemy-abyss-06',None),(290,'enemy-iron-17',None),(308,'enemy-null-06',None)]
    battle(mix,'battle-factions.png','REDESIGN / 12 FACTIONS');battle(mix,'battle-factions-before.png','BEFORE / 12 FACTIONS',True)
    for scene,(a,b) in enumerate(((0,3),(1,8),(2,4),(6,9))):      # every background and eight of the fortresses behind the same units
        for original in (False,True):battle(allies[:5]+enemies[:4],f'battle-scene{scene}{"-before" if original else ""}.png',('BEFORE' if original else 'REDESIGN')+f' / SCENE {scene}',original,scene,((a,4,0,-70),(b,4,1,246)))
    for kind in (0,3,5,6):
        for original in (False,True):hangar(kind,4,f'hangar-{TYPES[kind]}{"-before" if original else ""}.png',original)
    wall=Image.new('RGBA',(288*2,80*5),BG)
    for i,key in enumerate(TYPES):
        for j,path in enumerate((ROOT/f'assets/fortresses/{key}/hull.png',art_set.hull_sheet(key))):wall.alpha_composite(Image.open(path).convert('RGBA'),((i%2)*288+j*144,(i//2)*80))
    wall.resize((wall.width*2,wall.height*2),Image.Resampling.NEAREST).save(OUT/'fortress-hulls-before-after.png')
    # Before/after catalogue of all 500 (25 per row, real size and 2x).
    keys=[u['key'] for u in profiles['units']]
    sheet(keys,'all-500-new.png',25,2,cell=(56,52));sheet(keys,'all-500-before.png',25,2,original=True,cell=(56,52));sheet(keys,'all-500-new-unarmed.png',25,2,armed=False,cell=(56,52))
    print('evidence/redesign:',', '.join(sorted(p.name for p in OUT.glob('*.png'))))
if __name__=='__main__':main()
