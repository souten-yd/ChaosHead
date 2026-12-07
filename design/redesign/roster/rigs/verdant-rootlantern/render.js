'use strict';

const rootlanternImages={};
const rootlanternReady=Promise.all(Object.entries(rootlanternParts).map(async ([name,part])=>{
  const image=new Image();
  image.src=part.src;
  await image.decode();
  if(image.width!==part.size[0]||image.height!==part.size[1])throw Error('Invalid part: '+name);
  rootlanternImages[name]=image;
}));

function rootlanternPart(ctx,name,angle=0,dx=0,dy=0) {
  const {origin,pivot}=rootlanternParts[name];
  ctx.save();
  ctx.translate(origin[0]+pivot[0]+dx,origin[1]+pivot[1]+dy);
  ctx.rotate(angle);
  ctx.drawImage(rootlanternImages[name],-pivot[0],-pivot[1]);
  ctx.restore();
}

function drawRootlantern(ctx,x,y,scale,mode,seconds) {
  const phase=seconds%2.4/2.4;
  const flex=Math.sin(Math.PI*phase)**2;
  const burst=mode==='attack'?flex:0;
  const brace=mode==='special'?flex:0;
  const opening=mode==='finisher'?flex:0;
  const recoil=mode==='hit'?flex:0;
  const droop=mode==='death'?phase:0;
  ctx.save();
  ctx.translate(x-4*recoil*scale,y+(4*brace+7*droop)*scale);
  ctx.scale(scale,scale);
  ctx.globalAlpha*=1-droop;
  for(const [index,name] of ['hind_root','middle_root','fore_root'].entries()){
    const step=mode==='move'?Math.sin(seconds*7-index*2.1):0;
    rootlanternPart(ctx,name,step*.17+(index-1)*brace*.13,0,-Math.max(0,step)*2.3);
  }
  rootlanternPart(ctx,'chassis',-.055*recoil+(mode==='victory'?-.055*flex:0));
  rootlanternPart(ctx,'middle_leaf',-.18*opening+.13*brace-.055*burst,2*opening);
  rootlanternPart(ctx,'forward_leaf',-.31*opening+.15*brace-.17*burst,1.5*opening);
  ctx.restore();
}
