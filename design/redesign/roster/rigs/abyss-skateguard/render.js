'use strict';

const skateGuardImages = {};
const skateGuardReady = Promise.all(Object.entries(skateGuardParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  skateGuardImages[name] = image;
}));

function drawSkateGuard(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const wave = mode === 'move' ? Math.sin(seconds * 8) : 0;
  const counterwave = mode === 'move' ? Math.sin(seconds * 8 - .85) : 0;
  const ram = mode === 'attack' ? pulse : 0;
  const turn = mode === 'special' ? pulse : 0;
  const surge = mode === 'finisher' ? pulse * Math.sin(2 * Math.PI * phase) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;

  ctx.save();
  ctx.translate(x + scale * (13 * ram - 23 * surge - 7 * hit), y + scale * (2 * wave + 3 * ram + 7 * fall));
  ctx.scale(scale, scale);
  ctx.globalAlpha *= 1 - fall;
  const angles = {
    dorsal_flap: -.15 * wave + .14 * ram - .25 * turn + .25 * surge,
    lower_flap: -.18 * counterwave + .23 * ram + .27 * turn + .37 * surge - .11 * hit,
    runner: .035 * wave + .05 * ram + .09 * turn - .10 * surge + .14 * fall,
    chassis: mode === 'victory' ? -.07 * pulse : 0,
  };
  for (const [name, part] of Object.entries(skateGuardParts)) {
    const [px, py] = part.pivot;
    ctx.save();
    ctx.translate(part.origin[0] + px, part.origin[1] + py);
    ctx.rotate(angles[name]);
    ctx.drawImage(skateGuardImages[name], -px, -py);
    ctx.restore();
  }
  ctx.restore();
}
