'use strict';

async function loadSurveyLayers(parts, images) {
  await Promise.all(Object.entries(parts).map(async ([name, part]) => {
    const image = new Image();
    image.src = part.src;
    await image.decode();
    images[name] = image;
  }));
}

function drawSurveyLayers(ctx, parts, images, x, y, scale, alpha, poses) {
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(scale, scale);
  ctx.globalAlpha *= alpha;
  for (const [name, part] of Object.entries(parts)) {
    const [px, py] = part.pivot;
    const [angle, offsetY = 0, swell = 1] = poses[name];
    ctx.save();
    ctx.translate(part.origin[0] + px, part.origin[1] + py + offsetY);
    ctx.rotate(angle);
    ctx.scale(swell, swell);
    ctx.drawImage(images[name], -px, -py);
    ctx.restore();
  }
  ctx.restore();
}
