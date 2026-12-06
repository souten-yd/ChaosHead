#pragma once
// IMA ADPCM（WAV の形式 0x11・モノラル・16kHz）を 16bit PCM へ戻す。デモの曲・声・効果音を SD に 1/4 の大きさで置くため
// （USB での SD への送りが約 0.23MB/s と遅い。PCM のままでは 20 分のデモの音を朝までに送れない）。
// ffmpeg -c:a adpcm_ima_wav -ar 16000 -ac 1 で作った物を読む（ブロック = 4 バイトの頭＋ニブル。頭の予測値が最初の 1 標本）。
#include <stdint.h>
#include <string.h>
namespace device { namespace adpcm {
struct Info {uint32_t offset=0,bytes=0,sampleRate=0;uint16_t format=0,channels=0,bits=0,blockAlign=0;uint32_t samplesPerBlock()const{return blockAlign>4?(blockAlign-4)*2+1:0;}};
inline uint16_t rd16(const uint8_t*p){return uint16_t(p[0]|p[1]<<8);}
inline uint32_t rd32(const uint8_t*p){return uint32_t(p[0])|uint32_t(p[1])<<8|uint32_t(p[2])<<16|uint32_t(p[3])<<24;}
// PCM（形式 1・16bit）か IMA ADPCM（形式 0x11・4bit）のモノラル 16kHz だけを受ける
inline bool parse(const uint8_t*d,size_t n,size_t fileBytes,Info&o){
 if(n<12||memcmp(d,"RIFF",4)||memcmp(d+8,"WAVE",4))return false;bool fmt=false;size_t p=12;
 while(p+8<=n){uint32_t len=rd32(d+p+4);
  if(!memcmp(d+p,"fmt ",4)){if(len<16||p+8+16>n)return false;o.format=rd16(d+p+8);o.channels=rd16(d+p+10);o.sampleRate=rd32(d+p+12);o.blockAlign=rd16(d+p+20);o.bits=rd16(d+p+22);
   fmt=o.channels==1&&o.sampleRate==16000&&((o.format==1&&o.bits==16)||(o.format==0x11&&o.bits==4&&o.blockAlign>4&&o.blockAlign<=2048));if(!fmt)return false;}
  if(!memcmp(d+p,"data",4)){if(!fmt)return false;o.offset=p+8;o.bytes=len;if(o.offset+o.bytes>fileBytes)o.bytes=fileBytes>o.offset?fileBytes-o.offset:0;if(o.format==0x11)o.bytes-=o.bytes%o.blockAlign;return o.bytes>0;}
  p+=8+len+(len&1);}
 return false;}
// 1 ブロックを戻す。戻した標本の数を返す（out は samplesPerBlock 個ぶん要る）
inline size_t decodeBlock(const uint8_t*b,size_t blockAlign,int16_t*out){
 static const int16_t step[89]={7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,1878,2066,2272,2499,2749,3024,3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,16818,18500,20350,22385,24623,27086,29794,32767};
 static const int8_t adj[8]={-1,-1,-1,-1,2,4,6,8};
 int pred=int16_t(rd16(b)),idx=b[2];if(idx>88)idx=88;size_t k=0;out[k++]=int16_t(pred);
 for(size_t i=4;i<blockAlign;i++)for(int h=0;h<2;h++){int nib=h?(b[i]>>4):(b[i]&15);int s=step[idx],diff=s>>3;if(nib&4)diff+=s;if(nib&2)diff+=s>>1;if(nib&1)diff+=s>>2;pred+=nib&8?-diff:diff;if(pred>32767)pred=32767;else if(pred<-32768)pred=-32768;idx+=adj[nib&7];if(idx<0)idx=0;else if(idx>88)idx=88;out[k++]=int16_t(pred);}
 return k;}
}}
