'use strict';

const cathedralImages={};
const cathedralReady=Promise.all(Object.entries(cathedralParts).map(async ([name,part])=>{
  const image=new Image();
  image.src=part.src;
  await image.decode();
  if(image.width!==part.size[0]||image.height!==part.size[1])throw Error('Invalid part: '+name);
  cathedralImages[name]=image;
}));

function cathedralPart(ctx,name,angle=0,dx=0,dy=0) {
  const {origin,pivot}=cathedralParts[name];
  ctx.save();
  ctx.translate(origin[0]+pivot[0]+dx,origin[1]+pivot[1]+dy);
  ctx.rotate(angle);
  ctx.drawImage(cathedralImages[name],-pivot[0],-pivot[1]);
  ctx.restore();
}

function drawCathedral(ctx,x,y,scale,mode,seconds) {
  const phase=seconds%2.4/2.4;
  const flex=Math.sin(phase*Math.PI)**2;
  const opening=mode==='special'?flex:0;
  const charge=mode==='finisher'?flex:0;
  const thrust=mode==='attack'?flex:0;
  const step=mode==='move'?seconds*8:0;
  const rock=mode==='hit'?flex:0;
  ctx.save();
  ctx.translate(x+scale*(8*thrust-4*rock),y+scale*(4*thrust+2*opening+(mode==='death'?7*phase:0)));
  ctx.scale(scale,scale);
  if(mode==='death')ctx.globalAlpha*=1-phase;
  for(const [index,name] of ['front_far','back_far','front_near','back_near'].entries()){
    const lift=mode==='move'?Math.sin(step+index*Math.PI/2):0;
    const spread=index%2===0?1:-1;
    cathedralPart(ctx,name,.13*lift-spread*.12*opening,spread*opening*2,-Math.max(0,lift)*1.5);
  }
  cathedralPart(ctx,'chassis');
  cathedralPart(ctx,'rear_shutter',-.24*opening-.14*charge-.08*rock,opening*2);
  cathedralPart(ctx,'tower',.10*thrust+.10*charge-.11*opening-.09*rock+(mode==='victory'?.08*flex:0),-charge*2);
  ctx.restore();
}
