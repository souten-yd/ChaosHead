'use strict';

const swarm = [
  {
    id:'swarm-stitch', name:'ステッチ', rank:'機体', mobility:'三機編隊・狭所飛行',
    origin:'崩れた通気坑を糸状の回線でつないだ補修機。三機が前後に並び、最後尾から順に上昇して障害物を越える。',
    colors:['#aede82','#3c5845','#fff4ad'], formation:'chain', nodes:3, size:11,
    weapons:['継ぎ目短射','交差縫い','貫通縫合'],
  },
  {
    id:'swarm-lantern', name:'キャリア・ランタン', rank:'機体', mobility:'着地と浮遊の交替',
    origin:'集落の誘導灯を運ぶ四機。着地した一機が基準点になり、残りが次の安全地点を探る。',
    colors:['#83cfdf','#305265','#ffc978'], formation:'relay', nodes:4, size:10,
    weapons:['走査杭','四点網','灯列掃射'],
  },
  {
    id:'swarm-sieve', name:'シーヴ・ゲート', rank:'中ボス', mobility:'多列滑空',
    origin:'砂塵の中から救難信号を拾う八機一組の観測隊。列ごとに速度を変え、崩落が来た方向に厚い面を作る。',
    colors:['#d5c9f2','#544668','#f5da85'], formation:'gate', nodes:8, size:9,
    weapons:['八点リレー','濾過壁','格子圧縮'],
  },
  {
    id:'swarm-palisade', name:'パリセード', rank:'中ボス', mobility:'六機・地表包囲',
    origin:'救助区画に立入境界を示す散開機。交互に着地して路面を測り、囲みを一面ずつ開き直す。',
    colors:['#f1a78b','#533f50','#ffe7a2'], formation:'fence', nodes:6, size:12,
    weapons:['柵際斉射','片開き襲撃','封鎖交点'],
  },
  {
    id:'swarm-meridian', name:'メリディアン', rank:'大ボス', mobility:'二重編隊・同期転回',
    origin:'分散都市の気象観測網を再編した二つの飛行冠。内側が計測を受け持ち、外側が襲来方向に展開する。中心に母艦は存在しない。',
    colors:['#bdcee9','#253951','#8ef7cd'], formation:'crowns', nodes:14, size:8,
    weapons:['外冠連射','双冠すり抜け','子午線・双冠干渉'],
  },
  {
    id:'swarm-crib', name:'クリブ・クロウ', rank:'機体', mobility:'五機・交互多脚',
    origin:'倒れた家屋の下を探る五機。前列が脚を揃えて隙間を読み、後列が支持点を引き継ぐ。',
    colors:['#b6c998','#40554b','#ffd78f'], formation:'crib', chassis:'crawler', nodes:5, size:11,
    weapons:['支脚連射','枠組み固定','前列押し上げ'],
  },
  {
    id:'swarm-kestrel', name:'ケストレル・ドロップ', rank:'機体', mobility:'四機・交互着地',
    origin:'高所から物資を降ろす四機。二機が展翼して留まり、残りは翼を折って次の地点に着地する。',
    colors:['#a5bdd9','#334650','#ffe4a5'], formation:'drops', chassis:'folding', nodes:4, size:10,
    weapons:['滑降短射','折翼急落','連続着地撃'],
  },
  {
    id:'swarm-spool', name:'リール・ハンド', rank:'機体', mobility:'二機分離・索巻き',
    origin:'地下経路へ索を通す一組。先に進む側と巻き戻す側を一定間隔で交替し、曲がり角で索が絡まないようにする。',
    colors:['#ddae8d','#654859','#d8fff3'], formation:'spool', chassis:'reel', nodes:2, size:13,
    weapons:['索端弾','回線引戻し','双巻胴締め'],
  },
  {
    id:'swarm-delta', name:'デルタ・ステップ', rank:'機体', mobility:'三機・跳躍交替',
    origin:'斜面で崩れた足場を計る三機。二点を残し、一機ずつ跳んで三角形を組み直す。',
    colors:['#d4bcdf','#4e4265','#f2ffaf'], formation:'delta', chassis:'spring', nodes:3, size:12,
    weapons:['三角弾','支点跳び','三点同時踏破'],
  },
  {
    id:'swarm-skiff', name:'スキフ・ファン', rank:'機体', mobility:'五機・側方ホバー',
    origin:'水路の漂流物を岸へ寄せる扇隊。左右のベーンを逆向きに倒し、隊列を保ったまま横へ滑る。',
    colors:['#9de7da','#355861','#ffc7ad'], formation:'fan', chassis:'vane', nodes:5, size:10,
    weapons:['扇端短射','側滑り牽制','水路横断圧'],
  },
  {
    id:'swarm-latch', name:'ラッチ・モザイク', rank:'機体', mobility:'四機連結・分割走行',
    origin:'運べない大きさの荷物を四隅から持ち上げる機体。走行時は前後の連結を外し、停止時に四枚が荷台へ閉じる。',
    colors:['#e0c784','#574f39','#c6e8ed'], formation:'mosaic', chassis:'latch', nodes:4, size:11,
    weapons:['角板短射','荷台連結','四隅圧締'],
  },
  {
    id:'swarm-portcullis', name:'ポートカリス', rank:'中ボス', mobility:'十機・折り重ね列',
    origin:'崩落時に通路を支える二列の補修群。列ごとに荷重を交替し、門の左右を同時に閉じる。',
    colors:['#c6d9a4','#485941','#ffe1a6'], formation:'portcullis', chassis:'latch', nodes:10, size:9,
    weapons:['柱端射','門枠閉じ','十点荷重落とし'],
  },
  {
    id:'swarm-chevron', name:'シェブロン・メッセンジャー', rank:'中ボス', mobility:'七機・先導交替',
    origin:'前線の通信を受け渡す七機。先導機が信号を渡すと後尾へ下がり、矢尻全体が向きを変える。',
    colors:['#b0c9ed','#3f5067','#f7c2ac'], formation:'chevron', chassis:'folding', nodes:7, size:10,
    weapons:['先導短射','矢尻交替','斜列交差射'],
  },
  {
    id:'swarm-caisson', name:'ケーソン・ウォーカー', rank:'中ボス', mobility:'八機・分割多脚',
    origin:'軟らかい地盤に基礎を運ぶ二組の歩行群。片方が基礎を持ち上げ、もう片方が足場を組み直す。',
    colors:['#e2b6a0','#5d4650','#cbffe2'], formation:'caisson', chassis:'crawler', nodes:8, size:11,
    weapons:['脚座斉射','基礎引き込み','交互圧締'],
  },
  {
    id:'swarm-loom', name:'ヘリカル・ルーム', rank:'大ボス', mobility:'十六機・二重螺旋',
    origin:'分散都市の防災線を空中で織る二重螺旋群。八機ずつが逆に回り、崩れた側の八機を他方が追い越して穴を埋める。',
    colors:['#d3b6eb','#4f426b','#fff0a4'], formation:'loom', chassis:'vane', nodes:16, size:8,
    weapons:['螺旋順射','二列追越し','全節・干渉織り'],
  },
  {id:'swarm-shuttle', name:'シャトル・ウィーヴ', rank:'機体', mobility:'五機・左右交差',
   origin:'切れた防風索をつなぐ補修群。左右に分かれて交差し、受け渡し役だけを中央へ寄せる。',
   colors:['#acd6c7','#374f56','#ffe09a'], formation:'shuttle', chassis:'folding', nodes:5, size:10,
   weapons:['交差短射','シャトル退避','五機横断織り']},
  {id:'swarm-raft', name:'ラフト・キー', rank:'機体', mobility:'四機・接地支点交替',
   origin:'水路で荷台を組む機体。四隅のうち一隅だけを固定し、他の機体を回して荷台の向きを変える。',
   colors:['#d7bd9a','#62534f','#c4f8e8'], formation:'raft', chassis:'latch', nodes:4, size:11,
   weapons:['隅板短射','支点固定','四隅締め戻し']},
  {id:'swarm-stepwell', name:'ステップウェル', rank:'機体', mobility:'六機・段差送り',
   origin:'崩れた斜面を調べる歩行群。低い段で足場を確かめた組が、高い段にいる組へ移動の合図を送る。',
   colors:['#b6b7df','#494661','#f8d9a1'], formation:'steps', chassis:'crawler', nodes:6, size:10,
   weapons:['段端短射','下段先行','三段追い上げ']},
  {id:'swarm-bastion',name:'バスティオン・リレー',rank:'中ボス',mobility:'十機・二列展開',
   origin:'壊れた堤防へ補強材を並べた群機。後列が前列の隙間へ入り、交替しながら壁を沿岸へ送る。',
   colors:['#c6cc9a','#4c5546','#ffdc9a'],formation:'bastion',chassis:'latch',nodes:10,size:10,
   weapons:['列端順射','交替壁','二列閉塞']},
  {id:'swarm-asterism',name:'アステリズム・フリート',rank:'大ボス',mobility:'十八機・小隊分離',
   origin:'離れた集落へ観測点を置く三小隊。各隊が広がって計測し、号令なしで結果を共有して再集結する。',
   colors:['#b8c8ed','#42486b','#e9fb9c'],formation:'asterism',chassis:'vane',nodes:18,size:8,
   weapons:['小隊順射','分隊退避','三小隊・星図連鎖']},
  {id:'swarm-bellows',name:'ベローズ・シェルター',rank:'中ボス',mobility:'十二機・蛇腹屈伸',
   origin:'坑道火災で避難路へ空気を送った換気群。六組の蝶番機が順に開き、閉鎖区画を地表に沿って押し進める。',
   colors:['#e6a579','#493b55','#a5f1ef'],formation:'bellows',chassis:'hinge',nodes:12,size:9,
   weapons:['排気弁短射','蛇腹前進','十二節・圧縮噴流']},
  {id:'swarm-weir',name:'タイダル・ウィア',rank:'大ボス',mobility:'二十機・四堰分流',
   origin:'低地都市の洪水を四方へ逃がした浮遊堰群。五機ずつで樋を組み、隣接する堰が詰まれば流れを引き受ける。',
   colors:['#7ed9c5','#343951','#f9bbdb'],formation:'weir',chassis:'sluice',nodes:20,size:7,
   weapons:['堰口水撃','分流引き込み','四堰・越流収束']},
  {id:'swarm-roller-bridge',name:'ローラー・ブリッジ',rank:'機体',mobility:'六機・前転架橋',
   origin:'瓦礫の切れ目に橋を渡す補修群。後方の三機が荷重を支える間に、前方の三機が回転して次の橋脚を作る。',
   colors:['#e4bc94','#4a4158','#c3f5b0'],formation:'bridge',chassis:'reel',nodes:6,size:11,
   weapons:['車輪端短射','前転踏み込み','架橋押し渡し']},
  {id:'swarm-plumb',name:'プラム・ライン',rank:'機体',mobility:'六機・吊り下げ測量',
   origin:'崩落箇所の深さを測る六機組。測量台を支える上段が軸となり、三対の端末が縦に離れて落差を測る。',
   colors:['#9abbf0','#394b46','#fbceae'],formation:'plumb',chassis:'hinge',nodes:6,size:10,
   weapons:['落差照射','対端末退避','三段過電流']},
  {id:'swarm-caliper',name:'キャリパー・ラン',rank:'機体',mobility:'八機・左右挟み込み',
   origin:'氷の割れ目を測る二組の機体。外側の二列が互いに寄りながら交互に先端を送り出す。',
   colors:['#c7cbf5','#43476d','#ffc08e'],formation:'caliper',chassis:'latch',nodes:8,size:9,
   weapons:['測脚短射', '二列挟撃', '測幅切断']},
  {id:'swarm-ferry',name:'フェリー・ベント',rank:'機体',mobility:'六機・上下受け渡し',
   origin:'地下街の排気路へ交換材を運ぶ群機。昇る列と降りる列が端で入れ替わる。',
   colors:['#c5ddae','#3d5950','#f0aac3'],formation:'ferry',chassis:'folding',nodes:6,size:11,
   weapons:['搬送端射', '列交差防壁', '双列排気圧']},
  {id:'swarm-trebuchet',name:'トレビュシェット',rank:'中ボス',mobility:'九機・転がり振り子',
   origin:'海岸で大型の救命具を投げた群機。接地側が支点を保ち、先端の三機が大きく振り抜く。',
   colors:['#e5b28f','#634550','#bcffd7'],formation:'trebuchet',chassis:'reel',nodes:9,size:10,
   weapons:['索端斉射', '振り子突撃', '九点投擲']},
  {id:'swarm-honeycomb',name:'ハニカム・サージ',rank:'中ボス',mobility:'十二機・鱗状列波',
   origin:'微小岩片から観測所を守った鱗列。外列が空けた隙間に内列が入り、波を端へ伝える。',
   colors:['#dcbd82','#574637','#b3dfef'],formation:'honeycomb',chassis:'latch',nodes:12,size:9,
   weapons:['鱗端順射', '鱗列交替', '全列反射波']},
  {id:'swarm-outrigger',name:'アウトリガー・クロス',rank:'中ボス',mobility:'十機・片舷支持',
   origin:'強風の採掘桟橋を監視した二つの側列。片側が留まり、反対側が先を回る。',
   colors:['#9ddbcc','#36536a','#f7d3b0'],formation:'outrigger',chassis:'vane',nodes:10,size:9,
   weapons:['帆端射', '支持列回し', '両舷交差刃']},
  {id:'swarm-tumbler',name:'タンブラー・アーク',rank:'中ボス',mobility:'十五機・三連弓転回',
   origin:'崩れる谷を越える三組の弓形群機。最後尾が先に回り込み、残る二組が順に続く。',
   colors:['#d8a5d4','#4f4165','#f7edb5'],formation:'tumbler',chassis:'spring',nodes:15,size:8,
   weapons:['弓端射', '三連突進', '三弓落とし']},
];

function swarmPosition(unit, i, mode, t, wave) {
  const active = mode === 1;
  const a = i * Math.PI * 2 / unit.nodes;
  const pulse = Math.sin(t * (active ? 6 : 2.3) - i*.9);
  switch(unit.formation) {
    case 'chain':
      return [(1-i)*40 + wave*i*12, pulse*(active?29:9) + wave*(i-1)*27, pulse*.45];
    case 'relay': {
      const grounded = Math.floor(t*2)%4 === i;
      return [Math.cos(a)*56 + (grounded?0:pulse*13), grounded ? 45 : Math.sin(a)*34-12 + wave*i*5, a*.28];
    }
    case 'gate':
      return [(i%4-1.5)*(28+wave*12) + (i<4 ? -1:1)*pulse*(active?14:4), (i<4 ? -1:1)*(36-wave*24) + pulse*7, (i<4 ? -1:1)*wave*.52];
    case 'fence':
      return [Math.cos(a)*73 + (i===0 ? wave*58 : 0), Math.sin(a)*37 + pulse*(active?21:4), a + wave*.37];
    case 'crib':
      return [(i-2)*25+pulse*(active?10:4), 18+(i%2)*18-Math.max(0,pulse)*9-wave*(i===2?21:0),pulse*.16];
    case 'drops': {
      const landing=(1+Math.cos(t*(active?4.6:2.6)+i*Math.PI))*.5;
      return [(i-1.5)*34+wave*(i%2?12:-12),-30+landing*(active?74:47)+wave*20,i%2?landing*.48:-landing*.48];
    }
    case 'spool':
      return [(i?1:-1)*(43+wave*28)+pulse*(active?26:9),pulse*24,i*Math.PI+pulse*.19];
    case 'delta': {
      const jump=Math.max(0,Math.sin(t*(active?5.2:2.7)+i*tau/3));
      return [Math.cos(a)*(50+wave*25),Math.sin(a)*28-jump*(active?34:16),a+jump*.27];
    }
    case 'fan':
      return [(i-2)*(25+wave*9),Math.abs(i-2)*16-22+pulse*(active?13:5),i*.25-.5+pulse*.17];
    case 'mosaic': {
      const shift=active?12+pulse*8:8-wave*7;
      return [((i%2)*2-1)*(19+shift), (i<2?-1:1)*(16+shift)+pulse*4, (i%2?1:-1)*wave*.33];
    }
    case 'portcullis': {
      const side=i<5?-1:1;
      const col=i%5-2;
      return [col*(22+wave*7)+side*wave*21,side*(32-wave*20)+pulse*(active?13:5),side*wave*.53];
    }
    case 'chevron': {
      const lead=Math.floor(t*(active?2.7:1.2))%7;
      const slot=(i+7-lead)%7;
      const row=Math.ceil(slot/2);
      return [57-row*32+wave*(slot%2?16:-14), (slot%2?1:-1)*row*(13+wave*5)+pulse*4, pulse*.25+wave*.35];
    }
    case 'caisson': {
      const block=i<4?-1:1;
      const leg=(i%4)-1.5;
      const lift=Math.max(0,Math.sin(t*(active?5:2)*1.1+block*Math.PI*.5));
      return [block*(44+wave*28)+leg*16+pulse*(active?12:4),20+(i%2)*20-lift*18,block*wave*.16];
    }
    case 'loom': {
      const side=i<8?-1:1;
      const slot=i%8;
      const spin=t*(active?2.6:1.15);
      const helix=slot*.75+spin*side;
      return [(slot-3.5)*(19+wave*5)+side*wave*16,Math.sin(helix)*(32+wave*18)+side*8,Math.cos(helix)*.66];
    }
    case 'shuttle': {
      const lane=i-2;
      const exchange=Math.sin(t*(active?4.8:2.2)+lane*.8);
      return [lane*(23+wave*8)+exchange*(active?28:8),exchange*(31-wave*12),exchange*.65];
    }
    case 'raft': {
      const corner=(i+Math.floor(t*(active?2.4:1)))%4;
      const a=corner*tau/4+wave*.6;
      return [Math.cos(a)*(42-wave*15),Math.sin(a)*(33-wave*12)+pulse*5,a];
    }
    case 'steps': {
      const step=Math.floor(i/2);
      const lift=Math.max(0,Math.sin(t*(active?5:2)+step*1.3));
      return [(step-1)*43+(i%2)*18+pulse*8+wave*step*12,36-step*24-lift*(active?23:9),pulse*.19];
    }
    case 'bastion': {
      const row=i<5?-1:1, col=i%5-2;
      const travel=t*(active?4.2:1.9);
      const slide=Math.sin(travel+row*Math.PI*.5);
      return [col*(22+wave*8)+row*(12+slide*18),row*(27-wave*14)+pulse*5,slide*.23+wave*row*.47];
    }
    case 'asterism': {
      const squad=Math.floor(i/6), index=i%6;
      const angle=squad*tau/3+t*(active?1.4:.48);
      const orbit=index*tau/6+t*(squad===1?-1.2:1.2);
      const split=40+wave*31+(active?Math.sin(t*2+squad)*11:0);
      return [Math.cos(angle)*split+Math.cos(orbit)*21,Math.sin(angle)*split*.73+Math.sin(orbit)*18,orbit];
    }
    case 'bellows': {
      const pair=Math.floor(i/2);
      const side=i%2===0?-1:1;
      const fold=Math.sin(t*(active?6:2.3)-pair*.8);
      return [(pair-2.5)*(23-wave*8)+fold*8,side*(13+8*fold)+pair*5-10,side*fold*.85];
    }
    case 'weir': {
      const gate=Math.floor(i/5);
      const slot=i%5-2;
      const heading=gate*tau/4+t*(active?1.7:.34);
      const radius=49+Math.sin(t*3+gate)*7+wave*20;
      return [Math.cos(heading)*radius-Math.sin(heading)*slot*12,
        Math.sin(heading)*radius*.65+Math.cos(heading)*slot*10,heading+slot*.16];
    }
    case 'bridge': {
      const block=Math.floor(i/3);
      const step=t*(active?4.4:1.4)+block*Math.PI;
      const roll=Math.max(0,Math.sin(step));
      return [block*59-29+(i%3-1)*15+roll*(active?16:5)+wave*17,
        32-(i%3)*13-roll*24,roll*1.8+wave*.85];
    }
    case 'plumb': {
      const pair=Math.floor(i/2);
      const side=i%2===0?-1:1;
      const sway=Math.sin(t*(active?4.2:1.8)-pair*.82);
      return [side*(17+pair*9)+sway*(active?23:7), (pair-1)*(29+wave*14),side*(sway*.54+wave*.42)];
    }
    case 'caliper': {
      const side=i<4?-1:1;
      const slot=i%4-1.5;
      return [slot*27+side*pulse*(active?14:5),side*(31-wave*24+slot*4),side*(.25+wave*.35)];
    }
    case 'ferry': {
      const side=i<3?-1:1;
      const angle=t*(active?3:.9)+(i%3)*tau/3;
      return [side*(34+wave*23)+Math.cos(angle)*21,Math.sin(angle)*35+side*wave*14,angle*.65];
    }
    case 'trebuchet': {
      const arm=Math.floor(i/3);
      const reach=(i%3+1)*17;
      const angle=arm*.7+Math.sin(t*(active?4:1.8)+arm)*.7+wave*1.4;
      return [-27+Math.cos(angle)*reach+arm*16,26-Math.sin(angle)*reach,angle];
    }
    case 'honeycomb': {
      const row=Math.floor(i/4);
      const col=i%4;
      const ripple=Math.sin(t*(active?6:2)-col*.9-row);
      return [(col-1.5)*28+row*8+ripple*13,(row-1)*(24+wave*14)+ripple*6,ripple*.36];
    }
    case 'outrigger': {
      const side=i<5?-1:1;
      const x=(i%5-2)*23;
      const swing=Math.sin(t*(active?3.5:1.3)+side*.9);
      return [x*Math.cos(swing*.52)+side*wave*30,side*(26+wave*11)+x*swing*.41,swing*.6];
    }
    case 'tumbler': {
      const group=Math.floor(i/5);
      const angle=(i%5-2)*.43+t*(active?3.9:.53)+group*.68;
      return [(group-1)*(43+wave*15)+Math.cos(angle)*22,Math.sin(angle)*37+group*4,angle];
    }
    case 'crowns': {
      const inner=i<7;
      const turn=(i%7)*Math.PI*2/7+(inner ? -t:t)*(active ? 1.35:.58);
      const radius=(inner?34:71)+wave*(inner?8:-9);
      return [Math.cos(turn)*radius + (inner? -1:1)*wave*35,Math.sin(turn)*radius*.76,turn];
    }
  }
}

function swarmPod(unit,x,y,angle,pulse) {
  const [edge,shell,light]=unit.colors;
  const s=unit.size;
  ctx.save();
  ctx.translate(x,y);
  ctx.rotate(angle);
  if(unit.chassis==='crawler'||unit.chassis==='spring') {
    const legs=unit.chassis==='crawler'?[-.6,0,.6]:[-.48,.48];
    for(const side of [-1,1])for(const leg of legs){
      const knee=[leg*s+pulse*side*4,side*s*.82];
      swarmCircuit([[leg*s,0],knee,[knee[0]+4,side*s*1.12]],edge,2.3);
    }
  }
  if(unit.chassis==='reel'){
    ctx.beginPath();
    ctx.arc(0,0,s*.91,0,tau);
    ctx.strokeStyle=edge;
    ctx.lineWidth=2;
    ctx.stroke();
  }
  if(unit.chassis==='hinge'||unit.chassis==='sluice'){
    const hinge=unit.chassis==='hinge';
    const jaw=hinge?[[0,0],[s,0],[s*.66,s*.5],[0,s*.32]]:
      [[0,0],[s*.7,0],[s*1.25,s*.66],[s*.14,s*.78]];
    for(const side of [-1,1]){
      ctx.save();
      ctx.scale(1,side);
      ctx.rotate(.35+pulse*(hinge?.55:.35));
      plate(jaw,shell,edge);
      ctx.restore();
    }
    ctx.fillStyle=light;
    ctx.fillRect(-s*.45,-1.5,s*.65,3);
    ctx.restore();
    return;
  }
  if(unit.chassis==='latch'){
    const spread=pulse*2.3;
    plate([[-s,-s*.8],[s*.65,-s*.8-spread],[s,s*.65],[-s*.6,s*.88]],shell,edge);
    swarmCircuit([[-s*.45,s*.53],[s*.73,s*.53]],light,2);
    ctx.restore();
    return;
  }
  const art=factionArt.get(unit.id);
  if(art)ctx.drawImage(art.hull,-s,-s*.73,s*2,s*1.46);
  else plate([[-s,-s*.48],[-s*.1,-s*.73],[s,s*.05],[-s*.1,s*.73],[-s,s*.48]],shell,edge);
  for (const sign of [-1,1]) {
    ctx.save();
    ctx.translate(-s*.25,sign*s*.25);
    ctx.rotate(sign * pulse*(unit.chassis==='folding'?1.12:unit.chassis==='vane'?.81:.52));
    if(art){
      ctx.scale(1,sign);
      ctx.drawImage(art.fin,-s*.5,-s*.08,s*.74,s*1.02);
    }else plate([[-s*.5,0],[s*.24,0],[0,sign*s*.94],[-s*.48,sign*s*.59]],edge,shell);
    ctx.restore();
  }
  if(!art){
    ctx.fillStyle=light;
    ctx.fillRect(0,-1.4,s*.45,2.8);
  }
  ctx.restore();
}

function swarmCircuit(points,color,width) {
  ctx.beginPath();
  points.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));
  ctx.strokeStyle=color;
  ctx.lineWidth=width;
  ctx.stroke();
}

function drawSwarm(unit,mode,t,battlePhase,attack,showEffects=true) {
  const battle=battlePhase!==undefined;
  const cycle=battle?battlePhase:t%2.3/2.3;
  const contact=battle&&(attack===2||attack===3);
  const transform=mode>=3||mode===2&&contact?Math.sin(cycle*Math.PI)**2:0;
  const [edge,,light]=unit.colors;
  const points=Array.from({length:unit.nodes},(_,i)=>swarmPosition(unit,i,mode,t,transform));
  ctx.save();
  if(!battle){
    ctx.translate(222+(mode===1?Math.sin(t*2)*54:0),155);
    ctx.scale(1.6,1.6);
  }else if(mode===2&&contact){
    ctx.translate(transform*(attack===3?34:15),0);
  }
  if(mode===3 || mode===4 || unit.formation==='spool') {
    const opacity=ctx.globalAlpha;
    ctx.globalAlpha*=.3+.48*transform;
    if(unit.formation==='crowns'){
      for(const offset of [0,7])swarmCircuit([...points.slice(offset,offset+7),points[offset]],edge,1.8);
    }else{
      swarmCircuit(['chain','spool'].includes(unit.formation)?points:[...points,points[0]],edge,2);
    }
    ctx.globalAlpha=opacity;
  }
  for (const [i,[x,y,angle]] of points.entries()) swarmPod(unit,x,y,angle,Math.sin(t*6-i));
  if(showEffects && mode>=2 && !contact && !(battle&&attack===0) && cycle>.35 && cycle<.95) {
    const flight=(cycle-.35)/.6;
    if(mode===2) {
      for(const [i,[x,y]] of points.entries()){
        const shot=Math.max(0,flight*2-i*.11);
        if(shot>0 && shot<1)swarmCircuit([[x+shot*151,y],[x+shot*151+10,y]],light,2.2);
      }
    } else if(unit.formation==='bellows') {
      const x=82+flight*89;
      const height=mode===3?26:8+flight*37;
      for(const side of [-1,1]){
        swarmCircuit([...points.filter((_,i)=>i%2===(side===1?1:0)),
          [x-17,side*height],[x,side*height*.26]],light,mode===3?2:4);
      }
    } else if(unit.formation==='weir') {
      for(let i=0;i<points.length;i+=5){
        const gate=points.slice(i,i+5);
        const y=(i/5-1.5)*(mode===3?19:31)*(1-flight);
        const x=mode===3?158-flight*49:109+flight*69;
        swarmCircuit([...gate,[x-16,y],[x,mode===3?y:0]],light,mode===3?2:3);
      }
    } else if(mode===3 && unit.formation==='raft') {
      const x=107+flight*43;
      swarmCircuit([[x,-30],[x+11,0],[x,30]],light,5);
    } else if(mode===3 && unit.formation==='steps') {
      swarmCircuit([points[1],[88+flight*62,35],[133+flight*34,5]],light,3);
    } else if(mode===3 && unit.formation==='shuttle') {
      swarmCircuit([points[4],[112+flight*32,-28],[142+flight*40,22],points[0]],light,2.6);
    } else if(mode===3 && unit.formation==='bastion') {
      const x=102+flight*44;
      swarmCircuit([[x-17,-36],[x,-21],[x,21],[x-17,36]],light,4.7);
    } else if(mode===3 && unit.formation==='asterism') {
      for(const offset of [0,6,12]){
        const squad=points.slice(offset,offset+6);
        swarmCircuit([...squad,squad[0]],light,2.6);
      }
    } else if(mode===3 && unit.formation==='spool') {
      swarmCircuit([points[0],[148-flight*63,26],points[1]],light,3);
    } else if(mode===3 && unit.formation==='portcullis') {
      const tip=147-flight*38;
      for(const side of [-1,1])swarmCircuit([[58,side*29],[tip,side*(26-21*transform)],[tip,0]],light,3.8);
    } else if(mode===3 && unit.formation==='caisson') {
      swarmCircuit([points[2],[142-flight*54,38],points[6]],light,3.4);
    } else if(mode===3 && unit.formation==='loom') {
      for(const side of [0,8])swarmCircuit([...points.slice(side,side+8),[110+flight*52,(side?1:-1)*19]],light,2.2);
    } else if(mode===3 && ['crib','mosaic'].includes(unit.formation)) {
      swarmCircuit(points.map(([,y],i)=>[103+Math.sin(i+flight)*19,y]),light,4);
    } else if(mode===3) {
      const boundary=118+flight*64;
      for(const [i,p] of points.entries()) {
        const y=(i-(points.length-1)/2)*8;
        swarmCircuit([p,[boundary,y],[boundary+12,y+9]],light,1.3);
      }
    } else {
      const targetX=163+flight*54;
      for(const [i,p] of points.entries()) {
        let aim=0;
        if(unit.formation==='shuttle')aim=Math.sin(t*4+i)*32;
        if(unit.formation==='raft')aim=(i%2?1:-1)*(20-flight*12);
        if(unit.formation==='steps')aim=40-Math.floor(i/2)*(20+flight*12);
        if(unit.formation==='bastion')aim=(i<5?-1:1)*(33-flight*27);
        if(unit.formation==='asterism')aim=(Math.floor(i/6)-1)*(34-flight*16)+Math.sin(t*4+i)*8;
        if(unit.formation==='gate')aim=(i-3.5)*4;
        if(unit.formation==='crowns')aim=(i<7?-1:1)*18;
        if(unit.formation==='loom')aim=(i<8?-1:1)*Math.sin(t*5+i)*36;
        if(unit.formation==='portcullis')aim=(i<5?-1:1)*(6+flight*21);
        if(unit.formation==='chevron')aim=(i%2?1:-1)*(i%4)*12;
        if(unit.formation==='caisson')aim=(i<4?-1:1)*(19-flight*17);
        swarmCircuit([p,[targetX-18,aim*2],[targetX,aim]],light,2);
      }
      ctx.beginPath();
      ctx.ellipse(targetX,0,7+flight*18,4+flight*25,0,0,Math.PI*2);
      ctx.strokeStyle=light;
      ctx.stroke();
    }
  }
  ctx.restore();
}
