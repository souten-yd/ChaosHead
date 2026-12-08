const perigeeTridentRig = paintedKeyframeRig(perigeeTridentParts, {
  move: {thrust:0, parts:{
    upper_prong: [-0.1, 0, 0.08],
    lower_prong: [0.13, 0, 0.4],
    drive: [0.09, 0, 0.52],
  }},
  attack: {thrust:9, parts:{
    upper_prong: [0.13, 1, 0.58],
    lower_prong: [-0.22, -2, 0.64],
    drive: [0.12, 0, 0.48],
  }},
  special: {thrust:-8, parts:{
    upper_prong: [-0.22, 0, 0.34],
    lower_prong: [0.32, 1, 0.46],
    drive: [0.18, 0, 0.48],
  }},
  finisher: {thrust:15, parts:{
    upper_prong: [-0.34, 0, 0.7],
    lower_prong: [0.41, 0, 0.73],
    drive: [-0.15, 0, 0.64],
  }},
}, 1.2);
