'use strict';
const select = document.querySelector('#unit');
const controls = document.querySelector('#moves');
const ctx = document.querySelector('canvas').getContext('2d');
const tau = Math.PI * 2;
let mode = 0;
let started = 0;

const factions = [['オービット', [...orbit, ...orbitService, ...orbitCommand]], ['アビス', [...abyss, ...abyssService, ...abyssCommand, ...abyssHadal]], ['クリスタル', [...crystal, ...crystalService, ...crystalCommand, ...crystalFaults]], ['アイアン', [...iron, ...ironService, ...ironCommand, ...ironForge]], ['スウォーム', swarm], ['ヌル', [...nullMachines, ...nullService, ...nullCommand, ...nullFrontier]], ['ヴァーダント', [...verdant, ...verdantService, ...verdantCommand]], ['プリズム', [...prism, ...prismService, ...prismCommand]], ['ハイブリッド', [...hybrid, ...hybridService, ...hybridCommand]], ['原生生物', [...wildlife, ...wildlifeRange, ...wildlifeCommand]], ['人類連合', [...humanAlly, ...coalitionService, ...coalitionCommand]], ['敵対人類軍', [...humanEnemy, ...armyService, ...armyCommand]]];
const units = factions.flatMap(([, units]) => units);
for (const [label, faction] of factions) {
  const group = document.createElement('optgroup');
  group.label = label;
  for (const unit of faction) group.append(new Option(`${unit.rank} · ${unit.name}`, unit.id));
  select.append(group);
}

function chooseMode(index) {
  mode = index;
  started = performance.now();
  [...controls.children].forEach((button, i) => button.setAttribute('aria-pressed', i === mode));
}

function selectUnit() {
  const unit = units[select.selectedIndex];
  document.querySelector('#origin').textContent = `${unit.mobility} — ${unit.origin}`;
  const labels = ['待機', '移動', ...unit.weapons];
  controls.replaceChildren(...labels.map((label, index) => {
    const button = document.createElement('button');
    button.textContent = label;
    button.onclick = () => chooseMode(index);
    return button;
  }));
  chooseMode(0);
}
select.onchange = selectUnit;
selectUnit();

function limb(joint, angle, bend, width, accent, frame, light) {
  ctx.save();
  ctx.translate(joint.x, joint.y);
  ctx.rotate(angle);
  for (const [index, length] of joint.links.entries()) {
    if (index) ctx.rotate(bend * (index === 1 ? 1 : -0.75));
    const girth = width * (1 - index * 0.18);
    plate([[0,-girth],[length*.67,-girth],[length,-girth*.4],[length,girth*.4],[4,girth]], frame, accent);
    ctx.fillStyle = light;
    ctx.fillRect(0,-2,5,4);
    ctx.translate(length, 0);
  }
  const muzzle = ctx.getTransform().transformPoint({x:0,y:0});
  ctx.restore();
  return muzzle;
}

function hull(model, accent, frame, light) {
  if (model === 'keel') {
    plate([[-47,0],[-25,-18],[27,-12],[47,0],[27,12],[-25,18]],frame,accent);
    plate([[-8,-7],[29,0],[-8,7],[-17,0]],accent,light);
  } else if (model === 'cradle') {
    plate([[-36,-17],[27,-22],[38,-10],[38,14],[24,21],[-36,17]],frame,accent);
    for (const y of [-11, 2]) plate([[-22,y],[27,y],[21,y+7],[-25,y+7]],accent,light);
  } else {
    ctx.strokeStyle = accent;
    ctx.lineWidth = 5;
    ctx.beginPath();
    ctx.ellipse(0,0,35,24,0,0,tau);
    ctx.stroke();
    plate([[-18,0],[0,-15],[18,0],[0,15]],frame,light);
    plate([[-7,0],[0,-7],[7,0],[0,7]],accent,light);
  }
}

function fire(unit, muzzles, phase, accent, mode) {
  const p = Math.max(0, Math.min(1, (phase - 0.34) * 1.75));
  if (p === 0 || p === 1) return;
  ctx.strokeStyle = accent;
  ctx.lineWidth = mode === 4 ? 4 : 2;
  ctx.globalAlpha = Math.sin(p * Math.PI);
  ctx.beginPath();
  for (const [i, end] of muzzles.entries()) {
    if (mode === 2 && unit.body === 'cradle' && i > 1) break;
    if (mode === 3 && unit.body === 'ring') {
      ctx.moveTo(end.x, end.y);
      ctx.quadraticCurveTo(320, 18 + i * 53, 510 - p * 170, 160);
    } else if (mode === 3 && unit.body === 'cradle') {
      const pullX = 573 - p * 265;
      ctx.moveTo(end.x, end.y);
      ctx.lineTo(pullX + 18, 160 - 24);
      ctx.lineTo(pullX, 160);
      ctx.lineTo(pullX + 18, 160 + 24);
    } else if (mode === 3) {
      ctx.moveTo(end.x,end.y);
      ctx.quadraticCurveTo(390, 160 + (i - 1) * 193, 530 - p * 150, 160);
    } else {
      ctx.moveTo(end.x + p * (mode === 2 ? 120 : 0), end.y);
      ctx.lineTo(510 + p * 72, mode === 4 ? 160 : end.y + (i - 1) * 9);
    }
  }
  if (mode === 4) {
    ctx.moveTo(510 + p * 72, 160);
    ctx.ellipse(510,160,72*p,24*p,0,0,tau);
  }
  ctx.stroke();
  ctx.globalAlpha = 1;
}

function renderMachine(unit, mode, t) {
  if (unit.forge) return drawIronForge(unit, mode, t);
  if (unit.mill) return drawIronCommand(unit, mode, t);
  if (unit.works) return drawIronService(unit, mode, t);
  if (unit.fault) return drawCrystalFault(unit, mode, t);
  if (unit.crystalWorks) return drawCrystalCommand(unit, mode, t);
  if (unit.lattice) return drawCrystalService(unit, mode, t);
  if (unit.hadal) return drawAbyssHadal(unit, mode, t);
  if (unit.pressureRig) return drawAbyssCommand(unit, mode, t);
  if (unit.depthRig) return drawAbyssService(unit, mode, t);
  if (unit.station) return drawOrbitCommand(unit, mode, t);
  if (unit.service) return drawOrbitService(unit, mode, t);
  if (unit.rescueBoss) return drawCoalitionCommand(unit, mode, t);
  if (unit.rescueRig) return drawCoalitionService(unit, mode, t);
  if (unit.blockade) return drawArmyCommand(unit, mode, t);
  if (unit.patrolRig) return drawArmyService(unit, mode, t);
  if (unit.platform) return drawHuman(unit, mode, t);
  if (unit.megafauna) return drawWildlifeCommand(unit, mode, t);
  if (unit.biome) return drawWildlifeRange(unit, mode, t);
  if (unit.anatomy) return drawWildlife(unit, mode, t);
  if (unit.graftRig) return drawHybridCommand(unit, mode, t);
  if (unit.tissue) return drawHybridService(unit, mode, t);
  if (unit.symbiosis) return drawHybrid(unit, mode, t);
  if (unit.optArray) return drawPrismCommand(unit, mode, t);
  if (unit.lightWork) return drawPrismService(unit, mode, t);
  if (unit.optics) return drawPrism(unit, mode, t);
  if (unit.grove) return drawVerdantCommand(unit, mode, t);
  if (unit.nursery) return drawVerdantService(unit, mode, t);
  if (unit.architecture) return drawVerdant(unit, mode, t);
  if (unit.frontier) return drawNullFrontier(unit, mode, t);
  if (unit.command) return drawNullCommand(unit, mode, t);
  if (unit.route) return drawNullService(unit, mode, t);
  if (unit.pattern) return drawNullMachine(unit, mode, t);
  if (unit.formation) return drawSwarm(unit, mode, t);
  if (unit.machine) return drawIron(unit, mode, t);
  if (unit.form) return drawCrystal(unit, mode, t);
  if (unit.arms) return drawAbyss(ctx, unit, mode, t);
  const [accent, frame, light] = unit.colors;
  const phase = t % 2.3 / 2.3;
  const motion = t * (mode === 1 ? 7 : 2);
  const charge = mode >= 2 ? Math.sin(phase * Math.PI) : 0;
  const inverse = ctx.getTransform().inverse();
  ctx.save();
  ctx.translate(265 + (mode === 1 ? Math.sin(t*2) * 65 : 0), 160 + Math.sin(motion) * (unit.body === 'cradle' ? 2 : 7));
  ctx.scale(1.65,1.65);
  if (unit.body === 'ring') ctx.rotate(mode === 1 ? t * .65 : charge * .8);
  const muzzles = unit.joints.map((joint, i) => {
    const gait = Math.sin(motion + (unit.body === 'cradle' ? (i === 0 || i === 3 ? 0 : Math.PI) : i));
    const spread = mode === 3 ? -1.15 : mode === 4 ? .9 : -.32;
    const angle = joint.angle + gait * (mode === 1 ? .46 : .11) + charge * spread;
    return limb(joint, angle, gait*.35 + charge*(mode === 4 ? -.95 : .75), joint.width, accent, frame, light);
  });
  hull(unit.body,accent,frame,light);
  ctx.restore();
  if (mode >= 2) fire(unit,muzzles.map(point => inverse.transformPoint(point)),phase,light,mode);
}

function draw(now) {
  ctx.clearRect(0,0,640,320);
  if (Duel.active) Duel.draw(now);
  else renderMachine(units[select.selectedIndex], mode, Math.max(0,(now-started)/1000));
  requestAnimationFrame(draw);
}
factionArtReady.then(() => requestAnimationFrame(draw));
