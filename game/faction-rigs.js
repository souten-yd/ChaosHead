// This file is embedded with the shared Wildlife Lab renderers in a closure.
// 2026-12-08: Codex's faction rigs are OFF by default (flat single-colour shapes, lower quality than the original 48x48 core art).
// Everything below is kept; flip this one switch (or call drawFactionRig.setEnabled(true)) to bring them back.
let factionRigsEnabled=false;
const unitsById=new Map([...wildlife,...wildlifeRange,...wildlifeCommand,...swarm,...nullMachines,...nullService,...nullCommand,...nullFrontier,...iron,...ironService,...ironCommand,...ironForge,...crystal,...crystalService,...crystalCommand,...crystalFaults,...abyss,...abyssService,...abyssCommand,...abyssHadal,...humanEnemy,...armyService,...armyCommand].map(unit=>[unit.id,unit]));
function drawSwarmBattle(unit,mode,t,phase,_pose,_battle,attack,showEffects) {
  drawSwarm(unit,mode,t,phase,attack,showEffects);
}

function crystalWalkerBattle(unit,mode,t,phase,_pose,battle) {
  crystalWalker(unit,mode,phase,t,battle);
}
function crystalMirrorsBattle(unit,mode,t,phase,_pose,battle) {
  crystalMirrors(unit,mode,phase,t,battle);
}
function crystalStrataBattle(unit,mode,t,phase,_pose,battle) {
  crystalStrata(unit,mode,phase,t,battle);
}

function drawAbyssBattle(unit,mode,t,phase) {
  drawAbyss(ctx,unit,mode,t,phase);
}

const campaignRigs=new Map([
  ['wildlife-00',['wildlife-ridge-mantis',rangeMantis]],
  ['wildlife-02',['wildlife-scree',rangeScree]],
  ['wildlife-03',['wildlife-tidecup',rangeTidecup]],
  ['wildlife-04',['wildlife-flintback',flintback]],
  ['wildlife-05',['wildlife-mudhorn',rangeMud]],
  ['wildlife-06',['wildlife-shingle',rangeShingle]],
  ['wildlife-07',['wildlife-reed',rangeReed]],
  ['wildlife-08',['wildlife-cragcrab',wildBossCrab]],
  ['wildlife-10',['wildlife-salt-hare',rangeSaltHare]],
  ['wildlife-15',['wildlife-thermal-kite',rangeKite,12]],
  ['wildlife-16',['wildlife-bladder-ray',rangeRay,13]],
  ['wildlife-25',['wildlife-longjaw',wildBossDragon]],
  ['wildlife-31',['wildlife-gorge-colony',wildBossColony]],
  ['wildlife-48',['wildlife-cloudmanta',wildBossCloudmanta,16]],
  ['wildlife-40',['wildlife-sail-polyp',rangePolyp,18]],
  ['enemy-swarm-00',['swarm-meridian',drawSwarmBattle,9]],
  ['enemy-swarm-01',['swarm-stitch',drawSwarmBattle,8]],
  ['enemy-swarm-02',['swarm-spool',drawSwarmBattle]],
  ['enemy-swarm-03',['swarm-delta',drawSwarmBattle]],
  ['enemy-swarm-04',['swarm-portcullis',drawSwarmBattle,6]],
  ['enemy-swarm-05',['swarm-skiff',drawSwarmBattle,8]],
  ['enemy-swarm-06',['swarm-chevron',drawSwarmBattle,10]],
  ['enemy-swarm-07',['swarm-latch',drawSwarmBattle]],
  ['enemy-swarm-08',['swarm-caisson',drawSwarmBattle]],
  ['enemy-swarm-09',['swarm-bellows',drawSwarmBattle]],
  ['enemy-swarm-10',['swarm-shuttle',drawSwarmBattle,8]],
  ['enemy-swarm-11',['swarm-sieve',drawSwarmBattle,7]],
  ['enemy-swarm-12',['swarm-crib',drawSwarmBattle]],
  ['enemy-swarm-13',['swarm-stepwell',drawSwarmBattle]],
  ['enemy-swarm-14',['swarm-bastion',drawSwarmBattle]],
  ['enemy-swarm-15',['swarm-kestrel',drawSwarmBattle,9]],
  ['enemy-swarm-16',['swarm-raft',drawSwarmBattle]],
  ['enemy-swarm-18',['swarm-roller-bridge',drawSwarmBattle]],
  ['enemy-swarm-20',['swarm-lantern',drawSwarmBattle,6]],
  ['enemy-swarm-21',['swarm-palisade',drawSwarmBattle]],
  ['enemy-swarm-22',['swarm-asterism',drawSwarmBattle,12]],
  ['enemy-swarm-24',['swarm-loom',drawSwarmBattle,9]],
  ['enemy-swarm-25',['swarm-plumb',drawSwarmBattle,11]],
  ['enemy-swarm-29',['swarm-weir',drawSwarmBattle,13]],
  ['enemy-swarm-17',['swarm-caliper',drawSwarmBattle,0]],
  ['enemy-swarm-19',['swarm-ferry',drawSwarmBattle,8]],
  ['enemy-swarm-23',['swarm-trebuchet',drawSwarmBattle,0]],
  ['enemy-swarm-26',['swarm-honeycomb',drawSwarmBattle,7]],
  ['enemy-swarm-27',['swarm-outrigger',drawSwarmBattle,10]],
  ['enemy-swarm-28',['swarm-tumbler',drawSwarmBattle,5]],
  ['enemy-null-00',['null-address',nullAddress,10]],
  ['enemy-null-01',['null-indexer',serviceNullIndex,8]],
  ['enemy-null-02',['null-switchframe',nullCommandSwitchframe,4]],
  ['enemy-null-03',['null-shutter',serviceNullShutter,0]],
  ['enemy-null-04',['null-patch',serviceNullPatch,4]],
  ['enemy-null-05',['null-cipher',nullCommandCipher,9]],
  ['enemy-null-06',['null-echo',serviceNullEcho,9]],
  ['enemy-null-07',['null-cursor',serviceNullFork,0]],
  ['enemy-null-08',['null-parity',nullCommandParity,0]],
  ['enemy-null-09',['null-router',nullCommandRouter,4]],
  ['enemy-null-10',['null-gimbal',serviceNullGimbal,9]],
  ['enemy-null-12',['null-prune',serviceNullPrune,0]],
  ['enemy-null-11',['null-keychain',nullCommandKeychain,9]],
  ['enemy-null-13',['null-ratchet',serviceNullRatchet,0]],
  ['enemy-null-14',['null-fold',serviceNullFold,2]],
  ['enemy-null-15',['null-rootvault',nullCommandVault,11]],
  ['enemy-null-16',['null-quarantine',nullCommandQuarantine,9]],
  ['enemy-null-17',['null-waymark',serviceNullMarker,5]],
  ['enemy-null-18',['null-checksum',nullCommandStilt,0]],
  ['enemy-null-19',['null-capstan',serviceNullCapstan,0]],
  ['enemy-null-20',['null-offset',nullOffset,8]],
  ['enemy-null-21',['null-sluice',nullSluice,6]],
  ['enemy-null-22',['null-dovetail',nullFrontierPose,0]],
  ['enemy-null-23',['null-keystone',nullFrontierPose,0]],
  ['enemy-null-24',['null-louver',nullFrontierPose,7]],
  ['enemy-null-25',['null-platen',nullFrontierPose,0]],
  ['enemy-null-26',['null-ferrule',nullFrontierPose,7]],
  ['enemy-null-27',['null-pantograph',nullFrontierPose,0]],
  ['enemy-null-28',['null-escapement',nullFrontierPose,0]],
  ['enemy-null-29',['null-citadel',nullFrontierPose,11]],
  ['enemy-iron-00',['iron-foundry',drawFoundry,0]],
  ['enemy-iron-01',['iron-gauge',drawCrawler,0]],
  ['enemy-iron-02',['iron-cutter',ironCutter,0]],
  ['enemy-iron-03',['iron-castor',ironBalance,0]],
  ['enemy-iron-04',['iron-truss',commandTruss,0]],
  ['enemy-iron-05',['iron-rack',ironRack,8]],
  ['enemy-iron-06',['iron-riveter',ironRiveter,0]],
  ['enemy-iron-07',['iron-tension',ironTension,0]],
  ['enemy-iron-08',['iron-slag',ironSlag,0]],
  ['enemy-iron-09',['iron-shear',commandShear,0]],
  ['enemy-iron-10',['iron-keelrail',ironMaglev,12]],
  ['enemy-iron-11',['iron-bogie',commandBogie,0]],
  ['enemy-iron-12',['iron-punch',ironPress,0]],
  ['enemy-iron-13',['iron-reclaimer',drawReclaimer,0]],
  ['enemy-iron-14',['iron-rollingmill',commandRollingMill,0]],
  ['enemy-iron-15',['iron-converter',commandConverter,0]],
  ['enemy-iron-20',['iron-gantry',commandGantry,0]],
  ['enemy-iron-21',['iron-indexer',commandIndexer,0]],
  ['enemy-iron-22',['iron-straddle',commandStraddle,0]],
  ['enemy-iron-16',['iron-crank',ironForgePose]],
  ['enemy-iron-17',['iron-ratchetjaw',ironForgePose]],
  ['enemy-iron-18',['iron-hopper',ironForgePose]],
  ['enemy-iron-19',['iron-ladle',ironForgePose]],
  ['enemy-iron-23',['iron-rollercouple',ironForgePose]],
  ['enemy-iron-24',['iron-screwjack',ironForgePose]],
  ['enemy-iron-25',['iron-sinter',ironForgePose]],
  ['enemy-iron-26',['iron-shunt',ironForgePose]],
  ['enemy-iron-27',['iron-scissor',ironForgePose]],
  ['enemy-iron-28',['iron-forgepress',ironForgePose]],
  ['enemy-iron-29',['iron-blastkeep',ironForgePose]],
  ['enemy-crystal-00',['crystal-stratum',crystalStrataBattle,0]],
  ['enemy-crystal-01',['crystal-palimpsest',crystalWalkerBattle,0]],
  ['enemy-crystal-02',['crystal-cleaver',serviceCrystalBlade,0]],
  ['enemy-crystal-03',['crystal-rosette',serviceCrystalRosette,0]],
  ['enemy-crystal-04',['crystal-ravelin',ravelin,2]],
  ['enemy-crystal-05',['crystal-catenary',serviceCrystalTrain,9]],
  ['enemy-crystal-06',['crystal-louver',serviceCrystalShutters,0]],
  ['enemy-crystal-07',['crystal-arch',serviceCrystalArch,2]],
  ['enemy-crystal-08',['crystal-moirage',crystalMirrorsBattle,11]],
  ['enemy-crystal-09',['crystal-spindle',serviceCrystalSpindle,12]],
  ['enemy-crystal-10',['crystal-keystone',serviceCrystalKeystone,0]],
  ['enemy-crystal-11',['crystal-archive',tessera,10]],
  ['enemy-crystal-12',['crystal-gaugefork',serviceCrystalGaugefork,0]],
  ['enemy-crystal-13',['crystal-sill',serviceCrystalSill,7]],
  ['enemy-crystal-14',['crystal-geode',geode,0]],
  ['enemy-crystal-15',['crystal-mantle',mantle,0]],
  ['enemy-crystal-16',['crystal-anticline',anticline,0]],
  ['enemy-crystal-17',['crystal-terrace',terrace,0]],
  ['enemy-crystal-18',['crystal-dovetail',dovetail,0]],
  ['enemy-crystal-19',['crystal-caryatid',caryatid,0]],
  ['enemy-crystal-20',['crystal-isocline',crystalFaultPose,0]],
  ['enemy-crystal-21',['crystal-bipyramid',crystalFaultPose,12]],
  ['enemy-crystal-22',['crystal-lamella',crystalFaultPose,6]],
  ['enemy-crystal-23',['crystal-twinhinge',crystalFaultPose,0]],
  ['enemy-crystal-24',['crystal-cleavage',crystalFaultPose,0]],
  ['enemy-crystal-25',['crystal-facetweave',crystalFaultPose,8]],
  ['enemy-crystal-26',['crystal-outrigger',crystalFaultPose,0]],
  ['enemy-crystal-27',['crystal-mosaicroot',crystalFaultPose,0]],
  ['enemy-crystal-28',['crystal-petalwheel',crystalFaultPose,0]],
  ['enemy-crystal-29',['crystal-caustic',crystalFaultPose,13]],
  ['enemy-abyss-00',['abyss-vent',drawAbyssBattle,11]],
  ['enemy-abyss-01',['abyss-siphon',drawAbyssBattle,8]],
  ['enemy-abyss-02',['abyss-tether',depthTether,6]],
  ['enemy-abyss-03',['abyss-urchin',depthSphere,0]],
  ['enemy-abyss-04',['abyss-limpet',commandLimpet,0]],
  ['enemy-abyss-05',['abyss-plummet',depthPlummet,10]],
  ['enemy-abyss-06',['abyss-ray',depthRay,10]],
  ['enemy-abyss-07',['abyss-silt',depthSilt,0]],
  ['enemy-abyss-08',['abyss-crawler',commandCrawler,0]],
  ['enemy-abyss-09',['abyss-loop',depthLoop,9]],
  ['enemy-abyss-10',['abyss-valve',depthValve,9]],
  ['enemy-abyss-11',['abyss-bellows',commandBellows,8]],
  ['enemy-abyss-12',['abyss-brine',depthBrine,8]],
  ['enemy-abyss-13',['abyss-seastilt',commandSeaStilt,0]],
  ['enemy-abyss-14',['abyss-capstan',commandCapstan,0]],
  ['enemy-abyss-15',['abyss-thermocline',commandStratified,12]],
  ['enemy-abyss-16',['abyss-lock',commandPressureLock,10]],
  ['enemy-abyss-18',['abyss-bathy',drawAbyssBattle,11]],
  ['enemy-abyss-21',['abyss-peristaltic',commandPeristaltic,10]],
  ['enemy-abyss-17',['abyss-keel',abyssHadalPose,7]],
  ['enemy-abyss-19',['abyss-blister',abyssHadalPose,0]],
  ['enemy-abyss-20',['abyss-auger',abyssHadalPose,8]],
  ['enemy-abyss-22',['abyss-tubeworm',abyssHadalPose,0]],
  ['enemy-abyss-23',['abyss-ballast',abyssHadalPose,9]],
  ['enemy-abyss-24',['abyss-clamshell',abyssHadalPose,4]],
  ['enemy-abyss-25',['abyss-membranefan',abyssHadalPose,10]],
  ['enemy-abyss-26',['abyss-ventricle',abyssHadalPose,9]],
  ['enemy-abyss-27',['abyss-limbnet',abyssHadalPose,0]],
  ['enemy-abyss-28',['abyss-pumpingheel',abyssHadalPose,0]],
  ['enemy-abyss-29',['abyss-hadalheart',abyssHadalPose,10]],
  ['enemy-07',['army-checkpoint',drawShield,0]],
  ['enemy-08',['army-arcwheel',armyArcwheel,0]],
  ['enemy-09',['army-bollard',armyBollard,0]],
  ['enemy-12',['army-lockdown',drawTripod,0]],
  ['enemy-13',['army-fencepost',armyFence,0]],
  ['enemy-14',['army-bulkhead',blockadeDoors,0]],
  ['enemy-15',['army-overwatch',armyWatch,9]],
  ['enemy-18',['army-shunt',drawRail,0]],
  ['enemy-19',['army-visor',armyVisor,0]],
  ['enemy-20',['army-coupler',armyCoupler,0]],
  ['enemy-23',['army-citadel',blockadeCitadel,0]],
  ['enemy-24',['army-echelon',blockadeColumn,0]],
  ['enemy-25',['army-traverse',armyTraverse,9]],
  ['enemy-26',['army-buttress',armyBolt,0]],
  ['enemy-28',['army-redoubt',blockadeRedoubt,0]],
  ['enemy-30',['army-anchor',blockadeAnchors,0]],
  ['enemy-31',['army-pincer',blockadePincer,0]],
].map(([key,[id,draw,altitude=0]])=>[key,{unit:unitsById.get(id),draw,altitude}]));

function drawFactionRig(context,unit,fighter,x,ground,phase,scale,time,targetX) {
  if(!factionRigsEnabled)return false;
  const rig=campaignRigs.get(unit.key);
  if(!rig?.unit)return false;
  const state=fighter.state;
  const mode=state===1?1:state===2?fighter.attack===4?3:fighter.attack>=5?4:2:0;
  const pose=mode>=2?Math.sin(phase*Math.PI)**2:0;
  const size=.36*scale;
  const y=ground-20*scale-rig.altitude*(state===4?1-phase:1);
  const previousIronEffects=ironEffects;
  const previousCrystalEffects=crystalEffects;
  const previousAbyssEffects=abyssEffects;
  const previousHumanEffects=humanEffects;
  ironEffects=crystalEffects=abyssEffects=humanEffects=Number.isFinite(targetX);
  ctx=context;
  ctx.save();
  try {
    ctx.translate(x,y+(state===4?phase*14:0));
    ctx.scale(fighter.side?-size:size,size);
    if(state===3)ctx.rotate(-Math.sin(phase*Math.PI)*.2);
    if(state===4){
      ctx.rotate(phase*1.12);
      ctx.globalAlpha*=1-phase;
    }
    // The shared simulation owns movement across the battlefield.
    rig.draw(rig.unit,mode,time/1000,phase,pose,true,fighter.attack,Number.isFinite(targetX));
  } finally {
    ctx.restore();
    ctx=null;
    ironEffects=previousIronEffects;
    crystalEffects=previousCrystalEffects;
    abyssEffects=previousAbyssEffects;
    humanEffects=previousHumanEffects;
  }
  if(mode===2&&fighter.attack===0&&rig.altitude&&Number.isFinite(targetX)&&phase>.36&&phase<.7){
    const reach=Math.min(Math.abs(targetX-x),220);
    const direction=fighter.side?-1:1;
    const wave=(phase-.36)/.34;
    for(let i=0;i<3;i++){
      const progress=wave-i*.14;
      if(progress<=0)continue;
      const center=x+reach*progress*direction;
      R.ring(context,center,y+(ground-23-y)*progress,2+i*2,rig.unit.colors[2],1.5);
    }
  }
  return true;
}
drawFactionRig.has=key=>factionRigsEnabled&&Boolean(campaignRigs.get(key)?.unit);
drawFactionRig.setEnabled=value=>{factionRigsEnabled=Boolean(value)};
Object.defineProperty(drawFactionRig,'enabled',{get:()=>factionRigsEnabled});
return drawFactionRig;
