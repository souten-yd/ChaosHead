'use strict';

const periapsisImages = {};
const periapsisReady = Promise.all(Object.entries(periapsisParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  if (image.width !== part.size[0] || image.height !== part.size[1]) throw Error('Invalid part: ' + name);
  periapsisImages[name] = image;
}));

function drawPeriapsisPart(ctx,name,angle,shiftX=0) {
  const {origin,pivot}=periapsisParts[name];
  ctx.save();
  ctx.translate(origin[0]+pivot[0]+shiftX,origin[1]+pivot[1]);
  ctx.rotate(angle);
  ctx.drawImage(periapsisImages[name],-pivot[0],-pivot[1]);
  ctx.restore();
}

function drawPeriapsis(ctx,x,y,scale,mode,seconds,localEffects=true) {
  const phase=seconds%2.4/2.4;
  const wave=Math.sin(seconds*3);
  const charge=Math.sin(phase*Math.PI)**2;
  const thrust={rest:0,move:.13+wave*.04,attack:.06*charge,special:-.25*charge,finisher:.16*charge,hit:-.18*charge,death:-.2*phase,victory:.11*charge}[mode];
  const ring={rest:0,move:wave*.068,attack:charge*.12,special:-charge*.16,finisher:charge*.24,hit:-.13*charge,death:.22*phase,victory:.14*charge}[mode];
  const drift=mode==='special'?-11*charge:0;
  const hover=mode==='rest'?0:-3+wave*1.5-(mode==='special'?charge*5:0);
  ctx.save();
  ctx.translate(x+scale*drift,y+scale*hover);
  ctx.scale(scale,scale);
  if(mode==='death')ctx.globalAlpha*=1-phase;
  drawPeriapsisPart(ctx,'drive',thrust,2*Math.abs(thrust));
  drawPeriapsisPart(ctx,'ring',ring,-3*Math.abs(ring));
  drawPeriapsisPart(ctx,'chassis',0);
  if(localEffects&&(mode==='attack'||mode==='finisher')&&phase>.49&&phase<.87){
    const flash=Math.sin((phase-.49)/.38*Math.PI);
    ctx.save();
    ctx.globalAlpha*=flash;
    ctx.strokeStyle='#95e9f4';
    ctx.lineWidth=mode==='finisher'?3.5:1.7;
    ctx.beginPath();
    ctx.moveTo(245,131);
    ctx.lineTo(255+(mode==='finisher'?19:7)*flash,131);
    ctx.stroke();
    ctx.restore();
  }
  ctx.restore();
}
