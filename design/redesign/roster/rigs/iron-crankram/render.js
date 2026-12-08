'use strict';

const crankRamImages = {};
const crankRamReady = loadSurveyLayers(crankRamParts, crankRamImages);

function drawCrankRam(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const step = mode === 'move' ? Math.sin(seconds * 8) : 0;
  const rush = mode === 'attack' ? pulse : 0;
  const brace = mode === 'special' ? pulse : 0;
  const windup = mode === 'finisher' ? pulse : 0;
  const shove = mode === 'finisher' ? Math.max(0, 1 - Math.abs(phase - .63) * 6) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;

  ctx.save();
  ctx.translate(x + scale * (14 * rush - 9 * windup + 22 * shove - 7 * hit),
    y + scale * (2 * Math.abs(step) + 5 * brace + 6 * fall));
  ctx.scale(scale, scale);
  ctx.globalAlpha *= 1 - fall;

  function hinge(name, angle) {
    const {origin, pivot} = crankRamParts[name];
    const [px, py] = pivot;
    ctx.translate(origin[0] + px, origin[1] + py);
    ctx.rotate(angle);
    ctx.translate(-origin[0] - px, -origin[1] - py);
  }

  function part(name, angle) {
    ctx.save();
    hinge(name, angle);
    ctx.drawImage(crankRamImages[name], ...crankRamParts[name].origin);
    ctx.restore();
  }

  part('front_leg', .20 * step - .22 * brace + .23 * shove);
  part('rear_leg', -.18 * step + .19 * brace - .18 * shove);
  part('chassis', 0);
  hinge('upper_arm', .08 * step - .14 * rush + .22 * windup - .31 * shove + .17 * fall - .18 * rise);
  part('upper_arm', 0);
  hinge('forearm', .11 * rush + .18 * brace + .30 * windup - .43 * shove - .16 * hit);
  part('forearm', 0);
  part('shield', -.07 * step - .13 * rush - .23 * windup + .22 * shove);
  ctx.restore();
}
