'use strict';

const argosySkiffImages = {};
const argosySkiffReady = loadSurveyLayers(argosySkiffParts, argosySkiffImages);

function drawArgosySkiff(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;
  const bank = mode === 'move' ? Math.sin(seconds * 7) : 0;
  const aim = mode === 'attack' ? pulse : 0;
  const brake = mode === 'special' ? pulse : 0;
  const surge = mode === 'finisher' ? pulse * Math.sin(2 * Math.PI * phase) : 0;
  drawSurveyLayers(ctx, argosySkiffParts, argosySkiffImages,
    x - scale * (14 * brake + 19 * surge + 6 * hit), y + scale * (3 * bank + 7 * fall - 6 * rise), scale, 1 - fall, {
      rear_drive: [.16 * bank - .14 * aim + .32 * brake + .36 * surge + .19 * fall],
      front_drive: [-.14 * bank + .19 * aim + .28 * brake - .30 * surge - .15 * hit],
      chassis: [0],
    });
}
