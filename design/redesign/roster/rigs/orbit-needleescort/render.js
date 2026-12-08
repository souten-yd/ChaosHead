'use strict';

const needleEscortImages = {};
const needleEscortReady = loadSurveyLayers(needleEscortParts, needleEscortImages);

function drawNeedleEscort(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;
  const bank = mode === 'move' ? Math.sin(seconds * 9) : 0;
  const burst = mode === 'attack' ? pulse * Math.sin(phase * 12 * Math.PI) : 0;
  const reverse = mode === 'special' ? pulse : 0;
  const dash = mode === 'finisher' ? pulse * Math.sin(2 * Math.PI * phase) : 0;
  drawSurveyLayers(ctx, needleEscortParts, needleEscortImages,
    x - scale * (22 * dash + 10 * reverse + 6 * hit + 5 * burst),
    y + scale * (3 * bank - 5 * reverse + 6 * fall - 5 * rise), scale, 1 - fall, {
      upper_fin: [.15 * bank - .26 * reverse + .34 * dash + .12 * fall],
      lower_fin: [.11 * bank + .23 * reverse - .31 * dash - .17 * fall],
      drive: [.10 * bank + .16 * reverse - .21 * dash - .14 * hit, 0, 1 + .09 * burst + .14 * rise],
      chassis: [0],
    });
}
