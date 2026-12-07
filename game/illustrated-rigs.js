// Catalog IDs stay stable across saves and both versions of the battle engine.
const illustratedRigs = new Map([
  ['hybrid-38', {ready:annelidReady, draw:drawAnnelid, size:.27}],
  ['enemy-27', {ready:telltaleReady, draw:drawTelltale, size:.31}],
  ['wildlife-08', {ready:basaltbellReady, draw:drawBasaltbell, size:.31}],
]);
const illustratedModes=['rest','move','attack','hit','death','victory','hit'];
for (const rig of illustratedRigs.values()) {
  rig.ready.then(()=>{rig.loaded=true;}).catch(()=>{rig.loaded=false;});
}

function drawIllustratedRig(ctx,unit,fighter,x,ground,phase,scale,time,targetX) {
  const rig=illustratedRigs.get(unit.key);
  const mode=illustratedModes[fighter.state];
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

  if (fighter.state===2 && fighter.attack===6 && phase>.42 && phase<.76) {
    const travel=(phase-.42)/.34;
    const cx=x+(targetX-x)*travel;
    R.ring(ctx,cx,ground-7,4+travel*7,'#fac48a',1.5);
  }
  return true;
}
