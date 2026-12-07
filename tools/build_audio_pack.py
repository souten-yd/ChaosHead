from pathlib import Path
import zipfile
root=Path(__file__).resolve().parents[1]
out=root/'dist/chaoshead-sound-pack.zip'
files=[p for folder in ('assets/audio','preview/audio') for p in (root/folder).rglob('*') if p.is_file()]
files+=[root/'preview/audio.html',root/'preview/index.html']
files += [root/'tools'/name for name in ('compose_audio.py','build_audio_preview.py','verify_audio.py','verify_sound_lab.cjs')]
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(files):z.write(p,p.relative_to(root))
with zipfile.ZipFile(out) as z:assert z.testzip() is None
assert out.stat().st_size<1_900_000_000  # GitHub Release の添付の上限（2 GiB）の内
print('Audio pack ZIP verified:',out.stat().st_size,'bytes')
