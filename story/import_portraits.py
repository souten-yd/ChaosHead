import argparse, hashlib, io, json, struct, zipfile
from pathlib import Path
from PIL import Image
p=argparse.ArgumentParser()
p.add_argument("pack")
p.add_argument("--root",type=Path,default=Path(__file__).resolve().parent)
a=p.parse_args()
ids={c["id"] for c in json.loads((a.root/"characters.json").read_text())}
with zipfile.ZipFile(a.pack) as z:
    records=json.loads(z.read("manifest.json"))
    seen=set()
    validated=[]
    for rec in records:
        cid=rec["id"]
        assert cid in ids and cid not in seen
        seen.add(cid)
        path=f"portraits/{cid}/front.png"
        assert rec["path"]==path
        raw=z.read(path)
        assert hashlib.sha256(raw).hexdigest()==rec["sha256"]
        im=Image.open(io.BytesIO(raw)).convert("RGBA")
        assert im.size==(160,160)
        assert im.getchannel("A").getextrema()==(0,255)
        rgb=bytearray()
        for r,g,b,alpha in im.getdata():
            v=((r>>3)<<11)|((g>>2)<<5)|(b>>3) if alpha>=128 else 0xf81f
            if alpha>=128 and v==0xf81f: v=0xf81e
            rgb.extend(struct.pack("<H",v))
        validated.append((path,raw,rgb))
    for path,raw,rgb in validated:
        dest=a.root/path
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(raw)
        dest.with_suffix(".rgb").write_bytes(rgb)
print(f"Installed {len(validated)} portraits; missing identities: {len(ids-seen)}")
