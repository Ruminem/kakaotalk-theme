import json, unittest, tempfile, sys
from pathlib import Path
from neon398 import BASE, ROOT, NEON, NAMES, images, make, verify, sha
from stage_catalog import plan
from zipfile import ZipFile
class TestNeon(unittest.TestCase):
    def test_catalog(self):
        active, legacy=plan()
        self.assertEqual(len(legacy),461)
        self.assertEqual({r['slug'] for r in BASE if active[r['file']]!=r['sha256']},NEON)
        for slug in NEON:
            self.assertEqual(set(images(slug)),set(NAMES))
    def test_bad_checksum(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            (folder/BASE[0]['file']).write_bytes(b'invalid')
            with self.assertRaisesRegex(ValueError,'source checksum'):
                make(folder,folder/'out')
    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(sys.argv_base)
            out=Path(tmp)/'out'
            self.assertEqual(make(base,out),json.loads((ROOT/'tools/catalog-0398.json').read_text(encoding='utf8')))
            item=next(r for r in BASE if r['slug']=='star-arcade')
            data=(out/item['file']).read_bytes()
            broken=bytearray(data)
            with ZipFile(out/item['file']) as z:
                broken[z.start_dir+38]^=1
            with self.assertRaisesRegex(ValueError,'directory metadata'):
                verify((base/item['file']).read_bytes(),bytes(broken),images('star-arcade'))
if __name__=='__main__':
    sys.argv_base=sys.argv.pop(1)
    unittest.main()
