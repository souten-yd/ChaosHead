"""機器の音（SD の ChaosHead/audio。CoreS3 の SD と StopWatch の HTTP は同じ中身）を、宣言ではなく実際の PCM で確かめる。

既定（音 v2）: tools/build_runtime_pack.py が assets/audio/v2/device.json どおりに入れた WAV を、SD の manifest.json の記録から読む。
- 枠: BGM 60（勢力 12 × 役 5）・効果音 44（v1 と同じ key と並び）・cue 5。どの記録も device.json と同じ path・大きさ。中身は記録の sha256 どおり。
- 形式: PCM・モノラル・16 kHz・16 bit（runtime/AssetFormat.h）。長さは device.json どおり。
- 大きさ: 1 曲 614,400 バイト以下（StopWatch の曲の置き場 1800 KB に 戦闘＋ボス＋物語の曲）。効果音の合計は v1 以下で 2 MB の置き場に入る。
- 中身: 割れ（-1 dBFS を超える）・ほぼ無音・直流のずれが無い。BGM はループの継ぎ目に穴（RMS の落ち込み）も段差も無い。
結果は evidence/audio-device-verification.json。

--v1: 旧の確かめ（assets/audio/manifest.json の WAV と OGG。結果は preview/audio/verification.json）。
"""
from pathlib import Path
import argparse,collections,hashlib,json,subprocess,sys,wave
import numpy as np
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools/audio_v2'));import device_audio as D


def verify_v1():
    audio=root/'assets/audio';m=json.loads((audio/'manifest.json').read_text());report=[]
    assert len(m['bgm'])==60 and len(m['sfx'])==44 and len(m['cues'])==5
    assert set(collections.Counter(t['faction'] for t in m['bgm']).values())=={5}
    assert len({t['wavSha256'] for group in ('bgm','sfx','cues') for t in m[group]})==109
    for group in ('bgm','sfx','cues'):
        for t in m[group]:
            wav=audio/t['wav'];ogg=audio/t['ogg']
            assert hashlib.sha256(wav.read_bytes()).hexdigest()==t['wavSha256']
            assert hashlib.sha256(ogg.read_bytes()).hexdigest()==t['sha256']
            with wave.open(str(wav)) as f:
                assert (f.getnchannels(),f.getsampwidth(),f.getframerate())==(1,2,16000)
                pcm=np.frombuffer(f.readframes(f.getnframes()),'<i2').astype(float)/32768
            assert abs(len(pcm)/16000-t['duration'])<.002
            assert np.max(np.abs(pcm))<.999, (t['key'],'PCM clipping')
            assert np.sqrt(np.mean(pcm**2))>.008,(t['key'],'near-silence')
            assert abs(np.mean(pcm))<.004,(t['key'],'DC offset')
            info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(ogg)]))['streams'][0]
            assert info['codec_name']=='vorbis' and info['channels']==2 and info['sample_rate']=='48000'
            decoded=subprocess.check_output(['ffmpeg','-v','error','-i',str(ogg),'-f','f32le','-acodec','pcm_f32le','-ac','2','pipe:1'])
            samples=np.frombuffer(decoded,'<f4')
            peak=float(np.max(np.abs(samples)));rms=float(np.sqrt(np.mean(samples**2)))
            assert peak<1.0,(t['key'],'encoded clipping',peak)
            assert rms>.008,(t['key'],'encoded silence')
            if group=='bgm':assert abs(pcm[0]-pcm[-1])<.02,(t['key'],'loop seam click')
            report.append(dict(key=t['key'],group=group,duration=t['duration'],oggPeak=round(peak,6),oggRms=round(rms,6),pcmLoopJump=round(abs(float(pcm[0]-pcm[-1])),6)))
    result=dict(bgm=60,effects=44,cinematicCues=5,checkedFiles=218,oggFormat='48000Hz stereo Vorbis',wavFormat='16000Hz mono PCM16',allDecoded=True,clipping=False,nearSilence=False,measurements=report)
    (root/'preview/audio/verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Verified 218 files: 60 loops + 44 effects + 5 cues, WAV/OGG; no clipping or near-silence')


def verify_device(sd):
    plan=json.loads((root/'assets/audio/v2/device.json').read_text());v1=json.loads((root/'assets/audio/manifest.json').read_text())
    factions=json.loads((root/'runtime/catalog.json').read_text())['factions']
    records={(r['kind'],r['id']):r for r in json.loads((sd/'ChaosHead/manifest.json').read_text())['records']}
    # 枠と並び
    slots=plan['bgm']['slots'];assert [s['id'] for s in slots]==list(range(60)),'BGM の 60 枠が埋まっていない'
    assert all(s['id']==factions.index(s['faction'])*5+D.ROLES.index(s['role']) for s in slots)
    assert [s['key'] for s in plan['sfx']]==[s['key'] for s in v1['sfx']],'効果音の key と並びが v1（ファームの soundId）と違う'
    assert [c['key'] for c in plan['cues']]==[c['key'] for c in v1['cues']]
    assert sorted(k for k,_ in records if k in (8,9,10))==[8]*60+[9]*44+[10]*5,'SD の音の記録の数が違う'
    expect={}
    for s in slots:t=plan['bgm']['tracks'][s['scene']];expect[(8,s['id'])]=(f"/ChaosHead/audio/bgm/{s['scene']}.wav",t['length'],'bgm',s['scene'])
    for s in plan['sfx']:expect[(9,s['id'])]=(f"/ChaosHead/audio/sfx/{s['key']}.wav",s['samples'],'sfx',s['key'])
    for c in plan['cues']:expect[(10,c['id'])]=(f"/ChaosHead/audio/cues/{c['key']}.wav",c['samples'],'cues',c['key'])
    report=[];checked=set()
    for key,(path,samples,group,name) in expect.items():
        r=records[key];assert r['path']==path,(key,r['path'],path)
        raw=(sd/path.lstrip('/')).read_bytes()
        assert len(raw)==r['bytes'] and hashlib.sha256(raw).hexdigest()==r['sha256'],(path,'SD の中身が記録と違う')
        if path in checked:continue
        checked.add(path)
        with wave.open(str(sd/path.lstrip('/'))) as f:
            assert (f.getnchannels(),f.getsampwidth(),f.getframerate(),f.getcomptype())==(1,2,16000,'NONE'),path
            pcm=np.frombuffer(f.readframes(f.getnframes()),'<i2').astype(float)/32768
        assert len(pcm)==samples,(path,len(pcm),samples)
        peak=float(np.max(np.abs(pcm)));rms=float(np.sqrt(np.mean(pcm**2)))
        assert peak<=D.CEILING+1e-4,(name,'割れ',peak)
        assert rms>.008,(name,'ほぼ無音')
        assert abs(np.mean(pcm))<.004,(name,'直流のずれ')
        row=dict(group=group,key=name,path=path,bytes=len(raw),seconds=round(len(pcm)/16000,3),peakDbfs=round(20*np.log10(peak),2),rmsDbfs=round(20*np.log10(rms),2))
        if group=='bgm':
            assert len(raw)<=D.TRACK_MAX_BYTES,(name,'StopWatch の曲の置き場に 3 曲入らない',len(raw))
            jump=abs(pcm[0]-pcm[-1]);seam=D.seam_ratio(pcm)
            # 継ぎ目の段差は、その曲の中の隣り合う標本の差の 99.9 パーセンタイル以下（曲の中で普通に起きる大きさ）
            assert jump<=max(.02,float(np.percentile(np.abs(np.diff(pcm)),99.9))),(name,'継ぎ目の段差',jump)
            assert seam>=.5,(name,'継ぎ目に穴',seam)
            row.update(loopJump=round(float(jump),5),seamRatio=round(seam,3))
        report.append(row)
    sfx_bytes=sum(records[(9,s['id'])]['bytes'] for s in plan['sfx'])
    v1_sfx=sum(44+2*int(round(s['duration']*16000)) for s in v1['sfx'])
    assert sfx_bytes<=v1_sfx and sfx_bytes<2*1024*1024-64*1024,('効果音の合計が v1・置き場を超える',sfx_bytes)
    worst=sorted((r['bytes'] for r in report if r['group']=='bgm'),reverse=True)[:3]
    assert sum(worst)<=1800*1024,('StopWatch の曲の置き場（1800 KB）に最大の 3 曲が入らない',worst)
    totals=dict(bgmSlots=60,bgmFiles=sum(1 for r in report if r['group']=='bgm'),sfx=44,cues=5,
                bgmBytes=sum(r['bytes'] for r in report if r['group']=='bgm'),sfxBytes=sfx_bytes,cueBytes=sum(r['bytes'] for r in report if r['group']=='cues'))
    result=dict(source='assets/audio/v2 (device.json '+plan['recipe']+')',wavFormat='16000Hz mono PCM16',totals=totals,clipping=False,nearSilence=False,loopSeamsOk=True,measurements=report)
    (root/'evidence/audio-device-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
    print(f"Verified device audio (v2): 60 BGM slots in {totals['bgmFiles']} loops, 44 effects, 5 cues; {sum(totals[k] for k in ('bgmBytes','sfxBytes','cueBytes')):,} bytes; no clipping, silence or seam gaps")


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--sd',type=Path,default=root/'.runtime/sd');p.add_argument('--v1',action='store_true');a=p.parse_args()
    verify_v1() if a.v1 else verify_device(a.sd.resolve())
