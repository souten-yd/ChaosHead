// Catalog IDs stay stable across saves and both versions of the battle engine.
const illustratedRigs = new Map([
  ['hybrid-38', {ready:annelidReady, draw:drawAnnelid, size:.27}],
  ['enemy-27', {ready:telltaleReady, draw:drawTelltale, size:.31}],
  ['wildlife-08', {ready:basaltbellReady, draw:drawBasaltbell, size:.31, finisher:true}],
]);
const illustratedModes=['rest','move','attack','hit','death','victory','hit'];
for (const rig of illustratedRigs.values()) {
  rig.ready.then(()=>{rig.loaded=true;}).catch(()=>{rig.loaded=false;});
}

function drawIllustratedRig(ctx,unit,fighter,x,ground,phase,scale,time,targetX) {
  const rig=illustratedRigs.get(unit.key);
  const finisher=rig?.finisher&&fighter.state===2&&fighter.attack===6;
  const mode=finisher?'finisher':illustratedModes[fighter.state];
  if(!rig?.loaded||!mode)return false;
  if(unit.key==='hybrid-38'&&(fighter.attack!==3||fighter.armor||fighter.frame||fighter.weaponLevel))return false;
  const size=rig.size*scale;
  const seconds=mode==='move'?time/1000:phase*2.4;
  ctx.save();
  ctx.translate(x,ground);
  // The originals face right. The shared kernel advances enemies to the left.
  ctx.scale(fighter.side?-1:1,1);
  rig.draw(ctx,-128*size,-154*size,size,mode,seconds);
  ctx.restore();

  if (finisher && Number.isFinite(targetX) && phase>.50 && phase<.86) {
    const travel=(phase-.50)/.36;
    const cx=x+(targetX-x)*travel;
    ctx.save();
    ctx.globalAlpha*=1-travel;
    R.ring(ctx,cx,ground-7,4+travel*9,'#fac48a',1.5);
    R.ring(ctx,cx,ground-6,2+travel*5,'#9c5f43',1);
    ctx.restore();
  }
  return true;
}
