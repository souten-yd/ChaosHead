'use strict';

const deadletterImages={};
const deadletterReady=Promise.all(Object.entries(deadletterParts).map(async ([name,part])=>{
  const image=new Image();
  image.src=part.src;
  await image.decode();
  if(image.width!==part.size[0]||image.height!==part.size[1])throw Error('Invalid part: '+name);
  deadletterImages[name]=image;
}));

function deadletterPart(ctx,name,angle=0,dx=0,dy=0) {
  const {origin,pivot}=deadletterParts[name];
  ctx.save();
  ctx.translate(origin[0]+pivot[0]+dx,origin[1]+pivot[1]+dy);
  ctx.rotate(angle);
  ctx.drawImage(deadletterImages[name],-pivot[0],-pivot[1]);
  ctx.restore();
}

function drawDeadletter(ctx,x,y,scale,mode,seconds) {
  const phase=seconds%2.4/2.4;
  const charge=Math.sin(phase*Math.PI)**2;
  const stride=mode==='move'?Math.sin(seconds*7):0;
  const pulse=mode==='attack'?charge:0;
  const open=mode==='special'?charge:0;
  const seal=mode==='finisher'?charge:0;
  const hit=mode==='hit'?charge:0;
  const collapse=mode==='death'?phase:0;
  ctx.save();
  ctx.translate(x+scale*(5*pulse-3*hit),y+scale*(-2*Math.abs(stride)+6*collapse));
  ctx.scale(scale,scale);
  ctx.globalAlpha*=1-collapse;
  deadletterPart(ctx,'left_legs',-.16*stride+.12*open,0,Math.min(0,stride)*2);
  deadletterPart(ctx,'right_legs',-.16*stride-.12*open,0,-Math.max(0,stride)*2);
  deadletterPart(ctx,'left_shutter',-.22*open+.13*seal+.08*hit,-open*2,-seal*3);
  deadletterPart(ctx,'right_shutter',.22*open-.13*seal-.08*hit,open*2,seal*3);
  deadletterPart(ctx,'chassis',mode==='victory'?.052*charge:0);
  ctx.restore();
}
