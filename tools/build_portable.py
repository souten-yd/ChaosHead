"""Bundle the standalone viewer, all source assets and reusable rendering parts."""
from pathlib import Path
import zipfile
ROOT=Path(__file__).resolve().parents[1]
out=ROOT/'dist/chaoshead-combat-lab.zip'
out.parent.mkdir(exist_ok=True)
files=[ROOT/'README.md']
for directory in ('preview','assets','tools'):
    files.extend(p for p in (ROOT/directory).rglob('*') if p.is_file() and not (p.is_relative_to(ROOT/'assets/audio') or p.is_relative_to(ROOT/'preview/audio') or p==ROOT/'preview/audio.html') and p.suffix not in ('.zip','.pyc') and '__pycache__' not in p.parts)
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(files):z.write(p,p.relative_to(ROOT))
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    assert 'preview/index.html' in z.namelist()
    assert len([p for p in z.namelist() if '/sprites/' in p and p.endswith('.png') and not p.startswith('assets/redesign/')])==500  # the 500 originals (the redesign set is bundled beside them)
print(f'Portable pack: {len(files)} files / {out.stat().st_size:,} bytes; ZIP CRC verified')
