// Orbit grew from maintenance crews working outside rotating habitats.
globalThis.orbit = [
  {
    id: 'orbit-keel', name: 'キール・スレッド', rank: '機体', mobility: '浮遊',
    origin: '居住環の継ぎ目で配管を通した巡回艇。船首の三本の姿勢翼が射線と船体を別々に向ける。',
    colors: ['#66d5cc', '#203b48', '#fff0be'], body: 'keel',
    weapons: ['翼端三点射', '継ぎ目反転', '極軸収束'],
    joints: [
      { x: -24, y: -9, angle: -1.4, links: [32, 19], width: 8 },
      { x: -24, y: 9, angle: 1.4, links: [32, 19], width: 8 },
      { x: 22, y: 0, angle: 0, links: [19, 12], width: 6 },
    ],
  },
  {
    id: 'orbit-switchyard', name: 'スイッチヤード', rank: '中ボス', mobility: '四脚',
    origin: '無重力貨物駅の移設装置。四脚で地面をつかみ、巻胴を展開すると足場ごと射撃方向を変える。',
    colors: ['#e7a467', '#3d324c', '#81d9ff'], body: 'cradle',
    weapons: ['隅桁パルス', '空荷引き込み', '駅軸スイング'],
    joints: [
      { x: -30, y: -13, angle: -2.2, links: [25, 21], width: 11 },
      { x: 27, y: -13, angle: -0.9, links: [25, 21], width: 11 },
      { x: -30, y: 13, angle: 2.2, links: [25, 21], width: 11 },
      { x: 27, y: 13, angle: 0.9, links: [25, 21], width: 11 },
    ],
  },
  {
    id: 'orbit-periapsis', name: 'ペリアプシス', rank: '大ボス', mobility: '分節浮遊',
    origin: '居住環の軌道を直した分節式の移動工廠。五枚の帆をたたんで通過し、敵の前で二重の環へ組み替える。',
    colors: ['#cbbfff', '#252842', '#ffde82'], body: 'ring',
    weapons: ['帆縁交差射', '潮汐折り返し', '二重環・近点収束'],
    joints: [0, 1, 2, 3, 4].map(i => {
      const angle = i * Math.PI * 2 / 5;
      return {x: Math.cos(angle)*31, y: Math.sin(angle)*21, angle, links: [25, 18, 12], width: 12};
    }),
  },
];
