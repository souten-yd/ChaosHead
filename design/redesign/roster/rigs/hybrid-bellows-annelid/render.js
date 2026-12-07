'use strict';

const annelidImage = new Image();
annelidImage.src=typeof annelidEmbedded==='string'?annelidEmbedded:'../../sprites/hybrid-bellows-annelid.png';
const annelidReady=annelidImage.decode();

// The two outer spans hold the hard contact shoes. Only the intervening
// textured tissue deforms, with shared edges between neighboring spans.
const annelidCuts=[0,77,116,152,187,256];

function annelidOffsets(mode,seconds) {
  const phase=seconds%2.4/2.4;
  const action=Math.sin(Math.PI*phase)**2;
  if(mode==='move'){
    const front=Math.sin(Math.PI*Math.min(1,phase*2))*13;
    const rear=Math.sin(Math.PI*Math.max(0,phase*2-1))*12;
    return [rear,front];
  }
  if(mode==='attack')return [-3*action,Math.sin(phase*Math.PI*2)*-14];
  if(mode==='hit')return [-6*action,-14*action];
  if(mode==='death')return [8*phase,-10*phase];
  if(mode==='victory')return [-3*action,6*action];
  return [0,0];
}

function drawAnnelid(ctx,x,y,scale,mode,seconds) {
  const [rear,front]=annelidOffsets(mode,seconds);
  const offsets=[rear,rear,(rear*2+front)/3,(rear+front*2)/3,front,front];
  ctx.save();
  ctx.translate(x,y);
  ctx.scale(scale,scale);
  if(mode==='death')ctx.globalAlpha*=1-(seconds%2.4/2.4);
  // Round interior boundaries on the destination grid so downsampling
  // cannot leave a transparent column between adjoining spans.
  const edges=annelidCuts.map((cut,i)=>Math.round((cut+offsets[i])*scale)/scale);
  for(let i=0;i<annelidCuts.length-1;i++){
    const left=annelidCuts[i],sourceWidth=annelidCuts[i+1]-left;
    ctx.drawImage(annelidImage,left,0,sourceWidth,160,edges[i],0,edges[i+1]-edges[i],160);
  }
  ctx.restore();
}
