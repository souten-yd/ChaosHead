"""Build preview/poses.html: all 500 units in all 35 baked poses, filterable, offline."""
from pathlib import Path
import collections,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import renderer_bundle,lab_bundle
root=Path(__file__).resolve().parents[1];out=root/'preview';data=renderer_bundle.embedded_data(root)
for key in ('fortresses','bases','environments'):data[key]=[]          # the inspector draws units only
profiles=json.loads((root/'preview/combat-profiles.json').read_text())
for u,source in zip(data['units'],profiles['units']):u['sheet']=lab_bundle.webp_sheet(root/'preview'/source['sheet'])   # same pixels, half the bytes
check=dict(summary=dict(findings=0),findings={},healed={},legacy=None)
report=root/'evidence/joint-check.json'
if report.exists():
    r=json.loads(report.read_text());check['summary']=r['summary'];check['findings']={k:dict(collections.Counter(i[0] for i in v)) for k,v in r['units'].items()}
legacy=root/'evidence/joint-check-legacy.json'
if legacy.exists():check['legacy']=json.loads(legacy.read_text())['summary']
manifest=root/'.runtime/rigs/manifest.json'
if manifest.exists():check['healed']={s['key']:dict(damped=s['damped'],merged=s['merged']) for s in json.loads(manifest.read_text()) if s.get('damped') or s.get('merged')}
script='const DATA='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\nconst CHECK='+json.dumps(check,ensure_ascii=False)+';\n'
html=(out/'poses.template.html').read_text().replace('/*__LAB_THEME__*/',lab_bundle.theme(root)).replace('/*__LAB_NAV__*/',lab_bundle.nav('poses.html')).replace('/*__POSE_DATA__*/',script).replace('/*__POSE_RENDERER__*/',renderer_bundle.renderer(root)).replace('/*__POSE_APP__*/',(out/'poses.js').read_text())
(out/'poses.html').write_text(html)
print(f'Pose inspector: {len(data["units"])} units x 35 poses; {check["summary"]["findings"]} inspector findings, {len(check["healed"])} units auto-adjusted; {(out/"poses.html").stat().st_size:,} bytes')
