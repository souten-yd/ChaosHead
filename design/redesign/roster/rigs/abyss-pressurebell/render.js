'use strict';

const pressureBellImages = {};
const pressureBellReady = Promise.all(Object.entries(pressureBellParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  pressureBellImages[name] = image;
}));

function drawPressureBell(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const swim = mode === 'move' ? Math.sin(seconds * 7) : 0;
  const ripple = mode === 'move' ? Math.sin(seconds * 7 - .9) : 0;
  const burst = mode === 'attack' ? pulse * Math.sin(12 * Math.PI * phase) : 0;
  const charge = mode === 'special' || mode === 'finisher' ? pulse : 0;
  const release = mode === 'finisher' ? Math.max(0, 1 - Math.abs(phase - .57) * 6) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const rise = mode === 'victory' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;

  ctx.save();
  ctx.translate(x + scale * (8 * release - 6 * hit), y + scale * (4 * swim - 5 * charge + 8 * fall - 10 * rise));
  ctx.scale(scale, scale);
  ctx.globalAlpha *= 1 - fall;
  const angles = {
    left_arms: .15 * swim - .19 * charge + .28 * release + .15 * fall,
    right_arms: .13 * ripple - .26 * charge + .36 * release - .11 * hit,
    chassis: 0,
    bladders: .08 * swim + .10 * burst - .15 * charge + .20 * release,
  };
  for (const [name, part] of Object.entries(pressureBellParts)) {
    const [px, py] = part.pivot;
    ctx.save();
    ctx.translate(part.origin[0] + px, part.origin[1] + py);
    ctx.rotate(angles[name]);
    if (name === 'bladders') {
      const swell = 1 + .20 * charge - .16 * release + .10 * burst;
      ctx.scale(swell, swell);
    }
    if (name === 'chassis') {
      ctx.scale(1 + .05 * charge + .03 * swim, 1 - .09 * charge - .05 * swim);
    }
    ctx.drawImage(pressureBellImages[name], -px, -py);
    ctx.restore();
  }
  ctx.restore();
}
