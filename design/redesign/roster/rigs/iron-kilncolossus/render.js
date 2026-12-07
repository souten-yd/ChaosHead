'use strict';

const kilnColossusImages = {};
const kilnColossusReady = Promise.all(Object.entries(kilnColossusParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  kilnColossusImages[name] = image;
}));

function drawKilnColossus(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const stride = mode === 'move' ? Math.sin(seconds * 7) : 0;
  const grind = mode === 'attack' || mode === 'special' ? pulse : 0;
  const drop = mode === 'finisher' ? Math.max(0, 1 - Math.abs(phase - .61) * 5) : 0;
  const windup = mode === 'finisher' ? pulse : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;
  const millLift = -10 * windup + 20 * drop + 4 * fall;

  ctx.save();
  ctx.translate(x - scale * (7 * hit + 8 * drop), y + scale * (2 * stride + 5 * drop + 7 * fall));
  ctx.scale(scale, scale);
  ctx.globalAlpha *= 1 - fall;
  const angles = {
    rear_legs: -.15 * stride + .22 * drop,
    front_legs: .19 * stride - .18 * drop,
    chassis: 0,
    mill: .13 * stride + .58 * grind + 1.35 * drop - .26 * hit + .22 * rise,
    drive_arm: -.17 * windup + .36 * drop - .10 * hit,
  };
  for (const [name, part] of Object.entries(kilnColossusParts)) {
    const [px, py] = part.pivot;
    ctx.save();
    ctx.translate(part.origin[0] + px, part.origin[1] + py + (name === 'mill' ? millLift : 0));
    ctx.rotate(angles[name]);
    ctx.drawImage(kilnColossusImages[name], -px, -py);
    ctx.restore();
  }
  ctx.restore();
}
