const obsidianSutureRig = paintedKeyframeRig(obsidianSutureParts, {
  move: {thrust:0, parts:{
    upper_sickle: [-0.12, 0, 0.23],
    lower_sickle: [0.13, 0, 0.6],
    crystal_carriage: [0.04, 1, 0.74],
  }},
  attack: {thrust:5, parts:{
    upper_sickle: [0.34, 0, 0.58],
    lower_sickle: [-0.39, 0, 0.64],
    crystal_carriage: [0.1, -1, 0.6],
  }},
  special: {thrust:-3, parts:{
    upper_sickle: [-0.27, 0, 0.31],
    lower_sickle: [0.32, 0, 0.41],
    crystal_carriage: [-0.08, 0, 0.42],
  }},
  finisher: {thrust:10, parts:{
    upper_sickle: [0.49, 1, 0.68],
    lower_sickle: [-0.53, -1, 0.76],
    crystal_carriage: [0.13, 2, 0.72],
  }},
}, 1.0);
