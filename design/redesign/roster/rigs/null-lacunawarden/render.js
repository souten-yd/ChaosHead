const lacunaWardenRig = paintedKeyframeRig(lacunaWardenParts, {
  move: {thrust:0, parts:{
    top_lock: [0.15, 0, 0.22],
    bottom_lock: [-0.14, 0, 0.63],
    stern: [0.08, 1, 0.51],
  }},
  attack: {thrust:5, parts:{
    top_lock: [0.3, 0, 0.47],
    bottom_lock: [-0.26, 0, 0.61],
    stern: [-0.15, 0, 0.45],
  }},
  special: {thrust:-9, parts:{
    top_lock: [0.47, 0, 0.41],
    bottom_lock: [-0.46, 0, 0.43],
    stern: [0.11, 1, 0.3],
  }},
  finisher: {thrust:11, parts:{
    top_lock: [-0.35, 1, 0.69],
    bottom_lock: [0.31, 0, 0.74],
    stern: [-0.19, -1, 0.61],
  }},
}, 1.2);
