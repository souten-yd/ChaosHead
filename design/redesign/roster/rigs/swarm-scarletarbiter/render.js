'use strict';

const scarletArbiterImages = {};
const scarletArbiterReady = Promise.all(Object.entries(scarletArbiterParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  scarletArbiterImages[name] = image;
}));

function drawScarletArbiter(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const stride = mode === 'move' ? Math.sin(seconds * 10) : 0;
  const signal = mode === 'attack' ? pulse : mode === 'finisher'
    ? Math.max(0, 1 - Math.abs(phase - .25) * 4) : 0;
  const lunge = mode === 'finisher' ? Math.max(0, 1 - Math.abs(phase - .58) * 4) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;

  ctx.save();
  ctx.translate(x + scale * (17 * lunge - 7 * hit), y + scale * (2 * stride + 8 * fall));
  ctx.scale(scale, scale);
  ctx.globalAlpha *= 1 - fall;
  const angles = {
    hindlegs: -.17 * stride + .25 * lunge - .13 * fall,
    forelegs: .22 * stride - .28 * lunge + .16 * fall,
    chassis: 0,
    crest: .21 * signal - .29 * lunge - .15 * hit + .13 * fall + (mode === 'victory' ? .13 * pulse : 0),
  };
  for (const [name, part] of Object.entries(scarletArbiterParts)) {
    const [px, py] = part.pivot;
    ctx.save();
    ctx.translate(part.origin[0] + px, part.origin[1] + py);
    ctx.rotate(angles[name]);
    ctx.drawImage(scarletArbiterImages[name], -px, -py);
    ctx.restore();
  }
  ctx.restore();
}
