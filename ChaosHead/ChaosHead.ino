#include <M5Unified.h>
#include <Preferences.h>
#include <math.h>
#include "Assets.h"
Assets assets;
bool sdReady=false, artReady=false;
Preferences prefs;
M5Canvas canvas(&M5.Display);
struct Unit {float x,hp; int type,side,cd; bool live;};
struct Spark {float x,y,vx,vy; int life; uint16_t color;};
Unit units[64]; Spark sparks[96];
const char* roles[]={"Scout","Guard","Rifle","Laser","Tank","Drone","Rocket","Titan"};
const uint16_t colors[]={0x07ff,0x07e0,0xffe0,0xf81f,0x7bef,0x7dff,0xfd20,0xffff};
int stage=1, unlocked=1, credits=0, upgrades[4]={}, page=0, cash=100, income=1, tick=0, own=1000, enemy=1000, cooldown[40]={};
bool autoMode=false, shop=true, done=false, won=false;
float camera=0, tilt=0, zero=0; bool calibrated=false;
int W,H; uint32_t last=0;
int cost(int t){return 35+(t%8)*22+(t/8)*30;}
int health(int t){return 55+(t%8)*23+(t/8)*35;}
int damage(int t){return 9+(t%8)*5+(t/8)*7;}
int rangeOf(int t){return (t%8==1||t%8==4)?24:35+(t%8)*10;}
void save(){prefs.putInt("stage",unlocked);prefs.putInt("credits",credits);prefs.putBytes("up",upgrades,sizeof upgrades);}
void start(){M5.Display.fillScreen(0);M5.Display.setCursor(20,100);M5.Display.print("Loading stage assets...");artReady=assets.prepare(stage,unlocked);for(auto &u:units)u.live=false;for(auto &s:sparks)s.life=0;for(auto &c:cooldown)c=0;cash=100;income=1;tick=0;own=1000+upgrades[3]*180;enemy=650+stage*65;camera=0;done=false;shop=false;}
bool spawn(int t,int side){for(auto &u:units)if(!u.live){u={side?960.f:40.f,float(health(t)+(side?stage*4:upgrades[1]*18+upgrades[2]*12)),t,side,0,true};return true;}return false;}
void deploy(int t){if(t>=40||t>=4+(unlocked-1)*2||cash<cost(t)||cooldown[t])return;if(spawn(t,0)){cash-=cost(t);M5.Speaker.tone(880,35);cooldown[t]=30+(t%8)*8;}}
void boost(){int c=80*income;if(cash>=c&&income<10){cash-=c;income++;}}
void burst(float x,float y,uint16_t c){int n=0;for(auto &s:sparks)if(!s.life){s={x,y,float(random(-30,31))/10,float(random(-30,1))/10,12,c};if(++n==7)break;}}
void step(){tick++;if(tick%15==0)cash=min(9999,cash+8+income*4);for(auto &c:cooldown)if(c)c--;
if(tick%max(18,85-stage/2)==0)spawn(random(min(40,4+stage)),1);
if(autoMode&&tick%15==0){if(income<4&&cash>=80*income+60)boost();else for(int t=min(39,3+(unlocked-1)*2);t>=0;t--)if(cash>=cost(t)&&!cooldown[t]){deploy(t);break;}}
for(auto &u:units){if(!u.live)continue;if(u.cd)u.cd--;Unit* target=nullptr;float dist=2000;for(auto &v:units)if(v.live&&v.side!=u.side&&fabsf(v.x-u.x)<dist){dist=fabsf(v.x-u.x);target=&v;}
float base=u.side?25:975;bool near=fabsf(base-u.x)<rangeOf(u.type);if((target&&dist<rangeOf(u.type))||near){if(!u.cd){int d=damage(u.type)+(u.side?stage/2:upgrades[0]*4+upgrades[2]*2);u.cd=18+(u.type%8)*3;if(target&&dist<rangeOf(u.type)){target->hp-=d;burst(target->x,145,colors[u.type%8]);if(target->hp<=0){target->live=false;if(!u.side)cash=min(9999,cash+20);}}else{if(u.side)own-=d;else enemy-=d;burst(base,140,0xfd20);}}}else u.x+= (u.side?-1:1)*(1.0f+(7-u.type%8)*0.12f);}
for(auto &s:sparks)if(s.life){s.x+=s.vx;s.y+=s.vy;s.vy+=0.2;s.life--;}
if(own<=0||enemy<=0){done=true;M5.Speaker.tone(own>0?1200:220,180);won=enemy<=0&&own>0;if(won){credits+=100+stage*15;if(stage==unlocked&&unlocked<100)unlocked++;save();}}}
void button(int x,int y,int w,int h,const char* label,uint16_t c=0x39e7){canvas.fillRoundRect(x,y,w,h,7,c);canvas.setTextColor(0xffff);canvas.setTextSize(1);canvas.setTextDatum(middle_center);canvas.drawString(label,x+w/2,y+h/2);}
void mech(int x,int y,int t,int side,int phase){
if(assets.draw(canvas,x,y,t,side,(phase/3)%8))return;
uint16_t c=side?0xf986:colors[t%8], steel=0xbdf7, dark=0x2104;int d=side?-1:1,k=t%8, tier=t/8;
if(k==4||k==6){canvas.fillRoundRect(x-16,y-10,32,10,3,dark);for(int i=-12;i<=12;i+=8)canvas.fillCircle(x+i,y-5,3,steel);canvas.fillRect(x-13,y-20,26,10,steel);canvas.fillRect(x-7,y-26,14,8,c);canvas.drawLine(x,y-23,x+d*(22+tier),y-23,0xffff);if(k==6)canvas.drawLine(x,y-26,x+d*18,y-32,c);}
else if(k==5){y-=18+(phase%8)/4;canvas.fillEllipse(x,y-8,15,6,steel);canvas.fillRect(x-7,y-11,14,5,c);canvas.drawLine(x-9,y,x-9,y+7,c);canvas.drawLine(x+9,y,x+9,y+7,c);}
else {int r=k==7?13:8;int stride=phase%8<4?3:-3;canvas.drawLine(x-4,y-10,x-5+stride,y-1,steel);canvas.drawLine(x+4,y-10,x+5-stride,y-1,steel);canvas.fillRect(x-r,y-23,r*2,13,steel);canvas.fillRoundRect(x-6,y-31,12,9,2,dark);canvas.fillRect(x-4,y-29,8,3,c);canvas.fillRect(x-3,y-20,6,6,c);canvas.fillRect(x+(d>0?3:-19),y-18,16,4,dark);canvas.drawLine(x,y-17,x+d*(20+tier),y-17,c);if(k==1)canvas.drawCircle(x+d*10,y-15,10,c);if(k==3)canvas.drawLine(x,y-16,x+d*24,y-16,c);}
for(int i=0;i<tier;i++)canvas.drawPixel(x-6+i*3,y-34,c);
}
void draw(){canvas.fillScreen(0x0843);canvas.setTextDatum(middle_center);canvas.setTextColor(0xffff);canvas.setTextSize(2);
if(shop){canvas.drawString("CHAOS HEAD",160,18);canvas.setTextSize(1);char b[64];snprintf(b,sizeof b,"STAGE %d/100   CR %d",stage,credits);canvas.drawString(b,160,40);canvas.drawString(sdReady?"SD READY":"NO SD - BASIC ART",160,176);button(8,52,72,30,"PREV");button(88,52,144,30,"BATTLE");button(240,52,72,30,"NEXT");const char* labels[]={"WEAPON","ARMOR","FRAME","BASE"};for(int i=0;i<4;i++){snprintf(b,sizeof b,"%s Lv%d / %d",labels[i],upgrades[i],100+upgrades[i]*75);button(8+(i%2)*156,92+(i/2)*44,148,38,b);}button(80,184,160,40,autoMode?"AUTO ON":"AUTO OFF");}
else {canvas.setTextSize(1);char b[48];snprintf(b,sizeof b,"S%02d  $%d  E%d",stage,cash,income);canvas.drawString(b,160,8);canvas.fillRect(8,18,146,6,0x4208);canvas.fillRect(8,18,max(0,own)*146/(1000+upgrades[3]*180),6,0x07e0);canvas.fillRect(166,18,146,6,0x4208);canvas.fillRect(166,18,max(0,enemy)*146/(650+stage*65),6,0xf800);
if(!assets.background(canvas,int(camera)))for(int i=0;i<18;i++){int x=i*75-int(camera*0.35f);canvas.fillRect(x,45+(i%4)*12,45,110-(i%4)*12,0x18c6);for(int j=65;j<145;j+=14)canvas.fillRect(x+8,j,3,5,0x32aa);}canvas.fillRect(0,155,W,10,0x2104);canvas.drawFastHLine(0,155,W,0x07ff);
for(int side=0;side<2;side++){int x=(side?975:25)-camera;canvas.fillRect(x-20,90,40,65,side?0x7800:0x034f);canvas.fillTriangle(x-25,90,x,65,x+25,90,side?0xf800:0x07ff);}
for(auto &u:units)if(u.live){int x=u.x-camera;if(x<-40||x>W+40)continue;mech(x,154,u.type,u.side,tick);if(u.cd>15)canvas.drawFastHLine(u.side?x-30:x,133,30,u.side?0xf800:0x07ff);}
for(auto &s:sparks)if(s.life)canvas.fillCircle(int(s.x-camera),int(s.y),1+s.life/5,s.color);
button(2,166,102,25,"ENERGY");button(109,166,102,25,autoMode?"AUTO ON":"AUTO OFF");button(216,166,102,25,"HANGAR");
button(0,195,24,43,"<");button(296,195,24,43,">");for(int i=0;i<4;i++){int t=page*4+i;int x=26+i*68;snprintf(b,sizeof b,"%s%d",roles[t%8],t/8+1);button(x,195,66,43,"",(t>=4+(unlocked-1)*2||cooldown[t])?0x2104:0x0350);canvas.drawString(b,x+33,207);snprintf(b,sizeof b,"$%d",cost(t));canvas.drawString(b,x+33,224);}
if(done){canvas.fillRoundRect(65,65,190,90,8,0x2104);canvas.setTextSize(2);canvas.drawString(won?"VICTORY":"DEFEAT",160,85);button(90,108,140,36,"CONTINUE");}}
canvas.pushSprite(0,0);}
void touch(int x,int y){if(shop){if(y>=52&&y<82){if(x<80)stage=max(1,stage-1);else if(x<232)start();else stage=min(unlocked,stage+1);}else if(y>=92&&y<174){int i=((y-92)/44)*2+(x>=164);int c=100+upgrades[i]*75;if(credits>=c&&upgrades[i]<50){credits-=c;upgrades[i]++;save();}}else if(y>=184&&y<224)autoMode=!autoMode;return;}
if(done){if(y>=108&&y<144&&x>=90&&x<230){if(won)stage=min(unlocked,stage+1);assets.clear();shop=true;}return;}if(y>=166&&y<191){if(x<105)boost();else if(x<215)autoMode=!autoMode;else {assets.clear();shop=true;}}else if(y>=195){if(x<26)page=(page+9)%10;else if(x>=296)page=(page+1)%10;else deploy(page*4+(x-26)/68);}}
void setup(){auto cfg=M5.config();M5.begin(cfg);M5.Display.setRotation(1);W=M5.Display.width();H=M5.Display.height();canvas.setColorDepth(16);canvas.setPsram(true);if(!canvas.createSprite(W,H)){M5.Display.println("Sprite allocation failed");while(true)delay(1000);}sdReady=assets.begin();prefs.begin("chaoshead",false);unlocked=constrain(prefs.getInt("stage",1),1,100);stage=unlocked;credits=max(0,prefs.getInt("credits",0));prefs.getBytes("up",upgrades,sizeof upgrades);last=millis();}
void loop(){M5.update();auto d=M5.Touch.getDetail();if(d.wasPressed())touch(d.x,d.y);if(M5.Imu.update()){auto data=M5.Imu.getImuData();if(!calibrated){zero=data.accel.x;calibrated=true;}tilt=tilt*0.8f+(data.accel.x-zero)*0.2f;}uint32_t now=millis();if(now-last>=33){last=now;if(!shop&&!done){if(fabsf(tilt)>0.08f)camera=constrain(camera+tilt*18,0.f,float(1000-W));step();}draw();}delay(1);}
