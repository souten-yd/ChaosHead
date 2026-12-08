'use strict';

const cleaveArrayImages = {};
const cleaveArrayReady = loadSurveyLayers(cleaveArrayParts, cleaveArrayImages);

function drawCleaveArray(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const cruise = mode === 'move' ? Math.sin(seconds * 6) : 0;
  const cut = mode === 'attack' ? pulse * Math.sin(2 * Math.PI * phase) : 0;
  const guard = mode === 'special' ? pulse : 0;
  const strike = mode === 'finisher' ? Math.max(0, 1 - Math.abs(phase - .56) * 6) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;

  drawSurveyLayers(ctx, cleaveArrayParts, cleaveArrayImages,
    x + scale * (10 * strike - 7 * hit),
    y + scale * (4 * cruise + 7 * fall - 6 * rise), scale, 1 - fall, {
      upper_blade: [.13 * cruise + .60 * cut + .36 * guard + .54 * strike - .14 * hit + .22 * fall],
      lower_blade: [-.14 * cruise - .32 * cut - .27 * guard - .61 * strike - .16 * fall],
      chassis: [0],
    });
}
