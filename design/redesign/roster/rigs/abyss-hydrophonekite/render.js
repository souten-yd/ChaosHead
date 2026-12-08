const hydrophoneKiteRig = paintedKeyframeRig(hydrophoneKiteParts, {
  move: {thrust:0, parts:{
    tail: [0.19, 1, 0.24],
    top_fin: [0.2, 0, 0],
    lower_fin: [-0.29, 0, 0.4],
  }},
  attack: {thrust:5, parts:{
    tail: [0.06, -3, 0.36],
    top_fin: [-0.28, 0, 0.42],
    lower_fin: [-0.42, 1, 0.56],
  }},
  special: {thrust:-10, parts:{
    tail: [-0.25, 2, 0.48],
    top_fin: [-0.35, 0, 0.38],
    lower_fin: [0.38, 0, 0.53],
  }},
  finisher: {thrust:12, parts:{
    tail: [0.33, -4, 0.78],
    top_fin: [0.19, 0, 0.64],
    lower_fin: [-0.61, -2, 0.7],
  }},
}, 1.6);
