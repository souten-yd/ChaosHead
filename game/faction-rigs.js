// This file is embedded with the shared Wildlife Lab renderers in a closure.
const mantis=wildlifeRange.find(unit=>unit.id==='wildlife-ridge-mantis');

return function drawFactionRig(context,unit,fighter,x,ground,phase,scale,time) {
  if(unit.key!=='wildlife-00'||!mantis)return false;
  const state=fighter.state;
  const mode=state===1?1:state===2?2:0;
  const pose=mode===2?Math.sin(phase*Math.PI)**2:0;
  const size=.36*scale;
  ctx=context;
  ctx.save();
  try {
    ctx.translate(x,ground-20*scale+(state===4?phase*14:0));
    ctx.scale(fighter.side?-size:size,size);
    if(state===3)ctx.rotate(-Math.sin(phase*Math.PI)*.2);
    if(state===4){
      ctx.rotate(phase*1.12);
      ctx.globalAlpha*=1-phase;
    }
    // Battle displacement is owned by the shared simulation. Pass only the
    // gait clock to the drawing and cancel the lab's side-to-side preview.
    const t=time/1000;
    if(mode===1)ctx.translate(-Math.sin(t*2)*44,0);
    rangeMantis(mantis,mode,t,phase,pose,true);
  } finally {
    ctx.restore();
    ctx=null;
  }
  return true;
};
