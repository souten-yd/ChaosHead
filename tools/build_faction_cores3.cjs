// Bake the same browser battle rig into the shared Animation.h pose order.
const {chromium}=require('playwright');
const fs=require('node:fs');
const path=require('node:path');
const {createHash}=require('node:crypto');
const {pathToFileURL}=require('node:url');
const root=path.resolve(__dirname,'..');
const width=72,height=56;
const illustrated=process.argv.includes('--illustrated');
const catalog=JSON.parse(fs.readFileSync(path.join(root,'runtime/catalog.json')));
const attacks=['beam','machinegun','sword','ram','special','strongest','finisher'];
const sources=catalog.units.filter(unit=>unit.side==='enemy').map(unit=>({
 key:unit.key,id:(catalog.factions.indexOf(unit.faction)<<8)|unit.id,attack:attacks.indexOf(unit.primary),
 asset:illustrated?'illustrated-'+unit.key+'.rgb':unit.key==='wildlife-00'?'ridge-mantis.rgb':unit.key+'.rgb'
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
  atlases=await page.evaluate(async ({width,height,clips,sources,illustrated})=>{
   if(illustrated)await Promise.all([...illustratedRigs.values()].map(rig=>rig.ready));
   const canvas=document.createElement('canvas');
   canvas.width=width; canvas.height=height;
   const ctx=canvas.getContext('2d',{willReadFrequently:true});
   const poses=clips.flatMap(([state,count,fps])=>Array.from({length:count},(_,i)=>({state,phase:i/count,time:1000*i/fps})));
   function render(g,key,attack,pose,x,ground){
    const {state,phase,time}=pose;
    const draw=illustrated?drawIllustratedRig:drawFactionRig;
    if(!draw(g,{key},{state,side:1,attack},x,ground,phase,illustrated?.85:1.25,time))throw new Error('Missing campaign rig: '+key);
   }
   function poseBounds(key,attack){
    const scratch=document.createElement('canvas');
    scratch.width=320; scratch.height=180;
    const g=scratch.getContext('2d',{willReadFrequently:true});
    let left=320,right=0,top=180,bottom=0;
    for(const pose of poses){
     g.clearRect(0,0,320,180);
     render(g,key,attack,pose,160,116);
     const pixels=g.getImageData(0,0,320,180).data;
     for(let y=0;y<180;y++)for(let x=0;x<320;x++){
      if(pixels[(y*320+x)*4+3]<24)continue;
      left=Math.min(left,x);right=Math.max(right,x);
      top=Math.min(top,y);bottom=Math.max(bottom,y);
     }
    }
    const scale=Math.min(1,(width-4)/(right-left+1),(height-4)/(bottom-top+1));
    return {scale,x:width/2-(left+right)*scale/2,y:height-3-bottom*scale};
   }
   return sources.filter(({key})=>illustrated?illustratedRigs.has(key):drawFactionRig.has(key)).map(({key,attack})=>{
    const fit=!illustrated&&/^enemy-(?:iron-|crystal-|abyss-|[0-9])/.test(key)?poseBounds(key,attack):null;
    return {key,frames:poses.map(pose=>{
    ctx.setTransform(1,0,0,1,0,0);
    ctx.clearRect(0,0,width,height);
    if(fit){
     ctx.setTransform(fit.scale,0,0,fit.scale,fit.x,fit.y);
     render(ctx,key,attack,pose,160,116);
    }else render(ctx,key,attack,pose,width/2,height-4);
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
  },{width,height,clips,sources,illustrated});
 }finally{await browser.close();}
 const out=path.join(root,illustrated?'design/redesign/roster/cores3':'design/faction-mechanics/cores3');
 fs.mkdirSync(out,{recursive:true});
 const records=atlases.map(({key,frames})=>{
  const {id,asset}=sources.find(source=>source.key===key);
  const buffers=frames.map(frame=>Buffer.from(frame,'base64'));
  for(const frame of buffers){
   if(illustrated)for(let y=0;y<height;y++)for(let x=0;x<width;x++){
    if((x===0||x===width-1||y===0||y===height-1)&&frame.readUInt16LE((y*width+x)*2)!==0xf81f)throw new Error('Clipped illustration: '+asset);
   }
   if(!frame.some((value,i)=>value!==(i%2?0xf8:0x1f)))throw new Error('Empty pose in '+asset);
  }
  const bytes=Buffer.concat(buffers);
  fs.writeFileSync(path.join(out,asset),bytes);
  return {id,path:asset,format:'rgb565le-frames',width,height,frames:frames.length,bytes:bytes.length,
   sha256:createHash('sha256').update(bytes).digest('hex'),crc32:crc32(bytes)};
 });
 fs.writeFileSync(path.join(out,'manifest.json'),JSON.stringify({records},null,2)+'\n');
 const entries=records.map(record=>` {${record.id},"/ChaosHead/story/variants/${record.path}",${record.crc32}u},`).join('\n');
 if(illustrated){
  fs.writeFileSync(path.join(root,'runtime/IllustratedArt.h'),`// Generated by tools/build_faction_cores3.cjs --illustrated.
#pragma once
#include "FactionArt.h"
namespace chaos {
inline constexpr FactionArt kIllustratedArt[]={
${entries}
};
static_assert(kFactionPoseBytes==${records[0].bytes},"Illustrated pose size");
}
`);
 }else fs.writeFileSync(path.join(root,'runtime/FactionArt.h'),`// Generated by tools/build_faction_cores3.cjs.
#pragma once
#include "Animation.h"
namespace chaos {
struct FactionArt { uint16_t key; const char* path; uint32_t crc; };
inline constexpr uint8_t kFactionPoseWidth=${width}, kFactionPoseHeight=${height};
inline constexpr uint32_t kFactionPoseBytes=${records[0].bytes};
inline constexpr FactionArt kFactionArt[]={
${entries}
};
static_assert(kFactionPoseBytes==kFactionPoseWidth*kFactionPoseHeight*kPoseCount*2,"Faction pose size");
}
`);
 console.log(`${records.length} atlases, ${records.reduce((sum,record)=>sum+record.frames,0)} poses`);
})().catch(error=>{console.error(error);process.exitCode=1;});
