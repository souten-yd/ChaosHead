'use strict';

const shearstitchImages = {};
const shearstitchReady = Promise.all(Object.entries(shearstitchParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  if (image.width !== part.size[0] || image.height !== part.size[1]) throw Error('Invalid part: ' + name);
  shearstitchImages[name] = image;
}));

function drawShearstitch(ctx,x,y,scale,mode,seconds) {
  const phase=seconds%2.4/2.4;
  const charge=Math.sin(phase*Math.PI)**2;
  const advance=mode==='attack'?charge:0;
  const split=mode==='special'?charge:0;
  const converge=mode==='finisher'?charge:0;
  const scatter=mode==='death'?phase:0;
  const recoil=mode==='hit'?charge:0;
  const glide=mode==='move'||mode==='victory';
  const movement=[
    [21*advance+29*converge-18*scatter, 12*split+8*scatter, .17*advance-.25*split],
    [27*advance+8*converge, -16*split, -.13*advance+.26*split],
    [-17*advance-26*converge+14*scatter, -22*split-8*scatter, -.21*advance+.12*converge],
  ];
  ctx.save();
  ctx.translate(x-recoil*scale*8,y);
  ctx.scale(scale,scale);
  ctx.globalAlpha*=1-scatter;
  for(const [i,name] of ['support','cutter','relay'].entries()){
    const {origin,pivot}=shearstitchParts[name];
    const [dx,dy,angle]=movement[i];
    const wave=glide?Math.sin(seconds*5-i*1.7):0;
    ctx.save();
    ctx.translate(origin[0]+pivot[0]+dx+wave*7,origin[1]+pivot[1]+dy+wave*9);
    ctx.rotate(angle+wave*.12+scatter*(i-1)*.32);
    ctx.drawImage(shearstitchImages[name],-pivot[0],-pivot[1]);
    ctx.restore();
  }
  ctx.restore();
}
