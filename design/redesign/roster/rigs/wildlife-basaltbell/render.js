'use strict';

const basaltbellImages = {};
const basaltbellReady = Promise.all(Object.entries(basaltbellParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  if (image.width !== part.size[0] || image.height !== part.size[1]) throw Error('Invalid part: ' + name);
  basaltbellImages[name] = image;
}));

function drawBasaltbellPart(ctx, name, angle, lift=0, shift=0) {
  const {origin, pivot} = basaltbellParts[name];
  ctx.save();
  ctx.translate(origin[0]+pivot[0]+shift, origin[1]+pivot[1]-lift);
  ctx.rotate(angle);
  ctx.drawImage(basaltbellImages[name], -pivot[0], -pivot[1]);
  ctx.restore();
}

function drawBasaltbell(ctx,x,y,scale,mode,seconds) {
  const phase=seconds%2.4/2.4;
  const gait=seconds*7;
  const flex=Math.sin(phase*Math.PI)**2;
  const windup=mode==='finisher'?Math.max(0,1-Math.abs(phase-.3)/.3):0;
  const impact=mode==='finisher'?Math.max(0,1-Math.abs(phase-.58)/.21):0;
  const dip=mode==='attack'?flex:impact*.75;
  const stagger=mode==='hit'?flex:0;
  ctx.save();
  ctx.translate(x+scale*(14*dip-5*stagger),y+scale*(5*dip+4*stagger-4*windup+(mode==='death'?6*phase:0)));
  ctx.scale(scale,scale);
  if(mode==='death')ctx.globalAlpha*=1-phase;
  drawBasaltbellPart(ctx,'tail',mode==='move'?.065*Math.sin(gait-.55):-.07*dip);
  for(const [index,name] of ['hindleg','middleleg','foreleg'].entries()){
    const stride=mode==='move'?Math.sin(gait+index*2.1):0;
    drawBasaltbellPart(ctx,name,.14*stride+(index-1)*dip*.06,Math.max(0,stride)*1.7);
  }
  drawBasaltbellPart(ctx,'chassis',0);
  const head=mode==='move'?.04*Math.sin(gait):.21*dip-.10*stagger-.22*windup+.15*impact+(mode==='death'?.19*phase:mode==='victory'?-.09*flex:0);
  // Keep the neck under the first shell plate as the crest pitches down.
  drawBasaltbellPart(ctx,'head',head,0,-7*dip-3*stagger-4*impact);
  ctx.restore();
}
