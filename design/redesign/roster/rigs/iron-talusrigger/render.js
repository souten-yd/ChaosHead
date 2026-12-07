'use strict';

const talusImages = {};
const talusReady = Promise.all(Object.entries(talusParts).map(async ([name, part]) => {
  const image = new Image();
  image.src = part.src;
  await image.decode();
  if (image.width !== part.size[0] || image.height !== part.size[1]) throw Error('Invalid part: ' + name);
  talusImages[name] = image;
}));

function drawTalus(ctx, x, y, scale, mode, seconds) {
  const wave = Math.sin(seconds * 2.5);
  const charge = Math.sin(Math.PI * (seconds % 2.4) / 2.4) ** 2;
  const angles = {
    rest: [0, 0, 0],
    move: [wave * .035, wave * -.09, wave * .08],
    reach: [-charge * .18, charge * .32, -charge * .17],
    retract: [charge * .045, -charge * .25, charge * .19],
  }[mode];
  ctx.save();
  ctx.translate(x, y + (mode === 'move' ? wave * 1.1 * scale : 0));
  ctx.scale(scale, scale);
  let previous = [0, 0];
  for (const [index, name] of ['chassis', 'boom', 'forearm', 'claw'].entries()) {
    const {origin, pivot} = talusParts[name];
    if (index) {
      const joint = [origin[0] + pivot[0], origin[1] + pivot[1]];
      ctx.translate(joint[0] - previous[0], joint[1] - previous[1]);
      ctx.rotate(angles[index - 1]);
      previous = joint;
      ctx.drawImage(talusImages[name], -pivot[0], -pivot[1]);
    } else {
      ctx.drawImage(talusImages[name], ...origin);
    }
  }
  ctx.restore();
}
