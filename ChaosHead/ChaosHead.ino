#include <M5Unified.h>
#include <Preferences.h>
#include <math.h>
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
void start(){for(auto &u:units)u.live=false;for(auto &s:sparks)s.life=0;for(auto &c:cooldown)c=0;cash=100;income=1;tick=0;own=1000+upgrades[3]*180;enemy=650+stage*65;camera=0;done=false;shop=false;}
bool spawn(int t,int side){for(auto &u:units)if(!u.live){u={side?960.f:40.f,float(health(t)+(side?stage*4:upgrades[1]*18+upgrades[2]*12)),t,side,0,true};return true;}return false;}
void deploy(int t){if(t>=40||t>=4+(unlocked-1)*2||cash<cost(t)||cooldown[t])return;if(spawn(t,0)){cash-=cost(t);cooldown[t]=30+(t%8)*8;}}
void boost(){int c=80*income;if(cash>=c&&income<10){cash-=c;income++;}}
void burst(float x,float y,uint16_t c){int n=0;for(auto &s:sparks)if(!s.life){s={x,y,float(random(-30,31))/10,float(random(-30,1))/10,12,c};if(++n==7)break;}}
void step(){tick++;if(tick%15==0)cash=min(9999,cash+8+income*4);for(auto &c:cooldown)if(c)c--;
if(tick%max(18,85-stage/2)==0)spawn(random(min(40,4+stage)),1);
if(autoMode&&tick%15==0){if(income<4&&cash>=80*income+60)boost();else for(int t=min(39,3+(unlocked-1)*2);t>=0;t--)if(cash>=cost(t)&&!cooldown[t]){deploy(t);break;}}
for(auto &u:units){if(!u.live)continue;if(u.cd)u.cd--;Unit* target=nullptr;float dist=2000;for(auto &v:units)if(v.live&&v.side!=u.side&&fabsf(v.x-u.x)<dist){dist=fabsf(v.x-u.x);target=&v;}
float base=u.side?25:975;bool near=fabsf(base-u.x)<rangeOf(u.type);if((target&&dist<rangeOf(u.type))||near){if(!u.cd){int d=damage(u.type)+(u.side?stage/2:upgrades[0]*4+upgrades[2]*2);u.cd=18+(u.type%8)*3;if(target&&dist<rangeOf(u.type)){target->hp-=d;burst(target->x,225,colors[u.type%8]);if(target->hp<=0){target->live=false;if(!u.side)cash=min(9999,cash+20);}}else{if(u.side)own-=d;else enemy-=d;burst(base,220,0xfd20);}}}else u.x+= (u.side?-1:1)*(1.0f+(7-u.type%8)*0.12f);}
for(auto &s:sparks)if(s.life){s.x+=s.vx;s.y+=s.vy;s.vy+=0.2;s.life--;}
if(own<=0||enemy<=0){done=true;won=enemy<=0&&own>0;if(won){credits+=100+stage*15;if(stage==unlocked&&unlocked<100)unlocked++;save();}}}
void button(int x,int y,int w,int h,const char* label,uint16_t c=0x39e7){canvas.fillRoundRect(x,y,w,h,7,c);canvas.setTextColor(0xffff);canvas.setTextSize(1);canvas.setTextDatum(middle_center);canvas.drawString(label,x+w/2,y+h/2);}
void draw(){canvas.fillScreen(0x0843);canvas.setTextDatum(middle_center);canvas.setTextColor(0xffff);canvas.setTextSize(2);
if(shop){canvas.drawString("CHAOS HEAD",W/2,75);canvas.setTextSize(1);canvas.setCursor(130,100);canvas.printf("STAGE %d / 100   CR %d",stage,credits);button(100,125,65,35,"PREV");button(180,125,100,35,"BATTLE");button(295,125,65,35,"NEXT");const char* labels[]={"WEAPON","ARMOR","FRAME","BASE"};for(int i=0;i<4;i++){char b[60];snprintf(b,sizeof b,"%s Lv%d  / %d CR",labels[i],upgrades[i],100+upgrades[i]*75);button(105,175+i*43,255,36,b);}button(145,355,175,35,autoMode?"AUTO ON":"AUTO OFF");}
else {canvas.setTextSize(1);canvas.setCursor(145,60);canvas.printf("S%02d  $%d  E%d",stage,cash,income);canvas.fillRect(105,82,120,8,0x4208);canvas.fillRect(105,82,max(0,own)*120/(1000+upgrades[3]*180),8,0x07e0);canvas.fillRect(241,82,120,8,0x4208);canvas.fillRect(241,82,max(0,enemy)*120/(650+stage*65),8,0xf800);
for(int i=0;i<18;i++){int x=i*75-int(camera*0.35f);canvas.fillRect(x,130+(i%4)*15,45,115-(i%4)*15,0x18c6);canvas.drawFastVLine(x+8,155,65,0x32aa);}canvas.fillRect(0,245,W,30,0x2104);canvas.drawFastHLine(0,245,W,0x07ff);
for(int side=0;side<2;side++){int x=(side?975:25)-camera;canvas.fillRect(x-20,170,40,75,side?0x7800:0x034f);canvas.fillTriangle(x-25,170,x,140,x+25,170,side?0xf800:0x07ff);}
for(auto &u:units)if(u.live){int x=u.x-camera;if(x<-30||x>W+30)continue;int y=232-(u.type%8==5?22:0);uint16_t c=u.side?0xf986:colors[u.type%8];int r=8+u.type%8;canvas.fillCircle(x,y-9,r,c);canvas.fillRect(x-r,y-8,r*2,12,c);canvas.drawFastHLine(x-8,y+5,16,0xffff);canvas.drawLine(x,y-10,x+(u.side?-1:1)*(r+8),y-10,0xffff);if(u.cd>15)canvas.drawFastHLine(u.side?x-30:x,y-10,30,c);}
for(auto &s:sparks)if(s.life)canvas.fillCircle(int(s.x-camera),int(s.y),1+s.life/5,s.color);
button(85,280,90,30,"ENERGY");button(185,280,95,30,autoMode?"AUTO ON":"AUTO OFF");button(290,280,90,30,"HANGAR");
for(int i=0;i<4;i++){int t=page*4+i;char b[32];snprintf(b,sizeof b,"%s%d $%d",roles[t%8],t/8+1,cost(t));button(65+i*85,320,80,38,b,(t>=4+(unlocked-1)*2||cooldown[t])?0x2104:0x0350);}button(125,370,70,30,"<");button(200,370,65,30,"PAGE");button(270,370,70,30,">");
if(done){canvas.fillRoundRect(100,155,265,115,12,0x2104);canvas.setTextSize(2);canvas.drawString(won?"VICTORY":"DEFEAT",W/2,185);button(145,215,175,40,"CONTINUE");}}
canvas.pushSprite(0,0);}
void touch(int x,int y){if(shop){if(y>=125&&y<160){if(x>=100&&x<165)stage=max(1,stage-1);else if(x>=180&&x<280)start();else if(x>=295&&x<360)stage=min(unlocked,stage+1);}else if(x>=105&&x<360&&y>=175&&y<347){int i=(y-175)/43;int c=100+upgrades[i]*75;if(credits>=c&&upgrades[i]<50){credits-=c;upgrades[i]++;save();}}else if(y>=355&&y<390)autoMode=!autoMode;return;}
if(done){if(y>=215&&y<255){if(won)stage=min(unlocked,stage+1);shop=true;}return;}if(y>=280&&y<310){if(x<175)boost();else if(x<280)autoMode=!autoMode;else shop=true;}else if(y>=320&&y<358&&x>=65&&x<405)deploy(page*4+(x-65)/85);else if(y>=370&&y<400){if(x<195)page=(page+9)%10;else if(x>=270)page=(page+1)%10;}}
void setup(){auto cfg=M5.config();M5.begin(cfg);W=M5.Display.width();H=M5.Display.height();canvas.setColorDepth(16);canvas.setPsram(true);if(!canvas.createSprite(W,H)){M5.Display.println("Sprite allocation failed");while(true)delay(1000);}prefs.begin("chaoshead",false);unlocked=constrain(prefs.getInt("stage",1),1,100);stage=unlocked;credits=max(0,prefs.getInt("credits",0));prefs.getBytes("up",upgrades,sizeof upgrades);last=millis();}
void loop(){M5.update();auto d=M5.Touch.getDetail();if(d.wasPressed())touch(d.x,d.y);if(M5.Imu.update()){auto data=M5.Imu.getImuData();if(!calibrated){zero=data.accel.x;calibrated=true;}tilt=tilt*0.8f+(data.accel.x-zero)*0.2f;}uint32_t now=millis();if(now-last>=33){last=now;if(!shop&&!done){if(fabsf(tilt)>0.08f)camera=constrain(camera+tilt*18,0.f,float(1000-W));step();}draw();}delay(1);}
