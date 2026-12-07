'use strict';

const meridianRingImages = {};
const meridianRingReady = Promise.all(Object.entries(meridianRingParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  meridianRingImages[name] = image;
}));

function drawMeridianRing(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const pitch = mode === 'move' ? Math.sin(seconds * 7) : 0;
  const aim = mode === 'attack' ? pulse : 0;
  const charge = mode === 'special' || mode === 'finisher' ? pulse : 0;
  const release = mode === 'finisher' ? Math.max(0, 1 - Math.abs(phase - .59) * 6) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;
  const ring = .07 * pitch - .19 * aim - .25 * charge + .31 * release - .17 * hit + .29 * fall + .12 * rise;

  ctx.save();
  ctx.translate(x - scale * (9 * release + 6 * hit), y + scale * (2 * pitch + 6 * fall));
  ctx.scale(scale, scale);
  ctx.globalAlpha *= 1 - fall;

  function part(name, angle, parentAngle = 0) {
    ctx.save();
    if (parentAngle) {
      const bearing = meridianRingParts.ring;
      const [ax, ay] = bearing.origin.map((value, axis) => value + bearing.pivot[axis]);
      ctx.translate(ax, ay);
      ctx.rotate(parentAngle);
      ctx.translate(-ax, -ay);
    }
    const {origin, pivot} = meridianRingParts[name];
    ctx.translate(origin[0] + pivot[0], origin[1] + pivot[1]);
    ctx.rotate(angle);
    ctx.drawImage(meridianRingImages[name], -pivot[0], -pivot[1]);
    ctx.restore();
  }

  part('treads', -.034 * pitch - .06 * release);
  part('chassis', 0);
  part('ring', ring);
  part('rotor', .10 * pitch + .24 * aim + 1.15 * charge + 1.40 * release + .23 * rise, ring);
  ctx.restore();
}
