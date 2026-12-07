'use strict';

const prism = [
  {
    id:'prism-heliograph',name:'ヘリオグラフ',rank:'機体',mobility:'反射翼飛行',
    origin:'山間の集落へ日照を届けた飛行鏡。翼の根元と先端を別々に傾け、飛行中でも同じ場所に光を落とす。',
    colors:['#98cdf1','#264b69','#ffeaa9'], optics:'wings',
    weapons:['翼端パルス','反射角急転','日照一点収束'],
  },
  {
    id:'prism-collimator',name:'コリメーター',rank:'機体',mobility:'旋回鏡筒・単輪',
    origin:'トンネルを掘る前に測量線を通した保線機。単輪で方向転換し、上下二軸の鏡筒だけを測線へ残す。',
    colors:['#a0dbd3','#315755','#fed885'], optics:'wheel',
    weapons:['平行短射','斜行測線','軸線全開'],
  },
  {
    id:'prism-diopter',name:'ディオプター',rank:'中ボス',mobility:'鏡筒旋回・浮上',
    origin:'水蒸気越しに救助信号を読む移動観測台。内外のレンズ枠が逆向きに回り、探す方角だけに絞りが開く。',
    colors:['#d2a8e6','#50386a','#fff0bc'], optics:'iris',
    weapons:['絞り短射','視野走査','逆相焦点'],
  },
  {
    id:'prism-dome',name:'アペックス・ドーム',rank:'大ボス',mobility:'多鏡筒・架台歩行',
    origin:'レンズを持ち寄って作った巡回天文台。三基の鏡筒を別々に傾け、架台で荷重を受けて対空迎撃する。',
    colors:['#aebcf2','#35375a','#ffd992'], optics:'array',
    weapons:['三筒順射','天頂扇掃','焦点合成・全鏡迎撃'],
  },
];

function prismRay(points,color,width=2) {
  ctx.beginPath();
  points.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));
  ctx.lineWidth=width;
  ctx.strokeStyle=color;
  ctx.stroke();
}

function prismLens(x,y,r,unit) {
  const [edge,shell,light]=unit.colors;
  ctx.beginPath();
  ctx.arc(x,y,r,0,Math.PI*2);
  ctx.fillStyle=shell;
  ctx.fill();
  ctx.lineWidth=2;
  ctx.strokeStyle=edge;
  ctx.stroke();
  ctx.beginPath();
  ctx.arc(x,y,r*.63,-2.6,-.2);
  ctx.strokeStyle=light;
  ctx.stroke();
}

function prismTube(x,y,length,angle,unit) {
  const [edge,shell,light]=unit.colors;
  ctx.save();
  ctx.translate(x,y);
  ctx.rotate(angle);
  plate([[0,-8],[length*.71,-8],[length,-13],[length,13],[length*.71,8],[0,8]],shell,edge);
  prismRay([[0,-3],[length*.82,-3],[length,-7]],light,1.6);
  prismLens(0,0,6,unit);
  ctx.restore();
  return [x + length*Math.cos(angle), y + length*Math.sin(angle)];
}

function prismWings(unit,mode,t,phase) {
  const [edge,shell,light]=unit.colors;
  const charge=mode>=2?Math.sin(Math.PI*phase):0;
  const bank=Math.sin(t*(mode===1?4.1:2.2));
  ctx.translate(mode===1?Math.sin(t*2)*53:0,bank*(mode===1?22:6));
  plate([[-29,0],[-16,-17],[28,-9],[43,0],[28,9],[-16,17]],shell,edge);
  prismLens(15,0,8,unit);
  const tips=[];
  for (const side of [-1,1]) {
    ctx.save();
    ctx.translate(-5,side*10);
    ctx.rotate(side*(.53+charge*.61)+bank*.19);
    plate([[0,0],[-29,side*5],[-61,side*19],[-20,side*13]],shell,edge);
    ctx.translate(-57,side*17);
    ctx.rotate(-side*(.48+charge*.48));
    plate([[0,0],[-26,side*9],[-30,side*16],[0,side*7]],edge,light);
    tips.push(ctx.getTransform().transformPoint({x:-27,y:side*9}));
    ctx.restore();
  }
  if(mode<2||phase<.36)return;
  const inverse=ctx.getTransform().inverse();
  const target=98+(phase-.36)*150;
  for(const [i,tip] of tips.entries()) {
    const {x,y}=inverse.transformPoint(tip);
    if(mode===2)prismRay([[target,y],[target+12,y]],light,2.5);
    if(mode===3)prismRay([[x,y],[45,y*1.24],[target,(i?1:-1)*46]],edge);
    if(mode===4)prismRay([[x,y],[58,y*.53],[target,0]],light,3);
  }
}

function prismWheel(unit,mode,t,phase) {
  const [edge,shell,light]=unit.colors;
  const moving=mode===1;
  const a=Math.sin(t*(moving?5:2));
  const charge=mode>=2?Math.sin(phase*Math.PI):0;
  ctx.translate(moving?Math.sin(t*2)*52:0,a*2);
  prismLens(-6,28,25,unit);
  for(let i=0;i<6;i++){
    const spin=(moving?t*5:t*.7)+Math.PI*i/3;
    prismRay([[-6,28],[-6+Math.cos(spin)*20,28+Math.sin(spin)*20]],edge);
  }
  plate([[-34,9],[-26,-15],[14,-17],[26,7],[12,20],[-23,20]],shell,edge);
  const end=prismTube(1,-10,62,mode===3 ? charge*-.67 : a*.19,unit);
  if(mode<2||phase<.38)return;
  const x=96+(phase-.38)*165;
  if(mode===2)for(const dy of [-3,3])prismRay([[x,end[1]+dy],[x+20,end[1]+dy]],light);
  if(mode===3)prismRay([end,[x,-36+charge*23]],edge,2);
  if(mode===4)prismRay([end,[x,-9]],light,4+charge*6);
}

function prismIris(unit,mode,t,phase) {
  const [edge,shell,light]=unit.colors;
  const charge=mode>=2?Math.sin(phase*Math.PI):0;
  ctx.translate(mode===1 ? Math.sin(t*2.4)*65 : 0,Math.sin(t*3)*(mode===1?18:6));
  prismLens(0,0,47,unit);
  for (let i=0;i<6;i++) {
    const angle=i*Math.PI/3+t*.7;
    ctx.save();
    ctx.rotate(angle);
    plate([[18,0],[38,-15],[43,3],[26,10]],shell,edge);
    ctx.translate(21+charge*11,0);
    ctx.rotate(-t*1.2);
    plate([[-9,-3],[6,-3],[10,4],[-8,5]],edge,light);
    ctx.restore();
  }
  prismLens(0,0,9+charge*10,unit);
  if(mode<2||phase<.33)return;
  const aim=100+(phase-.33)*145;
  if(mode===2)prismRay([[31,0],[aim,0]],light,3);
  if(mode===3)for(const dy of [-19,0,19])prismRay([[16,0],[aim,dy+Math.sin(phase*6)*59]],edge,2);
  if(mode===4)for(const side of [-1,1])prismRay([[0,side*26],[aim-42,side*17],[aim,0]],light,3);
}

function prismArray(unit,mode,t,phase) {
  const [edge,shell,light]=unit.colors;
  const moving=mode===1;
  const charge=mode>=2?Math.sin(phase*Math.PI):0;
  ctx.translate(moving?Math.sin(t*1.6)*36:0,Math.sin(t*2)*3);
  for(const [i,x] of [-52,-15,24,54].entries()){
    const stride=Math.sin(t*(moving?5.5:1.7)+i*Math.PI);
    prismRay([[x*.8,20],[x+stride*12,42],[x+stride*16,65]],edge,7);
    prismRay([[x+stride*16-10,65],[x+stride*16+10,65]],light,4);
  }
  plate([[-66,5],[-46,-38],[22,-45],[56,-21],[58,18],[-48,28]],shell,edge);
  const ends=[-1,0,1].map(i=>prismTube(i*8-14,i*24,61-i*9,i*(.31+charge*.24)+Math.sin(t*2+i)*.08,unit));
  if(mode<2||phase<.32)return;
  const p=(phase-.32)/.68;
  for(const [i,end] of ends.entries()) {
    if(mode===2&&p>i*.16)prismRay([end,[112+p*112-i*13,end[1]]],light,2.8);
    if(mode===3)prismRay([end,[95+p*113,(i-1)*(29+p*38)]],edge,2.5);
    if(mode===4)prismRay([end,[121+p*29,(i-1)*17],[150+p*76,0]],light,3.5);
  }
  if(mode===4)prismLens(150+p*76,0,5+p*13,unit);
}

function drawPrism(unit,mode,t) {
  ctx.save();
  ctx.translate(230,157);
  ctx.scale(1.57,1.57);
  const render={wings:prismWings,wheel:prismWheel,iris:prismIris,array:prismArray};
  render[unit.optics](unit,mode,t,t%2.3/2.3);
  ctx.restore();
}
