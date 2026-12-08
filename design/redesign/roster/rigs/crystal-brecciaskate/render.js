const brecciaSkateRig = paintedKeyframeRig(brecciaSkateParts, {
  move: {thrust:0, parts:{
    gimbal: [0.14, 0, 0],
    ski: [-0.1, 0, 0.3],
    blade: [0.12, 0, 0.64],
  }},
  attack: {thrust:12, parts:{
    gimbal: [0.23, 0, 0.49],
    ski: [0.08, -1, 0.44],
    blade: [-0.18, 0, 0.59],
  }},
  special: {thrust:-4, parts:{
    gimbal: [-0.4, 0, 0.37],
    ski: [0.11, 1, 0.35],
    blade: [0.17, 1, 0.68],
  }},
  finisher: {thrust:13, parts:{
    gimbal: [0.24, 0, 0.68],
    ski: [-0.13, -2, 0.56],
    blade: [-0.42, 0, 0.73],
  }},
}, 1.1);
