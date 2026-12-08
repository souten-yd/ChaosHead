'use strict';

const burrowTenderImages = {};
const burrowTenderReady = loadSurveyLayers(burrowTenderParts, burrowTenderImages);

function drawBurrowTender(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;
  const ripple = mode === 'move' ? Math.sin(seconds * 10) : 0;
  const drill = mode === 'attack' ? pulse : 0;
  const surge = mode === 'finisher' ? pulse * Math.sin(2 * Math.PI * phase) : 0;
  drawSurveyLayers(ctx, burrowTenderParts, burrowTenderImages,
    x + scale * (12 * drill - 21 * surge - 6 * hit), y + scale * (2 * ripple + 4 * drill + 6 * fall), scale, 1 - fall, {
      tail: [-.15 * ripple + .13 * drill + .27 * surge + .17 * fall],
      claw: [.19 * ripple -.24 * drill -.32 * surge],
      chassis: [0],
      auger: [.07 * ripple + .16 * drill + .42 * surge -.18 * hit -.15 * rise],
    });
}
