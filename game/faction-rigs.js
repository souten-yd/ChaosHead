// This file is embedded with the shared Wildlife Lab renderers in a closure.
const wildlifeById=new Map([...wildlife,...wildlifeRange].map(unit=>[unit.id,unit]));
const campaignRigs=new Map([
  ['wildlife-00',['wildlife-ridge-mantis',rangeMantis]],
  ['wildlife-02',['wildlife-scree',rangeScree]],
  ['wildlife-03',['wildlife-tidecup',rangeTidecup]],
  ['wildlife-04',['wildlife-flintback',flintback]],
  ['wildlife-05',['wildlife-mudhorn',rangeMud]],
  ['wildlife-06',['wildlife-shingle',rangeShingle]],
  ['wildlife-07',['wildlife-reed',rangeReed]],
  ['wildlife-10',['wildlife-salt-hare',rangeSaltHare]],
].map(([key,[id,draw]])=>[key,{unit:wildlifeById.get(id),draw}]));

return function drawFactionRig(context,unit,fighter,x,ground,phase,scale,time) {
  const rig=campaignRigs.get(unit.key);
  if(!rig?.unit)return false;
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
    // The shared simulation owns movement across the battlefield.
    rig.draw(rig.unit,mode,time/1000,phase,pose,true);
  } finally {
    ctx.restore();
    ctx=null;
  }
  return true;
};
