"""Original deterministic game music and effects synthesized locally with NumPy.
No recordings, downloaded songs, pretrained models or third-party melodies.
Master: 48 kHz stereo. Web: Vorbis. Device BGM: 16 kHz mono PCM WAV.
"""
from pathlib import Path
import argparse,hashlib,json,math,subprocess,tempfile,wave
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets/audio'
SR=48000
MODES=[('frontier','境界・探索',0.55,-10),('battle','遭遇・交戦',0.80,0),('assault','進軍・突破',0.92,10),('boss','決戦・ボス',1.0,4),('awakening','覚醒・最終兵装',1.0,8)]

def midi(note):return 440*2**((note-69)/12)
def timeline(duration):return np.arange(max(1,round(duration*SR)),dtype=np.float64)/SR
def envelope(n,attack=.006,release=.05):
    a=max(1,min(n//2,round(attack*SR)));r=max(1,min(n//2,round(release*SR)))
    e=np.ones(n,dtype=np.float32);e[:a]=np.sin(np.linspace(0,np.pi/2,a))**2;e[-r:]=np.sin(np.linspace(np.pi/2,0,r))**2;return e

def voice(note,duration,kind,seed=0):
    t=timeline(duration);f=midi(note);p=2*np.pi*f*t
    if kind in ('glass','ring'):
        ratios=(1,2.01,3.98,5.41) if kind=='glass' else (1,1.498,2.414,3.03)
        z=sum(g*np.sin(p*ratio)*np.exp(-t*(1.1+i*2)) for i,(ratio,g) in enumerate(zip(ratios,(1,.44,.22,.12))))
    elif kind in ('wood','pluck'):
        z=sum(g*np.sin(p*ratio)*np.exp(-t*(3+i*6)) for i,(ratio,g) in enumerate(zip((1,2.756,4.18),(1,.25,.12))))
        if kind=='pluck':z+=.12*np.sin(p*2)*np.exp(-t*4)
    elif kind=='deep':z=np.sin(p+.4*np.sin(p*.5))*np.exp(-t*.7)+.18*np.sin(p*2)
    elif kind=='bass':z=np.sin(p)+.28*np.sin(p*2)+.15*np.sin(p*3)
    elif kind=='flute':z=np.sin(p+.012*np.sin(2*np.pi*5*t))+.18*np.sin(p*2)+.07*np.sin(p*3)
    elif kind=='hybrid':z=.6*np.sin(p)+.2*np.sin(p*2.01)*np.exp(-t*2)+.25*np.sin(p+.6*np.sin(p*1.498))*np.exp(-t)
    else:
        harmonics=range(1,min(18,int(12000/max(f,1)))+1)
        if kind=='pulse':harmonics=[i for i in harmonics if i%2]
        z=sum(np.sin(p*i)*(1/i**1.25) for i in harmonics)
        if kind=='brass':z=.7*z+.3*np.sin(p*1.003)
        z=np.tanh(z*1.1)
    return (z*envelope(len(t),.012 if kind in ('brass','flute') else .004,min(.09,duration/4))).astype(np.float32)

def percussion(kind,duration,rng):
    t=timeline(duration);noise=rng.uniform(-1,1,len(t));high=np.diff(noise,prepend=0)*.5
    if kind=='kick':
        phase=2*np.pi*(45*t+100*.025*(1-np.exp(-t/.025)))
        z=np.sin(phase)*np.exp(-t*15)+noise*np.exp(-t*130)*.2
    elif kind=='snare':z=(high*.65+np.sin(2*np.pi*180*t)*.3)*np.exp(-t*24)
    elif kind=='hat':z=(high*.7+np.sin(2*np.pi*7351*t)*.06)*np.exp(-t*60)
    elif kind=='metal':z=(np.sin(2*np.pi*317*t)+.5*np.sin(2*np.pi*491*t)+.3*high)*np.exp(-t*22)
    elif kind=='tom':z=np.sin(2*np.pi*(105*t+50*.035*(1-np.exp(-t/.035))))*np.exp(-t*13)
    else:z=(np.sin(2*np.pi*1243*t)+high*.4)*np.exp(-t*16)
    return (z*envelope(len(t),.001,.025)).astype(np.float32)

def add(mix,signal,when,gain=.2,pan=0):
    n=len(mix);start=round(when*SR)%n;size=len(signal)
    stereo=np.column_stack((signal*math.sqrt((1-pan)/2),signal*math.sqrt((1+pan)/2)))*gain
    for offset in range(0,size,n):
        chunk=stereo[offset:offset+n];k=(start+offset)%n;first=min(len(chunk),n-k)
        mix[k:k+first]+=chunk[:first]
        if first<len(chunk):mix[:len(chunk)-first]+=chunk[first:]

def degree(root,scale,index,octave=0):
    q,r=divmod(index,len(scale));return root+scale[r]+12*(q+octave)

def master(mix,target=.12,loop=False):
    mix=mix.astype(np.float32)
    # Circular echoes carry tails across the musical loop boundary.
    wet=mix.copy()
    for seconds,gain in ((.125,.12),(.251,.09),(.373,.055)):
        shift=round(seconds*SR)
        if loop:wet+=np.roll(mix[:,::-1],shift,axis=0)*gain
        elif shift<len(mix):wet[shift:]+=mix[:-shift,::-1]*gain
    wet-=np.mean(wet,axis=0)
    wet=np.tanh(wet*1.12)
    rms=float(np.sqrt(np.mean(wet**2)));peak=float(np.max(np.abs(wet)))
    wet*=min(target/max(rms,1e-8),(.88 if loop else .66)/max(peak,1e-8))
    fade=min(240,len(wet)//4);wet[:fade]*=np.linspace(0,1,fade)[:,None];wet[-fade:]*=np.linspace(1,0,fade)[:,None]
    return wet

def write_wav(path,samples,sample_rate=SR):
    with wave.open(str(path),'wb') as f:
        f.setnchannels(1 if samples.ndim==1 else samples.shape[1]);f.setsampwidth(2);f.setframerate(sample_rate)
        f.writeframes((np.clip(samples,-1,1)*32767).astype('<i2').tobytes())

def encode(samples,folder,stem,device=True,loop=False):
    folder.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(prefix='chaos-audio-') as tmp:
        source=Path(tmp)/'master.wav';samples=samples.copy()
        web=folder/(stem+'.ogg')
        for attempt in range(5):
            write_wav(source,samples)
            subprocess.run(['ffmpeg','-v','error','-y','-i',str(source),'-c:a','libvorbis','-q:a','4' if loop else '6',str(web)],check=True)
            decoded=subprocess.check_output(['ffmpeg','-v','error','-i',str(web),'-f','f32le','-acodec','pcm_f32le','pipe:1'])
            codec_peak=float(np.max(np.abs(np.frombuffer(decoded,'<f4'))))
            if codec_peak<.95:break
            samples*=.88/codec_peak
        else:raise RuntimeError('Unable to establish codec headroom: '+stem)
        wav=folder/(stem+'.wav')
        subprocess.run(['ffmpeg','-v','error','-y','-i',str(source),'-ar','16000','-ac','1','-c:a','pcm_s16le',str(wav)],check=True)
    return dict(encodedPeakDbfs=round(20*np.log10(max(codec_peak,1e-10)),2),ogg=str(web.relative_to(OUT)),wav=str(wav.relative_to(OUT)),duration=round(len(samples)/SR,6),loop=loop,
        peakDbfs=round(20*np.log10(max(float(np.max(np.abs(samples))),1e-10)),2),rmsDbfs=round(20*np.log10(max(float(np.sqrt(np.mean(samples**2))),1e-10)),2),
        sha256=hashlib.sha256(web.read_bytes()).hexdigest(),wavSha256=hashlib.sha256(wav.read_bytes()).hexdigest())

def compose(theme,mode,index):
    key,label,intensity,delta=mode;seed=17000+index*107+list(m[0] for m in MODES).index(key)*19
    rng=np.random.default_rng(seed);bpm=theme['bpm']+delta;beat=60/bpm;meter=theme['meter'];bar=beat*meter;duration=8*bar
    mix=np.zeros((round(duration*SR),2),np.float32);root=theme['root'];scale=theme['scale'];motif=theme['motif'];kind=theme['voice']
    # Each faction has an eight-note identity, varied rhythmically in each cue.
    progression=[0,0,3,4,0,5,3,4] if key!='awakening' else [0,3,5,4,0,5,3,0]
    if key=='boss':progression=[0,1,0,4,3,1,4,0]
    for b in range(8):
        chord=progression[b]%len(scale);start=b*bar
        tension=key=='boss' and b in (3,7)
        for d in (0,2,4):
            tone=voice(degree(root,scale,chord+d),bar*.98,'flute' if theme['key'] in ('wildlife','ally-verdant') else 'deep')
            add(mix,tone,start,.075 if key!='frontier' else .095,(-.45,0,.45)[d//2])
        for step in range(meter*2):
            when=start+step*beat/2;on=step%2==0
            # Warm bass audible through harmonics even on a small device speaker.
            if (on or key in ('assault','boss')) and (key!='frontier' or step%4==0):
                note=degree(root,scale,chord,octave=-2)+(12 if step%4==2 else 0)
                add(mix,voice(note,beat*.40,'bass'),when,.23*intensity,0)
            if on and (step//2 in (0, meter//2) or key in ('assault','boss') and step%4==2):
                drum='tom' if theme['key']=='wildlife' else 'kick'
                add(mix,percussion(drum,.28,rng),when,.5*intensity)
            if on and step//2 in (meter//2, meter-1) and key!='frontier':
                add(mix,percussion('metal' if theme['key'] in ('enemy-iron','human-enemy') else 'snare',.2,rng),when,.23*intensity,.12)
            if key!='frontier' or step%2==1:
                add(mix,percussion('hat' if theme['key']!='wildlife' else 'tom',.09,rng),when,.05*intensity,(-.4 if step%2 else .4))
            arp_every=2 if key in ('frontier','battle') else 1
            if step%arp_every==0:
                a=(step//arp_every+b)%3;note=degree(root,scale,chord+(0,2,4)[a],octave=1)
                arp_kind='wood' if kind in ('wood','pluck') else 'glass' if kind in ('glass','hybrid') else 'ring'
                add(mix,voice(note,beat*.48,arp_kind),when,.065 if key!='frontier' else .09,math.sin(step*1.4)*.6)
        # Lead phrasing leaves breathing room; the last phrase resolves to the tonic.
        positions=[0,1.5,2.5] if meter>=4 else [0,1,2]
        if key=='frontier':positions=positions[:2]
        for k,pos in enumerate(positions):
            if pos>=meter:continue
            degree_index=motif[(b*2+k+index)%8]+(2 if key=='assault' and b%2 else 0)
            if b==7 and k==len(positions)-1:degree_index=0
            note=degree(root,scale,degree_index,octave=1 if kind in ('wood','glass') else 0)
            duration_note=beat*(1.15 if k==0 else .7)
            lead_kind='flute' if kind=='wood' and b%2 else kind
            add(mix,voice(note,duration_note,lead_kind),start+pos*beat,.15 if key=='frontier' else .21,math.sin(b)*.1)
            if key=='awakening' and b>=4:
                add(mix,voice(note+12,duration_note,'glass'),start+pos*beat,.075,-.3)
        if key=='boss' and tension:
            for j in range(4):add(mix,percussion('tom',.18,rng),start+bar-beat+j*beat/4,.17+j*.035,(-1)**j*.3)
        if key=='awakening' and b in (0,4):
            add(mix,percussion('metal',.5,rng),start,.4)
            add(mix,voice(root-12,bar,'deep'),start,.16)
    return master(mix,.085 if key=='frontier' else .13,True),dict(seed=seed,bpm=bpm,meter=meter,bars=8,description=theme['description'],motif=motif,voice=kind,scale=scale,rootMidi=root)

# Sound design follows weapon materials rather than assigning one generic shot.
def effect(name,duration,seed=0):
    rng=np.random.default_rng(seed+901);t=timeline(duration);n=len(t);noise=rng.uniform(-1,1,n);high=np.diff(noise,prepend=0)*.5
    organic=name.startswith('organic_');boss=name.startswith('boss_')
    if 'blackhole' in name:
        p=2*np.pi*(25*t+18*t*t);z=np.sin(p+2.3*np.sin(2*np.pi*7*t))*.5+np.sin(2*np.pi*(280*t-22*t*t))*.18+noise*.06
        if 'charge' in name:z*=np.linspace(.02,1,n)**1.6
        elif 'fire' in name:z+=high*np.exp(-t*8)*.7;z*=np.exp(-t*1.2)
        else:z*=np.sin(np.pi*t/duration)**.7
    elif 'charge' in name:
        phase=2*np.pi*(80*t+180*t*t+18*t*t*t);rise=np.linspace(.01,1,n)**1.6
        z=(np.sin(phase)+.3*np.sin(phase*1.5)+noise*.12)*rise
        z*=.7+.3*np.sin(2*np.pi*(4*t+4*t*t))**2
    elif 'particle' in name or 'rail' in name or 'ultimate_fire' in name:
        z=(np.sin(2*np.pi*(70*t+120*t*t))*.5+high*np.exp(-t*6)*.8+np.sin(2*np.pi*853*t)*np.exp(-t*4)*.3)*np.exp(-t*1.2)
    elif 'beam' in name:
        z=(np.sin(2*np.pi*(650*t-110*t*t))+.35*np.sin(2*np.pi*1307*t)+high*.15)*np.exp(-t*3)
    elif 'machinegun' in name:
        z=np.zeros(n)
        for shot in (0,.07,.14,.21):
            local=t-shot;mask=local>=0
            z[mask]+=(np.sin(2*np.pi*(130*local[mask]+40*(1-np.exp(-local[mask]*100))))*.5+high[mask]) *np.exp(-local[mask]*65)
    elif 'sword' in name or 'claw' in name:
        z=(high*(.2+.8*np.sin(np.pi*t/duration)**2)+np.sin(2*np.pi*(1600*t-700*t*t))*.1)*np.sin(np.pi*t/duration)**1.5
    elif 'spore' in name or 'acid' in name:
        z=np.sin(2*np.pi*(260*t+40*np.sin(2*np.pi*4*t)))*.3+noise*.2
        z*=np.exp(-t*4)*np.sin(2*np.pi*7*t)**2
    elif 'roar' in name:
        z=(np.sin(2*np.pi*(65*t+7*np.sin(2*np.pi*4*t)))+.4*np.sin(2*np.pi*127*t)+noise*.3)*np.sin(np.pi*t/duration)**.7
    elif 'missile' in name:
        z=(noise*.6+np.sin(2*np.pi*(200*t+180*t*t))*.2)*np.sin(np.pi*t/duration)**.7
    elif 'shield' in name:
        z=(np.sin(2*np.pi*360*t)+.35*np.sin(2*np.pi*541*t))*(np.exp(-t*3) if 'hit' in name else np.sin(np.pi*t/duration))
    elif 'upgrade' in name or 'exchange' in name or 'victory' in name:
        z=np.zeros(n)
        for i,ratio in enumerate((1,1.25,1.5,2)):
            local=t-i*.12;mask=local>=0;z[mask]+=.4*np.sin(2*np.pi*392*ratio*local[mask])*np.exp(-local[mask]*3)
    elif 'boss_enter' in name or 'phase' in name:
        z=(np.sin(2*np.pi*41*t)+.5*np.sin(2*np.pi*61*t)+noise*.15)*np.sin(np.pi*t/duration)**.6
    elif 'deploy' in name or 'move' in name or 'engine' in name:
        z=(np.sin(2*np.pi*(55*t+5*t*t))*.5+noise*.15)*(np.sin(np.pi*t/duration)**.7)
    elif 'click' in name or 'select' in name:
        z=np.sin(2*np.pi*1050*t)*np.exp(-t*80)
    elif organic:
        z=(np.sin(2*np.pi*(83*t+10*np.sin(2*np.pi*5*t)))*.6+noise*.3)*np.exp(-t*3)
    else:
        # Impact layers: transient, low body, metallic or organic midrange tail.
        z=(np.sin(2*np.pi*(48*t+80*.022*(1-np.exp(-t/.022))))*.7+noise*np.exp(-t*4)*.6+np.sin(2*np.pi*213*t)*np.exp(-t*6)*.15)*np.exp(-t*(1.4 if boss else 4))
    z=z.astype(np.float32)*envelope(n,.006,.07)
    # Deterministic stereo decorrelation without pre-echo at the attack transient.
    stereo=np.column_stack((z,np.concatenate((np.zeros(41,np.float32),z[:-41])) if n>41 else z))
    return master(stereo,.17 if 'charge' in name else .22,False)

SFX=[
('beam_fire','ビーム発射',.65),('machinegun_burst','マシンガン3連射',.36),('sword_swing','ソード斬撃',.40),('ram_impact','体当たり衝撃',.55),('missile_launch','誘導弾発射',.65),('missile_impact','誘導弾着弾',.8),('rail_fire','最強レール砲',1.25),
('shield_on','シールド展開',.7),('shield_hit','シールド被弾',.45),('unit_hit','機体被弾',.25),('unit_destroy','機体撃破',.85),('base_hit','基地被弾',.8),('base_destroy','基地崩壊',2.4),('base_engine','要塞駆動',1.5),('base_deploy','機体発進',1.0),('base_artillery','要塞榴弾砲',1.1),
('organic_beam','生体電撃放射',.7),('organic_spore','胞子連射',.65),('organic_claw','爪・牙の斬撃',.4),('organic_ram','生物突進',.7),('organic_acid','酸液射出',.8),('organic_roar','衝撃咆哮',1.5),('organic_ultimate_fire','生体プラズマ',1.8),('organic_hit','生物被弾',.45),('organic_destroy','生物撃破',1.2),
('boss_enter','ボス出現',3.0),('boss_phase','ボス第二形態',2.3),('boss_hit','ボス装甲被弾',.5),('boss_destroy','ボス崩壊',3.2),
('ultimate_charge','必殺技チャージ',3.2),('ultimate_fire','必殺技解放',1.7),('ultimate_impact','必殺技着弾',2.0),('particle_charge','荷電粒子砲チャージ',3.2),('particle_fire','荷電粒子砲発射',2.0),('particle_impact','荷電粒子砲着弾',2.0),('blackhole_charge','重力炉チャージ',3.2),('blackhole_fire','ブラックホール射出',1.7),('blackhole_impact','特異点展開・崩壊',3.0),
('ui_click','UI決定',.12),('unit_select','機体選択',.15),('upgrade','機体改造完了',.85),('exchange','文明技術交流',1.4),('victory','勝利',1.6),('defeat','敗北',1.5)
]

CUES=[('boss_encounter','ボス遭遇・威圧の序奏'),('boss_transition','ボス変異・緊迫の転調'),('ultimate_sequence','必殺技・覚醒の解放'),('particle_sequence','荷電粒子砲・光の奔流'),('blackhole_sequence','ブラックホール・重力崩壊')]
def cinematic(key):
    duration=12.;mix=np.zeros((int(duration*SR),2),np.float32)
    root=42 if 'blackhole' in key else 38 if 'boss' in key else 50
    minor='boss' in key or 'blackhole' in key
    scale=[0,2,3,5,7,8,11] if minor else [0,2,4,6,7,9,11]
    rng=np.random.default_rng(441+sum(map(ord,key)))
    charge='blackhole_charge' if 'blackhole' in key else 'particle_charge' if 'particle' in key else 'ultimate_charge'
    fire=charge.replace('charge','fire');impact=charge.replace('charge','impact')
    for start,name,dur,gain in [(0,charge,3.2,.65),(3.2,fire,1.9,.85),(4.3,impact,2.5,.7)]:
        sound=effect(name,dur,13);add(mix,sound.mean(axis=1),start,gain,0)
    for i in range(8):
        when=i*.4;note=degree(root,scale,i,octave=0)
        add(mix,voice(note,.6,'ring' if minor else 'glass'),when,.06+i*.013,(-1)**i*.3)
    for i in range(16):
        when=3.2+i*.5
        degree_index=[0,4,5,4,2,4,6,4][i%8] if not minor else [0,1,4,3,0,6,4,0][i%8]
        add(mix,voice(degree(root,scale,degree_index),.65,'brass' if not minor else 'ring'),when,.23,0)
        add(mix,voice(root-24,.45,'bass'),when,.38,0)
        add(mix,percussion('kick' if i%2==0 else 'snare',.25,rng),when,.32)
        if i%4==0:
            for d in (0,2,4):add(mix,voice(degree(root,scale,d),1.8,'deep'),when,.15,(-.4,0,.4)[d//2])
    return master(mix,.15,False)

def main():
    p=argparse.ArgumentParser();p.add_argument('--only',choices=['all','bgm','sfx','cues'],default='all');a=p.parse_args()
    themes=json.loads((OUT/'themes.json').read_text());manifest=dict(version=1,method='original deterministic additive/FM/percussion synthesis; no sampled recordings',masterSampleRate=SR,deviceFormat='PCM S16LE 16000 Hz mono WAV',themes=themes,bgm=[],sfx=[])
    existing=json.loads((OUT/'manifest.json').read_text()) if (OUT/'manifest.json').exists() else {}
    if a.only in ('all','bgm'):
        for i,theme in enumerate(themes):
            for mode in MODES:
                samples,score=compose(theme,mode,i);entry=encode(samples,OUT/'bgm'/theme['key'],mode[0],loop=True)
                manifest['bgm'].append(dict(key=theme['key']+'/'+mode[0],faction=theme['key'],name=theme['title']+' — '+mode[1],role=mode[0],score=score,**entry))
            print('Composed 5 loops:',theme['key'],flush=True)
    else:manifest['bgm']=existing.get('bgm',[])
    if a.only in ('all','sfx'):
        for i,(key,name,duration) in enumerate(SFX):
            samples=effect(key,duration,i);manifest['sfx'].append(dict(key=key,name=name,**encode(samples,OUT/'sfx',key,loop=False)))
        print('Synthesized effects:',len(SFX),flush=True)
    else:manifest['sfx']=existing.get('sfx',[])
    if a.only in ('all','cues'):
        manifest['cues']=[dict(key=key,name=name,chargeSeconds=3.2,impactSeconds=4.3,**encode(cinematic(key),OUT/'cues',key,loop=False)) for key,name in CUES]
        print('Composed cinematic cues:',len(CUES),flush=True)
    else:manifest['cues']=existing.get('cues',[])
    (OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    print('Audio manifest written:',len(manifest['bgm']),'BGM /',len(manifest['sfx']),'SFX')
if __name__=='__main__':main()
