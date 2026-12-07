'use strict';

const gyromantisImages = {};
const gyromantisReady = Promise.all(Object.entries(gyromantisParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  gyromantisImages[name] = image;
}));

function drawGyromantis(ctx, x, y, scale, mode, seconds) {
  const phase = (seconds % 2.4) / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const stride = mode === 'move' ? Math.sin(seconds * 9) : 0;
  const sweep = mode === 'attack' || mode === 'finisher'
    ? Math.sin(2 * Math.PI * phase) * pulse : 0;
  const flare = mode === 'special' || mode === 'finisher' ? pulse : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;

  ctx.save();
  ctx.translate(x + scale * (-12 * sweep - 6 * hit), y + scale * (9 * fall - 7 * flare));
  ctx.scale(scale, scale);
  ctx.globalAlpha *= 1 - fall;
  const angles = {
    hindlegs: .18 * stride + .16 * flare,
    foreleg: -.22 * stride - .19 * flare,
    wing: .09 * stride + (.29 + .12 * Math.sin(2 * Math.PI * phase)) * flare + (mode === 'victory' ? .2 * pulse : 0),
    chassis: 0,
    sickle: .58 * sweep - .31 * flare - .18 * hit,
  };
  for (const [name, part] of Object.entries(gyromantisParts)) {
    const [px, py] = part.pivot;
    ctx.save();
    ctx.translate(part.origin[0] + px, part.origin[1] + py);
    ctx.rotate(angles[name]);
    ctx.drawImage(gyromantisImages[name], -px, -py);
    ctx.restore();
  }
  ctx.restore();
}
