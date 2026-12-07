'use strict';

const ringCordonImages = {};
const ringCordonReady = Promise.all(Object.entries(ringCordonParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  ringCordonImages[name] = image;
}));

function drawRingCordon(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const bank = mode === 'move' ? Math.sin(seconds * 6) : 0;
  const aim = mode === 'attack' ? pulse : 0;
  const brake = mode === 'special' ? pulse : 0;
  const snap = mode === 'finisher' ? pulse * Math.sin(2 * Math.PI * phase) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;

  ctx.save();
  ctx.translate(x - scale * (10 * brake + 16 * snap + 6 * hit), y + scale * (3 * bank - 4 * aim + 7 * fall - 5 * rise));
  ctx.scale(scale, scale);
  ctx.globalAlpha *= 1 - fall;
  const angles = {
    rear_thrusters: -.13 * bank + .28 * brake + .31 * snap,
    front_thrusters: .14 * bank + .24 * brake - .28 * snap,
    chassis: 0,
    frame: .09 * bank - .23 * aim + .18 * brake + .39 * snap - .14 * hit + .20 * fall,
  };
  for (const [name, part] of Object.entries(ringCordonParts)) {
    const [px, py] = part.pivot;
    ctx.save();
    ctx.translate(part.origin[0] + px, part.origin[1] + py);
    ctx.rotate(angles[name]);
    ctx.drawImage(ringCordonImages[name], -px, -py);
    ctx.restore();
  }
  ctx.restore();
}
