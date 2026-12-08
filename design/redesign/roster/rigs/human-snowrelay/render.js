'use strict';

const snowRelayImages = {};
const snowRelayReady = loadSurveyLayers(snowRelayParts, snowRelayImages);

function drawSnowRelay(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const rise = mode === 'victory' ? pulse : 0;
  const terrain = mode === 'move' ? Math.sin(seconds * 11) : 0;
  const aim = mode === 'attack' ? pulse : 0;
  const brake = mode === 'special' ? pulse : 0;
  const vault = mode === 'finisher' ? Math.max(0, 1 - Math.abs(phase - .59) * 6) : 0;
  drawSurveyLayers(ctx, snowRelayParts, snowRelayImages,
    x + scale * (11 * vault - 8 * brake - 5 * hit), y + scale * (2 * terrain - 7 * vault + 6 * fall), scale, 1 - fall, {
      skis: [.12 * terrain + .24 * brake - .38 * vault + .18 * fall],
      tread: [-.05 * terrain - .11 * vault],
      sensor: [.08 * terrain - .24 * aim + .32 * vault - .16 * hit + .20 * rise],
      chassis: [0],
    });
}
