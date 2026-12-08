'use strict';

const spindleChoirImages = {};
const spindleChoirReady = loadSurveyLayers(spindleChoirParts, spindleChoirImages);

function drawSpindleChoir(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const drift = mode === 'move' ? Math.sin(seconds * 7) : 0;
  const lag = mode === 'move' ? Math.sin(seconds * 7 - .8) : 0;
  const slash = mode === 'attack' ? pulse * Math.sin(2 * Math.PI * phase) : 0;
  const spread = mode === 'special' ? pulse : 0;
  const snap = mode === 'finisher' ? Math.max(0, 1 - Math.abs(phase - .57) * 6) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;
  const rear = -.16 * drift - .23 * spread - .30 * snap + .16 * fall;
  const front = .19 * lag + .31 * slash + .26 * spread - .50 * snap - .16 * hit;

  ctx.save();
  ctx.translate(x + scale * (14 * snap - 5 * hit), y + scale * (4 * drift + 7 * fall - 5 * rise));
  ctx.scale(scale, scale);
  ctx.globalAlpha *= 1 - fall;

  function part(name, angle, parent, parentAngle) {
    ctx.save();
    if (parent) {
      const joint = spindleChoirParts[parent];
      const [ax, ay] = joint.origin.map((v, i) => v + joint.pivot[i]);
      ctx.translate(ax, ay);
      ctx.rotate(parentAngle);
      ctx.translate(-ax, -ay);
    }
    const {origin, pivot} = spindleChoirParts[name];
    ctx.translate(origin[0] + pivot[0], origin[1] + pivot[1]);
    ctx.rotate(angle);
    ctx.drawImage(spindleChoirImages[name], -pivot[0], -pivot[1]);
    ctx.restore();
  }

  part('rear_tip', -.20 * lag - .19 * spread + .27 * snap, 'rear_root', rear);
  part('rear_root', rear);
  part('front_tip', .21 * drift + .27 * slash - .33 * snap, 'front_root', front);
  part('front_root', front);
  part('chassis', 0);
  ctx.restore();
}
