'use strict';

// The painted layers keep their original pivots. Each track supplies an
// angle and vertical travel at a distinct point in the chosen action.
function paintedKeyframeRig(parts, clips, strideHz, parents = {}) {
  const images = {};
  const ready = loadSurveyLayers(parts, images);

  const names = Object.keys(parts);
  const pivots = Object.fromEntries(names.map(name => [name,
    parts[name].pivot.map((coordinate, axis) => coordinate + parts[name].origin[axis])]));
  const linked = Object.keys(parents);

  function inherit(name, poses, resolved) {
    if (resolved.has(name)) return;
    const parent = parents[name];
    if (parent) {
      inherit(parent, poses, resolved);
      const [angle, y, size, x] = poses[parent];
      const [localAngle, localY, localSize] = poses[name];
      const [dx, dy] = pivots[name].map((value, axis) => value - pivots[parent][axis]);
      const sin = Math.sin(angle), cos = Math.cos(angle);
      poses[name] = [angle + localAngle,
        y + size * (dx * sin + (dy + localY) * cos) - dy, size * localSize,
        x + size * (dx * cos - (dy + localY) * sin) - dx];
    }
    resolved.add(name);
  }

  function draw(ctx, x, y, scale, mode, seconds) {
    const clip = clips[mode];
    const phase = mode === 'move' ? seconds * strideHz % 1 : Math.min(1, seconds / 2.4);
    const fall = mode === 'death' ? phase : 0;
    const hit = mode === 'hit' ? Math.sin(Math.PI * phase) : 0;
    const lift = mode === 'victory' ? Math.sin(Math.PI * phase) : 0;
    const poses = {};
    for (const name of names) {
      const track = clip?.parts[name];
      if (!track) {
        poses[name] = [fall * .18, 0, 1, 0];
        continue;
      }
      const [angle, travel, timing, swell = 0] = track;
      const weight = mode === 'move'
        ? Math.sin(2 * Math.PI * (phase + timing))
        : phase < timing ? phase / timing : (1 - phase) / (1 - timing);
      const spin = (clip.spins?.[name] || 0) * phase * 2 * Math.PI;
      poses[name] = [angle * weight + spin, travel * weight, 1 + swell * weight, 0];
    }

    if (linked.length) {
      const resolved = new Set();
      for (const name of linked) inherit(name, poses, resolved);
    }
    const envelope = Math.sin(Math.PI * phase) ** 2;
    const thrust = clip ? clip.thrust * envelope : 0;
    const deformation = clip?.body && {
      stretch: clip.body[0] * envelope,
      height: 1 + clip.body[1] * envelope,
      ripple: clip.body[2],
      phase: 2 * Math.PI * phase,
    };
    drawSurveyLayers(ctx, parts, images,
      x + scale * (thrust - 5 * hit), y + scale * (10 * fall - 5 * lift),
      scale, 1 - fall, poses, deformation);
  }

  return {ready, draw};
}
