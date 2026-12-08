'use strict';

const reedRunnerImages = {};
const reedRunnerReady = loadSurveyLayers(reedRunnerParts, reedRunnerImages);

function drawReedRunner(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const roll = mode === 'move' ? Math.sin(seconds * 10) : 0;
  const aim = mode === 'attack' ? pulse : 0;
  const mark = mode === 'finisher' ? pulse : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const scan = mode === 'victory' ? pulse : 0;
  const mastLength = -.09 * roll + .08 * aim + .10 * mark - .16 * fall;

  drawSurveyLayers(ctx, reedRunnerParts, reedRunnerImages,
    x - scale * (5 * hit + 4 * aim), y + scale * (1.6 * roll + 5 * fall), scale, 1 - fall, {
      rear_wheels: [.11 * roll + .08 * fall],
      front_wheel: [.30 * roll - .10 * hit],
      mast: [0, 0, 1 + mastLength],
      chassis: [0],
      scope: [.14 * roll - .24 * aim + .39 * mark - .15 * hit + .20 * scan, -63 * mastLength],
    });
}
