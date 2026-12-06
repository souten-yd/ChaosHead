import importlib.util,json,shutil,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('story_verify',ROOT/'story/verify.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class StoryAssetTests(unittest.TestCase):
 def test_real_assets_valid_but_draft_is_not_complete(self):
  result=module.verify();self.assertTrue(result['schemaValid'],result['errors']);self.assertEqual(result['actualBasePortraits'],65);self.assertFalse(result['productionComplete']);self.assertFalse(result['animationLayersComplete'])
 def test_missing_and_corrupt_actual_files_rejected(self):
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory);shutil.copytree(ROOT/'story',root/'story');(root/'runtime').mkdir()
   for name in ['stages.json','factions.json']:shutil.copyfile(ROOT/'runtime'/name,root/'runtime'/name)
   p=root/'story/portraits/f0_0/front.rgb';p.write_bytes(b'broken');result=module.verify(root);self.assertFalse(result['schemaValid']);self.assertTrue(any('RGB' in e or 'size' in e for e in result['errors']))
   p=root/'story/portraits/f0_1/front.png';p.unlink();self.assertFalse(module.verify(root)['schemaValid'])
 def test_unknown_state_and_faction_do_not_pass(self):
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory);shutil.copytree(ROOT/'story',root/'story');(root/'runtime').mkdir()
   for name in ['stages.json','factions.json']:shutil.copyfile(ROOT/'runtime'/name,root/'runtime'/name)
   p=root/'story/campaign.json';data=json.loads(p.read_text());data[0]['scenes']['before'][0]['expression']='unimplemented';data[0]['enemyFaction']=99;p.write_text(json.dumps(data));result=module.verify(root);self.assertFalse(result['schemaValid']);self.assertTrue(any('Unknown expression' in e for e in result['errors']))
if __name__=='__main__':unittest.main()
