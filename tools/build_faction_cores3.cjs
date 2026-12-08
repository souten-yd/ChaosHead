// Bake the same browser battle rig into the shared Animation.h pose order.
const {chromium}=require('playwright');
const fs=require('node:fs');
const path=require('node:path');
const {createHash}=require('node:crypto');
const {pathToFileURL}=require('node:url');
const root=path.resolve(__dirname,'..');
const width=72,height=56;
const catalog=JSON.parse(fs.readFileSync(path.join(root,'runtime/catalog.json')));
const attacks=['beam','machinegun','sword','ram','special','strongest','finisher'];
const sources=[...catalog.units,...(catalog.additions||[])].map(unit=>({
 key:unit.key,id:(catalog.factions.indexOf(unit.faction)<<8)|unit.id,attack:attacks.indexOf(unit.primary),
 side:unit.side==='enemy'?1:0,asset:'illustrated-'+unit.key+'.rgb'
}));
const clips=[[0,4,4],[1,8,12],[2,8,16],[3,3,15],[4,8,12],[5,4,8]];

function crc32(bytes){
 let crc=0xffffffff;
 for(const byte of bytes){
  crc^=byte;
  for(let bit=0;bit<8;bit++)crc=(crc>>>1)^((crc&1)?0xedb88320:0);
 }
 return (~crc)>>>0;
}

(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 let atlases;
 try{
  const page=await browser.newPage();
  await page.goto(pathToFileURL(path.join(root,'game/index.html')).href);
  atlases=await page.evaluate(async ({width,height,clips,sources})=>{
   await Promise.all([...illustratedRigs.values()].map(rig=>rig.ready));
   const canvas=document.createElement('canvas');
   canvas.width=width; canvas.height=height;
   const ctx=canvas.getContext('2d',{willReadFrequently:true});
   const poses=clips.flatMap(([state,count,fps])=>Array.from({length:count},(_,i)=>({state,phase:i/count,time:1000*i/fps})));
   return [...illustratedRigs.keys()].map(rigKey=>{
    const [key,stageTag]=rigKey.split('@');
    const [stageText,role]=stageTag?.split(':')||[];
    const stage=Number(stageText)||0;
    const {attack,side}=sources.find(source=>source.key===key);
    const rig=illustratedRigs.get(rigKey);
    const regular=Boolean(rig.regular);
    const beamPort=rig.beamPort?.map((coordinate,index)=>Math.round(
      (coordinate-(index===0?128:154))*rig.size*.85-(index===1?(rig.altitude||0):0)));
    const equipment=rig.equipment?.flatMap(([x,y])=>[
      Math.round((x-128)*rig.size*.85), Math.round((y-154)*rig.size*.85-(rig.altitude||0)),
    ]);
    const alternates=Object.keys(rig.alternate||{}).map(Number).filter(alt=>alt!==attack);
    const attackPoses=poses.filter(pose=>pose.state===2);
    return {key,stage,role,regular,beamPort,equipment,alternates,frames:[...poses,...alternates.flatMap(alt=>
      attackPoses.map(pose=>({...pose,attack:alt})))].map(pose=>{
    const {state,phase,time}=pose;
    ctx.clearRect(0,0,width,height);
    if(!drawIllustratedRig(ctx,{key},{state,side,boss:stage!==0&&!regular,attack:pose.attack??attack},width/2,height-4,phase,.85,time,undefined,stage))throw new Error('Missing campaign rig: '+key);
    const rgba=ctx.getImageData(0,0,width,height).data;
    const pixels=[];
    for(let j=0;j<rgba.length;j+=4){
     let color=0xf81f;
     if(rgba[j+3]>=24){
      color=((rgba[j]>>3)<<11)|((rgba[j+1]>>2)<<5)|(rgba[j+2]>>3);
      if(color===0xf81f)color=0xf81e;
     }
     pixels.push(color&255,color>>8);
    }
    return btoa(String.fromCharCode(...pixels));
    })};
   });
  },{width,height,clips,sources});
 }finally{await browser.close();}
 const out=path.join(root,'design/redesign/roster/cores3');
 fs.mkdirSync(out,{recursive:true});
 const records=atlases.sort((a,b)=>sources.findIndex(s=>s.key===a.key)-sources.findIndex(s=>s.key===b.key)||a.stage-b.stage).map(({key,stage,role,regular,beamPort,equipment,frames,alternates})=>{
  const {id,asset:baseAsset}=sources.find(source=>source.key===key);
  const asset=stage?baseAsset.replace('.rgb','-stage-'+stage+(role?'-'+role:'')+'.rgb'):baseAsset;
  const buffers=frames.map(frame=>Buffer.from(frame,'base64'));
  for(const frame of buffers){
   for(let y=0;y<height;y++)for(let x=0;x<width;x++){
    if((x===0||x===width-1||y===0||y===height-1)&&frame.readUInt16LE((y*width+x)*2)!==0xf81f)throw new Error('Clipped illustration: '+asset);
   }
   if(!frame.some((value,i)=>value!==(i%2?0xf8:0x1f)))throw new Error('Empty pose in '+asset);
  }
  const bytes=Buffer.concat(buffers);
  fs.writeFileSync(path.join(out,asset),bytes);
  return {id,...(stage?{stage,regular}:{}),...(beamPort?{beamPort}:{}),...(equipment?{equipment}:{}),alternates,path:asset,format:'rgb565le-frames',width,height,frames:frames.length,bytes:bytes.length,
   sha256:createHash('sha256').update(bytes).digest('hex'),crc32:crc32(bytes)};
 });
 fs.writeFileSync(path.join(out,'manifest.json'),JSON.stringify({records},null,2)+'\n');
 const entries=records.map(record=>` {${record.id},${record.stage||0},"/ChaosHead/story/variants/${record.path}",${record.crc32}u,${record.frames},${record.alternates.reduce((mask,atk)=>mask|(1<<atk),0)},${Boolean(record.regular)},${record.beamPort?.[0]||0},${record.beamPort?.[1]||0}, {${record.equipment?.join(',')||'0'}}},`).join('\n');
 fs.writeFileSync(path.join(root,'runtime/IllustratedArt.h'),`// Generated by tools/build_faction_cores3.cjs.
#pragma once
namespace chaos {
struct FactionArt { uint16_t key, stage; const char* path; uint32_t crc; uint8_t frames, alternateMask; bool regular; int8_t beamX, beamY; int8_t equipment[6]; bool hasEquipment() const { return equipment[0] || equipment[1]; } };
inline constexpr uint8_t kFactionPoseWidth=${width}, kFactionPoseHeight=${height};
inline constexpr FactionArt kIllustratedArt[]={
${entries}
};
}
`);
 console.log(`${records.length} atlases, ${records.reduce((sum,record)=>sum+record.frames,0)} poses`);
})().catch(error=>{console.error(error);process.exitCode=1;});
