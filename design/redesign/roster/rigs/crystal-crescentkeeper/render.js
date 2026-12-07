'use strict';

const crescentKeeperImages = {};
const crescentKeeperReady = Promise.all(Object.entries(crescentKeeperParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  crescentKeeperImages[name] = image;
}));

function drawCrescentKeeper(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const stride = mode === 'move' ? Math.sin(seconds * 8) : 0;
  const aim = mode === 'attack' ? pulse : 0;
  const guard = mode === 'special' ? pulse : 0;
  const sweep = mode === 'finisher' ? pulse * Math.sin(2 * Math.PI * phase) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;

  ctx.save();
  ctx.translate(x + scale * (-13 * sweep - 6 * hit), y + scale * (Math.abs(stride) * 2 + 5 * guard + 7 * fall));
  ctx.scale(scale, scale);
  ctx.globalAlpha *= 1 - fall;
  const angles = {
    rear_legs: -.16 * stride + .16 * guard + .15 * sweep,
    front_legs: .19 * stride - .23 * guard - .21 * sweep,
    chassis: 0,
    neck: -.12 * aim + .14 * guard - .20 * sweep + .18 * fall,
    shield: .06 * stride - .21 * aim + .34 * guard + .47 * sweep - .13 * hit + .21 * fall - (mode === 'victory' ? .23 * pulse : 0),
  };
  for (const [name, part] of Object.entries(crescentKeeperParts)) {
    const [px, py] = part.pivot;
    ctx.save();
    ctx.translate(part.origin[0] + px, part.origin[1] + py);
    ctx.rotate(angles[name]);
    ctx.drawImage(crescentKeeperImages[name], -px, -py);
    ctx.restore();
  }
  ctx.restore();
}
