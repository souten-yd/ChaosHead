const flintKnotRig = paintedKeyframeRig(flintKnotParts, {
  move: {thrust:0, parts:{
    tail: [0.16, 0, 0.17],
    hind_leg: [0.24, -3, 0.5],
    head: [0.06, 1, 0.35],
    fore_leg: [-0.19, -4, 0],
  }},
  attack: {thrust:14, parts:{
    tail: [-0.14, 0, 0.42],
    hind_leg: [0.2, -2, 0.38],
    head: [-0.24, -1, 0.63],
    fore_leg: [0.12, 3, 0.71],
  }},
  special: {thrust:-3, parts:{
    tail: [0.17, 0, 0.31],
    hind_leg: [-0.18, 1, 0.4],
    head: [0.25, 4, 0.58],
    fore_leg: [-0.21, 0, 0.34],
  }},
  finisher: {thrust:16, parts:{
    tail: [-0.29, 0, 0.59],
    hind_leg: [0.23, -3, 0.62],
    head: [0.33, 2, 0.73],
    fore_leg: [0.18, 1, 0.74],
  }},
}, 1.35);
