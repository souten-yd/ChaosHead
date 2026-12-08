'use strict';

const amberNettleImages = {};
const amberNettleReady = loadSurveyLayers(amberNettleParts, amberNettleImages);

function drawAmberNettle(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;
  const drift = mode === 'move' ? Math.sin(seconds * 6) : 0;
  const contract = mode === 'attack' ? pulse : 0;
  const surge = mode === 'finisher' ? pulse * Math.sin(2 * Math.PI * phase) : 0;
  drawSurveyLayers(ctx, amberNettleParts, amberNettleImages,
    x - scale * (17 * surge + 6 * hit), y + scale * (4 * drift - 6 * contract - 8 * rise + 6 * fall), scale, 1 - fall, {
      bell: [.06 * drift - .16 * contract + .18 * surge - .14 * hit, 0, 1 - .11 * contract + .16 * surge],
      rear_filaments: [.20 * drift + .27 * contract + .39 * surge + .18 * fall],
      front_filaments: [.13 * drift - .25 * contract + .30 * surge - .16 * fall],
      chassis: [0],
    });
}
