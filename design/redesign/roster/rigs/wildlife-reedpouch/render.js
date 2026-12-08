'use strict';

const reedPouchImages = {};
const reedPouchReady = loadSurveyLayers(reedPouchParts, reedPouchImages);

function drawReedPouch(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const hop = mode === 'move' ? Math.abs(Math.sin(seconds * 7)) : 0;
  const leap = mode === 'attack' ? pulse : 0;
  const charge = mode === 'finisher' ? pulse : 0;
  const release = mode === 'finisher' ? Math.max(0, 1 - Math.abs(phase - .62) * 6) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const victory = mode === 'victory' ? pulse : 0;
  drawSurveyLayers(ctx, reedPouchParts, reedPouchImages,
    x + scale * (14 * leap + 8 * release - 6 * hit),
    y + scale * (-7 * hop - 13 * leap + 4 * charge + 7 * fall), scale, 1 - fall, {
      rear_leg: [.24 * hop + .27 * leap + .20 * charge - .17 * release],
      front_leg: [-.24 * hop - .29 * leap - .19 * charge + .22 * release],
      chassis: [0],
      pouch: [.09 * hop -.16 * charge + .20 * release - .14 * hit, 3 * charge + 4 * victory, 1 + .24 * charge - .18 * release + .14 * victory],
    });
}
