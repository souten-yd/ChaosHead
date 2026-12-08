#pragma once
#include "Storage.h"
#include "Opt.h"
#include "../runtime/Combat.h"
namespace device {
class Renderer {
 Storage&storage;M5Canvas&canvas;alignas(16) uint16_t scratch[96*96]{};
 const chaos::ImageDef*image(chaos::AssetKind kind,uint16_t id,const chaos::CachedAsset*&asset){asset=storage.images.get(kind,id);const auto*meta=chaos::imageDef(kind,id);if(!asset||!meta||asset->bytes!=size_t(meta->w)*meta->h*meta->frames*2)return nullptr;return meta;}
 void basic(int x,int y,const chaos::UnitDef&def,uint8_t frame){uint16_t color=def.side?0xf986:0x07ff;
  if(def.organic){canvas.fillEllipse(x+24,y+28,13,8,0x7c66);canvas.fillTriangle(x+10,y+23,x+4,y+31,x+15,y+29,0xbdd1);for(int i=0;i<3;i++)canvas.drawLine(x+16+i*8,y+33,x+14+i*8+(frame%2?2:-2),y+43,color);}
  else{canvas.fillRect(x+17,y+17,15,17,0x9cf3);canvas.fillRect(x+20,y+10,12,9,0x4208);canvas.fillRect(x+22,y+12,8,3,color);canvas.drawLine(x+20,y+32,x+18+(frame%2?3:0),y+43,0xffff);canvas.drawLine(x+29,y+32,x+31-(frame%2?3:0),y+43,0xffff);}
 }

 // 直接描画（既定で有効）。M5GFX の pushImage（透過色つき）は 1 画素ずつ変換するため遅い。
 // フレームバッファ（setSwapBytes 済みで 1 画素 = バイト入れ替えた RGB565）へ、RLE の連なりを直接書く。透過（0xf81f）の連なりは読み飛ばす。
 // `fastblit off` と `drawcmp` で従来の経路と画素単位で一致することを機器上で確かめられる。
 bool fast=true;
 static inline uint16_t sw(uint16_t v){return uint16_t(v<<8|v>>8);}
 struct Clip{int x0,y0,x1,y1;uint16_t*fb;};
 Clip clip(){int32_t x,y,w,h;canvas.getClipRect(&x,&y,&w,&h);int x1=x+w,y1=y+h;if(x<0)x=0;if(y<0)y=0;if(x1>320)x1=320;if(y1>240)y1=240;return {x,y,x1,y1,(uint16_t*)canvas.getBuffer()};}
 void blitRle(const Clip&c,const uint8_t*stream,size_t len,int x0,int y0,int w,int h){
  if(x0>=c.x1||x0+w<=c.x0||y0>=c.y1||y0+h<=c.y0)return;int row=0,col=0;
#ifdef CHAOS_PROBE // 計測専用（-DCHAOS_PROBE）。docs/PERF_OPTIONS.md の「PSRAM 読みの割合」
  if(probe){ // 計測専用。1: 4B/連を読むだけ 2: 2B/連だけ読む（8bit パレット化の下限）3: 展開の分岐だけで画素は書かない 5: 4B/連を 2 回読む（2 回目は PSRAM のキャッシュ）
   static volatile uint32_t sink;uint32_t acc=0;
   if(probe==1||probe==5){for(int rep=probe==5?2:1;rep>0;rep--)for(size_t i=0;i<len;i+=4)acc+=uint32_t(stream[i]|stream[i+1]<<8)+uint32_t(stream[i+2]|stream[i+3]<<8);}
   else if(probe==2){for(size_t i=0;i<len;i+=8)acc+=uint32_t(stream[i]|stream[i+1]<<8);}
   else if(probe==6){for(size_t i=0;i+4<=len/2;i+=4)acc+=uint32_t(stream[i]|stream[i+1]<<8)+uint32_t(stream[i+2]|stream[i+3]<<8);} // 6: ストリーム長の半分を連続で読む（パレット 2B/連の読み量）
   else if(probe==7){for(size_t i=0;i+4<=len*3/4;i+=4)acc+=uint32_t(stream[i]|stream[i+1]<<8)+uint32_t(stream[i+2]|stream[i+3]<<8);} // 7: 3/4（3B/連）
   else if(probe==3){for(size_t i=0;i<len;i+=4){uint16_t n=uint16_t(stream[i]|stream[i+1]<<8),v=uint16_t(stream[i+2]|stream[i+3]<<8);if(v!=0xf81f)acc+=n;}}
   sink=acc;return;} // 4: 何も読まず即 return（呼び出し側の固定費）
#endif
  for(size_t i=0;i<len;i+=4){uint16_t n=uint16_t(stream[i]|stream[i+1]<<8),v=uint16_t(stream[i+2]|stream[i+3]<<8);int y=y0+row;
   while(n){int seg=w-col;if(seg>n)seg=n;
    if(v!=0xf81f&&y>=c.y0&&y<c.y1){int xs=x0+col,xe=xs+seg;if(xs<c.x0)xs=c.x0;if(xe>c.x1)xe=c.x1;if(xs<xe){uint16_t s=sw(v);uint16_t*d=c.fb+y*320+xs;for(int k=xe-xs;k>0;k--)*d++=s;}}
    col+=seg;n=uint16_t(n-seg);if(col==w){col=0;row++;y++;if(y>=c.y1)return;}}}
 }
 void blitKeyed(const Clip&c,const uint16_t*src,int x0,int y0,int w,int h){
  for(int r=0;r<h;r++){int y=y0+r;if(y<c.y0)continue;if(y>=c.y1)break;int xs=0,xe=w;if(x0<c.x0)xs=c.x0-x0;if(x0+w>c.x1)xe=c.x1-x0;if(xs>=xe)continue;const uint16_t*s=src+size_t(r)*w;uint16_t*d=c.fb+y*320+x0;for(int k=xs;k<xe;k++){uint16_t v=s[k];if(v!=0xf81f)d[k]=sw(v);}}
 }
 void blitOpaque(const Clip&c,const uint16_t*src,int x0,int y0,int w,int h){
  for(int r=0;r<h;r++){int y=y0+r;if(y<c.y0)continue;if(y>=c.y1)break;int xs=0,xe=w;if(x0<c.x0)xs=c.x0-x0;if(x0+w>c.x1)xe=c.x1-x0;if(xs>=xe)continue;const uint16_t*s=src+size_t(r)*w;uint16_t*d=c.fb+y*320+x0;int k=xs;
   if(((x0+k)&1)==0&&((uintptr_t)s&3)==0){for(;k+1<xe;k+=2){uint32_t v=*(const uint32_t*)(s+k);*(uint32_t*)(d+k)=((v&0x00ff00ffu)<<8)|((v>>8)&0x00ff00ffu);}}
   for(;k<xe;k++)d[k]=sw(s[k]);}
 }
 void keyed(int x,int y,int w,int h,const uint16_t*src){if(fast){auto c=clip();blitKeyed(c,src,x,y,w,h);}else canvas.pushImage(x,y,w,h,src,(uint16_t)0xf81f);}
 void drawPart(const void*data,const chaos::RigHeader*rh,size_t i,uint8_t pose,int x,int y){
  const auto&p=((const chaos::RigPart*)(rh+1))[i];
  if(fast&&rh->flags==1&&!rleOn&&pose<chaos::kPoseCount){auto c=clip();const uint8_t*block=(const uint8_t*)data+p.offset;uint8_t f=p.map[pose];auto d32=[](const uint8_t*q){return uint32_t(q[0])|(uint32_t(q[1])<<8)|(uint32_t(q[2])<<16)|(uint32_t(q[3])<<24);};
   uint32_t b=d32(block+f*4),e=d32(block+(f+1)*4);const uint8_t*src=block+b;size_t len=e-b;
   if(opt.hot){const uint8_t*h=hotFrame(data,uint16_t(i),f,src,len);if(h)src=h;}
   blitRle(c,src,len,x+p.x,y+p.y,p.w,p.h);return;}
  const uint16_t*px=partPixels(data,rh,i,pose);if(px)keyed(x+p.x,y+p.y,p.w,p.h,px);
 }

 // E: 画面に出ている機体の RLE の 1 コマ分（圧縮のまま）を内部 RAM へ複写して使う（PSRAM 読みの削減）。満杯なら全部捨てて積み直す。
 struct HotEntry{const void*data;uint16_t part,frame;uint32_t off,len;};
 static constexpr size_t kHotSlots=512,kHotMax=256;
 uint8_t*hotPool=nullptr;size_t hotBudget=0,hotUsed=0,hotCount=0;HotEntry hotEntries[kHotMax]{};int16_t hotTable[kHotSlots]{};
 static size_t hotHash(const void*d,uint16_t part,uint16_t frame){uint32_t h=uint32_t((uintptr_t)d>>3)*2654435761u^(uint32_t(part)<<16|frame)*40503u;return (h^(h>>15))&(kHotSlots-1);}
 const uint8_t*hotFrame(const void*data,uint16_t part,uint16_t frame,const uint8_t*src,size_t len){
  if(!hotPool)return nullptr;size_t slot=hotHash(data,part,frame);
  for(size_t probe=0;probe<kHotSlots;probe++){int16_t e=hotTable[(slot+probe)&(kHotSlots-1)];if(!e)break;const auto&r=hotEntries[e-1];if(r.data==data&&r.part==part&&r.frame==frame){hotHits++;return hotPool+r.off;}}
  hotMisses++;if(len>hotBudget)return nullptr;if(hotUsed+len>hotBudget||hotCount>=kHotMax){flushHot();hotResets++;}
  uint32_t off=uint32_t(hotUsed);memcpy(hotPool+off,src,len);hotUsed+=(len+3)&~size_t(3);hotEntries[hotCount]={data,part,frame,off,uint32_t(len)};hotCount++;
  size_t s=hotHash(data,part,frame);while(hotTable[s])s=(s+1)&(kHotSlots-1);hotTable[s]=int16_t(hotCount);return hotPool+off;
 }

 // RLE 展開のキャッシュ（既定は無効）。(rig データの先頭, 部品, フレーム) をキーに、展開した RGB565 を PSRAM の固定の予算へ積む。
 // 満杯になったら全部捨てて積み直す（rleResets）。素材の入れ替え（images.clear）のたびに flushRle() が要る。全素材の一括展開はしない。
 struct RleEntry{const void*data;uint16_t part,frame;uint32_t offset,bytes;};
 static constexpr size_t kRleSlots=1024,kRleMax=768;
 struct Flash{int16_t x;uint16_t color;uint8_t ttl;};Flash flashes[8]{};uint8_t flashNext=0;
 // 機体ごとの足元の行（待機ポーズの最下行+1。0 は未計算）。地上機を 1 本の基準線へ揃えるのに使う。初めて描くときに 1 回だけ数える。
 uint8_t groundRow[chaos::kCatalogCount]{};
 uint8_t ground(uint16_t index,const void*data,const chaos::RigHeader*rh){uint8_t&g=groundRow[index];if(g)return g;int best=-1;const auto*parts=(const chaos::RigPart*)(rh+1);
  for(size_t i=0;i<rh->partCount;i++){const auto&p=parts[i];if(p.y+int(p.h)-1<=best)continue;const uint16_t*px=chaos::rigPartPixels(data,i,0,scratch,96*96);if(!px)continue;
   for(int row=int(p.h)-1;row>=0&&p.y+row>best;row--){const uint16_t*q=px+size_t(row)*p.w;bool solid=false;for(int k=0;k<p.w;k++)if(q[k]!=0xf81f){solid=true;break;}if(solid){best=p.y+row;break;}}}
  g=uint8_t(best<24?44:best>46?47:best+1);return g;}
 bool rleOn=false;uint8_t*rlePool=nullptr;size_t rleBudget=0,rleUsed=0,rleCount=0;RleEntry*rleEntries=nullptr;int16_t*rleTable=nullptr;
 static size_t rleHash(const void*d,uint16_t part,uint16_t frame){uint32_t h=uint32_t((uintptr_t)d>>3)*2654435761u^(uint32_t(part)<<16|frame)*40503u;return (h^(h>>15))&(kRleSlots-1);}
 const uint16_t*partPixels(const void*data,const chaos::RigHeader*rh,size_t part,uint8_t pose){
  if(!rleOn||!rlePool||rh->flags==0||part>=rh->partCount||pose>=chaos::kPoseCount)return chaos::rigPartPixels(data,part,pose,scratch,96*96);
  const auto&p=((const chaos::RigPart*)(rh+1))[part];uint16_t frame=p.map[pose];size_t slot=rleHash(data,uint16_t(part),frame);
  for(size_t probe=0;probe<kRleSlots;probe++){int16_t e=rleTable[(slot+probe)&(kRleSlots-1)];if(!e)break;const auto&r=rleEntries[e-1];if(r.data==data&&r.part==part&&r.frame==frame){rleHits++;return (const uint16_t*)(rlePool+r.offset);}}
  rleMisses++;const uint16_t*decoded=chaos::rigPartPixels(data,part,pose,scratch,96*96);if(!decoded)return nullptr;
  size_t bytes=size_t(p.w)*p.h*2;if(bytes>rleBudget)return decoded;
  if(rleUsed+bytes>rleBudget||rleCount>=kRleMax){flushRle();rleResets++;}
  uint32_t offset=uint32_t(rleUsed);memcpy(rlePool+offset,decoded,bytes);rleUsed+=(bytes+15)&~size_t(15);rleEntries[rleCount]={data,uint16_t(part),frame,offset,uint32_t(bytes)};rleCount++;
  size_t s=rleHash(data,uint16_t(part),frame);while(rleTable[s])s=(s+1)&(kRleSlots-1);rleTable[s]=int16_t(rleCount);return (const uint16_t*)(rlePool+offset);
 }
public:
 uint32_t rleHits=0,rleMisses=0,rleResets=0,hotHits=0,hotMisses=0,hotResets=0;
 void flushHot(){hotUsed=hotCount=0;memset(hotTable,0,sizeof hotTable);}
 // 内部 RAM の確保・解放（opt hot / bgcache）。足りなければ false（既存の動作は変えない）
 bool setHot(bool on,size_t budget=40*1024){flushHot();hotHits=hotMisses=hotResets=0;if(hotPool){free(hotPool);hotPool=nullptr;}hotBudget=0;if(!on)return true;hotPool=(uint8_t*)heap_caps_malloc(budget,MALLOC_CAP_INTERNAL|MALLOC_CAP_8BIT);if(!hotPool)return false;hotBudget=budget;return true;}
 int kBgRows=60; // キャッシュする背景の上の行数（最大 130 = y 25..154）。内部 RAM は断片化していて 83KB の塊が取れないため、取れる行数だけ
 uint8_t*bgBuf=nullptr;bool bgValid=false;int bgId=-1,bgX=0;uint32_t bgHits=0,bgMisses=0;
 bool setBgCache(bool on,size_t rows=60){bgValid=false;if(bgBuf){free(bgBuf);bgBuf=nullptr;}if(!on)return true;kBgRows=int(rows<8?8:rows>130?130:rows);bgBuf=(uint8_t*)heap_caps_malloc(size_t(kBgRows)*320*2,MALLOC_CAP_INTERNAL|MALLOC_CAP_8BIT);return bgBuf!=nullptr;}
 bool bgEnabled()const{return bgBuf!=nullptr;}
 void setFast(bool v){fast=v;}bool fastBlit()const{return fast;}
 bool rleEnabled()const{return rleOn;}size_t rleBytes()const{return rleUsed;}size_t rleBudgetBytes()const{return rleBudget;}size_t rleEntryCount()const{return rleCount;}
 void flushRle(){rleUsed=rleCount=0;if(rleTable)memset(rleTable,0,kRleSlots*sizeof(int16_t));flushHot();bgValid=false;clearEffects();}
 // budgetBytes=0 または enable=false で無効化し、PSRAM を返す
 bool setRleCache(bool enable,size_t budgetBytes=512*1024){
  flushRle();rleHits=rleMisses=rleResets=0;if(rlePool){free(rlePool);rlePool=nullptr;}if(rleEntries){free(rleEntries);rleEntries=nullptr;}if(rleTable){free(rleTable);rleTable=nullptr;}rleOn=false;rleBudget=0;
  if(!enable||!budgetBytes)return true;rlePool=(uint8_t*)heap_caps_malloc(budgetBytes,MALLOC_CAP_SPIRAM|MALLOC_CAP_8BIT);rleEntries=(RleEntry*)heap_caps_calloc(kRleMax,sizeof(RleEntry),MALLOC_CAP_SPIRAM|MALLOC_CAP_8BIT);rleTable=(int16_t*)heap_caps_calloc(kRleSlots,sizeof(int16_t),MALLOC_CAP_SPIRAM|MALLOC_CAP_8BIT);if(!rlePool||!rleEntries||!rleTable){setRleCache(false);return false;}rleBudget=budgetBytes;rleOn=true;return true;
 }
 Renderer(Storage&s,M5Canvas&c):storage(s),canvas(c){}
 // 着弾の閃光。固定 8 個・2 フレームだけ（白の十字 → 陣営色の輪）。戦闘の状態は読まない。
 void impact(float worldX,uint16_t color,bool big=false){auto&f=flashes[flashNext++&7];f.x=int16_t(worldX);f.color=color;f.ttl=big?4:2;}
 void clearEffects(){for(auto&f:flashes)f.ttl=0;memset(groundRow,0,sizeof groundRow);}
 void impacts(int camera,int baseline=154){for(auto&f:flashes){if(!f.ttl)continue;int x=f.x-camera,y=baseline-20;if(x>-8&&x<328){if(f.ttl>=2&&(f.ttl&1)==0){canvas.drawFastHLine(x-4,y,9,0xffff);canvas.drawFastVLine(x,y-4,9,0xffff);}else canvas.drawCircle(x,y,f.ttl>2?6:4,f.color);}}}
 // 着弾の閃光の寿命を 1 フレーム進める。描画（impacts）は状態を変えない（drawcmp で同じ状態を 2 回描いて一致を確かめられる）。フレームごとに 1 回だけ呼ぶ
 void tickEffects(){for(auto&f:flashes)if(f.ttl)f.ttl--;}
 void background(uint8_t id,int camera){const chaos::CachedAsset*a;const auto*m=image(chaos::AssetKind::Background,id,a);if(m){if(fast&&opt.bgcache&&bgBuf){int xo=-(camera/2)%320;auto c=clip();uint8_t*dst=(uint8_t*)c.fb+size_t(25)*320*2;
   if(bgValid&&bgId==id&&bgX==xo){memcpy(dst,bgBuf,size_t(kBgRows)*320*2);Clip c2=c;c2.y0=25+kBgRows;blitOpaque(c2,(const uint16_t*)a->data+size_t(kBgRows)*m->w*(m->w==320?1:1),xo,25+kBgRows,m->w,m->h-kBgRows);bgHits++;}else{blitOpaque(c,(const uint16_t*)a->data,xo,25,m->w,m->h);memcpy(bgBuf,dst,size_t(kBgRows)*320*2);bgValid=true;bgId=id;bgX=xo;bgMisses++;}}
  else if(fast){auto c=clip();blitOpaque(c,(const uint16_t*)a->data,-(camera/2)%320,25,m->w,m->h);}else canvas.pushImage(-(camera/2)%320,25,m->w,m->h,(uint16_t*)a->data);}else {canvas.fillRect(0,25,320,132,0x10a4);for(int i=0;i<10;i++){int x=i*54-(camera/3)%54;canvas.fillRect(x,65+i%3*14,38,92-i%3*14,0x2167);}}canvas.fillRect(0,155,320,10,0x2104);canvas.drawFastHLine(0,155,320,0x4b8e);}
 void fortress(uint8_t type,uint8_t level,uint8_t side,int x,int baseline=154){
  if(x>360||x<-185)return;static constexpr uint8_t minLevel[]={0,1,0,2,3,3,2,2,4,4};bool any=false;
  for(uint8_t part=0;part<10;part++)if(level>=minLevel[part]){uint16_t id=type*20+side*10+part;const chaos::CachedAsset*a;auto*m=image(chaos::AssetKind::Fortress,id,a);if(m){keyed(x+(side?143:0)-m->pivotX,baseline-74-m->pivotY,m->w,m->h,(const uint16_t*)a->data);any=true;}}
  if(!any){uint16_t c=side?0x7800:0x034f;canvas.fillRoundRect(x+12,baseline-45,116,43,5,c);canvas.fillRect(x+38,baseline-65,48,24,0x9cf3);canvas.fillRect(x+14,baseline-8,112,8,0x4208);}
 }
 void unitAttackEffect(const chaos::Fighter&u,int camera,int sx,int sy){
  if(u.animation.state==chaos::AnimState::Attack){const auto&def=chaos::kUnits[u.catalogIndex];float p=u.animation.localFrame()/7.f;int tx=int(u.targetX)-camera;uint16_t color=def.organic?0xafea:def.side?0xf986:0x07ff;
   uint8_t lf=u.animation.localFrame();bool ranged=u.attack!=uint8_t(chaos::Attack::Sword)&&u.attack!=uint8_t(chaos::Attack::Ram);
   // 砲口の閃光は発射の 1 コマだけ（3x3 の白 + 陣営色の十字）
   if(lf==3&&ranged){canvas.fillRect(sx-1,sy-1,3,3,0xffff);canvas.drawFastHLine(sx-3,sy,7,color);canvas.drawFastVLine(sx,sy-3,7,color);}
   if(p>.3f&&p<.8f){switch(chaos::Attack(u.attack)){
    case chaos::Attack::Beam:canvas.drawLine(sx,sy,tx,133,color);canvas.drawLine(sx,sy+1,tx,134,0xffff);break;
    case chaos::Attack::Machinegun:for(int i=0;i<3;i++){int xx=sx+(tx-sx)*((u.animation.localFrame()+i*2)%8)/8;canvas.fillRect(xx,sy,def.organic?2:4,def.organic?2:1,color);}break;
    case chaos::Attack::Sword:canvas.drawLine(sx,sy-10,tx,141,color);canvas.drawLine(sx,sy-7,tx,144,0xffff);break;
    case chaos::Attack::Ram:canvas.drawLine(sx-7,sy+5,sx-17,sy+5,color);canvas.fillCircle(tx,140,2,color);break;
    case chaos::Attack::Special:canvas.fillCircle((sx+tx)/2,sy-6,2,color);break;
    case chaos::Attack::Strongest:/* レール: 1 コマ目は太い白、以後は細い陣営色の残光 */if(lf==3){canvas.fillRect(sx<tx?sx:tx,sy-1,abs(tx-sx),3,0xffff);canvas.fillRect(tx-2,sy-3,5,7,color);}else canvas.drawFastHLine(sx<tx?sx:tx,sy,abs(tx-sx),color);break;
    case chaos::Attack::Finisher:canvas.drawLine(sx,sy-8,tx,135,color);canvas.drawLine(sx,sy,tx,135,0xffff);canvas.drawCircle(tx,135,5,color);break;
   }}
  }
 }
 void unitWeapon(const chaos::Fighter&u,int mountX,int mountY){
  const auto&def=chaos::kUnits[u.catalogIndex];
  const auto state=u.animation.state;
  const auto local=u.animation.localFrame();
  if(state==chaos::AnimState::Death&&local>=2)return;
  const uint16_t key=(def.faction*7+u.attack)*4+u.weaponLevel;
  const chaos::CachedAsset* asset;
  const auto* meta=image(chaos::AssetKind::Weapon,key,asset);
  if(!meta)return;
  unsigned frame=state==chaos::AnimState::Death?8+local:state==chaos::AnimState::Attack?local:0;
  if(frame>=meta->frames)frame=0;
  keyed(mountX-meta->pivotX,mountY-meta->pivotY,meta->w,meta->h,
   (const uint16_t*)asset->data+size_t(frame)*meta->w*meta->h);
 }
 void illustratedEquipment(const chaos::Fighter&u,int x,const int8_t* mounts,uint8_t alternateMask,
                          int& attackX,int& attackY){
  constexpr int baseline=154;
  attackX=x+mounts[0];
  attackY=baseline+mounts[1];
  if(u.animation.state==chaos::AnimState::Death)return;
  if(u.armor){
   const int ax=x+mounts[2]-3-u.armor,ay=baseline+mounts[3]-2-u.armor;
   canvas.fillRect(ax,ay,6+u.armor*2,4+u.armor,0x21aa);
   canvas.drawFastHLine(ax+1,ay,4+u.armor*2,0x9d77);
  }
  if(u.frame){
   const int fx=x+mounts[4]-3,fy=baseline+mounts[5]-1;
   canvas.fillRect(fx,fy,6+u.frame,4,0x21aa);
   for(int i=0;i<u.frame;i++)canvas.drawFastHLine(fx+1+i*3,fy+1,2,0x86ba);
  }
  const auto&def=chaos::kUnits[u.catalogIndex];
  const bool customWeapon=u.attack!=def.attack&&!(alternateMask&(1u<<u.attack));
  if(!def.organic&&(u.weaponLevel||customWeapon))unitWeapon(u,attackX,attackY);
 }
 void unit(const chaos::Fighter&u,int camera,uint8_t technology=0,int baseline=154){
  if(!u.used)return;int x=int(u.x)-camera-24,y=baseline-44;if(x<-96||x>350)return;const auto&def=chaos::kUnits[u.catalogIndex];uint8_t pose=u.animation.pose();bool dying=u.animation.state==chaos::AnimState::Death,airborne=def.locomotion==2||def.locomotion==3;
  if(u.animation.state==chaos::AnimState::Death&&u.animation.localFrame()>=6&&(u.animation.elapsed/60)%2)return;
  const auto artKey=chaos::fallbackArtKey(u.catalogIndex);
  const auto*asset=storage.images.get(chaos::AssetKind::Rig,artKey);const chaos::RigHeader*rh=asset?(const chaos::RigHeader*)asset->data:nullptr;
  chaos::RigPort mount{int16_t(def.side?47-def.weaponX:def.weaponX),def.weaponY,0};
  // 接地: 地上機は足元の行を基準線へ下ろす（元画像の下端は 34〜44 行でばらつく）。飛行・浮上は浮かせたまま。影は 2 本の横線だけ。
  if(rh&&!airborne)y+=44-ground(u.catalogIndex,asset->data,rh);
  if(!dying||u.animation.localFrame()<5){int half=airborne?6:10;canvas.drawFastHLine(x+24-half,baseline+1,half*2,0x0841);canvas.drawFastHLine(x+27-half,baseline+2,half*2-6,0x0841);}
  if(rh){const auto*parts=(const chaos::RigPart*)(rh+1);for(size_t i=0;i<rh->partCount;i++){drawPart(asset->data,rh,i,pose,x,y);}mount=((const chaos::RigPort*)(parts+rh->partCount))[pose];}
  else {const auto*body=storage.images.get(chaos::AssetKind::Body,artKey);if(body&&body->bytes==36864)keyed(x,y,48,48,(const uint16_t*)body->data+(u.animation.localFrame()%8)*48*48);else basic(x,y,def,u.animation.localFrame());}
  if(u.animation.state!=chaos::AnimState::Death){uint16_t light=def.organic?0xafea:def.side?0xf986:0x07ff;
   if(u.armor){if(def.organic){for(int i=0;i<u.armor;i++)canvas.fillTriangle(x+12+i*5,y+22,x+10+i*5,y+15-i,x+15+i*5,y+23,0xbdd1);}else{canvas.fillRect(x+18,y+21,7+u.armor,5,0x6b8e);canvas.drawFastHLine(x+18,y+21,7+u.armor,0xbdf7);canvas.drawPixel(x+19,y+23,light);}}
   if(u.frame&&!def.organic){int bx=x+(def.side?34:10);canvas.fillRect(bx,y+24,5,12,0x4208);if(u.animation.state==chaos::AnimState::Move)canvas.fillTriangle(bx,y+33,bx+5,y+33,bx+(def.side?9:-4),y+36+(u.animation.localFrame()%2),light);}
   if(!def.side&&technology){canvas.drawCircle(x+22,y+24,3,technology==1?0x07ff:technology==2?0xfdc0:0x97f0);}
  }
  unitWeapon(u,x+mount.x,y+mount.y);
  unitAttackEffect(u,camera,x+mount.x,y+mount.y);
  if(u.flash)canvas.drawFastHLine(x+17,y+15,13,0xffff);
  if(u.boss){canvas.drawRect(x+6,y-5,36,3,0xf800);canvas.fillRect(x+7,y-4,int(34*u.hp/u.maxHp),1,0xffe0);}
 }
 void ability(const chaos::Combat&game,int camera){if(!game.abilityActive)return;int sx=140-camera,sy=112,tx=int(game.abilityTarget)-camera;uint32_t elapsed=game.abilityElapsed();uint16_t color=game.ability==chaos::BaseAbility::Blackhole?0xeabf:0x07ff;
  if(elapsed<3200){canvas.drawCircle(sx,sy,3+elapsed/500,color);canvas.drawCircle(sx,sy,1+elapsed/900,0xffff);}
  else if(elapsed<4300){if(game.ability==chaos::BaseAbility::Blackhole){int xx=sx+(tx-sx)*int(elapsed-3200)/1100;canvas.fillCircle(xx,sy,5,0x0000);canvas.drawCircle(xx,sy,6,color);}else{canvas.drawLine(sx,sy,tx,137,color);canvas.drawLine(sx,sy-1,tx,136,0xffff);canvas.drawLine(sx,sy+1,tx,138,color);}}
  else if(elapsed<6500){if(game.ability==chaos::BaseAbility::Blackhole){canvas.drawEllipse(tx,137,18,7,color);canvas.fillCircle(tx,137,10,0x0000);canvas.drawCircle(tx,137,11,0xeabf);}else for(int i=-1;i<=1;i++){canvas.drawLine(tx-i*8,128,tx+i*8,147,color);canvas.drawLine(tx-i*8,147,tx+i*8,128,0xffff);}}
 }
};
}
