'use strict';

const mantaScoutImages = {};
const mantaScoutReady = Promise.all(Object.entries(mantaScoutParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  mantaScoutImages[name] = image;
}));

function drawMantaScout(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const bank = mode === 'move' ? Math.sin(seconds * 5) : 0;
  const burst = mode === 'attack' ? pulse * Math.sin(phase * 12 * Math.PI) : 0;
  const brake = mode === 'special' ? pulse : 0;
  const dive = mode === 'finisher' ? pulse : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;

  ctx.save();
  ctx.translate(x + scale * (18 * dive - 8 * brake - 4 * hit), y + scale * (2 * bank - 8 * dive + 12 * fall));
  ctx.scale(scale, scale);
  ctx.globalAlpha *= 1 - fall;
  const angles = {
    far_ring: -.1 * bank + .26 * brake - .18 * dive + .27 * fall,
    near_ring: .12 * bank + .31 * brake - .24 * dive - .2 * fall,
    far_wing: .09 * bank - .16 * brake + .23 * dive,
    near_wing: .13 * bank + .18 * brake - .25 * dive,
    chassis: .025 * burst - .04 * hit,
  };
  if (mode === 'victory') {
    angles.near_ring = -.15 * pulse;
    angles.far_ring = -.15 * pulse;
  }
  for (const [name, part] of Object.entries(mantaScoutParts)) {
    const [px, py] = part.pivot;
    ctx.save();
    ctx.translate(part.origin[0] + px, part.origin[1] + py);
    ctx.rotate(angles[name]);
    ctx.drawImage(mantaScoutImages[name], -px, -py);
    ctx.restore();
  }
  ctx.restore();
}
