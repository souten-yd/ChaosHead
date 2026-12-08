'use strict';

async function loadSurveyLayers(parts, images) {
  await Promise.all(Object.entries(parts).map(async ([name, part]) => {
    const image = new Image();
    image.src = part.src;
    await image.decode();
    images[name] = image;
  }));
}

function drawSurveyLayers(ctx, parts, images, x, y, scale, alpha, poses, deformation) {
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(scale, scale);
  ctx.globalAlpha *= alpha;
  for (const [name, part] of Object.entries(parts)) {
    const [px, py] = part.pivot;
    const [angle, offsetY = 0, swell = 1, offsetX = 0] = poses[name];
    ctx.save();
    ctx.translate(part.origin[0] + px + offsetX, part.origin[1] + py + offsetY);
    ctx.rotate(angle);
    ctx.scale(swell, swell);
    const image = images[name];
    if (name === 'chassis' && deformation) {
      const { stretch, height, ripple, phase } = deformation;
      const sections = 8;
      const scaleAt = i => 1 + stretch + ripple * Math.sin(phase - i * .8);
      let total = 0;
      for (let i = 0; i < sections; i++) total += scaleAt(i);
      const stride = image.width / sections;
      let left = -px + (image.width - total * stride) / 2;
      const bottom = image.height - py;
      for (let i = 0; i < sections; i++) {
        const width = stride * scaleAt(i);
        ctx.drawImage(image, i * stride, 0, stride, image.height,
          left, bottom - image.height * height, width, image.height * height);
        left += width;
      }
    } else ctx.drawImage(image, -px, -py);
    ctx.restore();
  }
  ctx.restore();
}
