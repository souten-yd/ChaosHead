'use strict';

const reedstriderImages = {};
const reedstriderReady = Promise.all(Object.entries(reedstriderParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  reedstriderImages[name] = image;
}));

function drawReedstrider(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const stride = mode === 'move' ? Math.sin(seconds * 11) : 0;
  const leap = mode === 'attack' || mode === 'finisher' ? pulse : 0;
  const kick = mode === 'finisher' ? Math.max(0, 1 - Math.abs(phase - .54) * 6) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;

  ctx.save();
  ctx.translate(x + scale * (13 * leap + 9 * kick - 7 * hit), y + scale * (-5 * Math.abs(stride) - 15 * leap + 8 * fall));
  ctx.scale(scale, scale);
  ctx.globalAlpha *= 1 - fall;

  function part(name, angle, parent, parentAngle) {
    ctx.save();
    if (parent) {
      const joint = reedstriderParts[parent];
      const x = joint.origin[0] + joint.pivot[0];
      const y = joint.origin[1] + joint.pivot[1];
      ctx.translate(x, y);
      ctx.rotate(parentAngle);
      ctx.translate(-x, -y);
    }
    const {origin, pivot} = reedstriderParts[name];
    ctx.translate(origin[0] + pivot[0], origin[1] + pivot[1]);
    ctx.rotate(angle);
    ctx.drawImage(reedstriderImages[name], -pivot[0], -pivot[1]);
    ctx.restore();
  }

  const rear = -.22 * stride + .22 * leap - .13 * fall;
  const front = .24 * stride - .21 * leap - .24 * kick + .18 * fall;
  part('tail', -.14 * stride + .24 * leap - .24 * kick + .12 * hit - (mode === 'victory' ? .17 * pulse : 0));
  part('rear_hock', .20 * stride - .25 * leap, 'rear_thigh', rear);
  part('rear_thigh', rear);
  part('front_hock', -.19 * stride + .24 * leap - .28 * kick, 'front_thigh', front);
  part('front_thigh', front);
  part('chassis', 0);
  ctx.restore();
}
