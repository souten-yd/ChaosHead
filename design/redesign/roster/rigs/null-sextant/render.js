'use strict';

const sextantImages = {};
const sextantReady = loadSurveyLayers(sextantParts, sextantImages);

function drawSextant(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const skate = mode === 'move' ? Math.sin(seconds * 8) : 0;
  const aim = mode === 'attack' ? pulse : 0;
  const balance = mode === 'special' ? pulse : 0;
  const discharge = mode === 'finisher' ? Math.max(0, 1 - Math.abs(phase - .58) * 5) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;

  drawSurveyLayers(ctx, sextantParts, sextantImages,
    x - scale * (9 * discharge + 6 * hit),
    y + scale * (2 * skate + 5 * balance + 7 * fall), scale, 1 - fall, {
      rear_skate: [-.16 * skate + .18 * balance + .16 * fall],
      front_skate: [.21 * skate - .24 * balance - .24 * discharge],
      chassis: [0],
      vane: [.045 * skate + .22 * aim + .20 * balance + .37 * discharge + .15 * hit - .16 * rise],
    });
}
