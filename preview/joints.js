/* Pixel-preserving hierarchical joints. Source sheets remain unchanged.
   Masks, pivots and the sampled motion tables come from tools/build_joint_rigs.py
   (runtime/joints.json); nothing here invents motion, it only interpolates it. */
const jointCache=new Map();
const JOINT_CLIP={idle:'Idle',move:'Move',attack:'Attack',hit:'Hit',death:'Death',victory:'Victory',defeat:'Hit'};
const jointMultiply=(a,b)=>[a[0]*b[0]+a[1]*b[3],a[0]*b[1]+a[1]*b[4],a[0]*b[2]+a[1]*b[5]+a[2],a[3]*b[0]+a[4]*b[3],a[3]*b[1]+a[4]*b[4],a[3]*b[2]+a[4]*b[5]+a[5]];
function jointRotation(p,angle){const a=angle*Math.PI/180,c=Math.cos(a),s=Math.sin(a),[x,y]=p;return [c,-s,x-c*x+s*y,s,c,y-s*x-c*y]}
function jointScaling(p,sx,sy){return [sx,0,p[0]-sx*p[0],0,sy,p[1]-sy*p[1]]}
/* Extra height the browser gives airborne units above their drawn position. */
function jointAltitude(u){return u.rig.kind==='fly'?10:u.rig.kind==='hover'?3:0}
/* phase 0..1 through the clip. smooth=false snaps to the baked pose (what the MCU shows). */
function jointMotion(u,act,phase,smooth){const rig=u.rig,name=JOINT_CLIP[act]||'Idle',clip=rig.clips.find(c=>c.name===name),table=DATA.motion[rig.kind+(rig.bio?'-bio':'')];
const pos=Math.min(clip.count-1e-4,Math.max(0,phase)*clip.count),i=Math.floor(pos),f=smooth?pos-i:0,j=clip.loop?i+1:Math.min(i+1,clip.count-1),mix=(a,b)=>a+(b-a)*f;
const ra=table.root[name][i],rb=table.root[name][j],lock=rig.lock&&rig.lock[name],pivot=rig.anchors[Math.abs(rb[2])>Math.abs(ra[2])?rb[5]:ra[5]];
const dy=mix(ra[1],rb[1])+mix(ra[6],rb[6])*(rig.drop+jointAltitude(u))+(lock?mix(lock[i],lock[j%clip.count]):0);
const root=jointMultiply(jointMultiply([1,0,mix(ra[0],rb[0]),0,1,dy],jointRotation(pivot,mix(ra[2],rb[2]))),jointScaling(pivot,mix(ra[3],rb[3]),mix(ra[4],rb[4])));
const matrices=[];for(const p of rig.parts){const rows=table.parts[p.role+':'+p.phase][name],a=rows[i],b=rows[j];
matrices.push(jointMultiply(jointMultiply(jointMultiply(p.parent>=0?matrices[p.parent]:root,[1,0,mix(a[1],b[1]),0,1,mix(a[2],b[2])]),jointRotation(p.pivot,mix(a[0],b[0])*p.amp)),jointScaling(p.pivot,mix(a[3],b[3]),mix(a[4],b[4]))))}
return {root,matrices,frame:clip.first+i};}
function jointLayers(u,lv){const key=u.key+'/'+lv+'/'+technology(u);if(jointCache.has(key))return jointCache.get(key);const source=rig(u,lv),body=surface(64,64),bg=body.getContext('2d');bg.drawImage(source,0,0);const parts=[];
function path(g,runs){g.beginPath();for(let i=0;i<runs.length;i+=3)g.rect(runs[i+1]+8,runs[i]+8,runs[i+2]-runs[i+1]+1,1)}
for(const p of u.rig.parts){const canvas=surface(64,64),g=canvas.getContext('2d');g.save();path(g,p.runs);g.clip();g.drawImage(source,0,0);g.restore();parts.push(canvas);bg.save();bg.globalCompositeOperation='destination-out';path(bg,p.runs);bg.fill();bg.restore()}
if(u.rig.keep.length){bg.save();path(bg,u.rig.keep);bg.clip();bg.drawImage(source,0,0);bg.restore()}
/* The weapon mount rides on the deepest part that owns its pixel. */
let holder=-1;const [mx,my]=u.sockets.weapon;u.rig.parts.forEach((p,i)=>{for(let k=0;k<p.runs.length;k+=3)if(p.runs[k]===my&&mx>=p.runs[k+1]&&mx<=p.runs[k+2])holder=i});
const order=[...u.rig.parts.map((p,i)=>p.under?i:-2).filter(i=>i>-2),-1,...u.rig.parts.map((p,i)=>p.under?-2:i).filter(i=>i>-2)];
const result={body,parts,holder,order};jointCache.set(key,result);return result;}
function drawArticulated(c,u,lv,act,phase,smooth=true){const layers=jointLayers(u,lv),motion=jointMotion(u,act,phase,smooth);
for(const i of layers.order){const m=i<0?motion.root:motion.matrices[i];c.save();c.transform(m[0],m[3],m[1],m[4],m[2],m[5]);c.drawImage(i<0?layers.body:layers.parts[i],-8,-8);c.restore()}
const matrix=layers.holder>=0?motion.matrices[layers.holder]:motion.root,[x,y]=u.sockets.weapon;
return [matrix[0]*x+matrix[1]*y+matrix[2],matrix[3]*x+matrix[4]*y+matrix[5],Math.atan2(matrix[3],matrix[0]),motion.frame];}
