'use strict';

const cliffPadImages = {};
const cliffPadReady = loadSurveyLayers(cliffPadParts, cliffPadImages);

function drawCliffPad(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const creep = mode === 'move' ? Math.sin(seconds * 11) : 0;
  const spring = mode === 'attack' ? pulse : 0;
  const whip = mode === 'finisher' ? pulse * Math.sin(2 * Math.PI * phase) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const perk = mode === 'victory' ? pulse : 0;

  drawSurveyLayers(ctx, cliffPadParts, cliffPadImages,
    x + scale * (14 * spring - 13 * whip - 7 * hit),
    y + scale * (2 * creep - 6 * spring + 5 * fall), scale, 1 - fall, {
      tail: [.21 * creep - .25 * spring + .54 * whip + .16 * hit + .19 * fall - .23 * perk],
      rear_pads: [-.18 * creep + .29 * spring - .15 * whip],
      front_pads: [.19 * creep - .20 * spring + .22 * whip],
      chassis: [0],
    });
}
