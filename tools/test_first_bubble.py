import io, json, tempfile, unittest
from pathlib import Path
from PIL import Image
from first_bubble import build, tinted, ROOT
from stage_catalog import plan

class FirstBubble(unittest.TestCase):
    def test_archive(self):
        active, legacy = plan()
        self.assertEqual((len(active),len(legacy)), (10,461))
        self.assertFalse(active.keys() & legacy.keys())

    def test_corrupt_source(self):
        row = json.loads((ROOT/'tools/catalog-0395.json').read_text(encoding='utf8'))[0]
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder/row['file']).write_bytes(b'corrupt')
            with self.assertRaisesRegex(ValueError, 'hash mismatch'):
                build(row,folder,folder)

    def test_glow_and_alpha(self):
        data = io.BytesIO()
        image = Image.new('RGBA',(3,3),(40,30,20,246))
        image.putpixel((0,0),(255,55,50,190))
        image.save(data,'PNG')
        result = Image.open(io.BytesIO(tinted(data.getvalue(),'285903',True)))
        self.assertEqual(result.getpixel((0,0)),image.getpixel((0,0)))
        self.assertEqual(result.getpixel((1,1)),(40,89,3,246))

if __name__=='__main__':
    unittest.main()
