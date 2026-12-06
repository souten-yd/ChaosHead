/* Pixel-preserving hierarchical joints. Source sheets remain unchanged. */
const jointCache=new Map();
const jointMultiply=(a,b)=>[a[0]*b[0]+a[1]*b[3],a[0]*b[1]+a[1]*b[4],a[0]*b[2]+a[1]*b[5]+a[2],a[3]*b[0]+a[4]*b[3],a[3]*b[1]+a[4]*b[4],a[3]*b[2]+a[4]*b[5]+a[5]];
function jointRotation(p,angle){const a=angle*Math.PI/180,c=Math.cos(a),s=Math.sin(a),[x,y]=p;return [c,-s,x-c*x+s*y,s,c,y-s*x-c*y]}
function jointMotion(u,act,phase){const stateName=act[0].toUpperCase()+act.slice(1),clip=u.rig.clips.find(c=>c.name===stateName)||u.rig.clips[0],f=Math.min(clip.count-1,Math.floor(phase*clip.count)),t=f/Math.max(1,clip.count-1),cycle=Math.PI*2*f/(act==='move'?8:4);let root=[1,0,0,0,1,0];
if(act==='move')root=[1,0,0,0,1,-Math.round(Math.abs(Math.sin(cycle)))];
if(act==='hit')root=jointMultiply([1,0,-Math.round(Math.sin(t*Math.PI)*3),0,1,0],jointRotation([24,43],-Math.sin(t*Math.PI)*8));
if(act==='death')root=jointMultiply([1,0,t*4,0,1,t*5],jointRotation([24,43],t*62));
if(act==='victory')root=jointMultiply([1,0,0,0,1,-Math.abs(Math.sin(cycle))*2],jointRotation([24,43],Math.sin(cycle)*3));
const matrices=[];for(const p of u.rig.parts){let angle=0,sign=p.phase%2?-1:1,n=p.name;
if(act==='idle')angle=Math.sin(cycle)*1.5*sign;
if(act==='move'){if(n.includes('wheel'))angle=f*45;else if(n.includes('lower'))angle=Math.max(0,Math.sin(cycle)*sign)*30;else if(n.includes('leg'))angle=Math.sin(cycle)*22*sign;else if(n.includes('wing'))angle=Math.sin(cycle)*12;else angle=Math.sin(cycle)*7*sign}
if(act==='attack')angle=Math.sin(t*Math.PI)*(n.includes('arm')?-18:7)*sign;
if(act==='hit')angle=Math.sin(t*Math.PI)*10*sign;if(act==='death')angle=t*25*sign;if(act==='victory')angle=Math.sin(cycle)*(n.includes('arm')||n.includes('wing')?-12:5)*sign;
matrices.push(jointMultiply(p.parent>=0?matrices[p.parent]:root,jointRotation(p.pivot,angle)))}return {root,matrices};}
function jointLayers(u,lv){const key=u.key+'/'+lv+'/'+technology(u);if(jointCache.has(key))return jointCache.get(key);const source=rig(u,lv),body=surface(64,64),bg=body.getContext('2d');bg.drawImage(source,0,0);const parts=[];
function path(g,p){const [x,y,x2,y2]=p.region;g.beginPath();if(p.shape==='circle')g.ellipse((x+x2)/2+8,(y+y2)/2+8,Math.max(.5,(x2-x)/2),Math.max(.5,(y2-y)/2),0,0,Math.PI*2);else g.rect(x+8,y+8,x2-x+1,y2-y+1)}
for(const p of u.rig.parts){const canvas=surface(64,64),g=canvas.getContext('2d');g.save();path(g,p);g.clip();g.drawImage(source,0,0);g.restore();parts.push(canvas);bg.save();bg.globalCompositeOperation='destination-out';path(bg,p);bg.fill();bg.restore()}
for(const p of u.rig.parts)if(p.parent<0){bg.save();bg.beginPath();bg.arc(p.pivot[0]+8,p.pivot[1]+8,1.6,0,Math.PI*2);bg.clip();bg.drawImage(source,0,0);bg.restore()}
const result={body,parts};jointCache.set(key,result);return result;}
function drawArticulated(c,u,lv,act,phase){const layers=jointLayers(u,lv),motion=jointMotion(u,act,phase);function draw(image,m){c.save();c.transform(m[0],m[3],m[1],m[4],m[2],m[5]);c.drawImage(image,-8,-8);c.restore()}draw(layers.body,motion.root);layers.parts.forEach((image,i)=>draw(image,motion.matrices[i]));let matrix=motion.root;
u.rig.parts.forEach((part,i)=>{const [x,y,x2,y2]=part.region,[px,py]=u.sockets.weapon;if((part.name.includes('arm')||part.name.includes('turret'))&&px>=x&&px<=x2&&py>=y&&py<=y2)matrix=motion.matrices[i]});const [x,y]=u.sockets.weapon;return [matrix[0]*x+matrix[1]*y+matrix[2],matrix[3]*x+matrix[4]*y+matrix[5]];}
