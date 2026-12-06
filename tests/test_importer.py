import hashlib,io,json,struct,subprocess,sys,tempfile,unittest,zipfile,zlib
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
class ImporterTests(unittest.TestCase):
 def invoke(self,pack,sd):return subprocess.run([sys.executable,str(ROOT/'tools/import_sprite_pack.py'),str(pack),str(sd)],capture_output=True,text=True)
 def make_pack(self,folder,size=(384,48),bad_hash=False,duplicate=False):
  image=Image.new('RGBA',size,(45,190,210,255));buffer=io.BytesIO();image.save(buffer,format='PNG');raw=buffer.getvalue();entry=dict(side='ally',id=0,path='unit.png',sha256='0'*64 if bad_hash else hashlib.sha256(raw).hexdigest());pack=folder/'pack.zip'
  with zipfile.ZipFile(pack,'w') as z:z.writestr('manifest.json',json.dumps([entry,entry] if duplicate else [entry]));z.writestr('unit.png',raw)
  return pack
 def test_current_sheet_canonical_ids_and_sizes(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);sd=root/'sd';result=self.invoke(self.make_pack(root),sd);self.assertEqual(result.returncode,0,result.stderr);body=sd/'ChaosHead/units/human-ally/00.rgb';self.assertEqual(body.stat().st_size,36864);self.assertEqual(json.loads((sd/'ChaosHead/manifest.json').read_text())['records'][0]['id'],0)
 def test_legacy_64_supported_without_claiming_animation(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);result=self.invoke(self.make_pack(root,(64,64)),root/'sd');self.assertEqual(result.returncode,0,result.stderr);self.assertIn('remain static',result.stdout)
 def test_bad_checksum_duplicate_and_shape_do_not_write(self):
  for options in ({'bad_hash':True},{'duplicate':True},{'size':(32,32)}):
   with tempfile.TemporaryDirectory() as t:
    root=Path(t);result=self.invoke(self.make_pack(root,**options),root/'sd');self.assertNotEqual(result.returncode,0);self.assertFalse((root/'sd/ChaosHead').exists())
 def test_changed_body_preserves_files_and_invalidates_rig_ref(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);sd=root/'sd';base=sd/'ChaosHead';base.mkdir(parents=True);(base/'keep.txt').write_text('protected');(base/'old.chr').write_bytes(b'preserved original rig')
   catalog=json.loads((ROOT/'runtime/catalog.json').read_text());records=[dict(kind=1,id=0,path='/ChaosHead/units/human-ally/00.rgb',bytes=36864,crc=0,sha256='1'*64),dict(kind=2,id=0,path='/ChaosHead/old.chr',bytes=22,crc=0,sha256='2'*64)]
   (base/'manifest.json').write_text(json.dumps(dict(version=1,catalogCrc=catalog['catalogCrc'],records=records)));result=self.invoke(self.make_pack(root),sd);self.assertEqual(result.returncode,0,result.stderr);new=json.loads((base/'manifest.json').read_text());self.assertEqual(len(new['records']),1);self.assertEqual((base/'keep.txt').read_text(),'protected');self.assertTrue((base/'old.chr').exists());binary=(base/'manifest.bin').read_bytes();magic,version,count,n,crc,catalog_crc=struct.unpack_from('<4sHHIII',binary);self.assertEqual((magic,version,count,n),(b'CHMF',1,1,140));self.assertEqual(crc,zlib.crc32(binary[20:]));self.assertEqual(catalog_crc,catalog['catalogCrc'])
if __name__=='__main__':unittest.main()
