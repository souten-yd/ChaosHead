// Abyss machines inherit compliant pressure vessels and current-driven propulsion.
globalThis.abyss = [
  {
    id: 'abyss-siphon', name: 'サイフォン', rank: '機体', mobility: '屈曲遊泳',
    origin: '深海圧を逃がしながら配管をくぐる点検機。腹の弁で進行方向を変え、尾のノズルから圧力波を打つ。',
    colors: ['#61baad', '#244852', '#dfffc1'],
    weapons: ['弁口パルス', '逆流ターン', '深層水槌'],
    arms: 1, segments: 12, spacing: 7, taper: 13, cadence: 5.5, curl: .26,
  },
  {
    id: 'abyss-bathy', name: 'バティ・ヴェール', rank: '中ボス', mobility: '膜推進',
    origin: '海底の熱水井を守る覆膜機。左右の膜を逆向きに波打たせ、狭い区画でもその場で向きを変える。',
    colors: ['#dc8ead', '#532f57', '#ffdbad'],
    weapons: ['膜縁射', '熱水ベール', '両膜圧壊'],
    arms: 2, segments: 9, spacing: 8, taper: 17, cadence: 3.1, curl: .34,
  },
  {
    id: 'abyss-vent', name: 'ヴェント・カテドラル', rank: '大ボス', mobility: '多腕・反動浮上',
    origin: '熱水都市の循環機関が避難区画を切り離してできた移動艦。六本の取水腕を開いて制動し、束ねて一気に浮上する。',
    colors: ['#a3a1f9', '#313052', '#e5fc87'],
    weapons: ['六弁斉射', '取水圏陥没', '熱層反転'],
    arms: 6, segments: 8, spacing: 9, taper: 10, cadence: 2.2, curl: .46,
  },
];
