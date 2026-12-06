/* Portrait layers are optional until individually authored artwork is installed. */
export class PortraitPlayer {
  constructor(canvas, root="portraits") {
    this.canvas=canvas; this.ctx=canvas.getContext("2d"); this.root=root;
    this.cache=new Map(); this.generation=0; this.frame=0;
  }
  async load(path) {
    if(!this.cache.has(path)) {
      if(this.cache.size>=48) this.cache.delete(this.cache.keys().next().value);
      this.cache.set(path,new Promise(resolve=>{
        const img=new Image(); img.onload=()=>resolve(img); img.onerror=()=>resolve(null); img.src=path;
      }));
    }
    return this.cache.get(path);
  }
  async show(id,{direction="front",expression="neutral",pose="normal",mouth="closed",eye="normal"}={}) {
    if(!/^f\d+_\d+$/.test(id)) throw Error("Invalid portrait ID");
    const allowed={direction:["front","left","right"],expression:["neutral","anger","sad","smile","shock","hurt"],pose:["normal","salute","command","crossed","comms","hurt"],mouth:["closed","half","open","a","i","u","e","o"],eye:["normal","half","closed"]};
    for(const [key,value] of Object.entries({direction,expression,pose,mouth,eye})) if(!allowed[key].includes(value)) throw Error("Invalid portrait state");
    const token=++this.generation, base=this.root+"/"+id+"/";
    const [body,face,lips,eyes]=await Promise.all([
      this.load(base+direction+"/"+pose+".png"),
      this.load(base+direction+"/expression/"+expression+".png"),
      this.load(base+direction+"/mouth/"+mouth+".png"),
      this.load(base+direction+"/eye/"+eye+".png")
    ]);
    const fallback=body||await this.load(base+"front.png");
    if(token!==this.generation)return;
    const c=this.ctx,w=this.canvas.width,h=this.canvas.height;
    c.clearRect(0,0,w,h);
    if(fallback)c.drawImage(fallback,0,0,w,h);
    else {c.fillStyle="#353c45";c.fillRect(0,0,w,h);c.fillStyle="#eee";c.fillText(id+" / missing art",8,h/2);}
    if(body)for(const layer of [face,eyes,lips])if(layer)c.drawImage(layer,0,0,w,h);
    return {body:!!body,fallback:!!fallback,expression:!!face,mouth:!!lips,eye:!!eyes,complete:!!body&&!!face&&!!lips&&!!eyes,missing:[!body&&"body",!face&&"expression",!lips&&"mouth",!eyes&&"eye"].filter(Boolean)};
  }
  clear(){this.generation++;this.ctx.clearRect(0,0,this.canvas.width,this.canvas.height);}
}
export function mouthAt(text,index,{reading=null,finished=false}={}){
  if(finished)return "closed";
  const chars=Array.from(reading||text),raw=chars[index]||"";
  if(!raw||/[、。！？\s,.!?…「」『』んンっッ]/u.test(raw))return "closed";
  const code=raw.codePointAt(0),ch=code>=0x30a1&&code<=0x30f6?String.fromCodePoint(code-0x60):raw;
  const groups={a:"あかさたなはまやらわがざだばぱぁゃゎ",i:"いきしちにひみりぎじぢびぴぃ",u:"うくすつぬふむゆるぐずづぶぷぅゅゔ",e:"えけせてねへめれげぜでべぺぇ",o:"おこそとのほもよろをごぞどぼぽぉょ"};
  for(const [v,letters]of Object.entries(groups))if(letters.includes(ch))return v;
  return index%2?"half":"open";
}
