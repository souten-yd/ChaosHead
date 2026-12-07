'use strict';

const wingChoirImages = {};
const wingChoirReady = Promise.all(Object.entries(wingChoirParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  wingChoirImages[name] = image;
}));

function drawWingChoir(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const wingbeat = mode === 'move' ? Math.sin(seconds * 11) : 0;
  const lag = mode === 'move' ? Math.sin(seconds * 11 - .65) : 0;
  const dive = mode === 'attack' || mode === 'finisher' ? pulse : 0;
  const recover = mode === 'finisher' ? Math.max(0, 1 - Math.abs(phase - .68) * 5) : 0;
  const signal = mode === 'special' || mode === 'victory' ? pulse : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;

  ctx.save();
  ctx.translate(x + scale * (17 * dive - 8 * recover - 6 * hit), y + scale * (3 * wingbeat + 6 * dive - 11 * recover + 9 * fall - 7 * signal));
  ctx.scale(scale, scale);
  ctx.globalAlpha *= 1 - fall;

  function part(name, angle, parentAngle = 0) {
    ctx.save();
    if (parentAngle) {
      const abdomen = wingChoirParts.abdomen;
      const [ax, ay] = abdomen.origin.map((value, axis) => value + abdomen.pivot[axis]);
      ctx.translate(ax, ay);
      ctx.rotate(parentAngle);
      ctx.translate(-ax, -ay);
    }
    const {origin, pivot} = wingChoirParts[name];
    ctx.translate(origin[0] + pivot[0], origin[1] + pivot[1]);
    ctx.rotate(angle);
    ctx.drawImage(wingChoirImages[name], -pivot[0], -pivot[1]);
    ctx.restore();
  }

  const abdomen = -.12 * lag + .24 * dive - .49 * recover + .13 * hit + .19 * fall;
  part('upper_wings', .19 * wingbeat - .29 * dive + .22 * recover + .13 * signal);
  part('lower_wings', .17 * lag - .16 * dive + .28 * recover + .20 * fall);
  part('tail_tip', .10 * lag - .26 * recover, abdomen);
  part('abdomen', abdomen);
  part('chassis', 0);
  ctx.restore();
}
