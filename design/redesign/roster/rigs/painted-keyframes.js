'use strict';

// The painted layers keep their original pivots. Each track supplies an
// angle and vertical travel at a distinct point in the chosen action.
function paintedKeyframeRig(parts, clips, strideHz) {
  const images = {};
  const ready = loadSurveyLayers(parts, images);

  function draw(ctx, x, y, scale, mode, seconds) {
    const clip = clips[mode];
    const phase = mode === 'move' ? seconds * strideHz % 1 : Math.min(1, seconds / 2.4);
    const fall = mode === 'death' ? phase : 0;
    const hit = mode === 'hit' ? Math.sin(Math.PI * phase) : 0;
    const lift = mode === 'victory' ? Math.sin(Math.PI * phase) : 0;
    const poses = {};
    for (const name of Object.keys(parts)) {
      const track = clip?.parts[name];
      if (!track) {
        poses[name] = [fall * .18];
        continue;
      }
      const [angle, travel, timing] = track;
      const weight = mode === 'move'
        ? Math.sin(2 * Math.PI * (phase + timing))
        : phase < timing ? phase / timing : (1 - phase) / (1 - timing);
      poses[name] = [angle * weight, travel * weight];
    }

    const thrust = clip ? clip.thrust * Math.sin(Math.PI * phase) ** 2 : 0;
    drawSurveyLayers(ctx, parts, images,
      x + scale * (thrust - 5 * hit), y + scale * (10 * fall - 5 * lift),
      scale, 1 - fall, poses);
  }

  return {ready, draw};
}
