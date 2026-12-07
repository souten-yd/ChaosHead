'use strict';

function drawAbyss(ctx, unit, mode, t, battlePhase) {
  const battle=battlePhase!==undefined;
  const inverse=ctx.getTransform().inverse();
  const [edge, membrane, light] = unit.colors;
  const phase = battle ? battlePhase : t % 2.3 / 2.3;
  const pressure = mode >= 2 ? Math.sin(phase * Math.PI) ** 2 : 0;
  const moving = mode === 1;
  const pulse = t * unit.cadence * (moving ? 1.6 : 1);
  const centers = [];
  const art = factionArt.get(unit.id);

  const thrust = moving && unit.arms === 6 ? Math.sin(t * 3.4) ** 4 : 0;
  ctx.save();
  ctx.translate(battle ? 0 : 278 + (moving ? Math.sin(t * 1.9) * 75 : 0),
    (battle ? 0 : 160) + (moving ? Math.sin(t * 2.6) * 31 : Math.sin(pulse) * 7) - 32 * thrust);
  if(!battle)ctx.scale(1.55,1.55);
  ctx.rotate(mode === 3 && unit.arms === 1 ? -pressure * 2.2 : Math.sin(pulse) * .1);

  for (let arm = 0; arm < unit.arms; arm++) {
    const heading = unit.arms === 1 ? Math.PI : (arm + .5) * Math.PI * 2 / unit.arms;
    const spine = [];
    let x = Math.cos(heading) * 13;
    let y = Math.sin(heading) * 9;
    for (let i = 0; i <= unit.segments; i++) {
      const u = i / unit.segments;
      const wave = Math.sin(pulse - i * .58 + arm * 1.7);
      const bend = u * wave * unit.curl * (moving ? 2.1 : 1);
      const squeeze = mode === 4 ? -pressure * (heading - Math.PI) * u : (pressure * .48 + thrust * .9) * u;
      const angle = heading + bend + squeeze;
      const width = unit.taper * (1 - .86 * u) * (1 + .11 * wave);
      const nx = Math.sin(angle) * width;
      const ny = -Math.cos(angle) * width;
      spine.push({ x, y, width, left: [x + nx, y + ny], right: [x - nx, y - ny] });
      x += Math.cos(angle) * unit.spacing;
      y += Math.sin(angle) * unit.spacing;
    }
    const last = spine.at(-1);
    if(!battle)centers.push(inverse.transformPoint(ctx.getTransform().transformPoint(last)));
    if (art) drawAbyssRibbon(ctx, art.arm, spine);
    else {
      plate(spine.map(v => v.left).concat(spine.slice().reverse().map(v => v.right)), membrane, edge);
      ctx.strokeStyle = edge;
      ctx.lineWidth = .8;
      for (const rib of spine.slice(0,-1)) {
        ctx.beginPath();
        ctx.moveTo(...rib.left);
        ctx.lineTo(...rib.right);
        ctx.stroke();
      }
    }
    ctx.fillStyle = light;
    ctx.beginPath();
    ctx.arc(last.x,last.y,2 + pressure * 3,0,Math.PI * 2);
    ctx.fill();
  }

  const width = unit.arms === 1 ? 26 : unit.arms === 2 ? 19 : 30;
  const height = unit.arms === 1 ? 12 : unit.arms === 2 ? 19 : 24;
  if (art) drawAbyssHull(ctx, art.hull, unit, width + pressure * 4, height - pressure * 4);
  else {
    ctx.beginPath();
    ctx.ellipse(0,0,width + pressure * 4,height - pressure * 4,0,0,Math.PI * 2);
    ctx.fillStyle = membrane;
    ctx.strokeStyle = edge;
    ctx.lineWidth = 2;
    ctx.fill();
    ctx.stroke();
    ctx.beginPath();
    ctx.ellipse(4,0,width * .46,height * .32,0,0,Math.PI * 2);
    ctx.fillStyle = light;
    ctx.fill();
  }
  if (unit.arms === 6) {
    for (const y of [-13,-5,5,13]) {
      if (!art) plate([[-24,y-3],[13,y-3],[19,y],[13,y+3],[-24,y+3]], membrane, edge);
      if (thrust > .15) {
        plate([[-24,y-1],[-24-38*thrust,y+4],[-24,y+2]], light, edge);
      }
    }
  }
  ctx.restore();

  if (battle || mode < 2 || phase < .38 || phase > .94) return;
  const distance = (phase - .38) / .56;
  ctx.save();
  ctx.strokeStyle = light;
  ctx.globalAlpha = Math.sin(distance * Math.PI);
  for (const [i, tip] of centers.entries()) {
    ctx.beginPath();
    if (mode === 2) {
      ctx.ellipse(tip.x + distance * 160,tip.y,8+distance * 10,4+distance * 7,0,0,Math.PI * 2);
    } else if (mode === 3 && unit.arms === 2) {
      ctx.moveTo(tip.x,tip.y);
      ctx.bezierCurveTo(tip.x + 30,tip.y + 50,480,120,480 - distance*72,180);
    } else if (mode === 3) {
      ctx.arc(tip.x,tip.y,8+distance * 56,-Math.PI*.65,Math.PI*.65);
    } else {
      const targetX = 466 + distance * 84;
      ctx.moveTo(tip.x,tip.y);
      ctx.quadraticCurveTo(430,tip.y + (i % 2 ? 34 : -34),targetX,160);
      ctx.moveTo(targetX + distance * 30,160);
      ctx.ellipse(targetX,160,distance * 30,distance * 8,0,0,Math.PI * 2);
    }
    ctx.lineWidth = mode === 4 ? 3.5 : 2;
    ctx.stroke();
  }
  ctx.restore();
}
