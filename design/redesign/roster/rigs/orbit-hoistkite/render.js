'use strict';

const hoistKiteImages = {};
const hoistKiteReady = loadSurveyLayers(hoistKiteParts, hoistKiteImages);

function drawHoistKite(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const drift = mode === 'move' ? Math.sin(seconds * 6) : 0;
  const lower = mode === 'attack' ? pulse : 0;
  const surge = mode === 'finisher' ? pulse * Math.sin(2 * Math.PI * phase) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const lift = mode === 'victory' ? pulse : 0;
  drawSurveyLayers(ctx, hoistKiteParts, hoistKiteImages,
    x + scale * (16 * surge - 5 * hit), y + scale * (3 * drift - 5 * lower + 5 * fall - 5 * lift), scale, 1 - fall, {
      cradle: [.17 * drift + .35 * surge - .16 * hit, 7 * lower + 4 * fall],
      rear_nacelle: [-.12 * drift + .22 * lower - .33 * surge],
      chassis: [0],
      front_nacelle: [-.11 * drift + .29 * lower - .29 * surge + .14 * fall],
    });
}
