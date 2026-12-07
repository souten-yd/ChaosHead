'use strict';

const tidemantleImages={};
const tidemantleReady=Promise.all(Object.entries(tidemantleParts).map(async ([name,part])=>{
  const image=new Image();
  image.src=part.src;
  await image.decode();
  if(image.width!==part.size[0]||image.height!==part.size[1])throw Error('Invalid part: '+name);
  tidemantleImages[name]=image;
}));

function tidemantlePart(ctx,name,angle=0,stretch=1,dy=0) {
  const {origin,pivot}=tidemantleParts[name];
  ctx.save();
  ctx.translate(origin[0]+pivot[0],origin[1]+pivot[1]+dy);
  ctx.rotate(angle);
  ctx.scale(stretch,1);
  ctx.drawImage(tidemantleImages[name],-pivot[0],-pivot[1]);
  ctx.restore();
}

function drawTidemantle(ctx,x,y,scale,mode,seconds) {
  const phase=seconds%2.4/2.4;
  const charge=Math.sin(phase*Math.PI)**2;
  const reverse=mode==='special'?charge:0;
  const compress=mode==='finisher'?charge:0;
  const attack=mode==='attack'?charge:0;
  const pulse=mode==='move'?Math.sin(seconds*6):0;
  const hit=mode==='hit'?charge:0;
  const sink=mode==='death'?phase:0;
  ctx.save();
  ctx.translate(x-scale*(9*reverse+4*hit),y+scale*(3*pulse+6*reverse+7*sink));
  ctx.scale(scale,scale);
  ctx.globalAlpha*=1-sink;
  tidemantlePart(ctx,'mantle',.10*pulse-.14*reverse+.12*compress+.09*sink,1+.10*pulse-.18*compress+.13*attack);
  tidemantlePart(ctx,'rear_hoops',.035*pulse-.10*reverse+.06*compress,1,3*compress);
  tidemantlePart(ctx,'front_hoop',-.045*pulse+.14*reverse-.12*compress+.045*attack+.07*hit,1,2*compress);
  tidemantlePart(ctx,'chassis',-.075*hit+(mode==='victory'?.055*charge:0));
  ctx.restore();
}
