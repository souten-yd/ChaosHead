'use strict';

const breakwaterImages={};
const breakwaterReady=Promise.all(Object.entries(breakwaterParts).map(async ([name,part])=>{
  const image=new Image();
  image.src=part.src;
  await image.decode();
  if(image.width!==part.size[0]||image.height!==part.size[1])throw Error('Invalid part: '+name);
  breakwaterImages[name]=image;
}));

function breakwaterPart(ctx,name,angle=0) {
  const {origin,pivot}=breakwaterParts[name];
  ctx.save();
  ctx.translate(origin[0]+pivot[0],origin[1]+pivot[1]);
  ctx.rotate(angle);
  ctx.drawImage(breakwaterImages[name],-pivot[0],-pivot[1]);
  ctx.restore();
}

function drawBreakwater(ctx,x,y,scale,mode,seconds) {
  const phase=seconds%2.4/2.4;
  const flex=Math.sin(Math.PI*phase)**2;
  const glide=mode==='move'?Math.sin(seconds*4):0;
  const aim=mode==='attack'?flex:0;
  const brake=mode==='special'?flex:0;
  const shield=mode==='finisher'?flex:0;
  const hit=mode==='hit'?flex:0;
  const sink=mode==='death'?phase:0;
  ctx.save();
  ctx.translate(x+scale*(-4*hit-7*brake),y+scale*(glide*2+2*brake+5*sink));
  ctx.scale(scale,scale);
  ctx.globalAlpha*=1-sink;
  breakwaterPart(ctx,'rear_fan',.13*glide-.24*brake+.19*shield+.11*sink);
  breakwaterPart(ctx,'fore_fan',.1*glide-.16*brake+.12*shield-.08*sink);
  breakwaterPart(ctx,'ramp',-.13*aim+.09*brake-.36*shield-.16*hit+.065*sink-(mode==='victory'?.18*flex:0));
  breakwaterPart(ctx,'chassis',-.04*hit);
  ctx.restore();
}
