'use strict';

const tailShuntImages = {};
const tailShuntReady = loadSurveyLayers(tailShuntParts, tailShuntImages);

function drawTailShunt(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;
  const sweep = mode === 'move' ? Math.sin(seconds * 8) : 0;
  const lash = mode === 'attack' ? pulse * Math.sin(2 * Math.PI * phase) : 0;
  const twist = mode === 'finisher' ? pulse * Math.sin(2 * Math.PI * phase) : 0;
  drawSurveyLayers(ctx, tailShuntParts, tailShuntImages,
    x + scale * (14 * lash - 20 * twist - 6 * hit), y + scale * (2 * sweep - 6 * rise + 7 * fall), scale, 1 - fall, {
      tail_fan: [-.22 * sweep + .49 * lash + .61 * twist + .20 * fall],
      trunk: [.12 * sweep -.20 * lash -.30 * twist],
      head: [.06 * sweep + .14 * lash + .32 * twist -.19 * hit],
      chassis: [0],
    });
}
