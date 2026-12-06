"""Inspect every pose of every articulated rig for visibly broken joints.

Findings (counted per unit/pose/part):
  detached  a part that touches its parent at rest no longer touches it
  crack     the contact edge of a part has pulled away from its parent (living poses)
  torn      a part carries pixels that belong to a different structure
  pivot     a joint pivot lies off its part or off its parent
  mount     the weapon mount is not on the posed body
  sunk      a grounded unit dips below the ground line while alive
  levitate  a grounded unit leaves the ground while alive
  corpse    the last death pose does not rest on the ground line
  clipped   a pose leaves the 96x96 component canvas

By default the shipped runtime/joints.json is posed from its motion tables (the
same data the browser renderer interpolates) and compared with the generator's
formulas.  `--legacy module.py` inspects an older generator for comparison.
"""
from pathlib import Path
from PIL import Image,ImageChops,ImageFilter
import argparse,collections,importlib.util,json,math,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_joint_rigs as B
ROOT=B.ROOT
STATES=[(clip['name'],f) for clip in B.CLIPS for f in range(clip['count'])]
ALIVE=('Idle','Move','Attack','Hit','Victory')
FREE_ROLES=('float','static')                       # never expected to touch the body
DEATH_DEBRIS=('turret','wheel','rotor','float')     # deliberately thrown clear when destroyed
BLANK=Image.new('L',(96,96))

def frame(mask,m):
    return mask.transform((96,96),Image.Transform.AFFINE,B.inverse(B.mul((1,0,24,0,1,24),m)),Image.Resampling.NEAREST)
def swell(mask,size):return mask.filter(ImageFilter.MaxFilter(size))
def count(mask):return mask.histogram()[255]
def overlap(a,b):return ImageChops.multiply(a,b).getbbox() is not None

def inspect(model):
    """model: layers/own (pixel sets, 0 = body), parents (layer index), roles, poses, ports, solid, pivots, grounded, ground."""
    issues=[];layers=[B.mask_image(p) for p in model['layers']];own=model['own'];parents=model['parents'];roles=model['roles'];n=len(layers)
    rest=[frame(mask,B.IDENTITY) for mask in layers];whole=BLANK
    for mask in rest:whole=ImageChops.lighter(whole,mask)
    rest_bottom=whole.getbbox()[3]-1-24
    attached=[False]+[roles[k] not in FREE_ROLES and overlap(swell(rest[k],5),rest[parents[k]]) for k in range(1,n)]
    contacts=[None]+[B.mask_image(own[k]&B.grow(own[parents[k]],1)) for k in range(1,n)]
    for k in range(1,n):
        groups=B.components(own[k]);others=B.grow(model['solid']-own[k],1)
        if any(len(g)>=2 and g&others for g in groups[1:]):issues.append(('torn',-1,k))
        if roles[k] in FREE_ROLES:continue
        px,py=model['pivots'][k]
        if min(math.hypot(x-px,y-py) for x,y in own[k])>2.5 or min(math.hypot(x-px,y-py) for x,y in own[parents[k]] or {(1e6,1e6)})>3.5:issues.append(('pivot',-1,k))
    for index,(state,f) in enumerate(STATES):
        matrices=model['poses'][index];frames=[frame(layers[k],matrices[k]) for k in range(n)];composite=BLANK
        for image in frames:composite=ImageChops.lighter(composite,image)
        box=composite.getbbox()
        if not box:issues.append(('clipped',index,-1));continue
        if box[0]<=0 or box[1]<=0 or box[2]>=96 or box[3]>=96:issues.append(('clipped',index,-1))
        for k in range(1,n):
            if roles[k] in FREE_ROLES or state=='Death' and roles[k] in DEATH_DEBRIS:continue
            parent=frames[parents[k]]
            if attached[k] and not overlap(swell(frames[k],5),parent):issues.append(('detached',index,k));continue
            total=count(contacts[k])
            if total and state!='Death':       # wrecks may open at a joint, but must not come apart
                moved=frame(contacts[k],matrices[k]);gap=count(ImageChops.subtract(moved,swell(parent,3)))
                if gap>=max(2,.34*count(moved)):issues.append(('crack',index,k))
        x,y=model['ports'][index];x=round(x)+24;y=round(y)+24
        if not(0<=x<96 and 0<=y<96) or not swell(composite,5).getpixel((x,y)):issues.append(('mount',index,-1))
        bottom=box[3]-1-24
        if model['grounded'] and state in ALIVE:
            if bottom>rest_bottom+1:issues.append(('sunk',index,-1))
            elif bottom<rest_bottom-3:issues.append(('levitate',index,-1))
        if state=='Death' and f==7:
            wreck=BLANK
            for k in range(n):
                if roles[k] not in DEATH_DEBRIS:wreck=ImageChops.lighter(wreck,frames[k])
            if not wreck.getbbox() or abs(wreck.getbbox()[3]-1-24-model['ground'])>3:issues.append(('corpse',index,-1))
    return issues

# ---------------------------------------------------------------- models
def model_from_rig(u,rig,poses=None):
    """Generator-internal rig (pixel sets)."""
    layers=B.layer_pixels(rig);parts=rig['parts'];claimed=set().union(*[p['own'] for p in parts])
    own=[set(rig['solid'])-claimed]+[p['own'] for p in parts];poses=poses or B.all_poses(rig)
    mount=u['sockets']['weapon'];holder=B.port_part(rig,mount)
    return dict(layers=layers,own=own,parents=[-1]+[p['parent']+1 for p in parts],roles=['body']+[p['role'] for p in parts],
        pivots=[None]+[p['pivot'] for p in parts],poses=[[root]+matrices for root,matrices in poses],
        ports=[B.point(m[holder] if holder>=0 else root,mount) for root,m in poses],solid=rig['solid'],
        grounded=rig['kind'] not in('fly','hover'),ground=rig['ground'])

def table_pose(rig,motion,state,f):
    """Pose a public (JSON) rig from the sampled tables, as the browser does."""
    table=motion[rig['kind']+('-bio' if rig['bio'] else '')];dx,dy,rot,sx,sy,pv,drop=table['root'][state][f];pivot=rig['anchors'][int(pv)];lock=rig['lock'].get(state)
    root=B.mul(B.mul(B.translation(dx,dy+drop*rig['drop']+(lock[f] if lock else 0)),B.rotation(pivot,rot)),B.scaling(pivot,sx,sy));matrices=[]
    for part in rig['parts']:
        angle,tx,ty,px,py=table['parts'][f'{part["role"]}:{part["phase"]}'][state][f];parent=matrices[part['parent']] if part['parent']>=0 else root
        matrices.append(B.mul(B.mul(B.mul(parent,B.translation(tx,ty)),B.rotation(part['pivot'],angle*part['amp'])),B.scaling(part['pivot'],px,py)))
    return root,matrices

def model_from_json(u,rig,motion,solid):
    masks=[B.from_runs(p['runs']) for p in rig['parts']];keep=B.from_runs(rig['keep'])
    # Own pixels: a part's mask minus what its children lend it as underlay.
    own=[set(m) for m in masks]
    for i,p in enumerate(rig['parts']):
        if p['parent']>=0:own[p['parent']]-=masks[i]
    claimed=set().union(*own);body=solid-claimed
    internal=dict(kind=rig['kind'],bio=rig['bio'],ground=rig['ground'],solid=solid,anchors=rig['anchors'],drop=rig['drop'],lock=rig['lock'],parts=[dict(p,own=own[i]) for i,p in enumerate(rig['parts'])])
    assert B.layer_pixels(internal)[0]==body|keep,u['key']+' body underlay differs from the generator'
    assert all(B.layer_pixels(internal)[i+1]==masks[i] for i in range(len(masks))),u['key']+' part masks differ'
    poses=[table_pose(rig,motion,state,f) for state,f in STATES]
    return model_from_rig(u,internal,poses)

def model_legacy(u,image,old):
    """The rectangle/circle rigs of an earlier generator."""
    rig=old.make_rig(u,image);alpha=image.getchannel('A');solid={(x,y) for y in range(48) for x in range(48) if alpha.getpixel((x,y))>=128}
    from PIL import ImageDraw
    masks=[];torso=Image.new('L',(48,48),255)
    for part in rig['parts']:
        mask=Image.new('L',(48,48));draw=ImageDraw.Draw(mask);(draw.ellipse if part['shape']=='circle' else draw.rectangle)(part['region'],fill=255)
        masks.append(mask);torso=ImageChops.subtract(torso,mask)
    for p in rig['parts']:
        if p['parent']<0:
            x,y=p['pivot'];ImageDraw.Draw(torso).ellipse((x-1,y-1,x+1,y+1),fill=255)
    def pixels(mask):return {(x,y) for x,y in solid if mask.getpixel((x,y))}
    layers=[pixels(m) for m in [torso]+masks];poses=[old.pose(rig,state,f) for state,f in STATES]
    mount=u['sockets']['weapon'];holder=-1
    for i,p in enumerate(rig['parts']):
        if masks[i].getpixel(tuple(mount)) and('arm' in p['name'] or 'turret' in p['name']):holder=i
    keep=[k for k in range(len(layers)) if k==0 or layers[k]]      # empty masks were never emitted
    remap={old_index:new for new,old_index in enumerate(keep)}
    return dict(layers=[layers[k] for k in keep],own=[layers[k] for k in keep],parents=[-1]+[remap.get(rig['parts'][k-1]['parent']+1,0) for k in keep[1:]],
        roles=['body']+['limb']*(len(keep)-1),pivots=[None]+[rig['parts'][k-1]['pivot'] for k in keep[1:]],
        poses=[[([root]+matrices)[k] for k in keep] for root,matrices in poses],
        ports=[old.point(m[holder] if holder>=0 else root,mount) for root,m in poses],solid=solid,grounded=rig['kind'] not in('fly','hover'),
        ground=max(p[1] for p in solid))

def failing_parts(u,rig):
    """Part indices (generator order) the builder must damp or merge."""
    return {k-1 for kind,_,k in inspect(model_from_rig(u,rig)) if kind in('detached','crack','torn','pivot') and k>0}

def summarize(results):
    kinds=['detached','crack','torn','pivot','mount','sunk','levitate','corpse','clipped']
    total=collections.Counter();units=collections.Counter()
    for key,issues in results.items():
        for kind in {i[0] for i in issues}:units[kind]+=1
        for i in issues:total[i[0]]+=1
    return dict(units=len(results),unitsWithFindings=sum(1 for v in results.values() if v),findings=sum(total.values()),
        byKind={k:dict(findings=total[k],units=units[k]) for k in kinds})

def main():
    p=argparse.ArgumentParser();p.add_argument('--legacy',type=Path,help='earlier build_joint_rigs.py to inspect instead');p.add_argument('--output',type=Path);p.add_argument('--list',action='store_true');a=p.parse_args()
    units=json.loads((ROOT/'preview/combat-profiles.json').read_text())['units'];results={}
    if a.legacy:
        spec=importlib.util.spec_from_file_location('legacy_rigs',a.legacy);old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
        for u in units:results[u['key']]=inspect(model_legacy(u,B.load_unit(u),old))
    else:
        data=json.loads((ROOT/'runtime/joints.json').read_text());drift=0
        for u in units:
            image=B.load_unit(u);alpha=image.getchannel('A');solid={(x,y) for y in range(48) for x in range(48) if alpha.getpixel((x,y))>=128}
            model=model_from_json(u,data['units'][u['key']],data['motion'],solid);results[u['key']]=inspect(model)
            # The sampled tables must reproduce the generator's formulas.
            internal=dict(data['units'][u['key']],solid=solid,parts=[dict(q,own=model['own'][i+1]) for i,q in enumerate(data['units'][u['key']]['parts'])])
            for got,(root,matrices) in zip(model['poses'],B.all_poses(internal)):
                drift=max(drift,max(abs(x-y) for a_,b_ in zip(got,[root]+matrices) for x,y in zip(a_,b_)))
        assert drift<1e-2,f'motion tables drifted from the generator ({drift})'
    summary=summarize(results);summary['source']=str(a.legacy) if a.legacy else 'runtime/joints.json'
    if a.list:
        for key,issues in results.items():
            if issues:print(key,dict(collections.Counter(i[0] for i in issues)))
    print(json.dumps(summary,indent=2))
    if a.output:a.output.write_text(json.dumps(dict(summary=summary,units={k:[list(i) for i in v] for k,v in results.items() if v}),indent=1)+'\n')
if __name__=='__main__':main()
