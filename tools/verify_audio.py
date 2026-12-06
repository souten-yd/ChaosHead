"""Check actual PCM/OGG data, not only manifest declarations."""
from pathlib import Path
import collections,hashlib,json,subprocess,wave
import numpy as np
root=Path(__file__).resolve().parents[1]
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
