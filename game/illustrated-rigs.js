// Catalog IDs stay stable across saves and both versions of the battle engine.
const illustratedRigs = new Map([
  ...paintedBatchRigs,
  ['enemy-null-16', {...lacunaWardenRig, size:.23, altitude:8, stock:1, alternate:{4:'special',6:'finisher'}}],
  ['wildlife-44@100:boss', {...marrowSailRig, size:.23, altitude:4, stock:1, alternate:{4:'special',6:'finisher'}, placement:'wildlife-marrowsail'}],
  ['enemy-crystal-29@95:boss', {...obsidianSutureRig, size:.23, altitude:6, stock:4, alternate:{4:'special',5:'attack',6:'finisher'}, placement:'crystal-obsidiansuture'}],
  ['enemy-swarm-29@90:boss', {...broodSpliceRig, size:.23, altitude:5, stock:4, alternate:{4:'special',5:'attack',6:'finisher'}, placement:'swarm-broodsplice'}],
  ['ally-prism-11', {...garnetCantorRig, size:.23, altitude:8, stock:1, alternate:{4:'special',6:'finisher'}}],
  ['enemy-99@85:boss', {...faultlineRig, size:.23, altitude:4, stock:0, alternate:{4:'special',6:'finisher'}, placement:'human-faultline', beamPort:[232,139], beamColor:'#ffc58f'}],
  ['enemy-abyss-26@75:boss', {...choirVaultRig, size:.23, altitude:6, stock:1, alternate:{4:'special',6:'finisher'}, placement:'abyss-choirvault'}],
  ['enemy-iron-14', {...castleGateRig, size:.23, altitude:4, stock:4, alternate:{4:'special',5:'attack',6:'finisher'}}],
  ['ally-orbit-07', {...perigeeTridentRig, size:.23, altitude:8, stock:2, alternate:{4:'special',6:'finisher'}}],
  ['enemy-null-14', {...cassetteDiverRig, size:.23, altitude:9, stock:4, alternate:{4:'special',5:'attack',6:'finisher'}}],
  ['wildlife-12', {...flintKnotRig, size:.23, altitude:4, stock:3, alternate:{4:'special',6:'finisher'}}],
  ['enemy-crystal-13', {...brecciaSkateRig, size:.23, altitude:5, stock:3, alternate:{4:'special',6:'finisher'}}],
  ['enemy-swarm-13', {...censerNeedleRig, size:.23, altitude:7, stock:3, alternate:{4:'special',6:'finisher'}}],
  ['ally-verdant-12', {...graftRakerRig, size:.23, altitude:5, stock:2, alternate:{4:'special',6:'finisher'}}],
  ['enemy-abyss-12', {...hydrophoneKiteRig, size:.23, altitude:8, stock:2, alternate:{4:'special',6:'finisher'}}],
  ['enemy-iron-04@10:boss', {ready:kilnGateReady, draw:drawKilnGate, size:.25, altitude:4, stock:4, alternate:{3:'attack',5:'special',6:'finisher'}, placement:'iron-kilngate'}],
  ['ally-orbit-05', {ready:argosySkiffReady, draw:drawArgosySkiff, size:.23, altitude:7, stock:0, beamPort:[244,125], beamColor:'#9fe8ff', alternate:{4:'special',6:'finisher'}}],
  ['ally-prism-10', {ready:fresnelLatchReady, draw:drawFresnelLatch, size:.24, altitude:6, stock:0, beamPort:[181,87], beamColor:'#efbefc', alternate:{4:'special',6:'finisher'}}],
  ['ally-56', {ready:torsionMuleReady, draw:drawTorsionMule, size:.24, altitude:5, stock:0, alternate:{4:'special',6:'finisher'}}],
  ['wildlife-14', {ready:siltBellowsReady, draw:drawSiltBellows, size:.23, altitude:5, stock:3, alternate:{6:'finisher'}}],
  ['enemy-iron-13', {ready:crankRamReady, draw:drawCrankRam, size:.23, altitude:6, stock:3, alternate:{4:'special',6:'finisher'}}],
  ['enemy-crystal-12', {ready:cleaveArrayReady, draw:drawCleaveArray, size:.23, altitude:8, stock:2, alternate:{4:'special',6:'finisher'}}],
  ['enemy-swarm-12', {ready:spindleChoirReady, draw:drawSpindleChoir, size:.23, altitude:8, stock:2, alternate:{4:'special',6:'finisher'}}],
  ['enemy-null-10', {ready:sextantReady, draw:drawSextant, size:.23, altitude:5, stock:0, beamPort:[195,72], beamColor:"#d8adff", alternate:{4:'special',6:'finisher'}}],
  ['ally-55', {ready:snowRelayReady, draw:drawSnowRelay, size:0.24, altitude:5, stock:0, alternate:{4:'special',6:'finisher'}}],
  ['ally-orbit-06', {ready:needleEscortReady, draw:drawNeedleEscort, size:0.24, altitude:7, stock:1, alternate:{4:'special',6:'finisher'}}],
  ['enemy-swarm-08@20:boss', {ready:scarletArbiterReady, draw:drawScarletArbiter, size:.26, altitude:4, stock:3, alternate:{6:'finisher'}, placement:'swarm-scarletarbiter'}],
  ['enemy-abyss-00@5', {ready:skateGuardReady, draw:drawSkateGuard, size:.25, altitude:5, alternate:{4:'special',6:'finisher'}, stock:0, placement:'abyss-skateguard'}],
  ['enemy-crystal-11@25', {ready:crescentKeeperReady, draw:drawCrescentKeeper, size:.25, altitude:4, alternate:{4:'special',6:'finisher'}, stock:1, placement:'crystal-crescentkeeper'}],
  ['wildlife-21@30', {ready:clampThicketReady, draw:drawClampThicket, size:.25, altitude:4, alternate:{6:'finisher'}, stock:3, placement:'verdant-clampthicket'}],
  ['enemy-iron-21@31', {ready:forkSentinelReady, draw:drawForkSentinel, size:.25, altitude:5, alternate:{4:'special',6:'finisher'}, stock:1, placement:'prism-forksentinel', regular:true}],
  ['enemy-abyss-14@40', {ready:tidemantleReady, draw:drawTidemantle, size:.29, altitude:5, alternate:{4:'special',6:'finisher'}, stock:4, placement:'abyss-tidemantle', regular:true}],
  ['enemy-iron-15@45', {ready:talusReady, draw:drawTalus, size:.27, alternate:{4:'special',6:'finisher'}, stock:0, placement:'iron-talusrigger', regular:true}],
  ['enemy-iron-24@45', {ready:anvilwardenReady, draw:drawAnvilwarden, size:.26, altitude:4, alternate:{6:'finisher'}, stock:4, placement:'iron-anvilwarden'}],
  ['enemy-null-28@70', {ready:deadletterReady, draw:drawDeadletter, size:.30, alternate:{4:'special',6:'finisher'}, stock:3, placement:'null-deadletter'}],
  ['enemy-swarm-07@13', {ready:liftMasonReady, draw:drawLiftMason, size:.24, altitude:5, stock:2, alternate:{6:'finisher'}, placement:'swarm-liftmason', regular:true}],
  ['wildlife-22@37', {ready:echoWeaverReady, draw:drawEchoWeaver, size:.24, altitude:5, stock:3, alternate:{6:'finisher'}, placement:'wildlife-echoweaver', regular:true}],
  ['enemy-24@8', {ready:reedRunnerReady, draw:drawReedRunner, size:0.25, altitude:5, stock:1, alternate:{6:'finisher'}, placement:'human-reedrunner', regular:true}],
  ['enemy-47@64', {ready:reedRunnerReady, draw:drawReedRunner, size:0.25, altitude:5, stock:0, alternate:{6:'finisher'}, placement:'human-reedrunner', regular:true}],
  ['wildlife-08@9', {ready:reedstriderReady, draw:drawReedstrider, size:0.26, altitude:5, stock:3, alternate:{6:'finisher'}, placement:'wildlife-reedstrider', regular:true}],
  ['wildlife-17@16', {ready:stoneshovelReady, draw:drawStoneshovel, size:0.26, altitude:3, stock:0, alternate:{6:'finisher'}, placement:'wildlife-stoneshovel', regular:true}],
  ['enemy-swarm-08@20', {ready:gyromantisReady, draw:drawGyromantis, size:0.27, altitude:5, stock:3, alternate:{6:'finisher'}, placement:'swarm-gyromantis', regular:true}],
  ['enemy-null-18@42', {ready:parallaxReady, draw:drawParallax, size:0.25, altitude:6, stock:3, alternate:{6:'finisher'}, placement:'null-parallax', regular:true}],
  ['wildlife-37@72', {ready:ribbonrayReady, draw:drawRibbonray, size:0.27, altitude:5, stock:4, alternate:{6:'finisher'}, placement:'wildlife-ribbonray', regular:true}],
  ['enemy-abyss-17@61', {ready:coilWispReady, draw:drawCoilWisp, size:.24, altitude:6, stock:2, alternate:{6:'finisher'}, placement:'abyss-coilwisp', regular:true}],
  ['enemy-abyss-19@61', {ready:amberNettleReady, draw:drawAmberNettle, size:.24, altitude:6, stock:4, alternate:{6:'finisher'}, placement:'abyss-ambernettle', regular:true}],
  ['enemy-abyss-27@61', {ready:tailShuntReady, draw:drawTailShunt, size:.24, altitude:6, stock:2, alternate:{6:'finisher'}, placement:'abyss-tailshunt', regular:true}],
  ['wildlife-24@58', {ready:seamSerpentReady, draw:drawSeamSerpent, size:.24, altitude:5, stock:3, alternate:{6:'finisher'}, placement:'hybrid-seamserpent', regular:true}],
  ['wildlife-38@58', {ready:spanStalkerReady, draw:drawSpanStalker, size:.24, altitude:5, stock:4, alternate:{6:'finisher'}, placement:'hybrid-spanstalker', regular:true}],
  ['wildlife-33@58', {ready:spineCourierReady, draw:drawSpineCourier, size:.26, altitude:4, stock:4, alternate:{6:'finisher'}, placement:'hybrid-spinecourier', regular:true}],
  ['wildlife-29@51', {ready:archesPorterReady, draw:drawArchesPorter, size:.24, altitude:5, stock:3, alternate:{6:'finisher'}, placement:'hybrid-archesporter', regular:true}],
  ['wildlife-32@51', {ready:siltPistonReady, draw:drawSiltPiston, size:.24, altitude:5, stock:4, alternate:{6:'finisher'}, placement:'hybrid-siltpiston', regular:true}],
  ['wildlife-23@51', {ready:burrowTenderReady, draw:drawBurrowTender, size:.24, altitude:5, stock:3, alternate:{6:'finisher'}, placement:'hybrid-burrowtender', regular:true}],
  ['wildlife-28@44', {ready:reedPouchReady, draw:drawReedPouch, size:.24, altitude:5, stock:3, alternate:{6:'finisher'}, placement:'wildlife-reedpouch', regular:true}],
  ['wildlife-32@44', {ready:marshStiltReady, draw:drawMarshStilt, size:.24, altitude:5, stock:4, alternate:{6:'finisher'}, placement:'wildlife-marshstilt', regular:true}],
  ['wildlife-26@23', {ready:cliffPadReady, draw:drawCliffPad, size:.24, altitude:4, stock:3, alternate:{6:'finisher'}, placement:'wildlife-cliffpad', regular:true}],
  ['wildlife-27@23', {ready:canopyHingeReady, draw:drawCanopyHinge, size:.24, altitude:5, stock:3, alternate:{6:'finisher'}, placement:'verdant-canopyhinge', regular:true}],
  ['ally-54', {ready:switchSpanReady, draw:drawSwitchSpan, size:.24, altitude:5, stock:0, alternate:{4:'special',6:'finisher'}}],
  ['ally-orbit-04', {ready:hoistKiteReady, draw:drawHoistKite, size:.23, altitude:8, stock:4, alternate:{6:'finisher'}}],
  ['enemy-crystal-14@46', {ready:plumbTriadReady, draw:drawPlumbTriad, size:.24, altitude:5, stock:4, alternate:{6:'finisher'}, placement:'crystal-plumbtriad', regular:true}],
  ['ally-verdant-02', {ready:rootGripReady, draw:drawRootGrip, size:.24, altitude:5, stock:2, alternate:{4:'special',6:'finisher'}}],
  ['enemy-66@50', {ready:mantaScoutReady, draw:drawMantaScout, size:.26, altitude:8, stock:4, alternate:{4:'special',6:'finisher'}, placement:'orbit-mantascout', regular:true}],
  ['enemy-59@50', {ready:ringCordonReady, draw:drawRingCordon, size:.24, altitude:7, stock:0, alternate:{4:'special',6:'finisher'}, placement:'orbit-ringcordon', regular:true}],
  ['enemy-46@50', {ready:meridianRingReady, draw:drawMeridianRing, size:.23, altitude:6, stock:0, alternate:{4:'special',6:'finisher'}, placement:'human-meridianring'}],
  ['enemy-iron-29@80', {ready:kilnColossusReady, draw:drawKilnColossus, size:.24, altitude:6, stock:4, alternate:{6:'finisher'}, placement:'iron-kilncolossus'}],
  ['wildlife-46', {ready:duneKeelReady, draw:drawDuneKeel, size:.24, altitude:5, stock:5, alternate:{6:'finisher'}, placement:'wildlife-dunekeel'}],
  ['wildlife-48', {ready:dunePlowReady, draw:drawDunePlow, size:.24, altitude:5, stock:5, alternate:{6:'finisher'}, placement:'wildlife-duneplow'}],
  ['wildlife-47', {ready:wheelCoilReady, draw:drawWheelCoil, size:.25, altitude:4, stock:5, alternate:{6:'finisher'}, placement:'wildlife-wheelcoil'}],
  ['enemy-null-15', {ready:shardLedgerReady, draw:drawShardLedger, size:.25, altitude:8, stock:0, alternate:{4:'special',6:'finisher'}, placement:'null-shardledger'}],
  ['enemy-iron-10', {ready:hingeBulwarkReady, draw:drawHingeBulwark, size:.24, altitude:5, stock:0, alternate:{4:'special',6:'finisher'}, placement:'iron-hingebulwark'}],
  ['ally-verdant-04', {ready:clampThicketReady, draw:drawClampThicket, size:.25, altitude:4, stock:4, alternate:{6:'finisher'}}],
  ['ally-prism-05', {ready:forkSentinelReady, draw:drawForkSentinel, size:.25, altitude:5, stock:0, alternate:{4:'special',6:'finisher'}}],
  ['enemy-crystal-25', {ready:triPillarReady, draw:drawTriPillar, size:.25, altitude:6, stock:0, alternate:{4:'special',6:'finisher'}, placement:'crystal-tripillar'}],
  ['enemy-swarm-23', {ready:wingChoirReady, draw:drawWingChoir, size:.25, altitude:8, stock:3, alternate:{4:'special',6:'finisher'}, placement:'swarm-wingchoir'}],
  ['wildlife-40', {ready:pressureBellReady, draw:drawPressureBell, size:.25, altitude:7, stock:1, alternate:{4:'special',6:'finisher'}, placement:'abyss-pressurebell'}],
  ['enemy-28', {ready:wheelBailiffReady, draw:drawWheelBailiff, size:.26, altitude:5, stock:1, alternate:{4:'special',6:'finisher'}, placement:'human-wheelbailiff'}],
  ['enemy-abyss-18', {ready:skateGuardReady, draw:drawSkateGuard, size:.25, altitude:5, stock:3, alternate:{4:'special',6:'finisher'}}],
  ['enemy-crystal-29', {ready:crescentKeeperReady, draw:drawCrescentKeeper, size:.25, altitude:4, stock:4, alternate:{4:'special',6:'finisher'}}],
  ['enemy-null-05', {ready:parallaxReady, draw:drawParallax, size:.25, altitude:6, stock:0, alternate:{4:'special',6:'finisher'}}],
  ['hybrid-39', {ready:spineCourierReady, draw:drawSpineCourier, size:.26, altitude:4, stock:4, alternate:{6:'finisher'}}],
  ['wildlife-06', {ready:reedstriderReady, draw:drawReedstrider, size:.26, altitude:5, stock:3, alternate:{6:'finisher'}}],
  ['wildlife-09', {ready:stoneshovelReady, draw:drawStoneshovel, size:.26, altitude:3, stock:3, alternate:{6:'finisher'}}],
  ['ally-orbit-01', {ready:mantaScoutReady, draw:drawMantaScout, size:.26, altitude:8, stock:1, alternate:{4:'special',6:'finisher'}}],
  ['enemy-swarm-29', {ready:scarletArbiterReady, draw:drawScarletArbiter, size:.26, altitude:4, stock:4, alternate:{6:'finisher'}}],
  ['enemy-iron-29', {ready:anvilwardenReady, draw:drawAnvilwarden, size:.26, altitude:4, stock:4, alternate:{6:'finisher'}}],
  ['wildlife-07', {ready:ribbonrayReady, draw:drawRibbonray, size:.27, altitude:5, stock:3, alternate:{6:'finisher'}}],
  ['enemy-swarm-07', {ready:gyromantisReady, draw:drawGyromantis, size:.28, stock:2, alternate:{4:'special',6:'finisher'}}],
  ['ally-50', {ready:breakwaterReady, draw:drawBreakwater, size:.28, altitude:7, beamColor:'#d3e7ff', stock:0, alternate:{4:'special',6:'finisher'}}],
  ['ally-orbit-00', {ready:periapsisReady, draw:drawPeriapsis, size:.30, beamColor:'#95e9f4', stock:0, alternate:{4:'special',6:'finisher'}}],
  ['ally-verdant-00', {ready:rootlanternReady, draw:drawRootlantern, size:.27, beamColor:'#ffca73', stock:0, alternate:{4:'special',6:'finisher'}}],
  ['hybrid-38', {ready:annelidReady, draw:drawAnnelid, size:.27, stock:3}],
  ['enemy-swarm-02', {ready:shearstitchReady, draw:drawShearstitch, size:.28, altitude:7, alternate:{4:'special',6:'finisher'}}],
  ['enemy-iron-03', {ready:talusReady, draw:drawTalus, size:.27, alternate:{4:'special',6:'finisher'}}],
  ['enemy-crystal-08', {ready:cathedralReady, draw:drawCathedral, size:.30, alternate:{4:'special',6:'finisher'}}],
  ['enemy-abyss-05', {ready:tidemantleReady, draw:drawTidemantle, size:.29, altitude:5, alternate:{4:'special',6:'finisher'}}],
  ['enemy-null-04', {ready:deadletterReady, draw:drawDeadletter, size:.30, alternate:{4:'special',6:'finisher'}}],
  ['enemy-27', {ready:telltaleReady, draw:drawTelltale, size:.31}],
  ['wildlife-08', {ready:basaltbellReady, draw:drawBasaltbell, size:.31, alternate:{6:'finisher'}}],
]);
for (const [key, rig] of paintedBatchRigs) {
  if (illustratedRigs.get(key) !== rig) throw new Error("Conflicting painted rig for " + key);
}
const illustratedModes=['rest','move','attack','hit','death','victory','hit'];
for (const rig of illustratedRigs.values()) {
  rig.ready.then(()=>{rig.loaded=true;}).catch(()=>{rig.loaded=false;});
}

function illustratedRigFor(key,stage,boss) {
  const stageKey=key+'@'+stage;
  const variant=(boss && illustratedRigs.get(stageKey+':boss')) || illustratedRigs.get(stageKey);
  if(variant && Boolean(variant.regular)!==Boolean(boss))return variant;
  return illustratedRigs.get(key);
}

function drawPaintedEquipment(ctx, rig, unit, fighter, size, phase) {
  const [[wx, wy], [ax, ay], [fx, fy]] = rig.equipment;
  const point = (x, y) => [(x - 128) * size, (y - 154) * size];
  const armor = fighter.armor || 0;
  const frame = fighter.frame || 0;
  if (armor) {
    const [x, y] = point(ax, ay);
    ctx.fillStyle = '#263746';
    ctx.fillRect(x - 3 - armor, y - 2 - armor, 6 + 2 * armor, 4 + armor);
    ctx.fillStyle = '#9aafba';
    ctx.fillRect(x - 2 - armor, y - 2 - armor, 4 + 2 * armor, 1);
  }
  if (frame) {
    const [x, y] = point(fx, fy);
    ctx.fillStyle = '#233747';
    ctx.fillRect(x - 3, y - 1, 6 + frame, 4);
    ctx.fillStyle = '#80d5d0';
    for (let i = 0; i < frame; i++) ctx.fillRect(x - 2 + i * 3, y, 2, 1);
  }
  const weaponLevel = fighter.weaponLevel || 0;
  if (unit.kind !== 'organic' &&
      (weaponLevel || (fighter.attack !== rig.stock && !rig.alternate?.[fighter.attack]))) {
    const [x, y] = point(wx, wy);
    const recoil = fighter.state === 2 && phase > .45 && phase < .64 ? 2 : 0;
    ctx.drawImage(R.weapon(unit.palette, ATTACKS[fighter.attack], weaponLevel),
      x - 4 - recoil, y - 8, 24, 16);
  }
}

function drawIllustratedRig(ctx,unit,fighter,x,ground,phase,scale,time,targetX,stage) {
  const rig=illustratedRigFor(unit.key,stage,fighter.boss);
  const alternate=fighter.state===2?rig?.alternate?.[fighter.attack]:null;
  const mode=alternate||illustratedModes[fighter.state];
  if(!rig?.loaded||!mode)return false;
  if(!fighter.side&&!rig.equipment&&rig.stock!==undefined&&((fighter.attack!==rig.stock&&!rig.alternate?.[fighter.attack])||fighter.armor||fighter.frame||fighter.weaponLevel))return false;
  const size=rig.size*scale;
  const seconds=mode==='move'?time/1000:phase*2.4;
  ctx.save();
  ctx.translate(x,ground-(rig.altitude||0));
  // The originals face right. The shared kernel advances enemies to the left.
  ctx.scale(fighter.side?-1:1,1);
  rig.draw(ctx,-128*size,-154*size,size,mode,seconds,false);
  if(rig.equipment&&!fighter.side&&fighter.state!==4)drawPaintedEquipment(ctx,rig,unit,fighter,size,phase);
  ctx.restore();

  if (unit.key==='wildlife-08' && alternate && Number.isFinite(targetX) && phase>.50 && phase<.86) {
    const travel=(phase-.50)/.36;
    const cx=x+(targetX-x)*travel;
    ctx.save();
    ctx.globalAlpha*=1-travel;
    R.ring(ctx,cx,ground-7,4+travel*9,'#fac48a',1.5);
    R.ring(ctx,cx,ground-6,2+travel*5,'#9c5f43',1);
    ctx.restore();
  }
  if(unit.key==='enemy-abyss-05'&&fighter.state===2&&Number.isFinite(targetX)&&phase>.45&&phase<.8){
    const travel=(phase-.45)/.35;
    const center=x+(targetX-x)*travel;
    ctx.save();
    ctx.globalAlpha*=1-travel;
    R.ring(ctx,center,ground-18,3+travel*8,'#9fbfff',1.4);
    ctx.restore();
  }
  if(rig.equipment&&!fighter.side&&fighter.state===2&&Number.isFinite(targetX)){
    const [wx, wy] = rig.equipment[0];
    const sx = x + (wx - 128) * size;
    const sy = ground - (rig.altitude || 0) + (wy - 154) * size;
    if (phase >= .46 && phase < .64) {
      if (fighter.attack === 0 || fighter.attack === 5 || fighter.attack === 6)
        R.glowLine(ctx,sx,sy,targetX,ground-21,'#a9eaff',fighter.attack===5?3:2);
      else if (fighter.attack === 1)
        R.star(ctx,sx+11,sy,3,'#ffdca6');
      else if (fighter.attack === 2)
        R.glowLine(ctx,sx,sy-6,Math.min(sx+28,targetX),ground-18,'#b6f1ff',1.2);
    }
  }
  if(rig.beamColor&&fighter.state===2&&Number.isFinite(targetX)){
    if(rig.beamPort){
      if(fighter.attack===0&&phase>=.375&&phase<.75){
        const dir=fighter.side?-1:1;
        const [portX,portY]=rig.beamPort;
        const sx=x+dir*(portX-128)*size;
        const sy=ground-(rig.altitude||0)+(portY-154)*size;
        R.glowLine(ctx,sx,sy,targetX,ground-21,rig.beamColor,2);
      }
    }else if(phase>.49&&phase<.74&&fighter.attack!==4){
      R.glowLine(ctx,x+(fighter.side?-1:1)*116*size,ground-23*size,targetX,ground-21,rig.beamColor,alternate?4:2);
    }
  }
  return true;
}
