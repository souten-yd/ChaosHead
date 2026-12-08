const cassetteDiverRig = paintedKeyframeRig(cassetteDiverParts, {
  move: {thrust:0, parts:{
    shutter: [-0.21, 1, 0.25],
    lower_fork: [0.06, -1, 0.72],
  }},
  attack: {thrust:8, parts:{
    shutter: [0.38, 1, 0.59],
    lower_fork: [-0.1, 0, 0.68],
  }},
  special: {thrust:-13, parts:{
    shutter: [-0.58, -1, 0.32],
    lower_fork: [0.13, 0, 0.53],
  }},
  finisher: {thrust:15, parts:{
    shutter: [0.48, 0, 0.77],
    lower_fork: [-0.2, 0, 0.7],
  }},
}, 0.8);
