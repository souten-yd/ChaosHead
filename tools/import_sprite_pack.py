import argparse, hashlib, json, zipfile
from pathlib import Path
from PIL import Image
import io, struct
p=argparse.ArgumentParser()
p.add_argument("pack")
p.add_argument("sd")
a=p.parse_args()
with zipfile.ZipFile(a.pack) as z:
    manifest=json.loads(z.read("manifest.json"))
    assert len(manifest)==200
    assert {(x["side"],x["id"]) for x in manifest}=={(s,i) for s in ("ally","enemy") for i in range(100)}
    assert len({x["sha256"] for x in manifest})==200
    for x in manifest:
        raw=z.read(x["path"])
        assert hashlib.sha256(raw).hexdigest()==x["sha256"]
        im=Image.open(io.BytesIO(raw)).convert("RGBA")
        assert im.size==(64,64)
        im=im.resize((48,48),Image.Resampling.NEAREST)
        if x["side"]=="enemy": im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        frame=bytearray()
        for r,g,b,alpha in im.getdata():
            v=((r>>3)<<11)|((g>>2)<<5)|(b>>3) if alpha>=128 else 0xf81f
            if alpha>=128 and v==0xf81f:v=0xf81e
            frame.extend(struct.pack("<H",v))
        path=Path(a.sd)/"ChaosHead"/"units"/x["side"]/f'{x["id"]:02d}.rgb'
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(frame*8)
print("Imported 200 static sprites; current firmware uses IDs 0-39 only.")
