import io, json, tempfile, unittest
from pathlib import Path
from PIL import Image
from first_bubble import build, tinted, ROOT
from stage_catalog import plan

class FirstBubble(unittest.TestCase):
    def test_preserve_package(self):
        from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED, ZIP_STORED
        import hashlib
        row = json.loads((ROOT/'tools/catalog-0395.json').read_text(encoding='utf8'))[0]
        names = ['Images/chatroomBubble%s01@%dx.png' % (s,k)
                 for s in ('Receive','Send') for k in (2,3)]
        buf = io.BytesIO()
        Image.new('RGBA',(80,80),(245,210,183,253)).save(buf,'PNG')
        css = ("-kakaotalk-theme-id: '%s';\n-kakaotalk-theme-version: '0.39.3';\n" % row['id']).encode()
        for method in (ZIP_STORED, ZIP_DEFLATED):
            with tempfile.TemporaryDirectory() as tmp:
                base = Path(tmp)
                file = base/row['file']
                out = base/'dest'
                out.mkdir()
                with ZipFile(file,'w') as z:
                    for n in ['Images/', 'KakaoTalkTheme.css', *names, 'Images/unchanged.png']:
                        info = ZipInfo(n,(2020,1,1,0,0,0))
                        info.create_system = 0
                        info.external_attr = 0x41fd0010 if n=='Images/' else 0x81b60000
                        blob = b'' if n=='Images/' else css if n.endswith('.css') else buf.getvalue()
                        z.writestr(info,blob,compress_type=method if n=='Images/' else ZIP_DEFLATED,compresslevel=1)
                row['sha256'] = hashlib.sha256(file.read_bytes()).hexdigest()
                build(row,base,out)
                with ZipFile(file) as a, ZipFile(out/file.name) as b:
                    self.assertIsNone(b.testzip())
                    self.assertEqual(a.namelist(),b.namelist())
                    self.assertEqual([n for n in a.namelist() if a.read(n)!=b.read(n)],names)
                    for i,j in zip(a.infolist(),b.infolist()):
                        for attr in ('date_time','create_system','external_attr','flag_bits','compress_type'):
                            self.assertEqual(getattr(i,attr),getattr(j,attr))
                        if i.filename not in names:
                            def raw(z,entry):
                                z.fp.seek(entry.header_offset)
                                return z.fp.read(30+len(entry.filename)+entry.compress_size)
                            self.assertEqual(raw(a,i),raw(b,j))

    def test_archive(self):
        active, legacy = plan()
        self.assertEqual(active['cat-stationery.ktheme'],
                         '5d2c85c913cac523538e6d57e863d6b1aea1e243764705d22d24d891af193b28')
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
