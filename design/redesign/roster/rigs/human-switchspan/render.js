'use strict';

const switchSpanImages = {};
const switchSpanReady = loadSurveyLayers(switchSpanParts, switchSpanImages);

function drawSwitchSpan(ctx, x, y, scale, mode, seconds) {
  const phase = seconds % 2.4 / 2.4;
  const pulse = Math.sin(Math.PI * phase) ** 2;
  const crawl = mode === 'move' ? Math.sin(seconds * 12) : 0;
  const aim = mode === 'attack' ? pulse : 0;
  const deploy = mode === 'special' ? pulse : 0;
  const slam = mode === 'finisher' ? pulse * Math.sin(2 * Math.PI * phase) : 0;
  const hit = mode === 'hit' ? pulse : 0;
  const fall = mode === 'death' ? phase : 0;
  const lift = mode === 'victory' ? pulse : 0;
  drawSurveyLayers(ctx, switchSpanParts, switchSpanImages,
    x - scale * (12 * slam + 6 * hit), y + scale * (1.6 * crawl + 6 * fall), scale, 1 - fall, {
      tread: [.04 * crawl - .05 * slam],
      strut: [.07 * crawl + .14 * aim + .28 * deploy + .34 * slam + .15 * fall],
      chassis: [0],
      deck: [.06 * crawl + .19 * aim + .18 * deploy + .42 * slam - .14 * hit - .19 * lift],
    });
}
